#!/usr/bin/env python3
"""stills.py s1:6.5 s3:20 ... : full-size test frames of the current script.json at seconds counted from each SCENE's start, plus a tiled sheet /tmp/recap/out/tile.jpg.
stills.py --from <video.mp4> <sheet.jpg> s1:6.5 s3:20 ... : the same moments pulled from a FINISHED file, three across, 960 px each."""
import json, os, subprocess, sys
from PIL import Image
SRC, OUT = '/tmp/recap/src/', '/tmp/recap/out/'; a = sys.argv[1:]; film = None
if not a: raise SystemExit(__doc__)
if a[0] == '--from': film, sheet, a = a[1], a[2], a[3:]
T = json.load(open(OUT + 'timings.json')); t0 = {}; at = 0.0
for s in json.load(open(SRC + 'script.json')): t0[s['id']] = at; at += round((0.40 + T[s['id']]['duration'] + 0.70) * 30) / 30
ts = [round(t0[q.split(':')[0]] + float(q.split(':')[1]), 2) for q in a]
if film:
    im = []
    for t in ts: subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', str(t), '-i', film, '-frames:v', '1', '-q:v', '2', OUT + 'one.jpg'], check=True); im.append(Image.open(OUT + 'one.jpg').copy())
    cols = 3
else:
    for t in ts:
        if os.path.exists(OUT + 'v2_%07.2f.jpg' % t): os.remove(OUT + 'v2_%07.2f.jpg' % t)      # so an old frame is never mistaken for a new one
    r = subprocess.run(['python3', 'render2.py', 'test'], cwd=SRC, env=dict(os.environ, STILLS=','.join(map(str, ts))), capture_output=True, text=True)
    if r.returncode: raise SystemExit(r.stderr[-2500:])
    print(r.stdout.strip()[-600:]); im = [Image.open(OUT + 'v2_%07.2f.jpg' % t) for t in ts]; cols = 2; sheet = OUT + 'tile.jpg'
m = Image.new('RGB', (960 * cols, 540 * -(-len(im) // cols)))
for k, x in enumerate(im): m.paste(x.resize((960, 540), Image.LANCZOS), (k % cols * 960, k // cols * 540))
m.save(sheet, quality=90); print('sheet:', sheet, '| frame times:', ts)
