# One take per episode, cut by word timings: aligns the script to a timed transcription of the take, snaps each
# sentence boundary to the nearest measured pause, writes s1..sN.wav and timings.json, then re-transcribes every piece
# with a second, local transcriber and measures the pitch of every scene.
import json, sys, re, glob, difflib, numpy as np, soundfile as sf
O = '/tmp/recap/out/'; scenes = json.load(open('/tmp/recap/src/script.json')); W = json.load(open(sys.argv[1]))['words']
x, sr = sf.read(O + 'take.wav', dtype='float32')
if x.ndim > 1: x = x.mean(1)
hop = int(sr * 0.01); n = len(x) // hop
e = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2)) for i in range(n)]); voiced = e > max(0.02 * e.max(), 1e-4)
first = int(np.argmax(voiced)); last = n - int(np.argmax(voiced[::-1])); gaps, i = [], first
while i < last:
    if not voiced[i]:
        j = i
        while j < last and not voiced[j]: j += 1
        if j - i >= 8: gaps.append((i * 0.01, j * 0.01))
        i = j
    else: i += 1
norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
parts = [(sc['id'], p[0], p[1]) for sc in scenes for p in sc['parts']]
stok, pstart, sorig = [], [], []
for _, text, _ in parts:
    pstart.append(len(stok)); stok += [norm(w) for w in text.split() if norm(w)]; sorig += [w for w in text.split() if norm(w)]
atok = [norm(w['text']) for w in W]
m = {}
for a, b, size in difflib.SequenceMatcher(None, stok, atok, autojunk=False).get_matching_blocks():
    for k in range(size): m[a + k] = b + k
def asr_index(i):
    # the boundary lies between script words i-1 and i; anchor on whichever matched word is nearer, the one before first
    if i - 1 in m: return m[i - 1] + 1
    if i in m: return m[i]
    kb = max([k for k in m if k < i], default=None); ka = min([k for k in m if k > i], default=None)
    if ka is None or (kb is not None and i - kb <= ka - i): return min(len(W) - 1, m[kb] + (i - kb))
    return max(0, m[ka] - (ka - i))
cuts = []
for k in range(1, len(parts)):
    j = asr_index(pstart[k]); t_end = W[j - 1]['end_ms'] / 1000; t_start = W[j]['start_ms'] / 1000
    cand = [g for g in gaps if g[1] > t_end - 0.15 and g[0] < t_start + 0.15 and (not cuts or g[0] >= cuts[-1][1])]
    g = max(cand, key=lambda g: min(g[1], t_start + 0.15) - max(g[0], t_end - 0.15)) if cand else ((t_end, t_start) if t_start - t_end >= 0.05 else (t_start - 0.06, t_start))
    cuts.append(g); print('cut %2d  words say %.2f-%.2f  pause %.2f-%.2f%s  -> %s' % (k, t_end, t_start, g[0], g[1], '' if cand else '  (NO PAUSE FOUND)', parts[k][1][:38]))
starts = [first * 0.01] + [b for a, b in cuts]; ends = [a for a, b in cuts] + [last * 0.01]
import sherpa_onnx
d = glob.glob('/tmp/recap/asr/*/')[0]
rec = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=d + 'tiny.en-encoder.int8.onnx', decoder=d + 'tiny.en-decoder.int8.onnx', tokens=d + 'tiny.en-tokens.txt', num_threads=2)
def f0(seg):
    nn = int(sr * 0.04); hp = int(sr * 0.02); lo, hi = int(sr / 400), int(sr / 70); out = []; thr = 0.3 * np.sqrt(np.mean(seg ** 2))
    for i in range(0, len(seg) - nn, hp):
        w = seg[i:i + nn] - np.mean(seg[i:i + nn])
        if np.sqrt(np.mean(w ** 2)) < thr: continue
        ac = np.correlate(w, w, 'full')[nn - 1:]
        if ac[0] <= 0: continue
        k = lo + int(np.argmax(ac[lo:hi]))
        if ac[k] / ac[0] > 0.45: out.append(sr / k)
    return float(np.median(out)) if out else float('nan')
tw = [(W[m[i]]['start_ms'] / 1000, W[m[i]]['end_ms'] / 1000) if i in m else None for i in range(len(stok))]
def word_times(lo, hi, a, b):
    out = [tw[i] for i in range(lo, hi)]; n = len(out); i = 0
    while i < n:
        if out[i] is None:
            j = i
            while j < n and out[j] is None: j += 1
            t0 = out[i - 1][1] if i > 0 else a; t1 = out[j][0] if j < n else b; step = max(0.0, t1 - t0) / (j - i)
            for q in range(i, j): out[q] = (t0 + (q - i) * step, t0 + (q - i + 1) * step)
            i = j
        else: i += 1
    return [(min(max(s0, a), b), min(max(e0, a), b)) for s0, e0 in out]
T, k, bad = {}, 0, 0
for sc in scenes:
    mm = len(sc['parts']); a0 = max(0.0, starts[k] - 0.04); b0 = min(len(x) / sr, ends[k + mm - 1] + 0.06); seg = x[int(a0 * sr):int(b0 * sr)]
    sf.write(O + sc['id'] + '.wav', seg, sr); p = f0(seg); flag = '' if 145 <= p <= 230 else '  <-- OUTSIDE THE NARRATOR RANGE'; bad += bool(flag)
    T[sc['id']] = {'parts': [[round(starts[k + q] - a0, 3), sc['parts'][q][1]] for q in range(mm)],
                   'sentences': [[round(starts[k + q] - a0, 3), round(ends[k + q] - a0, 3), sc['parts'][q][0]] for q in range(mm)], 'duration': round(b0 - a0, 3)}
    T[sc['id']]['t0'] = round(a0, 3); T[sc['id']]['words'] = []
    for q in range(mm):
        lo = pstart[k + q]; hi = pstart[k + q + 1] if k + q + 1 < len(pstart) else len(stok)
        T[sc['id']]['words'].append([[sorig[lo + z], round(s0 - a0, 3), round(e0 - a0, 3)] for z, (s0, e0) in enumerate(word_times(lo, hi, starts[k + q], ends[k + q]))])
    print('%s  pitch %.0f Hz%s' % (sc['id'], p, flag))
    for q in range(mm):
        s2 = x[int(max(0, starts[k + q] - 0.05) * sr):int((ends[k + q] + 0.08) * sr)]
        if len(s2) < 2 * sr: s2 = np.concatenate([np.zeros(sr // 2, dtype='float32'), s2, np.zeros(sr // 2, dtype='float32')])   # very short pieces can crash the transcriber
        st = rec.create_stream(); st.accept_waveform(sr, s2); rec.decode_stream(st)
        print('   script: %s\n   heard : %s' % (sc['parts'][q][0], st.result.text.strip()))
    k += mm
json.dump(T, open(O + 'timings.json', 'w')); print('take pitch %.0f Hz, scenes out of range: %d' % (f0(x), bad))
import os; sys.stdout.flush(); os._exit(0)      # leave without the transcriber's teardown, which sometimes crashes
