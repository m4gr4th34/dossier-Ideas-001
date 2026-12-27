# free_voice.py <episode id> [voice number]: the free voice (Kokoro, runs here, costs nothing). Reads /tmp/recap/eps/<id>.json,
# voices each part whole, joins them with pauses, and writes <id>.wav and <id>.words.json in the same form the paid voice's
# transcription has, so make_ep.sh runs unchanged. Word times are estimated from letter counts inside each part's measured span.
import sys, json, re, glob, numpy as np, sherpa_onnx, soundfile as sf
ep = sys.argv[1]; sid = int(sys.argv[2]) if len(sys.argv) > 2 else 3; E = '/tmp/recap/eps/'; SR = 24000
m = glob.glob('/tmp/recap/model/*/')[0]
tts = sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(
    kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(model=m + 'model.onnx', voices=m + 'voices.bin', tokens=m + 'tokens.txt', data_dir=m + 'espeak-ng-data', dict_dir=m + 'dict',
        lexicon=m + 'lexicon-us-en.txt,/tmp/recap/src/extra-lexicon.txt,' + m + 'lexicon-zh.txt', lang='en-us'), num_threads=2, provider='cpu'), max_num_sentences=10))
def trim(x, thr=0.012):
    idx = np.where(np.abs(x) > thr)[0]; return x[max(0, idx[0] - 600): idx[-1] + 1800] if len(idx) else x
def pause_after(text): return 0.45 + min(0.45, 0.022 * len(text.split())) + (0.20 if text.rstrip().endswith('?') else 0.0)
def spans(x):                                                     # stretches of speech inside one part, split at pauses of 0.18 s or more
    hop = 240; n = len(x) // hop; e = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2)) for i in range(n)]); v = e > max(0.03 * e.max(), 1e-4); out = []; i = 0
    while i < n:
        if v[i]:
            j = i
            while j < n and (v[j] or not v[j:j + 18].sum() == 0): j += 1
            out.append((i * 0.01, j * 0.01)); i = j
        else: i += 1
    return out
chunks, words, t = [], [], 0.0; scenes = json.load(open(E + ep + '.json'))
for si, sc in enumerate(scenes):
    for pi, (text, st) in enumerate(sc['parts']):
        x = trim(np.asarray(tts.generate(text, sid=sid, speed=0.92).samples, dtype='float32')); sp = spans(x); ws = text.split()
        sents, cur = [], []
        for w in ws:
            cur.append(w)
            if w[-1] in '.?!:': sents.append(cur); cur = []
        if cur: sents.append(cur)
        if len(sp) != len(sents): sp = [(sp[0][0], sp[-1][1])]; sents = [ws]            # pauses and sentences do not line up: spread the words over the whole part
        for (a, b), sw in zip(sp, sents):
            wt = [len(re.sub(r'[^A-Za-z0-9]', '', w)) + 1.5 + (2.5 if w[-1] in ',;' else 0) for w in sw]; tot = sum(wt); c = a
            for w, q in zip(sw, wt):
                d = (b - a) * q / tot; words.append({'text': w, 'start_ms': int((t + c) * 1000), 'end_ms': int((t + c + d * 0.92) * 1000)}); c += d
        chunks.append(x); t += len(x) / SR
        last = pi == len(sc['parts']) - 1; gap = (0.95 if last else pause_after(text)) if not (last and si == len(scenes) - 1) else 0.3
        chunks.append(np.zeros(int(gap * SR), dtype='float32')); t += int(gap * SR) / SR
    print(sc['id'], 'through %.1fs' % t, flush=True)
sf.write(E + ep + '.wav', np.concatenate(chunks), SR)
json.dump({'text': ' '.join(w['text'] for w in words), 'provider': 'local', 'model': 'kokoro-multi-lang-v1_0 voice %d' % sid, 'words': words}, open(E + ep + '.words.json', 'w'))
print('free voice: %.1f s, %d words, cost 0' % (t, len(words)))
