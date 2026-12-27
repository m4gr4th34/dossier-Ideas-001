# Renderer 2: draws every frame (1920x1080, 30 a second), so anything can move at any moment.
# Reads the same script.json (scenes, parts, screen) and timings.json (from split_words.py) as the first renderer.
# What it adds: a widescreen two-pane layout (words left, the number or chart on a stage at the right), a living background,
# captions that follow the voice word by word, eased and staggered entrances, older lines dimming as new ones arrive,
# scenes that slide into each other without going to black, charts that draw themselves, soft sound cues made in code,
# and a thumbnail. Paragraph elements are not shown: the captions carry the sentences.
import json, sys, os, re, math, subprocess, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
O = '/tmp/recap/out/'; W, H, FPS = 1920, 1080, 30; LEAD, TAIL = 0.40, 0.70; Z = 2
name = sys.argv[1] if len(sys.argv) > 1 else 'recap'
scenes = json.load(open('/tmp/recap/src/script.json')); T = json.load(open(O + 'timings.json'))
PAL = {'teal': ((12, 143, 134), (54, 196, 184)), 'amber': ((170, 120, 36), (238, 192, 98)), 'violet': ((112, 98, 204), (176, 162, 246)),
       'blue': ((38, 118, 190), (112, 182, 242)), 'rose': ((176, 74, 110), (240, 140, 170))}
ACCD, ACC = PAL[scenes[0].get('theme', 'teal')]
INK1, INK2 = (25, 44, 52), (10, 18, 23)
WHITE, SOFT, DIM, SRC, CORAL, AMBER, AHEAD = (255, 255, 255), (214, 224, 222), (70, 92, 98), (132, 158, 162), (236, 150, 118), (224, 178, 92), (120, 142, 147)
COL = {'white': WHITE, 'soft': SOFT, 'dim': DIM, 'teal': ACC, 'coral': CORAL, 'amber': AMBER, 'src': SRC}
F = lambda n, s: ImageFont.truetype('/tmp/fonts/' + n, int(round(s)))
serif = lambda s: F('Spectral-SemiBold.ttf', s); body = lambda s: F('Spectral-Regular.ttf', s); mono = lambda s: F('IBMPlexMono-Medium.ttf', s)
SCR = ImageDraw.Draw(Image.new('RGBA', (8, 8)))
clamp = lambda p: min(1.0, max(0.0, p)); ease = lambda p: 1 - (1 - clamp(p)) ** 3
def back(p):                                                    # eases past its target and settles: used for bars
    p = clamp(p); c = 1.4; return 1 + (c + 1) * (p - 1) ** 3 + c * (p - 1) ** 2
def counted(text, p):
    m = re.match(r'^([+\-\u2212]?)(\d[\d,]*)(\.\d+)?(\D*)$', text)
    if not m or p >= 1: return text
    v = float((m.group(2) + (m.group(3) or '')).replace(',', '')) * ease(p); dec = len(m.group(3) or '.') - 1
    return m.group(1) + (('{:,.%df}' % dec).format(v) if ',' in m.group(2) else ('%%.%df' % dec) % v) + m.group(4)
def wrap(text, font, maxw):
    lines, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if SCR.textlength(t, font=font) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w
    return lines + [cur]
def swidth(text, font, sp): return sum(SCR.textlength(c, font=font) + sp for c in text)
def spaced(d, xy, text, font, fill, sp):
    x, y = xy
    for ch in text: d.text((x, y), ch, font=font, fill=fill); x += SCR.textlength(ch, font=font) + sp
def canvas(w, h): im = Image.new('RGBA', (int(w * Z) + 8, int(h * Z) + 8), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
def fin(im): return im.resize((max(1, im.width // Z), max(1, im.height // Z)), Image.LANCZOS)

# ---- one sprite per element; `p` is its progress while it arrives (a list of per-row values for bars) ----
def sprite(el, maxw, p=1.0, big_title=False):
    t = el['t']; c = COL[el.get('col', 'white')]
    if t in ('title', 'para', 'bar'):
        if t == 'title': sz = (92 if big_title else 68) if len(el['text']) < 46 else (78 if big_title else 60); f = serif(sz * Z); col = c; lh = sz * 1.13; ind = 0
        elif t == 'bar': sz = min(el.get('size', 56), 60 if big_title else 50); f = serif(sz * Z); col = COL[el.get('col', 'teal')]; lh = sz * 1.2; ind = 30
        else: sz = min(el.get('size', 44), 54 if big_title else 46); f = serif(sz * Z); col = COL[el.get('col', 'soft')]; lh = sz * 1.22; ind = 0
        lines = wrap(el['text'], f, (maxw - ind) * Z); im, d = canvas(maxw, lh * len(lines) + 12)
        for k, l in enumerate(lines): d.text((ind * Z, k * lh * Z), l, font=f, fill=col)
        if t == 'bar': d.rounded_rectangle([0, 10 * Z, 6 * Z, (lh * len(lines) + 2) * Z], radius=3 * Z, fill=col)
        return fin(im)
    if t == 'tag':
        f = mono(21 * Z); lines = wrap(el['text'], f, maxw * Z * 0.82); im, d = canvas(maxw, 34 * len(lines))
        for k, l in enumerate(lines): spaced(d, (0, k * 34 * Z), l, f, COL[el.get('col', 'soft')], 2 * Z)
        return fin(im)
    if t == 'chips':
        f = mono(19 * Z); x = y = 0; rows = []
        for text, col in el['items']:
            w = swidth(text, f, 1.5 * Z) + 26 * Z
            if x > 0 and x + w > maxw * Z: x = 0; y += 52 * Z
            rows.append((x, y, w, text, col)); x += w + 14 * Z
        im, d = canvas(maxw, y / Z + 46)
        for x, y, w, text, col in rows:
            d.rounded_rectangle([x, y, x + w, y + 40 * Z], radius=20 * Z, outline=COL[col], width=2 * Z); spaced(d, (x + 13 * Z, y + 8 * Z), text, f, COL[col], 1.5 * Z)
        return fin(im)
    if t == 'src':
        f = mono(16 * Z); lines = [l for part in el['text'].split(' | ') for l in wrap(part, f, maxw * Z * 0.8)]; im, d = canvas(maxw, 26 * len(lines))
        for k, l in enumerate(lines): spaced(d, (0, k * 26 * Z), l, f, SRC, 1.5 * Z)
        return fin(im)
    if t == 'big':
        sz = min(el.get('size', 220) * 1.15, 250)
        while SCR.textlength(el['text'], font=serif(sz * Z)) > maxw * Z and sz > 60: sz -= 8
        f = serif(sz * Z); cap = el.get('cap', []); im, d = canvas(maxw, sz * 1.02 + 40 * len(cap) + 16)
        txt = counted(el['text'], p); glow = Image.new('RGBA', im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
        gd.text((0, -0.20 * sz * Z), txt, font=f, fill=c + (110,)); im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(14 * Z)))
        d.text((0, -0.20 * sz * Z), txt, font=f, fill=c)
        for k, s in enumerate(cap): spaced(d, (4 * Z, (sz * 1.0 + 8 + k * 38) * Z), s, mono(23 * Z), SOFT, 2 * Z)
        return fin(im)
    if t == 'bars':
        rows = el['rows']; top = max(r[1] for r in rows); full = (maxw - 190) * Z; pr = p if isinstance(p, list) else [p] * len(rows)
        im, d = canvas(maxw, 118 * len(rows))
        for k, r in enumerate(rows):
            if pr[k] <= 0: continue
            y = k * 118 * Z; a = int(255 * ease(pr[k] * 2)); spaced(d, (0, y), r[0], mono(21 * Z), SOFT + (a,), 2 * Z)
            w = max(8 * Z, full * r[1] / top * back(pr[k])); d.rounded_rectangle([0, y + 36 * Z, w, y + 92 * Z], radius=10 * Z, fill=COL[r[2]])
            d.text((w + 18 * Z, y + 30 * Z), r[3], font=serif(50 * Z), fill=WHITE + (a,))
        return fin(im)
    if t == 'dots':
        r = 15 * Z; im, d = canvas(maxw, 44); x = 0
        for k in range(el['of']):
            box = [x, 4 * Z, x + 2 * r, 4 * Z + 2 * r]
            if k < el['met'] and (k + 1) / max(1, el['met']) <= ease(p) + 1e-9: d.ellipse(box, fill=ACC)
            else: d.ellipse(box, outline=SOFT, width=2 * Z)
            x += 2 * r + 12 * Z
        spaced(d, (x + 12 * Z, 9 * Z), el['text'], mono(19 * Z), SOFT, 2 * Z); return fin(im)
    if t == 'curve':                                             # a chart of real numbers that draws itself from left to right
        hh = el.get('h', 320); im, d = canvas(maxw, hh + 70); x0, y0, x1, y1 = 64 * Z, 12 * Z, (maxw - 150) * Z, hh * Z
        allp = [q for s in el['series'] for q in s['pts']]; xs = [q[0] for q in allp]; ys = [q[1] for q in allp]
        fy = (lambda v: math.log10(v)) if el.get('logy') else (lambda v: v); lo, hi = fy(min(ys)), fy(max(ys)); xa, xb = min(xs), max(xs)
        X = lambda v: x0 + (v - xa) / (xb - xa) * (x1 - x0); Y = lambda v: y1 - (fy(v) - lo) / (hi - lo) * (y1 - y0)
        d.line([(x0, y0), (x0, y1), (x1, y1)], fill=DIM, width=2 * Z)
        for v in el.get('yticks', []): d.line([(x0 - 6 * Z, Y(v)), (x0, Y(v))], fill=DIM, width=2 * Z); spaced(d, (0, Y(v) - 11 * Z), el.get('yfmt', '%g') % v, mono(15 * Z), SRC, 0)
        for v in el.get('xticks', []): d.line([(X(v), y1), (X(v), y1 + 6 * Z)], fill=DIM, width=2 * Z); spaced(d, (X(v) - 10 * Z, y1 + 10 * Z), '%g' % v, mono(15 * Z), SRC, 0)
        spaced(d, (x0, y1 + 38 * Z), el.get('xlabel', ''), mono(16 * Z), SRC, 1.5 * Z)
        for s in el['series']:
            pts = [(X(a), Y(b)) for a, b in s['pts']]; n = len(pts) - 1; e = ease(p) * n; k = int(e); cut = pts[:k + 1]
            if k < n: fr = e - k; cut.append((pts[k][0] + (pts[k + 1][0] - pts[k][0]) * fr, pts[k][1] + (pts[k + 1][1] - pts[k][1]) * fr))
            if len(cut) > 1: d.line(cut, fill=COL[s['col']], width=5 * Z, joint='curve')
            hx, hy = cut[-1]; d.ellipse([hx - 7 * Z, hy - 7 * Z, hx + 7 * Z, hy + 7 * Z], fill=COL[s['col']])
            if p > 0.85: spaced(d, (hx + 14 * Z, hy - 12 * Z + s.get('dy', 0) * Z), s['name'], mono(16 * Z), COL[s['col']] + (int(255 * clamp((p - 0.85) / 0.15)),), 1 * Z)
        return fin(im)
    raise ValueError(t)

# ---- timeline: scene lengths, when each picture state starts, where every element sits ----
LEFT_T = ('title', 'tag', 'chips', 'bar', 'src'); STAGE_T = ('big', 'bars', 'dots', 'curve')
plan, t_at = [], 0.0
for sc in scenes:
    tm = T[sc['id']]; D = round((LEAD + tm['duration'] + TAIL) * FPS) / FPS; cuts = []
    for t, st in tm['parts']:
        if not cuts or cuts[-1][1] != st: cuts.append([max(0.0, LEAD + t - 0.12), st])
    cuts[0][0] = 0.0
    def when(st):
        for c0, s in cuts:
            if s >= st: return c0
        return None
    els = [e for e in sc['screen'] if e['t'] in LEFT_T + STAGE_T or (e['t'] == 'para' and (e.get('keep') or e.get('font') == 'serif'))]
    stage = [e for e in els if e['t'] in STAGE_T]; left = [e for e in els if e not in stage]
    LW = 880 if stage else 1500; SW = 720; items = []
    for pane, group, x0, mw, gap in (('left', left, 110, LW, 26), ('stage', stage, 1090, SW, 34)):
        sp = [sprite(e, mw, 1.0, big_title=not stage) for e in group]; hsum = sum(s.height for s in sp) + gap * max(0, len(sp) - 1)
        y = max(170, (170 + 880 - hsum) // 2) if pane == 'left' else max(170, (150 + 900 - hsum) // 2)
        if hsum > 720: print('TALL', sc['id'], pane, hsum)
        for e, s in zip(group, sp):
            r = when(e.get('st', 0)); rows = [when(q[4] if len(q) > 4 else e.get('st', 0)) for q in e['rows']] if e['t'] == 'bars' else None
            items.append(dict(el=e, pane=pane, x=x0, y=y, mw=mw, r=r, rows=rows, final=s, big=not stage)); y += s.height + gap
    order = {}
    for it in items:                                             # elements that arrive together follow each other closely
        if it['r'] is not None: k = order.get(it['r'], 0); order[it['r']] = k + 1; it['r2'] = it['r'] + 0.09 * k
    words = [[(w, s + LEAD, e + LEAD) for w, s, e in part] for part in tm.get('words', [])]; chunks = []
    for part in words:                                           # captions: a few words at a time, broken at punctuation
        cur = []
        for w in part:
            cur.append(w)
            if len(cur) >= 7 or (len(cur) >= 3 and w[0][-1] in '.?!:,'): chunks.append(cur); cur = []
        if cur: chunks.append(cur)
    plan.append(dict(sc=sc, t0=t_at, D=D, cuts=cuts, items=items, chunks=chunks, tm=tm)); t_at += D
TOTAL = t_at

# ---- the background: a deep gradient with two soft lights that drift ----
g = np.linspace(0, 1, H)[:, None, None]; BASE = Image.fromarray((np.array(INK1) * (1 - g) + np.array(INK2) * g).astype('uint8').repeat(W, 1), 'RGB')
def blob(rad, col, a):
    yy, xx = np.mgrid[-rad:rad, -rad:rad]; al = np.clip(1 - np.sqrt(xx ** 2 + yy ** 2) / rad, 0, 1) ** 2 * a
    im = np.zeros((2 * rad, 2 * rad, 4), 'uint8'); im[..., :3] = col; im[..., 3] = al.astype('uint8'); return Image.fromarray(im, 'RGBA')
B1, B2 = blob(560, ACCD, 70), blob(460, (60, 90, 120), 60)
f_cap, f_lab = serif(46), mono(22)
CHIP = sprite({'t': 'chips', 'items': [['AI-NARRATED  ·  NOT CHECKED BY A PERSON', 'coral']]}, 700); CHIP = CHIP.crop(CHIP.getbbox())
def put(fr, sp, x, y, a):
    if a <= 0.004: return
    if a >= 0.996: fr.paste(sp, (int(x), int(y)), sp)
    else: fr.paste(sp, (int(x), int(y)), sp.getchannel('A').point(lambda v: int(v * a)))
def frame(t):
    i = max(k for k, p in enumerate(plan) if p['t0'] <= t + 1e-6); P = plan[i]; tau = t - P['t0']
    fr = BASE.copy()
    fr.paste(B1, (int(1380 + 150 * math.sin(t * 0.21) - 560), int(300 + 90 * math.cos(t * 0.17) - 560)), B1)
    fr.paste(B2, (int(360 + 160 * math.sin(t * 0.13 + 2) - 460), int(840 + 70 * math.cos(t * 0.19) - 460)), B2)
    d = ImageDraw.Draw(fr); q = clamp((tau - (P['D'] - 0.30)) / 0.26) if i < len(plan) - 1 else 0.0; out = 1 - ease(q)
    for it in P['items']:
        if it['r'] is None or tau < it['r2']: continue
        p = (tau - it['r2']) / 0.6; e = ease(p / 0.8); el = it['el']
        if el['t'] == 'bars':
            pr = [0.0 if r is None or tau < r else clamp((tau - r) / 0.7) for r in it['rows']]
            sp = it['final'] if all(v >= 1 for v in pr) else sprite(el, it['mw'], pr)
        elif p < 1 and el['t'] in ('big', 'dots', 'curve'): sp = sprite(el, it['mw'], clamp((tau - it['r2']) / (1.4 if el['t'] == 'curve' else 0.8)))
        else: sp = it['final']
        if el['t'] == 'curve' and (tau - it['r2']) < 1.4: sp = sprite(el, it['mw'], clamp((tau - it['r2']) / 1.4))
        later = [o['r2'] for o in P['items'] if o['r'] is not None and o['r2'] > it['r2'] + 0.3 and o['r2'] <= tau and o['pane'] == 'left']
        dim = 1 - 0.5 * ease((tau - max(later)) / 0.4) if (later and it['pane'] == 'left' and el['t'] != 'title') else 1.0
        dx = (1 - e) * 46 if it['r'] == 0 else 0; dy = 0 if it['r'] == 0 else (1 - e) * 24
        put(fr, sp, it['x'] + dx - 40 * (1 - out), it['y'] + dy, e * dim * out)
    lab = P['sc']['label']; la = ease(tau / 0.4) * out; x = 110
    for ch in lab: d.text((x, 92), ch, font=f_lab, fill=tuple(int(b + (c - b) * la) for c, b in zip(ACC, INK1))); x += d.textlength(ch, font=f_lab) + 3
    d.rectangle([0, 0, int(W * t / TOTAL), 5], fill=ACC)
    ch = None
    for c in P['chunks']:
        if c[0][1] - 0.08 <= tau: ch = c
    if ch and tau <= ch[-1][2] + 0.9:
        x = 110
        for w, s0, e0 in ch:
            col = WHITE if tau >= e0 else (ACC if tau >= s0 - 0.03 else AHEAD); d.text((x, 928), w, font=f_cap, fill=col); x += d.textlength(w + ' ', font=f_cap)
    fr.paste(CHIP, (W - 110 - CHIP.width, 1016), CHIP)
    return fr

# ---- sound: the voice, plus soft cues made here (a tick when something appears, a breath of air between scenes) ----
track, sfx, srt, sr = [], [], [], None
for P in plan:
    x, sr = sf.read(O + P['sc']['id'] + '.wav', dtype='float32'); n = int(round(P['D'] * sr)); a = np.zeros(n, 'float32'); i0 = int(LEAD * sr); a[i0:i0 + len(x)] = x[:n - i0]; track.append(a)
    for s0, s1, text in P['tm']['sentences']: srt.append((P['t0'] + LEAD + s0, P['t0'] + LEAD + s1 + 0.25, text))
voice = np.concatenate(track); cue = np.zeros(len(voice), 'float32'); rng = np.random.default_rng(7)
def add(t, y):
    i = int(t * sr); y = y[:max(0, len(cue) - i)]; cue[i:i + len(y)] += y
tt = np.arange(int(0.09 * sr)) / sr; TICK = (0.030 * np.sin(2 * np.pi * 1320 * tt) + 0.020 * np.sin(2 * np.pi * 660 * tt)) * np.exp(-tt / 0.022)
nn = int(0.34 * sr); AIR = np.convolve(rng.standard_normal(nn), np.ones(40) / 40, 'same') * np.hanning(nn) * 0.05
for k, P in enumerate(plan):
    if k: add(P['t0'] - 0.10, AIR.astype('float32'))
    for c0, st in P['cuts'][1:]: add(P['t0'] + c0, TICK.astype('float32'))
sf.write(O + 'narration.wav', voice, sr); sf.write(O + 'cues.wav', cue, sr)
stamp = lambda t: '%02d:%02d:%02d,%03d' % (t // 3600, t % 3600 // 60, t % 60, round(t % 1 * 1000) % 1000)
open(O + name + '.srt', 'w').write(''.join('%d\n%s --> %s\n%s\n\n' % (i + 1, stamp(a), stamp(b), txt) for i, (a, b, txt) in enumerate(srt)))

if os.environ.get('STILLS'):                                     # a few frames only, to look at before a full render
    for t in [float(v) for v in os.environ['STILLS'].split(',')]: frame(t).save(O + 'v2_%07.2f.jpg' % t, quality=88)
    sys.exit(0)
enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-',
                        '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', O + 'silent2.tmp.mp4'], stdin=subprocess.PIPE)
for k in range(int(round(TOTAL * FPS))): enc.stdin.write(frame(k / FPS).tobytes())
enc.stdin.close(); assert enc.wait() == 0; os.replace(O + 'silent2.tmp.mp4', O + 'silent2.mp4')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', O + 'narration.wav', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', str(sr), O + 'voice_n.wav'], check=True)
vn, _ = sf.read(O + 'voice_n.wav', dtype='float32'); mix = np.zeros(len(voice), 'float32'); mix[:min(len(vn), len(mix))] = vn[:len(mix)]; mix += cue
sf.write(O + 'mix.wav', np.clip(mix, -0.98, 0.98), sr)             # the voice at broadcast loudness, with the cues added underneath
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', O + 'silent2.mp4', '-i', O + 'mix.wav', '-map', '0:v', '-map', '1:a',
                '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', O + name + '.tmp.mp4'], check=True)
os.replace(O + name + '.tmp.mp4', O + name + '.mp4')
P = plan[0]; frame(P['t0'] + P['D'] - 0.6).resize((1280, 720), Image.LANCZOS).save(O + name + '.thumb.jpg', quality=90)
print('built', name, '%.1fs' % TOTAL)
