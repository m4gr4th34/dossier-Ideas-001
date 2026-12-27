# Assembles the recap: one encoded file per scene, joined without re-encoding, then the narration added.
# Picture changes and captions use the measured sentence timings from tts.py.
import json, subprocess, os, sys, glob, numpy as np, soundfile as sf
O = '/tmp/recap/out/'; FPS = 30; LEAD, TAIL = 0.40, 0.70
name = sys.argv[1] if len(sys.argv) > 1 else 'recap'
scenes = json.load(open('/tmp/recap/src/script.json')); T = json.load(open(O + 'timings.json')); track, files, srt, t0 = [], [], [], 0.0
def stamp(t): return '%02d:%02d:%02d,%03d' % (t // 3600, t % 3600 // 60, t % 60, round(t % 1 * 1000) % 1000)
for sc in scenes:
    x, sr = sf.read(O + sc['id'] + '.wav', dtype='float32'); tm = T[sc['id']]
    D = round((LEAD + tm['duration'] + TAIL) * FPS) / FPS
    cuts = []
    for t, st in tm['parts']:
        if not cuts or cuts[-1][1] != st: cuts.append([max(0.0, LEAD + t - 0.12), st])   # picture leads the voice slightly
    cuts[0][0] = 0.0
    lst = O + sc['id'] + '.txt'
    with open(lst, 'w') as f:
        for k, (c0, st) in enumerate(cuts):
            c1 = cuts[k + 1][0] if k + 1 < len(cuts) else D
            dur = c1 - c0; tr = sorted(glob.glob(O + 'frames/%s_%d_a*.png' % (sc['id'], st))) if k > 0 else []
            if tr and dur > len(tr) / FPS + 0.1:              # the in-between frames that carry the new part of the picture in
                for t in tr: f.write("file '%s'\nduration %.4f\n" % (t, 1 / FPS))
                dur -= len(tr) / FPS
            f.write("file '%sframes/%s_%d.png'\nduration %.4f\n" % (O, sc['id'], st, dur))
        f.write("file '%sframes/%s_%d.png'\n" % (O, sc['id'], cuts[-1][1]))
    tmp = O + sc['id'] + '.tmp.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-vf',
        'fps=%d,format=yuv420p,fade=t=in:st=0:d=0.3,fade=t=out:st=%.3f:d=0.3' % (FPS, D - 0.3),
        '-t', '%.4f' % D, '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', tmp], check=True)
    os.replace(tmp, O + sc['id'] + '.mp4'); files.append(O + sc['id'] + '.mp4')
    n = int(round(D * sr)); a = np.zeros(n, dtype='float32'); i0 = int(LEAD * sr); a[i0:i0 + len(x)] = x[:n - i0]; track.append(a)
    for s0, s1, text in tm['sentences']: srt.append((t0 + LEAD + s0, t0 + LEAD + s1 + 0.25, text))
    t0 += D
sf.write(O + 'narration.wav', np.concatenate(track), sr)
open(O + name + '.srt', 'w').write(''.join('%d\n%s --> %s\n%s\n\n' % (i + 1, stamp(a), stamp(b), txt) for i, (a, b, txt) in enumerate(srt)))
open(O + 'join.txt', 'w').write(''.join("file '%s'\n" % f for f in files))
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', O + 'join.txt', '-c', 'copy', O + 'silent.mp4'], check=True)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', O + 'silent.mp4', '-i', O + 'narration.wav', '-map', '0:v', '-map', '1:a',
    '-c:v', 'copy', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-shortest', O + name + '.tmp.mp4'], check=True)
os.replace(O + name + '.tmp.mp4', O + name + '.mp4'); print('built', name, '%.1fs' % t0)
