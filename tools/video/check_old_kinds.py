#!/usr/bin/env python3
"""check_old_kinds.py <backup viz3.py> <old episode id> [seconds,seconds,...] : proves that a change to viz3.py left older pictures alone.
Draws the same stills of an older episode with the backup and with the current viz3.py and compares them pixel by pixel (0 = identical).
It works on a temporary copy of the renderer and puts script.json, the take, the timings and the cut scenes back afterwards. Never run it during a build."""
import sys, os, glob, shutil, subprocess, tempfile, numpy as np
from PIL import Image
SRC, OUT, EPS = '/tmp/recap/src/', '/tmp/recap/out/', '/tmp/recap/eps/'
if len(sys.argv) < 3: raise SystemExit(__doc__)
if subprocess.run(['pgrep', '-f', '^python3 render2.py'], capture_output=True).stdout: raise SystemExit('a render is running: wait for it')
bak, ep = os.path.abspath(sys.argv[1]), sys.argv[2]; times = sys.argv[3] if len(sys.argv) > 3 else '6,30,48,75,105,150'
for f in (bak, EPS + ep + '.json', EPS + ep + '.wav', EPS + ep + '.words.json'):
    if not os.path.exists(f): raise SystemExit('missing: ' + f)
tmp = tempfile.mkdtemp(prefix='oldkinds_'); keep = [SRC + 'script.json', OUT + 'take.wav', OUT + 'timings.json'] + glob.glob(OUT + 's[0-9]*.wav'); keep = [f for f in keep if os.path.exists(f)]; os.makedirs(tmp + '/keep')
for f in keep: shutil.copy2(f, tmp + '/keep/' + os.path.basename(f))
worst = 0
try:
    shutil.copy(EPS + ep + '.json', SRC + 'script.json'); shutil.copy(EPS + ep + '.wav', OUT + 'take.wav')
    for _ in range(3):
        if subprocess.run(['python3', SRC + 'split_words.py', EPS + ep + '.words.json'], cwd=SRC, capture_output=True).returncode == 0: break
    else: raise SystemExit('split_words.py failed on ' + ep)
    pics = {}
    for name, viz in (('backup', bak), ('current', SRC + 'viz3.py')):
        d = tmp + '/' + name; os.makedirs(d)
        for f in glob.glob(SRC + '*.py') + glob.glob(SRC + '*.txt'): shutil.copy(f, d)
        shutil.copy(viz, d + '/viz3.py'); r = subprocess.run(['python3', 'render2.py', 'test'], cwd=d, env=dict(os.environ, STILLS=times), capture_output=True, text=True)
        if r.returncode: raise SystemExit(name + ' failed:\n' + r.stderr[-1500:])
        if name == 'backup': print([l for l in r.stdout.splitlines() if l.startswith('PLAN')][0])
        pics[name] = [np.asarray(Image.open(OUT + 'v2_%07.2f.jpg' % float(t))).astype(int) for t in times.split(',')]
    for t, a, b in zip(times.split(','), pics['backup'], pics['current']): d = np.abs(a - b); worst = max(worst, d.max()); print('%7ss  largest difference %d, pixels that differ %d' % (t, d.max(), (d.max(2) > 0).sum()))
    print('SAME' if worst == 0 else 'CHANGED: an older picture is no longer what it was')
finally:
    for f in keep: shutil.copy2(tmp + '/keep/' + os.path.basename(f), f)
    shutil.rmtree(tmp); print('script.json, take, timings and scene cuts put back')
