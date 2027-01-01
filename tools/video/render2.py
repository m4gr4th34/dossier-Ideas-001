# Renderer 2: draws every frame (1920x1080, 30 a second), so anything can move at any moment.
# Reads the same script.json (scenes, parts, screen) and timings.json (from split_words.py) as the first renderer.
# What it adds: a widescreen two-pane layout (words left, the number or chart on a stage at the right), a living background,
# captions that follow the voice word by word, eased and staggered entrances, older lines dimming as new ones arrive,
# scenes that slide into each other without going to black, charts that draw themselves, soft sound cues made in code,
# and a thumbnail. Paragraph elements are not shown: the captions carry the sentences.
import json, sys, os, re, math, subprocess, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
O = '/tmp/recap/out/'; W, H, FPS = 1920, 1080, 30; LEAD, TAIL = 0.40, 0.70; Z = 2
name = sys.argv[1] if len(sys.argv) > 1 else 'recap'
CHANNEL = 'Skytree'; DIRECTOR = 'Irfan Ali-Khan'; AI_NOTE = 'MADE WITH AI, WHICH CAN MAKE MISTAKES  ·  SOURCES IN THE DESCRIPTION'; _LS = os.environ.get('LOGO_STYLE', 'seasoned'); _LS = {'four-seasons': 'v8', 'four seasons': 'v8', 'fourseasons': 'v8', 'spell-book': 'v9', 'spellbook': 'v9', 'aged-across': 'v9a', 'aged-time': 'v9t', 'seasoned': 'v9t'}.get(_LS.lower(), _LS); _AGE = {'v9a': 'across', 'v9t': 'time'}.get(_LS, 1.0); _SPELL = _LS in ('v9', 'v9a', 'v9t'); _LS = 'v8' if _SPELL else _LS     # 'spell-book' (v9) is Four Seasons with the letters redrawn as an old hand in ink: a trial
if _LS == 'v8' and not os.path.exists('/tmp/fonts/AlexBrush.ttf') and os.path.exists('/home/claude/fonts/AlexBrush.ttf'): os.makedirs('/tmp/fonts', exist_ok=True); open('/tmp/fonts/AlexBrush.ttf', 'wb').write(open('/home/claude/fonts/AlexBrush.ttf', 'rb').read())
if _LS == 'v8' and not os.path.exists('/tmp/fonts/AlexBrush.ttf'): _LS = 'v2'; _AGE = 1.0; _SPELL = False; print('NOTE: the Alex Brush typeface is missing, so the ending falls back to version 2')
END = 9.9 if _AGE == 'time' else {'v1': 4.8, 'v3': 5.6, 'v4': 5.6, 'v5': 6.2, 'v6': 6.2, 'v7': 6.8, 'v8': 7.4}.get(_LS, 5.2)                                   # the channel name signs every frame and the end card; END seconds of end card follow the last scene
scenes = json.load(open('/tmp/recap/src/script.json')); T = json.load(open(O + 'timings.json'))
for sc_ in scenes:                                               # "skip": [words dropped at the start, words dropped at the end] of a scene's take, to reuse a voice take without a line
    if sc_.get('skip'):
        tm_ = T[sc_['id']]; flat = [(k_, w_) for k_, part in enumerate(tm_['words']) for w_ in part]; h_, tl_ = sc_['skip']; keep_ = flat[h_:len(flat) - tl_ if tl_ else None]
        a_ = max(0.0, keep_[0][1][1] - 0.07); b_ = keep_[-1][1][2] + 0.22; x_, sr_ = sf.read(O + sc_['id'] + '.wav', dtype='float32'); x_ = x_[int(a_ * sr_):int(b_ * sr_)].copy()
        fd_ = int(0.012 * sr_); x_[:fd_] *= np.linspace(0, 1, fd_, dtype='float32'); x_[-fd_:] *= np.linspace(1, 0, fd_, dtype='float32'); sf.write(O + sc_['id'] + '.cut.wav', x_, sr_)
        tm_['words'] = [[[w_[0], w_[1] - a_, w_[2] - a_] for k2, w_ in keep_ if k2 == k_] for k_ in range(len(tm_['words']))]
        tm_['parts'] = [[max(0.0, (tm_['words'][k_][0][1] if tm_['words'][k_] else 0.0) - 0.02), st_] for k_, (t_, st_) in enumerate(tm_['parts']) if tm_['words'][k_]]
        tm_['words'] = [p_ for p_ in tm_['words'] if p_]; tm_['sentences'] = [[s0 - a_, s1 - a_, tx] for s0, s1, tx in tm_['sentences'] if s0 >= a_ - 0.15 and s1 <= b_ + 0.15]; tm_['duration'] = b_ - a_
        if not tm_['sentences']: tm_['sentences'] = [[p_[0][1], p_[-1][2], ' '.join(w_[0] for w_ in p_)] for p_ in tm_['words']]
PAL = {'teal': ((12, 143, 134), (54, 196, 184)), 'amber': ((170, 120, 36), (238, 192, 98)), 'violet': ((112, 98, 204), (176, 162, 246)),
       'blue': ((38, 118, 190), (112, 182, 242)), 'rose': ((176, 74, 110), (240, 140, 170)),
       'green': ((52, 146, 86), (128, 214, 150)), 'silver': ((112, 128, 138), (204, 216, 224))}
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
STEPS = {15: (66, 75, 0, 872), 14: (62, 73, 0, 864), 13: (57, 70, 25, 805), 12: (53, 64, 59, 746), 11: (48, 59, 92, 687), 10: (44, 53, 117, 637), 9: (40, 51, 151, 578), 8: (35, 46, 159, 536)}   # point size: pixel size, line step, inset, block width
def canvas(w, h): im = Image.new('RGBA', (int(w * Z) + 8, int(h * Z) + 8), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
def fin(im): return im.resize((max(1, im.width // Z), max(1, im.height // Z)), Image.LANCZOS)

# ---- one sprite per element; `p` is its progress while it arrives (a list of per-row values for bars) ----
def sprite(el, maxw, p=1.0, big_title=False):
    t = el['t']; c = COL[el.get('col', 'white')]
    if t in ('title', 'para', 'bar'):
        if t == 'title': sz = el.get('px') or ((92 if big_title else 68) if len(el['text']) < 46 else (78 if big_title else 60)); f = serif(sz * Z); col = c; lh = sz * 1.13; ind = 0
        elif t == 'bar': sz = min(el.get('size', 56), 60 if big_title else 50); f = serif(sz * Z); col = COL[el.get('col', 'teal')]; lh = sz * 1.2; ind = 30
        else: sz = min(el.get('size', 44), 54 if big_title else 46); f = serif(sz * Z); col = COL[el.get('col', 'soft')]; lh = sz * 1.22; ind = 0
        lines = wrap(el['text'], f, (maxw - ind) * Z); im, d = canvas(maxw, lh * len(lines) + 12)
        if t == 'title' and el.get('reveal') == 'words' and p < 1:              # the title arrives a word at a time, the newest word in the accent colour
            show = math.ceil(p * len(el['text'].split())); cnt = 0
            for k, l in enumerate(lines):
                ws = l.split(); ks = max(0, min(len(ws), show - cnt)); cnt += len(ws)
                if ks:
                    pre = ' '.join(ws[:ks - 1]) if cnt - len(ws) + ks == show else ' '.join(ws[:ks]); d.text((ind * Z, k * lh * Z), pre, font=f, fill=col)
                    if cnt - len(ws) + ks == show: d.text((ind * Z + (d.textlength(pre + ' ', font=f) if pre else 0), k * lh * Z), ws[ks - 1], font=f, fill=ACC)
            return fin(im)
        for k, l in enumerate(lines): d.text((ind * Z, k * lh * Z), l, font=f, fill=col)
        if t == 'bar': d.rounded_rectangle([0, 10 * Z, 6 * Z, (lh * len(lines) + 2) * Z], radius=3 * Z, fill=col)
        return fin(im)
    if t == 'step':                                              # one rung of a type ladder: each rung is smaller, closer set, narrower and further in from the left
        sz, lh, ind, wd = STEPS[el['pt']]; f = serif(sz * Z); lines = wrap(el['text'], f, wd * Z); im, d = canvas(maxw, lh * len(lines) + 10)
        for k, l in enumerate(lines): d.text((ind * Z, k * lh * Z), l, font=f, fill=c if el.get('col') else WHITE)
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
    if t == 'icon': return icon_sprite(el, p)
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


# ---- drawings: each is a list of strokes on a 100 by 100 grid ('a' accent stroke, 's' soft stroke, 'd' dot, 't' text) ----
def _c(cx, cy, r, a0=0, a1=360, n=48): return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
def _e(cx, cy, rx, ry, rot, n=64):
    c, s_ = math.cos(math.radians(rot)), math.sin(math.radians(rot)); out = []
    for k in range(n + 1):
        a = 2 * math.pi * k / n; x = rx * math.cos(a); y = ry * math.sin(a); out.append((cx + x * c - y * s_, cy + x * s_ + y * c))
    return out
def _r(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]
def _spark(x, y, r): return [('s', [(x - r, y), (x + r, y)]), ('s', [(x, y - r), (x, y + r)])]
def _rot(pts, cx, cy, deg):
    c, s_ = math.cos(math.radians(deg)), math.sin(math.radians(deg)); return [(cx + (x - cx) * c - (y - cy) * s_, cy + (x - cx) * s_ + (y - cy) * c) for x, y in pts]
def _sh(pts, dx, dy): return [(x + dx, y + dy) for x, y in pts]
def _sc(pts, cx, cy, f): return [(cx + (x - cx) * f, cy + (y - cy) * f) for x, y in pts]
def _S(ph): return math.sin(2 * math.pi * ph)
def _U(ph): return (1 - math.cos(2 * math.pi * ph)) / 2
def _B(ph, c, w=0.12): return max(0.0, 1 - abs(ph - c) / w)
def _head(E, ang, L=8): return [(E[0] + L * math.cos(math.radians(ang + 150)), E[1] + L * math.sin(math.radians(ang + 150))), E, (E[0] + L * math.cos(math.radians(ang - 150)), E[1] + L * math.sin(math.radians(ang - 150)))]
def _along(pts, f):
    seg = [math.dist(a, b) for a, b in zip(pts, pts[1:])]; left = f * sum(seg)
    for (a, b), L in zip(zip(pts, pts[1:]), seg):
        if left <= L: q = left / L if L else 0; return (a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q)
        left -= L
    return pts[-1]
def _gear(cx, cy, r, n, rot, h=5):
    pts = []; st = 360 / n
    for i in range(n):
        a = rot + i * st
        for da, rr in ((0, r), (0.12 * st, r + h), (0.38 * st, r + h), (0.5 * st, r), (0.75 * st, r)): pts.append((cx + rr * math.cos(math.radians(a + da)), cy + rr * math.sin(math.radians(a + da))))
    return pts + [pts[0]]
def _person(cx, cy, dy): return [('a', _c(cx, cy + dy, 8)), ('a', [(cx - 14, cy + 34)] + _sh(_c(cx, cy + 34, 14, 180, 360, 24)[1:-1], 0, dy * 0.4) + [(cx + 14, cy + 34)])]
def ic_chess(ph):
    dy = -7 * _U(ph)
    return [('a', _c(50, 24 + dy, 12)), ('a', [(36, 41 + dy), (64, 41 + dy)]), ('a', [(42, 42 + dy), (40, 58 + dy), (33, 78 + dy)]), ('a', [(58, 42 + dy), (60, 58 + dy), (67, 78 + dy)]), ('a', _r(27, 78 + dy, 73, 88 + dy)),
            ('s', [(14, 94), (86, 94)]), ('s', _r(10, 60, 20, 70)), ('s', _r(80, 60, 90, 70))]
def ic_atom(ph):
    def el(r, a): a = a + 2 * math.pi * ph; c, s_ = math.cos(math.radians(r)), math.sin(math.radians(r)); return (50 + 42 * math.cos(a) * c - 15 * math.sin(a) * s_, 50 + 42 * math.cos(a) * s_ + 15 * math.sin(a) * c, 3.2)
    return [('a', _e(50, 50, 42, 15, 0)), ('a', _e(50, 50, 42, 15, 60)), ('a', _e(50, 50, 42, 15, 120)), ('d', (50, 50, 6)), ('d', el(0, 0)), ('d', el(60, math.pi)), ('d', el(120, 0))]
def ic_errorbar(ph):
    return [('s', [(12, 12), (12, 88), (92, 88)]), ('s', [(16, 52), (90, 52)]), ('a', [(30, 48), (30, 76)]), ('a', [(25, 48), (35, 48)]), ('a', [(25, 76), (35, 76)]),
            ('a', [(52, 22), (52, 46)]), ('a', [(47, 22), (57, 22)]), ('a', [(47, 46), (57, 46)]), ('a', [(74, 34), (74, 64)]), ('a', [(69, 34), (79, 34)]), ('a', [(69, 64), (79, 64)]),
            ('d', (30, 62 + 9 * _S(ph), 4)), ('d', (52, 34 + 7 * _S(2 * ph), 4)), ('d', (74, 49 + 22 * _S(ph) * _B(ph, 0.25, 0.25), 4))]
def ic_moon(ph):
    return [('a', _c(46, 52, 30, 43.2, 316.8)), ('a', _c(60, 52, 22, 249.1, 110.9, 40))] + _spark(80, 20, 5 * (1 + 0.6 * _S(ph))) + _spark(90, 46, 3.5 * (1 + 0.7 * _S(2 * ph))) + _spark(72, 78, 4 * (1 - 0.6 * _S(ph))) + [('d', (86, 70, 1.6 + 1.2 * _U(2 * ph))), ('d', (68, 12, 1.6 + 1.2 * _U(ph)))]
def ic_sequence(ph):
    hi = int(ph * 5) if ph > 0 else -1
    return [('a' if k < 4 else 's', _sh(_r(4 + 19 * k, 38, 20 + 19 * k, 58), 0, -4 if k == hi else 0)) for k in range(5)] + [('t', (12 + 19 * k, 48 - (4 if k == hi else 0), v, 9, 's')) for k, v in enumerate(['1', '1', '2', '3'])] + \
           [('t', (88, 48 - (4 if hi == 4 else 0), '?', 10 * (1 + 0.3 * _U(2 * ph)), 'a')), ('s', [(12, 66), (12, 74), (88, 74), (88, 66)]), ('s', [(84, 70), (88, 66), (92, 70)])]
def ic_people(ph): return _person(24, 40, -4 * _U(2 * ph)) + _person(50, 30, -6 * _U(ph)) + _person(76, 40, -4 * _U(2 * ph + 0.5) + 4 * _U(0.5) * 0) + [('s', [(8, 80), (92, 80)])]
def ic_document(ph):
    dy = -5 * _U(ph)
    return [('a', [(22, 10), (56, 10), (68, 22), (68, 90), (22, 90), (22, 10)]), ('a', [(56, 10), (56, 22), (68, 22)]), ('s', [(30, 32), (60, 32)]), ('s', [(30, 42), (60, 42)]), ('s', [(30, 52), (48, 52)]),
            ('a', _sh([(54, 54), (92, 54), (92, 78), (70, 78), (62, 86), (63, 78), (54, 78), (54, 54)], 0, dy)), ('t', (73, 66 + dy, '?', 11, 'a'))]
def ic_qubits(ph):
    out = [('s', [(8, 50), (92, 50)])]; f = [1, math.cos(2 * math.pi * ph), math.cos(2 * math.pi * ph), 1, math.cos(4 * math.pi * ph)]
    for k in range(5):
        x = 18 + 16 * k; dr = (1 if k % 2 == 0 else -1) * f[k]; out += [('a', _c(x, 50, 6))]
        if abs(dr) > 0.3: out += [('a', [(x, 50 - 12 * dr), (x, 50 - 20 * dr)]), ('a', [(x - 3, 50 - 17 * dr), (x, 50 - 20 * dr), (x + 3, 50 - 17 * dr)])]
    return out + [('s', [(78, 10), (54, 42)]), ('s', [(84, 16), (60, 46)])]
def ic_ledger(ph):
    return [('a', [(10, 30), (48, 22), (48, 80), (10, 88), (10, 30)]), ('a', [(90, 30), (52, 22), (52, 80), (90, 88), (90, 30)]), ('s', [(50, 20), (50, 84)]),
            ('s', [(18, 42), (40, 38)]), ('s', [(18, 54), (40, 50)]), ('s', [(18, 66), (40, 62)]), ('s', [(60, 38), (82, 42)]), ('s', [(60, 50), (82, 54)]), ('s', [(60, 62), (82, 66)]),
            ('a', _sc([(72, 74), (76, 78), (84, 68)], 78, 73, 1 + 0.5 * _U(2 * ph)))]
def ic_bulb(ph):
    g = 1 + 1.0 * _U(2 * ph); rays = [((50, 10), (50, 4)), ((18, 40), (12, 40)), ((82, 40), (88, 40)), ((27, 17), (23, 13)), ((73, 17), (77, 13))]
    return [('a', _c(50, 40, 24, 130, 410, 56)), ('a', [(34.6, 58.4), (40, 68), (60, 68), (65.4, 58.4)]), ('a', [(41, 75), (59, 75)]), ('a', [(44, 82), (56, 82)])] + \
           [('s', [i_, (i_[0] + (o[0] - i_[0]) * g, i_[1] + (o[1] - i_[1]) * g)]) for i_, o in rays] + [('s', [(44, 48), (50, 40), (56, 48)])]
def ic_hourglass(ph):
    return [('a', [(24, 10), (76, 10)]), ('a', [(24, 90), (76, 90)]), ('a', [(30, 10), (30, 22), (50, 50), (70, 22), (70, 10)]), ('a', [(30, 90), (30, 78), (50, 50), (70, 78), (70, 90)]),
            ('s', [(38 + 6 * ph, 26 + 8 * ph), (62 - 6 * ph, 26 + 8 * ph)]), ('s', [(40 - 3 * ph, 84 - 2 * ph), (50, 74 - 4 * ph), (60 + 3 * ph, 84 - 2 * ph)])] + [('d', (50, 53 + 20 * ((ph + k / 3) % 1), 1.8)) for k in range(3)]
def ic_scales(ph):
    t = math.radians(3.58) * math.cos(2 * math.pi * ph) * (1 + 1.6 * _U(ph)); R = (50 + 32 * math.cos(t), 26 + 32 * math.sin(t)); L = (50 - 32 * math.cos(t), 26 - 32 * math.sin(t)); out = [('a', [(50, 14), (50, 84)]), ('a', [(34, 84), (66, 84)]), ('a', [L, R])]
    for E in (L, R): out += [('a', [E, (E[0] - 10, E[1] + 28)]), ('a', [E, (E[0] + 10, E[1] + 28)]), ('a', [(E[0] - 10, E[1] + 28)] + _c(E[0], E[1] + 28, 10, 180, 0, 20)[1:-1] + [(E[0] + 10, E[1] + 28)])]
    return out + [('d', (50, 14, 3))]
def ic_eye(ph):
    dx = 9 * _S(ph); bl = 1 - _B(ph, 0.5, 0.06)
    return [('a', [(8, 50)] + _c(50, 78, 50, 236, 304, 30) + [(92, 50)]), ('a', [(92, 50)] + _c(50, 22, 50, 56, 124, 30) + [(8, 50)]), ('a', _c(50 + dx, 50, 13)), ('d', (50 + dx, 50, 5 * bl)),
            ('s', [(50, 12), (50, 20)]), ('s', [(24, 20), (28, 27)]), ('s', [(76, 20), (72, 27)])]
def ic_magnifier(ph):
    dx, dy = 7 * _S(ph), 5 * _S(2 * ph)
    return [('a', _c(42 + dx, 42 + dy, 26)), ('a', [(61 + dx, 61 + dy), (88 + dx, 88 + dy)]), ('s', _c(42 + dx, 42 + dy, 17, 200, 260, 12))]
def ic_chart(ph):
    ln = [(18, 76), (34, 62), (48, 68), (64, 40), (84, 22)]; x, y = _along(ln, ph)
    return [('s', [(12, 12), (12, 88), (92, 88)]), ('a', ln), ('a', [(74, 22), (84, 22), (84, 32)]), ('d', (x, y, 4))]
def _target(cx, cy, tip, tail, ph):
    w = 5 * _S(3 * ph) * (1 - ph); T2 = _rot([tail], tip[0], tip[1], w)[0]; ang = math.degrees(math.atan2(tip[1] - T2[1], tip[0] - T2[0]))
    return [('a', _c(cx, cy, 32)), ('s', _c(cx, cy, 21)), ('a', _c(cx, cy, 10)), ('a', [T2, tip]), ('a', _head(tip, ang, 7)), ('s', [(T2[0] - 5, T2[1] - 1), T2, (T2[0] + 1, T2[1] - 5)]), ('d', (cx, cy, 3 + 1.5 * _U(2 * ph)))]
def ic_hit(ph): return _target(44, 56, (44, 56), (90, 10), ph)
def ic_miss(ph): return _target(38, 54, (82, 84), (97, 46), ph)
def ic_gears(ph): return [('a', _gear(36, 42, 17, 8, 45 * ph)), ('s', _c(36, 42, 6)), ('a', _gear(70, 67, 11, 6, 30 - 60 * ph, 4.5)), ('s', _c(70, 67, 4))]
def ic_loop(ph):
    A1 = _c(50, 50, 30, 200, 340, 30); A2 = _c(50, 50, 30, 20, 160, 30); r = 180 * ph
    return [('a', _rot(A1, 50, 50, r)), ('a', _rot(_head(A1[-1], 70, 9), 50, 50, r)), ('a', _rot(A2, 50, 50, r)), ('a', _rot(_head(A2[-1], 250, 9), 50, 50, r)), ('d', (50, 50, 3))]
def ic_checklist(ph):
    out = []
    for k in range(3):
        y = 16 + 26 * k; out += [('a', _r(16, y, 32, y + 16)), ('s', [(42, y + 8), (84 - 10 * k, y + 8)]), ('a', _sc([(19, y + 8), (23, y + 12), (30, y + 3)], 24, y + 8, 1 + 0.6 * _B(ph, (k + 1) / 4)))]
    return out
def ic_database(ph):
    out = [('a', _e(50, 22, 28, 9, 0)), ('a', [(22, 22), (22, 78)]), ('a', [(78, 22), (78, 78)])]
    for k, y in enumerate((40, 59, 78)): out += [('a', [(50 + 28 * math.cos(math.radians(a)), y + 9 * math.sin(math.radians(a))) for a in range(0, 181, 6)]), ('d', (66, y - 4, 2 + 2.2 * _B(ph, (k + 1) / 4)))]
    return out
def ic_note(ph):
    w = min(1.0, ph / 0.8); x = 30 + 34 * w
    return [('a', _r(20, 12, 74, 90)), ('s', [(28, 30), (64, 30)]), ('s', [(28, 42), (60, 42)])] + ([('a', [(30, 56), (x, 56)])] if w > 0.03 else []) + [('a', [(x, 56), (x + 16, 30)]), ('a', [(x + 16, 30), (x + 21, 33), (x + 5, 59), (x, 56)]), ('d', (30, 21, 1.6)), ('d', (47, 21, 1.6)), ('d', (64, 21, 1.6))]
def ic_dice(ph):
    r = 10 * _S(ph); sq = _rot(_r(26, 26, 74, 74), 50, 50, r); pips = _rot([(38, 38), (62, 38), (50, 50), (38, 62), (62, 62)], 50, 50, r)
    return [('a', sq), ('s', [(20, 86), (80, 86)])] + [('d', (x, y, 3.4)) for x, y in pips]
def ic_gauge(ph):
    th = 300 + 40 * _S(ph); out = [('a', _c(50, 64, 36, 180, 360)), ('s', [(10, 64), (90, 64)])]
    for a in (180, 225, 270, 315, 360): out += [('s', [(50 + 36 * math.cos(math.radians(a)), 64 + 36 * math.sin(math.radians(a))), (50 + 29 * math.cos(math.radians(a)), 64 + 29 * math.sin(math.radians(a)))])]
    return out + [('a', [(50, 64), (50 + 28 * math.cos(math.radians(th)), 64 + 28 * math.sin(math.radians(th)))]), ('d', (50, 64, 3.5))]
def ic_robot(ph):
    bl = 1 - _B(ph, 0.5, 0.05)
    return [('a', _r(26, 30, 74, 72)), ('a', [(50, 30), (50, 19)]), ('a', [(40, 62), (60, 62)]), ('s', [(22, 44), (22, 58)]), ('s', [(78, 44), (78, 58)]), ('s', [(42, 72), (42, 82), (58, 82), (58, 72)]),
            ('d', (50, 15, 3 + 2 * _U(2 * ph))), ('d', (40, 47, 4 * bl)), ('d', (60, 47, 4 * bl))]
def ic_satellite(ph):
    a = 2 * math.pi * ph; c, s_ = math.cos(math.radians(-25)), math.sin(math.radians(-25)); x, y = 40 * math.cos(a), 16 * math.sin(a)
    return [('a', _c(42, 58, 20)), ('s', _e(42, 58, 40, 16, -25)), ('s', _c(42, 58, 20, 300, 350, 8)), ('d', (42 + x * c - y * s_, 58 + x * s_ + y * c, 4))] + _spark(86, 16, 4) + _spark(12, 20, 3)
def ic_shield(ph):
    return [('a', [(50, 10), (82, 22), (82, 48), (74, 68), (62, 82), (50, 90), (38, 82), (26, 68), (18, 48), (18, 22), (50, 10)]), ('a', _sc([(36, 50), (46, 60), (64, 38)], 50, 50, 1 + 0.25 * _U(2 * ph)))]
def ic_fork(ph):
    up = [(8, 50), (40, 50), (60, 30), (90, 30)]; dn = [(8, 50), (40, 50), (60, 70), (90, 70)]; a, b = _along(up, ph), _along(dn, ph)
    return [('a', up), ('a', dn[1:]), ('a', _head((90, 30), 0, 7)), ('a', _head((90, 70), 0, 7)), ('d', (a[0], a[1], 3.6)), ('d', (b[0], b[1], 3.6))]
ICONS = {k[3:]: v for k, v in list(globals().items()) if k.startswith('ic_')}
def icon_sprite(el, p, ph=0.0):
    size = el.get('size', 520); k = size * Z / 100; im, d = canvas(size, size); items = ICONS[el['name']](ph)
    strokes = [it for it in items if it[0] in 'as']; lens = [sum(math.dist(a, b) for a, b in zip(it[1], it[1][1:])) for it in strokes]; goal = ease(p) * sum(lens) if p < 1 else sum(lens) + 1
    for it, L in zip(strokes, lens):
        if goal <= 0: break
        pts = it[1]; col = ACC if it[0] == 'a' else AHEAD; wd = int((2.4 if it[0] == 'a' else 1.7) * k)
        if goal >= L: cut = pts
        else:
            cut = [pts[0]]; left = goal
            for a, b in zip(pts, pts[1:]):
                seg = math.dist(a, b)
                if left >= seg: cut.append(b); left -= seg
                else: f_ = left / seg if seg else 0; cut.append((a[0] + (b[0] - a[0]) * f_, a[1] + (b[1] - a[1]) * f_)); break
        goal -= L; q = [(x * k, y * k) for x, y in cut]
        if len(q) > 1: d.line(q, fill=col, width=wd, joint='curve')
        for x, y in (q[0], q[-1]): d.ellipse([x - wd / 2, y - wd / 2, x + wd / 2, y + wd / 2], fill=col)
    a = int(255 * clamp((p - 0.7) / 0.3))
    for it in items:
        if it[0] == 'd': x, y, r = it[1]; d.ellipse([(x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k], fill=ACC + (a,))
        if it[0] == 't': x, y, txt, sz, c_ = it[1]; f = serif(sz * k); w = d.textlength(txt, font=f); d.text((x * k - w / 2, y * k - sz * k * 0.62), txt, font=f, fill=(ACC if c_ == 'a' else SOFT) + (a,))
    return fin(im)

# ---- timeline: scene lengths, when each picture state starts, where every element sits ----
LEFT_T = ('title', 'tag', 'chips', 'bar', 'src', 'step'); STAGE_T = ('big', 'bars', 'dots', 'curve', 'icon')
ICON_LIST = scenes[0].get('icons', []); icon_n = 0; LOOK = scenes[0].get('look') == 'particles'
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
    if sc is scenes[-1]:
        els.append({'t': 'tag', 'text': scenes[0].get('end_tag') or ('SOURCES: LINKS IN THE DESCRIPTION' if str(scenes[0].get('series', '')).upper().startswith('EPIC') else 'FULL WRITE-UP: LINK IN THE DESCRIPTION'), 'st': cuts[-1][1]})
    moved = [e for k, e in enumerate(els) if e['t'] == 'tag' and k + 1 < len(els) and els[k + 1]['t'] in ('bars', 'curve')]
    has = [e for e in els if e['t'] in ('big', 'bars', 'dots', 'curve')]; ic = None if LOOK else sc.get('icon')
    if not ic and ICON_LIST and not has and not LOOK: ic = ICON_LIST[icon_n % len(ICON_LIST)]; icon_n += 1
    if ic and not has: els.append({'t': 'icon', 'name': ic, 'st': cuts[0][1]})                                   # alone on the stage, large
    elif ic and all(e['t'] == 'dots' for e in has): els.insert(els.index(has[0]), {'t': 'icon', 'name': ic, 'size': 380, 'st': cuts[0][1]})
    elif ic: els.insert(0, {'t': 'icon', 'name': ic, 'size': 230, 'small': True, 'st': cuts[0][1]})              # beside numbers and bars: small, above the title
    stage = [e for e in els if (e['t'] in STAGE_T and not e.get('small')) or any(e is m_ for m_ in moved)]; left = [e for e in els if not any(e is s_ for s_ in stage)]
    LW = 880 if (stage or LOOK) else 1500; SW = 720; items = []; lay = sc.get('layout', 'left')                 # 'right': words on the right, picture on the left; 'hero': picture in the middle, words across the top
    if lay == 'hero': LW = 1700
    if lay == 'right': LW = 800
    for pane, group, x0, mw, gap in (('left', left, 1010 if lay == 'right' else 110, LW, 26), ('stage', stage, 110 if lay == 'right' else 1090, SW, 34)):
        sp = [sprite(e, mw, 1.0, big_title=not stage) for e in group]; hsum = sum(s.height for s in sp) + gap * max(0, len(sp) - 1)
        y = max(170, (170 + 880 - hsum) // 2) if pane == 'left' else (190 if LOOK else max(170, (150 + 900 - hsum) // 2))
        if lay == 'hero' and pane == 'left': y = 150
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
VIZ = None
if LOOK:
    import viz3; VC = []
    for p in plan:                                                   # a scene without its own picture gets its drawing, made of grains, placed clear of the numbers
        v = dict(p['sc'].get('viz') or {'kind': 'draw'}); st_ = [it for it in p['items'] if it['pane'] == 'stage']
        if 'c' not in v:
            bot = max([it['y'] + it['final'].height for it in st_], default=0); room = 985 - bot - 30
            if not st_: v.update(c=[1420, 500], R=300)
            elif room >= 300: v.update(c=[1500, 660], R=320)                    # the picture is the hero; numbers sit on top of it
            else: v.update(c=[1480, 600], R=360, dim=0.3)
        lay_ = p['sc'].get('layout', 'left')
        if 'c' not in (p['sc'].get('viz') or {}):
            if lay_ == 'hero': v.update(c=[960, 610], R=300)
            elif lay_ == 'right': v['c'] = [W - v['c'][0], v['c'][1]]
        if v['kind'] == 'draw': v['name'] = p['sc'].get('icon', 'bulb')
        VC.append(v)
    VIZ = viz3.Viz(VC, [p['D'] for p in plan], (0, 0, 0), None, ICONS, serif)

# ---- the background: a deep gradient with two soft lights that drift ----
g = np.linspace(0, 1, H)[:, None, None]; BASE = Image.fromarray((np.array(INK1) * (1 - g) + np.array(INK2) * g).astype('uint8').repeat(W, 1), 'RGB')
def blob(rad, col, a):
    yy, xx = np.mgrid[-rad:rad, -rad:rad]; al = np.clip(1 - np.sqrt(xx ** 2 + yy ** 2) / rad, 0, 1) ** 2 * a
    im = np.zeros((2 * rad, 2 * rad, 4), 'uint8'); im[..., :3] = col; im[..., 3] = al.astype('uint8'); return Image.fromarray(im, 'RGBA')
B1, B2 = blob(560, ACCD, 70), blob(460, (60, 90, 120), 60)
f_cap, f_lab = serif(46), mono(22)
LEAF, LEAF2, STAR, WOOD = (112, 204, 140), (178, 234, 190), (246, 224, 160), (242, 238, 224)       # the wordmark's own colours, the same in every video whatever the episode's theme
def boing(q, s=2.4): q = clamp(q); return 1 + (s + 1) * (q - 1) ** 3 + s * (q - 1) ** 2                 # overshoots its target and settles: the bounce
class Logo:
    """The channel's wordmark: the name itself is the tree. Each letter grows up out of the ground and bounces; leaves then sprout from the letters.
    Style 'v1' (28 Dec 2026): the house serif, pale letters, green leaves, small stars. Style 'v2' (trial): warmer and rounder: a soft old-style face, each letter tilted a little,
    cream letters in lamplight, round leaves in green and gold, slow fireflies instead of stars, a curved underline."""
    def __init__(s, px=156, style='v1'):
        s.style = style; s.warm = style == 'v2'; s.k = Z; s.px = px
        if s.warm: s.f = ImageFont.truetype('/tmp/fonts/Fraunces.ttf', int(px * 1.04 * Z)); s.f.set_variation_by_axes([144, 640, 100, 1])
        else: s.f = serif(px * Z)
        s.P = int(px * 0.8) * Z; asc, desc = s.f.getmetrics(); s.w = int(SCR.textlength(CHANNEL, font=s.f)) + 2 * s.P; s.h = asc + desc + 2 * s.P; s.gl = []; s.an = []
        s.ink = (255, 243, 220) if s.warm else WOOD; s.leaves = [(134, 206, 118), (200, 226, 128), (244, 196, 96)] if s.warm else [LEAF, LEAF2]; tilt = [-4, 3, -2, 4, -3, 2, -3] if s.warm else [0] * 16
        spec = {0: ('S', [(-35, 0.27)]), 1: ('k', [(-128, 0.30), (-52, 0.36)]), 2: ('y', [(142, 0.26)]), 3: ('t', [(-68, 0.30), (-140, 0.20)]), 4: ('r', [(-18, 0.27)]), 6: ('e', [(-30, 0.29), (28, 0.19)])}
        for i_, ch in enumerate(CHANNEL):
            lay = Image.new('L', (s.w, s.h), 0); ImageDraw.Draw(lay).text((s.P + SCR.textlength(CHANNEL[:i_], font=s.f), s.P), ch, font=s.f, fill=255); bb = lay.getbbox()
            if tilt[i_ % len(tilt)]: lay = lay.rotate(tilt[i_ % len(tilt)], resample=Image.BICUBIC, center=((bb[0] + bb[2]) / 2, bb[3])); bb = lay.getbbox()
            s.gl.append((lay.crop(bb), bb)); a = np.array(lay) > 128; ys, xs = np.nonzero(a)
            if i_ in spec and len(ys):
                kind, leaves = spec[i_]; top, bot = ys.min(), ys.max(); hh = bot - top
                if kind in ('k', 't'): m = ys <= top + 2; pt = (xs[m].mean(), top + 3)
                elif kind == 'y': m = ys >= bot - 2; pt = (xs[m].min() + 4, bot - 4)
                elif kind == 'S': m = ys <= top + hh * 0.16; pt = (xs[m].max() - 4, ys[m][xs[m].argmax()])
                elif kind == 'r': m = ys <= top + hh * 0.35; pt = (xs[m].max() - 4, ys[m][xs[m].argmax()])
                else: m = ys >= top + hh * 0.6; pt = (xs[m].max() - 4, ys[m][xs[m].argmax()])
                for ang, L in leaves: s.an.append((pt[0], pt[1], ang, L * px * Z * (0.9 if s.warm else 1.0)))
        s.stars = [(s.P + (s.w - 2 * s.P) * fx, s.P + (s.h - 2 * s.P) * fy, rr * px * Z / 156) for fx, fy, rr in ([(0.30, -0.12, 9), (0.50, -0.02, 7), (0.95, 0.02, 8), (0.05, 0.0, 6), (0.72, -0.14, 6)] if s.warm else [(0.36, -0.10, 9), (0.47, 0.02, 6), (0.93, 0.06, 7), (0.07, -0.02, 5)])]
    def draw(s, u=None):                                             # u: seconds since the ident began; None gives the finished wordmark
        im = Image.new('RGBA', (s.w, s.h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); big = u is None; u = 99.0 if big else u; bs = 1.9 if s.warm else 2.4; dt = 0.1 if s.warm else 0.085; dur = 0.6 if s.warm else 0.5
        for i_, (g, bb) in enumerate(s.gl):
            q = (u - 0.30 - dt * i_) / dur
            if q <= 0: continue
            sy = max(0.03, boing(q, bs)); sx = 1 + 0.22 * (1 - min(1.0, sy)) - 0.10 * max(0.0, sy - 1); gw, gh = max(1, int(g.width * sx)), max(1, int(g.height * sy)); g2 = g.resize((gw, gh), Image.BICUBIC)
            im.paste(Image.new('RGBA', (gw, gh), s.ink + (255,)), (bb[0] + (g.width - gw) // 2, bb[3] - gh), g2)
        d = ImageDraw.Draw(im); t0 = 0.30 + dt * len(s.gl) + 0.35; wide = 0.5 if s.warm else 0.36
        for n_, (x0, y0, ang, L) in enumerate(s.an):
            q = (u - t0 - 0.08 * n_) / 0.36
            if q <= 0: continue
            a = boing(q, 3.2); th = math.radians(ang + (5 * math.sin(1.9 * u + 1.7 * n_) if not big else 0)); Lr = L * max(0.05, a); ca, sa = math.cos(th), math.sin(th)
            prof = [(v / 12, wide * Lr * math.sin(math.pi * v / 12) ** (0.7 if s.warm else 0.85) * (1 - 0.3 * v / 12)) for v in range(13)]
            poly = [(x0 + ca * Lr * v - sa * w_, y0 + sa * Lr * v + ca * w_) for v, w_ in prof] + [(x0 + ca * Lr * v + sa * w_, y0 + sa * Lr * v - ca * w_) for v, w_ in reversed(prof)]
            d.polygon(poly, fill=s.leaves[n_ % len(s.leaves)] + (255,)); d.line([(x0, y0), (x0 + ca * Lr * 0.86, y0 + sa * Lr * 0.86)], fill=INK2 + (110,), width=max(1, int(L * 0.035)))
        for n_, (sx_, sy_, rr) in enumerate(s.stars):
            q = (u - t0 - 0.6 - 0.1 * n_) / 0.25
            if q <= 0: continue
            r2 = rr * max(0.05, boing(q, 3.2))
            if s.warm:                                               # fireflies: soft warm lights that drift and breathe
                fx = sx_ + (0 if big else 14 * s.k * math.sin(0.9 * u + 2.0 * n_)); fy = sy_ + (0 if big else 9 * s.k * math.cos(1.2 * u + n_)); br = 0.75 + (0 if big else 0.25 * math.sin(2.4 * u + 1.3 * n_))
                for m_, al in ((3.2, 22), (2.1, 46), (1.3, 110), (0.7, 255)): d.ellipse([fx - r2 * m_, fy - r2 * m_, fx + r2 * m_, fy + r2 * m_], fill=(255, 214, 130, int(al * br)))
            else:
                r2 *= (1 + (0.12 * math.sin(3 * u + n_) if not big else 0)); d.polygon([(sx_ + r2 * (1.0 if v % 2 == 0 else 0.34) * math.cos(v * math.pi / 4), sy_ + r2 * (1.0 if v % 2 == 0 else 0.34) * math.sin(v * math.pi / 4)) for v in range(8)], fill=STAR + (255,))
        return im.resize((s.w // s.k, s.h // s.k), Image.LANCZOS)
class Logo3:
    """Version 3 (trial): the name is a little tree. Lowercase, round and squat; the t in the middle is the trunk and carries a small round crown.
    It grows from dust, like the pictures in the episodes: glowing motes drift down to the ground, the word rises out of them from the bottom up, the crown puffs out, a few fireflies stay."""
    def __init__(s, px=176):
        from PIL import ImageFilter as _F
        k = 2; f = ImageFont.truetype('/tmp/fonts/Fredoka.ttf', int(px * k)); f.set_variation_by_axes([700, 108]); word = CHANNEL.lower(); it = word.index('t')
        tw = int(SCR.textlength(word, font=f)); asc, desc = f.getmetrics(); lay = Image.new('L', (tw + 80, asc + desc + 80), 0); ImageDraw.Draw(lay).text((40, 40), word, font=f, fill=255)
        bb = lay.getbbox(); lay = lay.crop(bb); lay = lay.resize((lay.width, int(lay.height * 0.90)), Image.LANCZOS)                                   # squashed: short and chubby
        xt0 = int(40 + SCR.textlength(word[:it], font=f) - bb[0]); xt1 = int(40 + SCR.textlength(word[:it + 1], font=f) - bb[0]); xs1 = int(40 + SCR.textlength(word[:1], font=f) - bb[0])
        a = np.array(lay) > 128; ground = np.nonzero(a[:, :xs1].any(axis=1))[0].max(); col = a[:, xt0:xt1]; top = np.nonzero(col.any(axis=1))[0].min(); xs = np.nonzero(col[top:top + 8].any(axis=0))[0]
        stem = xs.max() - xs.min() + 1; tx = xt0 + (xs.max() + xs.min()) / 2; Hw = ground - np.nonzero(a.any(axis=1))[0].min(); TH = int(0.78 * Hw); R = int(0.66 * Hw); px_, py_ = int(0.6 * R) + 60, TH + R + 90
        s.W2, s.H2 = lay.width + 2 * px_, lay.height + py_ + 40; s.k = k; s.ground = ground + py_; tx += px_; ty = top + py_
        body_ = Image.new('L', (s.W2, s.H2), 0); body_.paste(lay, (px_, py_)); d = ImageDraw.Draw(body_); lean = 0.10 * TH; L_, R_ = [], []
        for q in range(25):                                             # the trunk: the t's own stem carried upward, narrowing, leaning a little
            v = q / 24; cx = tx + lean * v * v; cy = ty + 8 - (TH + 8) * v; hw = stem / 2 * (1 - 0.40 * v); L_.append((cx - hw, cy)); R_.append((cx + hw, cy))
        d.polygon(L_ + R_[::-1], fill=255)
        for v, side in ((0.50, -1), (0.70, 1)):                         # two twigs
            cx = tx + lean * v * v; cy = ty - TH * v; ln = 0.20 * Hw; an = math.radians(-90 + side * 50); ex, ey = cx + ln * math.cos(an), cy + ln * math.sin(an); wd = int(stem * 0.40)
            d.line([(cx, cy), (ex, ey)], fill=255, width=wd); d.ellipse([ex - wd / 2, ey - wd / 2, ex + wd / 2, ey + wd / 2], fill=255)
        s.body = body_; s.top = (tx + lean, ty - TH); u_ = R / 1.5; cx0, cy0 = s.top
        s.crown = [(cx0 + dx * u_, cy0 + dy * u_, rr * u_, c) for dx, dy, rr, c in [(-0.82, 0.24, 0.74, (88, 172, 112)), (0.84, 0.22, 0.74, (100, 184, 118)), (-0.42, -0.50, 0.74, (124, 204, 128)), (0.46, -0.52, 0.72, (112, 196, 122)), (0.0, -0.02, 0.98, (142, 214, 134)), (-0.04, -0.86, 0.52, (176, 230, 146))]]
        s.ink = (255, 244, 224); s.final = s.art(1.0); s.bbox = s.final.getbbox()
        fa = np.array(s.final); ys, xs_ = np.nonzero(fa[..., 3] > 128); rng = np.random.default_rng(11); n = 5200; pick = rng.integers(0, len(ys), n); s.ty = ys[pick] / k; s.tx = xs_[pick] / k; s.col = fa[ys[pick], xs_[pick], :3].astype('float32') / 255
        g1 = s.ground / k; ymin = ys.min() / k; s.hf = np.clip((g1 - s.ty) / (g1 - ymin), 0, 1); s.w1, s.h1 = s.W2 // k, s.H2 // k
        s.sx = rng.uniform(-260, s.w1 + 260, n); s.sy = rng.uniform(-420, s.h1 * 0.5, n); s.gx = s.tx + rng.normal(0, 26, n); s.gy = g1 + rng.normal(0, 3.0, n); s.d0 = rng.uniform(0, 0.35, n); s.jit = rng.uniform(-0.08, 0.08, n); s.ph = rng.uniform(0, 6.28, n); s.amp = rng.uniform(8, 30, n)
        m = 16; s.fx = rng.uniform(s.w1 * 0.12, s.w1 * 0.88, m); s.fy = rng.uniform(10, (s.top[1] / k) + 60, m); s.fp = rng.uniform(0, 6.28, m); s.fr = rng.uniform(2.2, 4.2, m); s.F = _F
        ng = 420; s.dx = rng.uniform(s.w1 * 0.06, s.w1 * 0.94, ng); s.dy = g1 + 6 + rng.normal(0, 2.2, ng); s.dd = rng.uniform(0.2, 1.1, ng); s.g1 = g1; s.ymin = ymin
    def art(s, cs=1.0, crown=True):                                  # the finished drawing; cs scales the crown about the top of the trunk
        im = Image.new('RGBA', (s.W2, s.H2), (0, 0, 0, 0)); im.paste(Image.new('RGBA', (s.W2, s.H2), s.ink + (255,)), (0, 0), s.body)
        if crown and cs > 0.02:
            d = ImageDraw.Draw(im); cx0, cy0 = s.top
            for cx, cy, rr, c in s.crown: x = cx0 + (cx - cx0) * cs; y = cy0 + (cy - cy0) * cs; q = rr * cs; d.ellipse([x - q, y - q, x + q, y + q], fill=c + (255,))
            for cx, cy, rr, c in (s.crown[0], s.crown[3], s.crown[4]): x = cx0 + (cx - cx0) * cs + rr * cs * 0.22; y = cy0 + (cy - cy0) * cs - rr * cs * 0.12; q = rr * cs * 0.13; d.ellipse([x - q, y - q, x + q, y + q], fill=(255, 220, 140, 255))      # three small golden lights in the leaves
        return im
    def small(s, h):
        b = s.final.crop(s.bbox); return b.resize((int(b.width * h / b.height), h), Image.LANCZOS)
    def put(s, fr, u, cx, cy):                                       # draws the ident at time u, centred on (cx, cy), onto the frame
        k = s.k; x0 = int(cx - s.w1 / 2); y0 = int(cy - s.h1 / 2); front = (u - 1.2) / 1.15; hop = 1 + (0.075 * math.exp(-5 * (u - 2.35)) * math.sin(13 * (u - 2.35)) if u > 2.35 else 0)
        if front > 0:                                                # the solid word rises from the ground up, behind the motes
            cs = boing((u - 2.25) / 0.5, 3.0) * (1 + 0.012 * math.sin(2.2 * u)) if u > 2.25 else 0.0; im = s.art(cs)
            rows = np.arange(s.H2) / k; hfr = (s.g1 - rows) / (s.g1 - s.ymin); al = np.clip((front - hfr) / 0.07, 0, 1)
            if u < 2.6: A = np.array(im.getchannel('A'), 'float32') * al[:, None]; cr = Image.new('L', (s.W2, s.H2), 0); d = ImageDraw.Draw(cr); [d.ellipse([c_[0] - c_[2] * 1.2, c_[1] - c_[2] * 1.2, c_[0] + c_[2] * 1.2, c_[1] + c_[2] * 1.2], fill=255) for c_ in s.crown]; A = np.maximum(A, np.array(im.getchannel('A'), 'float32') * (np.array(cr) > 0)) if cs > 0 else A; im.putalpha(Image.fromarray(A.astype('uint8')))
            im = im.resize((s.w1, s.h1), Image.LANCZOS)
            if hop != 1: hh = int(s.h1 * hop); gy = int(s.g1); im2 = im.resize((int(s.w1 * (2 - hop)), hh), Image.BICUBIC); fr.paste(im2, (x0 + (s.w1 - im2.width) // 2, y0 + gy - int(gy * hop)), im2)
            else: fr.paste(im, (x0, y0), im)
        buf = np.zeros((s.h1 + 500, s.w1 + 600, 3), 'float32'); ox, oy = 300, 440                                              # motes, drawn as light
        ea = np.clip((u - s.d0) / 0.95, 0, 1); ea = 1 - (1 - ea) ** 3; arrive = 0.95 + 1.1 * s.hf + s.jit; eb = np.clip((u - arrive) / 0.5, 0, 1); eb = eb * eb * (3 - 2 * eb)
        px = s.sx + (s.gx - s.sx) * ea; py = s.sy + (s.gy - s.sy) * ea + np.sin(ea * 3.1416) * -30; px = px + (s.tx - px) * eb + np.sin(eb * 3.1416) * s.amp * np.cos(s.ph); py = py + (s.ty - py) * eb + np.sin(eb * 3.1416) * s.amp * np.sin(s.ph) * 0.6
        px = px + (1 - eb) * 3 * np.sin(2.3 * u + s.ph); al = np.clip(u / 0.35, 0, 1) * (1 - np.clip((u - arrive - 0.45) / 0.35, 0, 1)) * (0.55 + 0.45 * np.sin(5 * u + s.ph) ** 2)
        warm = np.array([1.0, 0.82, 0.5], 'float32'); col = warm[None, :] * (1 - eb[:, None]) + s.col * eb[:, None]
        xi = np.clip((px + ox).astype(int), 0, buf.shape[1] - 1); yi = np.clip((py + oy).astype(int), 0, buf.shape[0] - 1); np.add.at(buf, (yi, xi), col * (al * 0.85)[:, None])
        ga = np.clip((u - s.dd) / 0.6, 0, 1) * (0.5 + 0.3 * np.sin(1.7 * u + s.dx)); xi = np.clip((s.dx + ox).astype(int), 0, buf.shape[1] - 1); yi = np.clip((s.dy + oy).astype(int), 0, buf.shape[0] - 1); np.add.at(buf, (yi, xi), warm[None, :] * (ga * 0.55)[:, None])   # dust that stays on the ground
        img = Image.fromarray((np.clip(buf, 0, 1) * 255).astype('uint8')); glow = np.array(img.filter(s.F.GaussianBlur(3.2)), 'float32') * 2.4 + np.array(img.filter(s.F.GaussianBlur(1.0)), 'float32') * 1.6
        reg = (x0 - ox, y0 - oy, x0 - ox + buf.shape[1], y0 - oy + buf.shape[0]); base = np.array(fr.crop(reg), 'float32'); fr.paste(Image.fromarray(np.clip(base + glow, 0, 255).astype('uint8')), reg[:2])
        d = ImageDraw.Draw(fr, 'RGBA')
        for n_ in range(len(s.fx)):                                  # fireflies that stay: soft warm lights, drifting and breathing
            q = (u - 1.6 - 0.08 * n_) / 0.4
            if q <= 0: continue
            fx = x0 + s.fx[n_] + 16 * math.sin(0.8 * u + s.fp[n_]); fy = y0 + s.fy[n_] + 10 * math.cos(1.1 * u + 2 * s.fp[n_]); br = min(1.0, q) * (0.6 + 0.4 * math.sin(2.2 * u + s.fp[n_]) ** 2); r2 = s.fr[n_]
            for m_, al_ in ((3.4, 20), (2.2, 44), (1.3, 110), (0.7, 255)): d.ellipse([fx - r2 * m_, fy - r2 * m_, fx + r2 * m_, fy + r2 * m_], fill=(255, 216, 132, int(al_ * br)))
        return fr
class Logo4:
    """Version 4 (trial): the name in a round, joined-up script, written by one growing line, with a branch running on from the last letter and back under the word.
    Trees are mostly air: warm motes come into being inside the frame, circle slowly, and condense into the word from left to right; leaves open along it; fireflies stay."""
    def __init__(s, px=188):
        from PIL import ImageFilter as _F
        s.F = _F; k = s.k = 2; f = ImageFont.truetype('/tmp/fonts/Pacifico.ttf', int(px * k)); word = CHANNEL; tw = int(SCR.textlength(word, font=f)); asc, desc = f.getmetrics()
        lay = Image.new('L', (tw + 200, asc + desc + 200), 0); ImageDraw.Draw(lay).text((100, 100), word, font=f, fill=255); bb = lay.getbbox(); lay = lay.crop(bb); Wd, Hd = lay.size
        padx, padt, padb = int(0.14 * Wd) + 90, int(0.30 * Hd) + 70, int(0.66 * Hd) + 70; s.W2, s.H2 = Wd + 2 * padx, Hd + padt + padb; s.w1, s.h1 = s.W2 // k, s.H2 // k
        s.word = Image.new('L', (s.W2, s.H2), 0); s.word.paste(lay, (padx, padt)); a = np.array(s.word) > 128; s.x0, s.x1 = padx, padx + Wd; s.Hd = Hd
        xr = lambda i_: (int(100 + SCR.textlength(word[:i_], font=f) - bb[0] + padx), int(100 + SCR.textlength(word[:i_ + 1], font=f) - bb[0] + padx))
        e0, e1 = xr(len(word) - 1); sub = a[:, e0:e1 + 30]; rows = np.nonzero(sub.any(axis=1))[0]; top_e, base = rows.min(), rows.max(); s.base = base; y_lo = int(top_e + 0.50 * (base - top_e))
        ys_, xs_ = np.nonzero(sub[y_lo:base + 1]); j = xs_.argmax(); P0 = (e0 + xs_[j] - 6, y_lo + ys_[j]); st = 0.105 * Hd; s.st = st
        P1, P2, P3 = (P0[0] + 0.13 * Wd, P0[1] + 0.40 * Hd), (padx + 0.52 * Wd, base + 0.58 * Hd), (padx + 0.02 * Wd, base + 0.27 * Hd)
        bz = lambda t: tuple((1 - t) ** 3 * P0[q] + 3 * (1 - t) ** 2 * t * P1[q] + 3 * (1 - t) * t * t * P2[q] + t ** 3 * P3[q] for q in (0, 1))
        s.sw = [bz(q / 90) for q in range(91)]; s.sww = [st * (0.92 - 0.72 * (q / 90)) for q in range(91)]                # the branch: a tapering line from the last letter, sweeping back under the word
        s.leaf = []                                                    # (x, y, angle, length, when it opens: ('w', x) on the word, or ('s', t) on the branch)
        for i_, leaves in ((1, [(-128, 0.30), (-58, 0.36)]), (3, [(-70, 0.30), (-138, 0.22)])):
            c0, c1 = xr(i_); col = a[:, c0:c1]; top = np.nonzero(col.any(axis=1))[0].min(); xs2 = np.nonzero(col[top:top + 6].any(axis=0))[0]; ax = c0 + (xs2.min() + xs2.max()) / 2
            for ang, L in leaves: s.leaf.append((ax, top + 4, ang, L * Hd, ('w', ax)))
        for t_, side, L in ((0.20, 1, 0.20), (0.36, -1, 0.21), (0.52, 1, 0.20), (0.68, -1, 0.18), (0.84, 1, 0.16), (1.0, 0, 0.17)):
            q = int(t_ * 90); x, y = s.sw[q]; xa, ya = s.sw[max(0, q - 3)]; xb, yb = s.sw[min(90, q + 3)]; tang = math.degrees(math.atan2(yb - ya, xb - xa)); s.leaf.append((x, y, tang + side * 52, L * Hd, ('s', t_)))
        s.ink = (255, 243, 220); s.lc = [(134, 206, 118), (200, 226, 128), (244, 196, 96)]; s.final = s.art(1.0, 1.0, 99.0); s.bbox = s.final.getbbox()
        rng = np.random.default_rng(5); ys, xs = np.nonzero(a); n1 = 4400; pick = rng.integers(0, len(ys), n1); wx = xs[pick].astype('float32'); wy = ys[pick].astype('float32'); c = (wx - 0.22 * (base - wy) - s.x0) / (s.x1 - s.x0)
        n2 = 900; q2 = rng.integers(0, 91, n2); sx_ = np.array([s.sw[q][0] for q in q2]) + rng.normal(0, 1, n2) * np.array([s.sww[q] for q in q2]) * 0.3; sy_ = np.array([s.sw[q][1] for q in q2]) + rng.normal(0, 1, n2) * np.array([s.sww[q] for q in q2]) * 0.3
        s.tx = np.concatenate([wx, sx_]) / k; s.ty = np.concatenate([wy, sy_]) / k; s.ta = np.concatenate([0.70 + 1.20 * np.clip(c, 0, 1), 1.92 + 0.60 * q2 / 90]) - 0.06; n = n1 + n2
        s.cx, s.cy = (s.x0 + s.x1) / 2 / k, (padt + Hd * 0.62) / k; s.r0 = rng.uniform(90, 500, n); s.th = rng.uniform(0, 6.283, n); s.om = rng.uniform(0.5, 1.1, n); s.d0 = rng.uniform(0, 0.45, n); s.ph = rng.uniform(0, 6.283, n)
        m = 18; s.fx = rng.uniform(s.w1 * 0.08, s.w1 * 0.92, m); s.fy = rng.uniform(12, s.h1 * 0.42, m); s.fp = rng.uniform(0, 6.28, m); s.fr = rng.uniform(2.2, 4.4, m)
    def art(s, wp, sp, u):                                           # wp: how much of the word is written (0..1), sp: how much of the branch has grown, u: time, for the leaves
        im = Image.new('RGBA', (s.W2, s.H2), (0, 0, 0, 0))
        if wp > 0:
            if wp >= 1: m = s.word
            else: xx = np.arange(s.W2)[None, :] - 0.22 * (s.base - np.arange(s.H2)[:, None]); fr_ = s.x0 + (s.x1 - s.x0) * wp; m = Image.fromarray((np.array(s.word, 'float32') * np.clip((fr_ - xx) / 36, 0, 1)).astype('uint8'))
            im.paste(Image.new('RGBA', (s.W2, s.H2), s.ink + (255,)), (0, 0), m)
        d = ImageDraw.Draw(im); nq = int(90 * clamp(sp))
        for q in range(nq):
            (xa, ya), (xb, yb) = s.sw[q], s.sw[q + 1]; w_ = s.sww[q]; d.line([(xa, ya), (xb, yb)], fill=s.ink + (255,), width=max(2, int(w_))); d.ellipse([xb - w_ / 2, yb - w_ / 2, xb + w_ / 2, yb + w_ / 2], fill=s.ink + (255,))
        for n_, (x0, y0, ang, L, (kind, v)) in enumerate(s.leaf):
            if kind == 'w': t0 = 0.70 + 1.20 * clamp((v - 0.22 * (s.base - y0) - s.x0) / (s.x1 - s.x0)) + 0.18
            else: t0 = 1.92 + 0.60 * v + 0.05
            q = (u - t0) / 0.36
            if q <= 0: continue
            a_ = boing(q, 3.2); th = math.radians(ang + (5 * math.sin(1.9 * u + 1.7 * n_) if u < 90 else 0)); Lr = L * max(0.05, a_); ca, sa = math.cos(th), math.sin(th)
            prof = [(v2 / 12, 0.5 * Lr * math.sin(math.pi * v2 / 12) ** 0.7 * (1 - 0.3 * v2 / 12)) for v2 in range(13)]
            poly = [(x0 + ca * Lr * v2 - sa * w2, y0 + sa * Lr * v2 + ca * w2) for v2, w2 in prof] + [(x0 + ca * Lr * v2 + sa * w2, y0 + sa * Lr * v2 - ca * w2) for v2, w2 in reversed(prof)]
            d.polygon(poly, fill=s.lc[n_ % 3] + (255,)); d.line([(x0, y0), (x0 + ca * Lr * 0.86, y0 + sa * Lr * 0.86)], fill=(40, 30, 20, 110), width=max(1, int(L * 0.035)))
        return im
    def small(s, h):
        b = s.final.crop(s.bbox); return b.resize((int(b.width * h / b.height), h), Image.LANCZOS)
    def put(s, fr, u, cx, cy):
        k = s.k; x0 = int(cx - s.w1 / 2); y0 = int(cy - s.h1 / 2); wp = clamp((u - 0.70) / 1.20); sp = clamp((u - 1.92) / 0.60)
        if wp > 0:
            im = s.art(wp, sp, u).resize((s.w1, s.h1), Image.LANCZOS); hop = 1 + (0.045 * math.exp(-5 * (u - 2.6)) * math.sin(13 * (u - 2.6)) if u > 2.6 else 0)
            if hop != 1: im2 = im.resize((int(s.w1 * hop), int(s.h1 * hop)), Image.BICUBIC); fr.paste(im2, (x0 - (im2.width - s.w1) // 2, y0 - (im2.height - s.h1) // 2), im2)
            else: fr.paste(im, (x0, y0), im)
        ox, oy = 360, 200; buf = np.zeros((s.h1 + 2 * oy, s.w1 + 2 * ox, 3), 'float32')                                        # the motes, drawn as light
        th = s.th + s.om * u; sx = s.cx + s.r0 * np.cos(th); sy = s.cy + s.r0 * 0.5 * np.sin(th); e = np.clip((u - (s.ta - 0.6)) / 0.6, 0, 1); e = e * e * (3 - 2 * e)
        px = sx + (s.tx - sx) * e; py = sy + (s.ty - sy) * e; al = np.clip((u - s.d0) / 0.7, 0, 1) * (1 - np.clip((u - s.ta - 0.12) / 0.3, 0, 1)) * (0.5 + 0.5 * np.sin(4 * u + s.ph) ** 2)
        warm = np.array([1.0, 0.80, 0.48], 'float32'); cream = np.array(s.ink, 'float32') / 255; col = warm[None, :] * (1 - e[:, None]) + cream[None, :] * e[:, None]
        xi = np.clip((px + ox).astype(int), 0, buf.shape[1] - 1); yi = np.clip((py + oy).astype(int), 0, buf.shape[0] - 1); np.add.at(buf, (yi, xi), col * (al * 0.8)[:, None])
        img = Image.fromarray((np.clip(buf, 0, 1) * 255).astype('uint8')); glow = np.array(img.filter(s.F.GaussianBlur(3.4)), 'float32') * 2.4 + np.array(img.filter(s.F.GaussianBlur(1.0)), 'float32') * 1.6
        reg = (x0 - ox, y0 - oy); base_ = np.array(fr.crop((reg[0], reg[1], reg[0] + buf.shape[1], reg[1] + buf.shape[0])), 'float32'); fr.paste(Image.fromarray(np.clip(base_ + glow, 0, 255).astype('uint8')), reg)
        d = ImageDraw.Draw(fr, 'RGBA')
        for n_ in range(len(s.fx)):                                  # fireflies that stay
            q = (u - 1.7 - 0.07 * n_) / 0.4
            if q <= 0: continue
            fx = x0 + s.fx[n_] + 16 * math.sin(0.8 * u + s.fp[n_]); fy = y0 + s.fy[n_] + 10 * math.cos(1.1 * u + 2 * s.fp[n_]); br = min(1.0, q) * (0.6 + 0.4 * math.sin(2.2 * u + s.fp[n_]) ** 2); r2 = s.fr[n_]
            for m_, al_ in ((3.4, 20), (2.2, 44), (1.3, 110), (0.7, 255)): d.ellipse([fx - r2 * m_, fy - r2 * m_, fx + r2 * m_, fy + r2 * m_], fill=(255, 216, 132, int(al_ * br)))
        return fr
class Logo5:
    """Version 5 (trial): the name in a formal pointed-pen script, written the way a pen writes it. The centre line of every stroke is found and followed in order, so the word
    appears along the path of the nib, not as a wipe. Thick strokes thin out into hairlines like branches into twigs; slender leaves open at the ends of strokes and along them
    after the pen has passed. Motes come into being inside the frame and settle into the line just ahead of the nib."""
    def __init__(s, px=318, font=None, gnarl=False, baroque=False, seasons=False, spell=False, age=1.0):
        from skimage.morphology import skeletonize
        from scipy import ndimage as ndi
        from PIL import ImageFilter as _F
        font = font or os.environ.get('LOGO_FONT', 'GreatVibes'); s.F = _F; k = s.k = 2; f = ImageFont.truetype('/tmp/fonts/%s.ttf' % font, int(px * k)); word = CHANNEL; tw = int(SCR.textlength(word, font=f)); asc, desc = f.getmetrics()
        lay = Image.new('L', (tw + 500, asc + desc + 500), 0); ImageDraw.Draw(lay).text((250, 250), word, font=f, fill=255); bb = lay.getbbox(); lay = lay.crop(bb); Wd, Hd = lay.size; pad = int(0.18 * Hd) + 100
        s.W2, s.H2 = Wd + 2 * pad, Hd + 2 * pad; s.w1, s.h1 = s.W2 // k, s.H2 // k; s.Hd = Hd; s.word = Image.new('L', (s.W2, s.H2), 0); s.word.paste(lay, (pad, pad)); a = np.array(s.word) > 110
        sk = skeletonize(a); ys, xs = np.nonzero(sk); n = len(ys); idx = -np.ones(a.shape, int); idx[ys, xs] = np.arange(n); nb = [[] for _ in range(n)]
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dy == 0 and dx == 0: continue
                j = idx[np.clip(ys + dy, 0, a.shape[0] - 1), np.clip(xs + dx, 0, a.shape[1] - 1)]
                for i_ in np.nonzero(j >= 0)[0]: nb[i_].append(int(j[i_]))
        deg = np.array([len(v) for v in nb]); ends = np.nonzero(deg == 1)[0]; vis = np.zeros(n, bool); cur = int(ends[np.argmin(xs[ends] + 0.3 * ys[ends])]) if len(ends) else int(np.argmin(xs))
        import ductus; duct = None if os.environ.get('DUCTUS') == '0' else ductus.DUCTUS.get((font, word)); pen = None; bsp = ductus.BESPOKE.get((font, word)) if (spell and duct) else None; dist2s = tmap_s = None
        if bsp: duct = [st_ for i_, st_ in enumerate(duct) if i_ not in bsp['drop']]      # a stroke order set by hand for this typeface and word, if there is one (see ductus.py)
        order, tt, L, dv = [cur], [0.0], 0.0, np.array([1.0, 0.0]); vis[cur] = True
        if duct: order, tt, pth, tpth, L = ductus.route(xs, ys, nb, duct, pad, Hd); pen = (xs[pth].astype('float32'), ys[pth].astype('float32'), tpth / L)
        for _ in range(0 if duct else n - 1):                                          # follow the line as a pen would: keep going the way you were going; when a stroke ends, lift and start the next one
            cand = [j for j in nb[cur] if not vis[j]]
            if cand:
                best = max(cand, key=lambda j: (xs[j] - xs[cur]) * dv[0] + (ys[j] - ys[cur]) * dv[1]); st = np.array([xs[best] - xs[cur], ys[best] - ys[cur]], float); L += float(np.hypot(*st)); dv = 0.82 * dv + 0.18 * st / np.hypot(*st); cur = best
            else:
                un = np.nonzero(~vis)[0]; free = np.array([sum(1 for j in nb[q] if not vis[j]) for q in un]); pool = un[free <= 1] if (free <= 1).any() else un
                cur = int(pool[np.argmin(xs[pool] + 0.35 * np.hypot(xs[pool] - xs[cur], ys[pool] - ys[cur]))]); dv = np.array([1.0, 0.0]); L += 0.06 * Hd
            vis[cur] = True; order.append(cur); tt.append(L)
        tau = -np.ones(n, 'float32'); tau[order] = np.array(tt, 'float32') / L; s.ox, s.oy, s.ot = xs[order].astype('float32'), ys[order].astype('float32'), np.array(tt, 'float32') / L
        if (tau < 0).any():                                             # stubs the pen never ran along appear with the nearest line it did
            from scipy.spatial import cKDTree
            rest = np.nonzero(tau < 0)[0]; tau[rest] = s.ot[cKDTree(np.c_[s.ox, s.oy]).query(np.c_[xs[rest], ys[rest]])[1]]
        s.nx, s.ny, s.nt = pen if pen else (s.ox, s.oy, s.ot); n = len(s.ox)   # the nib's own path, which may go back over a line
        _sm = lambda v_: np.clip(v_, 0, 1) ** 2 * (3 - 2 * np.clip(v_, 0, 1)); wfn = (lambda xs_: _sm(((np.asarray(xs_, 'float32') - pad) / Wd - 0.16) / 0.70)) if age == 'across' else (lambda xs_: np.full(np.shape(xs_), float(age), 'float32'))      # how old the hand is: the same everywhere (age 0 is the plain typeface, 1 the full crooked hand), or growing older along the word ('across')
        if spell and pen is not None:                                   # the hand of an old book: the letters are drawn again along the pen's own path, heavy where the pen comes down and fine where it rises or runs sideways, never quite even, with ink pooled where the pen was set down and lifted
            HK = dict(wob=0.46, c0=0.60, c1=1.15, ce=1.2, sm=7, pool=1.0, warp=2.2, var=1.0, xw=0.22, rnd=0.0) if os.environ.get('HAND') == 'crooked' else dict(wob=0.05, c0=0.56, c1=1.2, ce=1.6, sm=18, pool=0.0, warp=-0.45, var=0.32, xw=0.04, rnd=1.0); s.HK = HK      # how the hand grows old. 'crooked': heavier and unsteady. The one in use (the author's idea, 28 Dec): seasoned, so more handsome, not less: a surer pen with fine upstrokes and full downstrokes, no wobble or blots, the line a little truer, and the stroke rounded like polished wood
            hpx, hpy = pen[0], pen[1]; rg0 = np.random.default_rng(21); dxp, dyp = np.gradient(ndi.gaussian_filter1d(hpx, 4)), np.gradient(ndi.gaussian_filter1d(hpy, 4)); down = np.clip(dyp / (np.hypot(dxp, dyp) + 1e-6), 0, 1)
            hw0 = ndi.distance_transform_edt(a)[hpy.astype(int), hpx.astype(int)]; wob = ndi.gaussian_filter1d(rg0.standard_normal(len(hpx)), 30); rad_ = ndi.gaussian_filter1d((0.35 * hw0 + 0.65 * float(np.median(hw0))) * (HK['c0'] + HK['c1'] * down ** HK['ce']), HK['sm']) * (1 + HK['wob'] * wob / np.abs(wob).max()); wp = wfn(hpx); rad_ = hw0 * (1 - wp) + rad_ * wp
            nw = Image.new('L', (s.W2, s.H2), 0); dd = ImageDraw.Draw(nw); hop = [0] + [i_ for i_ in range(1, len(hpx)) if abs(hpx[i_] - hpx[i_ - 1]) > 1.5 or abs(hpy[i_] - hpy[i_ - 1]) > 1.5] + [len(hpx) - 1]
            for x_, y_, r_ in zip(hpx[::2], hpy[::2], rad_[::2]): dd.ellipse([x_ - r_, y_ - r_, x_ + r_, y_ + r_], fill=255)
            for i_ in hop + [h_ - 1 for h_ in hop[1:-1]]: r_ = float(np.median(hw0)) * rg0.uniform(0.8, 1.05) * float(wp[i_]) * HK['pool']; dd.ellipse([hpx[i_] - r_, hpy[i_] - r_ * 0.9, hpx[i_] + r_, hpy[i_] + r_ * 0.9], fill=255)
            mt = pen[2].astype('float32'); ax_, ay_, at_ = [hpx], [hpy], [mt]; nbx, nby, nbt = [hpx], [hpy], [mt]
            if bsp:                                                     # strokes made for this word alone (see ductus.BESPOKE)
                from scipy.interpolate import CubicSpline
                med = float(np.median(hw0)); scq = Hd / 638.0; cur = []
                for e_ in bsp['extras']:
                    P_ = np.array([(pad + (x - 214) * scq, pad + (y - 214) * scq) for x, y in e_['pts']]); cl = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P_, axis=0).T))]); uu = np.arange(0, cl[-1], 1.0); v_ = uu / cl[-1]; lo, hi, shp = e_['w']
                    wn_ = ndi.gaussian_filter1d(rg0.standard_normal(len(uu)), 30); cur.append((CubicSpline(cl, P_[:, 0])(uu), CubicSpline(cl, P_[:, 1])(uu), med * (lo + (hi - lo) * (np.sin(np.pi * v_ ** 0.9) if shp == 'swell' else v_)) * (1 + HK['xw'] * wn_ / np.abs(wn_).max()), v_, float(cl[-1]), e_['kind']))
                L2 = L + sum(c_[4] + 0.06 * Hd for c_ in cur if c_[5] == 'after'); ks = L / L2; mt = mt * ks; ax_, ay_, at_ = [hpx], [hpy], [mt]; nbx, nby, nbt = [hpx], [hpy], [mt]; tnow = float(mt[-1]); tau[tau >= 0] *= ks; s.ot = s.ot * ks
                for cx_, cy_, rr_, v_, ln_, kd_ in cur:
                    if kd_ == 'after': tnow += 0.06 * Hd / L2; tt_ = tnow + v_ * ln_ / L2; tnow = float(tt_[-1]); nbx.append(cx_); nby.append(cy_); nbt.append(tt_)
                    else: tt_ = float(mt[int(np.argmin((hpx - cx_[-1]) ** 2 + (hpy - cy_[-1]) ** 2))]) - (1 - v_) * ln_ / L2
                    ax_.append(cx_); ay_.append(cy_); at_.append(tt_.astype('float32'))
                    for x_, y_, r_ in zip(cx_[::2], cy_[::2], (rr_ * wfn(cx_))[::2]):
                        if r_ > 1.2: dd.ellipse([x_ - r_, y_ - r_, x_ + r_, y_ + r_], fill=255)
            allx, ally, allt = np.concatenate(ax_), np.concatenate(ay_), np.concatenate(at_); ti = np.full((s.H2, s.W2), np.inf, 'float32'); np.minimum.at(ti, (np.clip(np.rint(ally).astype(int), 0, s.H2 - 1), np.clip(np.rint(allx).astype(int), 0, s.W2 - 1)), allt.astype('float32'))
            dist2s, (jy, jx) = ndi.distance_transform_edt(~np.isfinite(ti), return_indices=True); tmap_s = ti[jy, jx]; s.nx, s.ny, s.nt = np.concatenate(nbx).astype('float32'), np.concatenate(nby).astype('float32'), np.concatenate(nbt).astype('float32')      # every part of the picture appears when the pen is nearest to it, extra strokes included
            s.word = nw.filter(_F.GaussianBlur(1.3)); a = np.array(s.word) > 110
        dist2, (iy, ix) = ndi.distance_transform_edt(~sk, return_indices=True); s.tau = tau[idx[iy, ix]]; s.wordf = np.array(s.word, 'float32'); s.rgb = None; extra = []; s.disp = None; s.snow = None; s.perch = None; s.moon = None
        tmap = tau[idx[iy, ix]]
        if tmap_s is not None: dist2, tmap = dist2s, tmap_s; s.tau = tmap
        if gnarl:                                                       # old wood: twigs and knots grow from the line, the whole shape is bent a little out of true, and it is shaded like a branch
            rng = np.random.default_rng(3); din = ndi.distance_transform_edt(a); m_ = Image.fromarray((a * 255).astype('uint8')); d = ImageDraw.Draw(m_); knots = []; mid = a.shape[0] / 2
            def volute(px_, py_, hd, turn, R0, w0):                       # a scroll: the line curls in on itself, tightening, and ends in a bud
                R, ww = R0, w0
                for _ in range(420):
                    hd += turn * 3.0 / R; nx_, ny_ = px_ + 3.0 * math.cos(hd), py_ + 3.0 * math.sin(hd); d.line([(px_, py_), (nx_, ny_)], fill=255, width=int(max(2, ww))); px_, py_ = nx_, ny_; R *= 0.986; ww = max(2.0, ww * 0.994)
                    if R < 5: break
                d.ellipse([px_ - ww * 1.3, py_ - ww * 1.3, px_ + ww * 1.3, py_ + ww * 1.3], fill=255)
            spots = (0.03, 0.09, 0.15, 0.21, 0.28, 0.34, 0.41, 0.47, 0.54, 0.60, 0.67, 0.73, 0.80, 0.86, 0.92, 0.97) if baroque else (0.05, 0.14, 0.24, 0.34, 0.44, 0.54, 0.64, 0.74, 0.84, 0.93)
            for qi, q in enumerate(spots):
                mi = int(q * (n - 1)); x0, y0 = float(s.ox[mi]), float(s.oy[mi]); m2 = min(n - 1, mi + 16); tang = math.atan2(s.oy[m2] - s.oy[mi], s.ox[m2] - s.ox[mi]); hw = max(3.0, float(din[int(y0), int(x0)]))
                if qi % 2 == 0:                                         # a twig, leaving the line at an angle, kinked, thinning, pointing away from the middle of the word
                    opts = [(math.sin(tang + sd * math.radians(54)) * (1 if y0 > mid else -1), sd) for sd in (1, -1)]; side = max(opts)[1]; a1 = tang + side * math.radians(rng.uniform(44, 64)); Lt = Hd * rng.uniform(0.075, 0.12); w0 = min(10.0, max(4.0, hw * 0.8)); pts = [(x0, y0)]
                    for sg in range(4): a1 += math.radians(rng.uniform(-17, 17)) - side * math.radians(5); pts.append((pts[-1][0] + Lt / 4 * math.cos(a1), pts[-1][1] + Lt / 4 * math.sin(a1)))
                    for sg in range(4): w_ = w0 * (1 - 0.2 * sg); d.line([pts[sg], pts[sg + 1]], fill=255, width=max(2, int(w_))); d.ellipse([pts[sg + 1][0] - w_ / 2, pts[sg + 1][1] - w_ / 2, pts[sg + 1][0] + w_ / 2, pts[sg + 1][1] + w_ / 2], fill=255)
                    if baroque and (qi // 2) % 3 != 2: volute(pts[-1][0], pts[-1][1], a1, side if (qi // 2) % 2 else -side, Hd * rng.uniform(0.035, 0.06), w0 * 0.55); extra.append((pts[2][0], pts[2][1], math.degrees(a1) + side * 55, 0.07 * Hd, float(s.ot[mi]) + 0.04))
                    else: extra.append((pts[-1][0], pts[-1][1], math.degrees(a1), 0.085 * Hd, float(s.ot[mi]) + 0.05)); extra.append((pts[2][0], pts[2][1], math.degrees(a1) + side * 55, 0.06 * Hd, float(s.ot[mi]) + 0.04))
                elif not spell: rk = max(7.0, hw * 1.45); d.ellipse([x0 - rk, y0 - rk * 0.9, x0 + rk, y0 + rk * 0.9], fill=255); knots.append((x0, y0, rk))      # a knot
            if seasons:                                                 # more growth sites on the edge of the line: blossom in the spring part of the word, thick leaf in the summer part, a few in the autumn part
                fzr = (s.ox - pad) / Wd
                for lo, hi, cnt_, Lx in ((-1.0, 0.29, 10, 0.05), (0.29, 0.555, 8, 0.10), (0.555, 0.785, 4, 0.085)):
                    ids = np.nonzero((fzr >= lo) & (fzr < hi))[0]
                    for mi in ids[np.linspace(0, len(ids) - 1, cnt_ + 2).astype(int)[1:-1]]:
                        m2 = min(n - 1, int(mi) + 16); a1 = math.atan2(s.oy[m2] - s.oy[mi], s.ox[m2] - s.ox[mi]) + (1 if rng.random() < 0.5 else -1) * 1.25; hw = float(din[int(s.oy[mi]), int(s.ox[mi])]) * 0.85
                        extra.append((float(s.ox[mi]) + hw * math.cos(a1), float(s.oy[mi]) + hw * math.sin(a1), math.degrees(a1), Lx * Hd, float(s.ot[mi]) + 0.05))
            if baroque:                                                 # a last flourish where the pen leaves the paper, and one where it began
                e_ = n - 1; b_ = max(0, e_ - 18); volute(float(s.ox[e_]), float(s.oy[e_]), math.atan2(s.oy[e_] - s.oy[b_], s.ox[e_] - s.ox[b_]), -1, Hd * 0.085, 7.0)
                volute(float(s.ox[0]), float(s.oy[0]), math.atan2(s.oy[0] - s.oy[18], s.ox[0] - s.ox[18]), 1, Hd * 0.06, 6.0)
            taum = tmap + dist2.astype('float32') * (0.0007 if baroque else 0.0010); H_, W_ = a.shape                                  # the clock runs on a little with distance from the line, so twigs grow outward
            f1 = ndi.gaussian_filter(rng.standard_normal((2, H_, W_)), (0, 16, 16)); f1 = f1 / np.abs(f1).max() * 5.0; f2 = ndi.gaussian_filter(rng.standard_normal((2, H_, W_)), (0, 5, 5)); f2 = f2 / np.abs(f2).max() * 1.6; s.disp = (f1 + f2).astype('float32')
            Y, X = np.mgrid[0:H_, 0:W_].astype('float32')
            if spell:                                                   # no two letters the same size: each letter is a little taller or shorter than its neighbours, sits a little above or below the line, and leans a little more or less, as in a word written by hand. The S is left as it is, for the raven
                fxw = (X[0] - pad) / Wd; wc = wfn(X[0]); s.disp *= (1 + s.HK['warp'] * wc)[None, None, :]; cen = np.array([0.14, 0.35, 0.47, 0.62, 0.74, 0.84, 0.94]); itp = lambda v: ndi.gaussian_filter1d(np.interp(fxw, cen, np.array(v, 'float32')), 0.03 * Wd); yb = pad + 0.77 * Hd
                wv_ = wc * s.HK['var']; sc_, bs_, sh_ = 1 + (itp([1.0, 1.2, 0.84, 1.22, 0.8, 1.1, 0.84]) - 1) * wv_, itp([0, -10, 12, -8, 14, -6, 16]) * Hd / 638.0 * wv_, itp([0, 0.07, -0.05, 0.08, -0.06, 0.05, -0.07]) * wv_; s.disp[0] += (Y - yb) * (1 / sc_[None, :] - 1) - bs_[None, :]; s.disp[1] += -sh_[None, :] * (Y - yb)
            co = [Y + s.disp[0], X + s.disp[1]]; s.wordf = ndi.map_coordinates(np.array(m_, 'float32'), co, order=1); s.tau = ndi.map_coordinates(taum, co, order=1)
            ring = Image.new('L', (W_, H_), 0); dr = ImageDraw.Draw(ring)
            for x0, y0, rk in knots: dr.ellipse([x0 - rk * 0.42, y0 - rk * 0.36, x0 + rk * 0.42, y0 + rk * 0.36], outline=255, width=2); dr.arc([x0 - rk * 0.82, y0 - rk * 0.72, x0 + rk * 0.82, y0 + rk * 0.72], 200, 340, fill=170, width=2)
            din3 = ndi.distance_transform_edt(s.wordf > 128); sh = 0.70 + 0.30 * np.clip(din3 / 5.0, 0, 1); gr = ndi.gaussian_filter(rng.standard_normal((H_, W_)), (1.2, 11)); sh *= 1 + (0.0 if spell else 0.08) * gr / np.abs(gr).max(); sh *= 1 - 0.32 * ndi.map_coordinates(np.array(ring, 'float32'), co, order=1) / 255
            if spell: dn_ = ndi.gaussian_filter(rng.standard_normal((H_, W_)), 34); ag_ = (float(age) if not isinstance(age, str) else 1.0) * s.HK['rnd']; sh = ((0.80 + 0.20 * np.clip(din3 / 4.0, 0, 1)) * (1 - ag_) + (0.56 + 0.44 * np.clip(din3 / 7.5, 0, 1) ** 0.8) * ag_) * (0.95 + 0.07 * (1 - ag_) * dn_ / np.abs(dn_).max())      # ink, not wood: flat and matte, a little darker at the edge of the line, a little uneven where the pen ran dry
            col_ = np.array([244, 226, 184] if spell else [252, 234, 206], 'float32')[None, None, :] * sh[..., None] + np.array([10, 2, -8], 'float32')[None, None, :] * (1 - sh[..., None])
            if baroque and not spell:                                                 # wear: fine cracks along the grain, patches of lichen, uneven staining
                ck = Image.new('L', (W_, H_), 0); dc = ImageDraw.Draw(ck)
                for _ in range(16):
                    m0 = int(rng.integers(0, n - 130)); ln = int(rng.integers(40, 120)); off = rng.normal(0, 2.2, 2); dc.line([(float(s.ox[m0 + j]) + off[0] + rng.normal(0, 0.8), float(s.oy[m0 + j]) + off[1] + rng.normal(0, 0.8)) for j in range(0, ln, 5)], fill=255, width=int(rng.integers(1, 3)))
                col_ *= (1 - 0.42 * ndi.map_coordinates(np.array(ck, 'float32'), co, order=1) / 255)[..., None]
                bl = np.zeros((H_, W_), 'float32')
                for _ in range(22): m0 = int(rng.integers(0, n)); bl[int(s.oy[m0]), int(s.ox[m0])] = rng.uniform(600, 2400)
                bl = np.clip(ndi.map_coordinates(ndi.gaussian_filter(bl, 9), co, order=1), 0, 1)[..., None]; col_ = col_ * (1 - 0.6 * bl) + np.array([150, 170, 132], 'float32')[None, None, :] * 0.6 * bl
                st_ = ndi.gaussian_filter(rng.standard_normal((H_, W_)), 26); col_ *= (0.90 + 0.10 * st_ / np.abs(st_).max())[..., None]
            if seasons:                                                 # the year runs through the word, left to right: fresh wood, golden, amber, then cold with snow lying on it
                fzp = (X - pad) / Wd; sm_ = lambda c: np.clip((fzp - c) / 0.06 + 0.5, 0, 1); q1, q2, q3 = sm_(0.29), sm_(0.555), sm_(0.785)
                tint = sum(np.array(c, 'float32')[None, None, :] * w_[..., None] for c, w_ in (((0.99, 1.0, 0.94), 1 - q1), ((1.0, 0.96, 0.84), q1 - q2), ((1.0, 0.88, 0.74), q2 - q3), ((0.70, 0.76, 0.86), q3))); col_ = col_ * tint
                wm_ = s.wordf > 128; sn_ = np.clip(ndi.gaussian_filter((wm_ & ~np.roll(wm_, 7, axis=0)).astype('float32'), 1.4) * 1.5, 0, 1) * q3; col_ = col_ * (1 - sn_[..., None]) + np.array([246, 250, 255], 'float32')[None, None, :] * sn_[..., None]
                G_ = ndi.gaussian_filter(wm_.astype('float32'), 3.0); gy_, gx_ = np.gradient(G_); upn = np.clip(gy_ / (np.hypot(gx_, gy_) + 1e-6), 0, 1)       # how far each edge faces the sky: snow piles on the flat tops and only dusts the steep sides
                ey_, ex_ = np.nonzero(wm_ & ~np.roll(wm_, 1, axis=0) & (q3 > 0.05)); pile = Image.new('L', (W_, H_), 0); dp = ImageDraw.Draw(pile); lump = ndi.gaussian_filter1d(rng.standard_normal(W_), 9); lump = lump / np.abs(lump).max()
                for x_, y_ in zip(ex_[::2], ey_[::2]):
                    rr_ = (2 + 18 * upn[y_, x_] ** 2.4) * (0.8 + 0.45 * lump[x_]) * q3[y_, x_]
                    if rr_ > 2: dp.ellipse([x_ - rr_, y_ - rr_ * 1.45, x_ + rr_, y_ + rr_ * 0.25], fill=255)
                sw = np.clip(ndi.gaussian_filter(np.array(pile, 'float32') / 255, 1.3) * 1.25, 0, 1); lit = np.clip(1 - ndi.gaussian_filter(np.roll(sw, 8, axis=0), 2.5), 0, 1)[..., None]     # lit from above, blue in its own shadow
                cs_ = np.nonzero(sw.max(axis=0) > 0.01)[0]; s.sx = (int(cs_.min()), int(cs_.max()) + 1); s.snow = sw[:, s.sx[0]:s.sx[1]].copy(); s.snowc = (np.array([196, 212, 238], 'float32') + np.array([56, 41, 17], 'float32') * lit)[:, s.sx[0]:s.sx[1]].copy()
                cols = np.arange(pad, int(pad + 0.31 * Wd)); tp_ = np.where(a[:, cols].any(axis=0), a[:, cols].argmax(axis=0), 10 ** 6); flat = cols[tp_ <= tp_.min() + 2]; pcx, pcy = int(np.median(flat)), int(tp_.min())     # the top of the S: where the raven sits
                s.perch = ((pcx - float(s.disp[1][pcy, pcx])) / k, (pcy - float(s.disp[0][pcy, pcx])) / k)
                R_ = 128; M_ = 2 * R_ + 260; yy, xx = np.mgrid[0:M_, 0:M_].astype('float32'); rr = np.hypot(xx - M_ / 2, yy - M_ / 2) / R_; rg = np.random.default_rng(11)     # the moon: seas, a darker limb, a halo
                n1, n2, n3 = [ndi.gaussian_filter(rg.standard_normal((M_, M_)), sg) for sg in (15, 5, 1.6)]; n1, n2, n3 = n1 / np.abs(n1).max(), n2 / np.abs(n2).max(), n3 / np.abs(n3).max()
                mar = np.clip(0.5 + 2.2 * n1 + 0.6 * n2, 0, 1); mar = mar * mar * (3 - 2 * mar); lum = (1.0 - 0.34 * mar + 0.05 * n3) * (0.56 + 0.44 * np.sqrt(np.clip(1 - rr ** 2, 0, 1))) * (0.94 + 0.06 * ((xx - yy) / M_))
                disc = np.clip((1 - rr) * R_ / 1.2, 0, 1); halo = 0.40 * np.exp(-(np.maximum(rr, 1) - 1) * 3.0) * np.clip((1.95 - rr) / 0.4, 0, 1)
                mrgb = (lum[..., None] * np.array([222, 228, 242], 'float32')) * disc[..., None] + np.array([138, 166, 220], 'float32') * (1 - disc[..., None]); s.moon = Image.fromarray(np.dstack([np.clip(mrgb, 0, 255), np.maximum(disc, halo) * 255]).astype('uint8'), 'RGBA')
            s.rgb = np.clip(col_, 0, 255).astype('uint8')
        s.leaf = []                                                     # (x, y, angle in degrees, length, time on the 0..1 pen clock)
        for e in ends:                                                  # a leaf where a stroke ends, pointing the way the stroke was going
            if e == order[0]: pass
            path, p, prev = [e], e, -1
            for _ in range(40):
                nx = [j for j in nb[p] if j != prev and j not in path[-3:]]
                if len(nx) != 1: break
                prev, p = p, nx[0]; path.append(p)
            if len(path) < 26: continue                                 # a stub left by the thinning, not a real stroke end
            b = path[min(len(path) - 1, 22)]; ang = math.degrees(math.atan2(ys[e] - ys[b], xs[e] - xs[b]))
            if all(np.hypot(xs[e] - q[0], ys[e] - q[1]) > 0.10 * Hd for q in s.leaf): s.leaf.append((float(xs[e]), float(ys[e]), ang, 0.125 * Hd, float(tau[e])))
        for q, side in (() if gnarl else ((0.10, -1), (0.24, 1), (0.37, -1), (0.50, 1), (0.63, -1), (0.76, 1), (0.90, -1))):   # and small ones along the way, to either side
            m = int(q * (n - 1)); m2 = min(n - 1, m + 14); ang = math.degrees(math.atan2(s.oy[m2] - s.oy[m], s.ox[m2] - s.ox[m])) + side * 58
            if all(np.hypot(s.ox[m] - z[0], s.oy[m] - z[1]) > 0.09 * Hd for z in s.leaf): s.leaf.append((float(s.ox[m]), float(s.oy[m]), ang, 0.085 * Hd, float(s.ot[m])))
        s.leaf += extra
        if s.disp is not None: s.leaf = [(x - float(s.disp[1][int(min(s.H2 - 1, max(0, y))), int(min(s.W2 - 1, max(0, x)))]), y - float(s.disp[0][int(min(s.H2 - 1, max(0, y))), int(min(s.W2 - 1, max(0, x)))]), ang, L, tq) for x, y, ang, L, tq in s.leaf]
        if s.disp is not None and spell: ii_ = (np.clip(s.ny.astype(int), 0, s.H2 - 1), np.clip(s.nx.astype(int), 0, s.W2 - 1)); s.nx, s.ny = s.nx - s.disp[1][ii_], s.ny - s.disp[0][ii_]      # the nib's light follows the letters as they now sit
        s.fall = {5: 3.7, 9: 4.3, 13: 4.9} if baroque else {}; s.kind = None; s.ls = 1.5 if baroque else 1.0      # leaf size: larger in the ornate styles, by the author's wish
        if seasons:                                                     # spring: blossom and pale new leaves; summer: big dark leaves; autumn: amber and russet, some of them falling; winter: bare twigs with a few red berries
            s.kind = []; au = []
            for i_, (x, y, ang, L_, tq) in enumerate(s.leaf):
                f_ = (x - pad) / Wd
                if f_ < 0.29: s.kind.append(('bloom', [(252, 212, 226), (255, 236, 240), (248, 190, 212)][i_ % 3]) if i_ % 3 != 1 else ('leaf', (162, 216, 124)))
                elif f_ < 0.555: s.kind.append(('leaf', [(66, 142, 80), (90, 162, 84), (116, 176, 92)][i_ % 3])); s.leaf[i_] = (x, y, ang, L_ * 1.05, tq)
                elif f_ < 0.785: s.kind.append(('leaf', [(232, 166, 70), (206, 110, 60), (160, 96, 58), (224, 138, 58)][i_ % 4])); au.append(i_)
                else: s.kind.append(('berry', (200, 52, 46)) if i_ % 2 == 0 else ('none', None))
            s.fall = {au[j]: 3.9 + 0.5 * c_ for c_, j in enumerate(np.linspace(0, len(au) - 1, min(4, len(au))).astype(int))} if au else {}
        if len(s.nt) > 50:                                            # the pen has a hand behind it: it hurries down the long strokes, slows into the tight turns and at both ends of a stroke, and is not a motor running at one speed
            gx_ = np.linspace(0, float(s.nt[-1]), 700); xx_, yy_ = (np.interp(gx_, s.nt, c_) for c_ in (s.nx, s.ny)); st_ = np.hypot(np.diff(xx_), np.diff(yy_)); up_ = np.nonzero(st_ > 6 * np.median(st_))[0]; dx_, dy_ = (ndi.gaussian_filter1d(np.gradient(c_), 3) for c_ in (xx_, yy_))
            hd_ = np.unwrap(np.arctan2(dy_, dx_)); kv_ = np.abs(np.gradient(hd_)); sp_ = np.clip((np.median(kv_) / np.maximum(kv_, 1e-4)) ** 0.42, 0.45, 1.8); jn_ = np.concatenate([[0], up_, [699]]); sp_ = ndi.gaussian_filter1d(sp_, 5) * (0.45 + 0.55 * np.clip(np.abs(np.arange(700)[:, None] - jn_).min(1) / 14, 0, 1))
            cl_ = np.concatenate([[0], np.cumsum(1 / (0.5 * (sp_[1:] + sp_[:-1])))]); cl_ *= gx_[-1] / cl_[-1]; pace = lambda t_: np.interp(t_, gx_, cl_) + np.maximum(0, np.asarray(t_) - gx_[-1]); s.tau = pace(s.tau).astype('float32'); s.nt = pace(s.nt); s.leaf = [l_[:4] + (float(pace(l_[4])),) + tuple(l_[5:]) for l_ in s.leaf]
        s.ink = (255, 243, 220); s.lc = ([(110, 170, 100), (160, 182, 104), (222, 168, 84), (196, 118, 72), (150, 104, 66)] if baroque else [(120, 186, 108), (172, 198, 112), (232, 180, 92), (214, 136, 86)]) if gnarl else [(128, 198, 116), (182, 214, 124), (236, 190, 98)]; s.T0, s.TW = 0.75, (3.55 if spell else 2.5); s.final = s.art(2.0, 99.0); s.bbox = s.final.getbbox()
        rng = np.random.default_rng(5); my, mx = np.nonzero(a); nP = 4200; pick = rng.integers(0, len(my), nP); s.tx = mx[pick] / k; s.ty = my[pick] / k; s.ta = s.T0 + s.TW * s.tau[my[pick], mx[pick]] - 0.03
        if s.disp is not None and spell: s.tx = (mx[pick] - s.disp[1][my[pick], mx[pick]]) / k; s.ty = (my[pick] - s.disp[0][my[pick], mx[pick]]) / k
        s.cx, s.cy = s.w1 / 2, s.h1 / 2; s.r0 = rng.uniform(80, 520, nP); s.th = rng.uniform(0, 6.283, nP); s.om = rng.uniform(0.45, 1.0, nP); s.d0 = rng.uniform(0, 0.45, nP); s.ph = rng.uniform(0, 6.283, nP)
        m = 18; s.fx = rng.uniform(s.w1 * 0.06, s.w1 * 0.94, m); s.fy = rng.uniform(10, s.h1 * 0.45, m); s.fp = rng.uniform(0, 6.28, m); s.fr = rng.uniform(2.2, 4.4, m); s.air = None
        if seasons:                                                     # petals drift over the spring letters, fireflies gather over summer, leaves come down in autumn, snow falls on winter
            Xz = lambda f_: (pad + f_ * Wd) / k; s.fx = rng.uniform(Xz(0.26), Xz(0.60), m); s.fy = rng.uniform(40, s.h1 * 0.5, m)
            mk = lambda lo, hi, c_, v0, v1, r0, r1: (rng.uniform(Xz(lo), Xz(hi), c_), rng.uniform(0, s.h1, c_), rng.uniform(v0, v1, c_), rng.uniform(0, 6.28, c_), rng.uniform(r0, r1, c_))
            s.air = [(mk(-0.03, 0.27, 16, 9, 20, 2.0, 3.2), (255, 208, 224), 1.2, 0), (mk(0.57, 0.77, 7, 22, 40, 2.4, 3.6), (224, 148, 68), 2.7, 1), (mk(0.78, 1.04, 62, 15, 32, 1.6, 3.2), (248, 251, 255), 3.1, 2)]
    def art(s, front, u):                                            # front: how far the pen has gone on its 0..1 clock; u: time, for the leaves
        A = s.wordf if front >= 1.3 else s.wordf * np.clip((front - s.tau) / 0.012, 0, 1)
        if s.rgb is not None and s.snow is not None:                  # the snow settles on a stroke a little after it is written
            a0, a1 = s.sx; sa = s.snow if front >= 1.3 else s.snow * np.clip((front - s.tau[:, a0:a1] - 0.05) / 0.30, 0, 1); rgb = s.rgb.copy(); Aa = np.clip(A, 0, 255)
            rgb[:, a0:a1] = rgb[:, a0:a1] * (1 - sa[..., None]) + s.snowc * sa[..., None]; Aa[:, a0:a1] = np.maximum(Aa[:, a0:a1], sa * 255); im = Image.fromarray(np.dstack([rgb, Aa.astype('uint8')]), 'RGBA')
        elif s.rgb is not None: im = Image.fromarray(np.dstack([s.rgb, np.clip(A, 0, 255).astype('uint8')]), 'RGBA')
        else: im = Image.new('RGBA', (s.W2, s.H2), s.ink + (0,)); im.putalpha(Image.fromarray(np.clip(A, 0, 255).astype('uint8')))
        d = ImageDraw.Draw(im)
        for n_, (x0, y0, ang, L, tq) in enumerate(s.leaf):
            q = (u - (s.T0 + s.TW * tq + 0.10)) / 0.55
            if q <= 0: continue
            kd = s.kind[n_] if s.kind else ('leaf', s.lc[n_ % len(s.lc)])
            if kd[0] == 'none': continue
            e = 1 - math.exp(-5.5 * min(q, 9)) * math.cos(7.5 * min(q, 9)); th = math.radians(ang + (1 - e) * 26 * (1 if n_ % 2 else -1) + (3.5 * math.sin(1.6 * u + 1.7 * n_) + s.stir(n_, x0 / s.k, y0 / s.k, u) if u < 90 else 0)); Lr = L * s.ls * max(0.04, e); fa = 255
            if kd[0] == 'bloom':                                        # five petals round a yellow eye, on a short stalk
                bx, by = x0 + math.cos(th) * Lr * 0.55, y0 + math.sin(th) * Lr * 0.55; pr = 0.026 * s.Hd * e; d.line([(x0, y0), (bx, by)], fill=(120, 150, 90, 255), width=3)
                for p_ in range(5): pa = th + p_ * 1.2566; d.ellipse([bx + pr * 0.95 * math.cos(pa) - pr, by + pr * 0.95 * math.sin(pa) - pr, bx + pr * 0.95 * math.cos(pa) + pr, by + pr * 0.95 * math.sin(pa) + pr], fill=kd[1] + (255,))
                d.ellipse([bx - pr * 0.55, by - pr * 0.55, bx + pr * 0.55, by + pr * 0.55], fill=(244, 196, 92, 255)); continue
            if kd[0] == 'berry':                                        # winter: nothing left on the twig but a few berries
                for p_ in range(3):
                    bx, by = x0 + math.cos(th + (p_ - 1) * 0.7) * Lr * (0.42 + 0.1 * p_), y0 + math.sin(th + (p_ - 1) * 0.7) * Lr * (0.42 + 0.1 * p_); br_ = 0.013 * s.Hd * e
                    d.line([(x0, y0), (bx, by)], fill=(92, 64, 44, 255), width=2); d.ellipse([bx - br_, by - br_, bx + br_, by + br_], fill=kd[1] + (255,)); d.ellipse([bx - br_ * 0.5, by - br_ * 0.6, bx - br_ * 0.1, by - br_ * 0.2], fill=(255, 190, 180, 255))
                continue
            if n_ in s.fall and s.fall[n_] < u < 90:                   # a few leaves let go and drift down
                v_ = u - s.fall[n_]; x0 = x0 + 44 * math.sin(2.3 * v_ + n_); y0 = y0 + 150 * v_ ** 1.25; th += math.radians(70 * v_ * (1 if n_ % 2 else -1)); fa = int(255 * clamp(1.6 - v_ * 0.9))
                if fa <= 0: continue
            ca, sa = math.cos(th), math.sin(th)
            prof = [(v / 14, 0.30 * Lr * math.sin(math.pi * v / 14) ** 0.9 * (1 - 0.35 * v / 14)) for v in range(15)]
            poly = [(x0 + ca * Lr * v - sa * w_, y0 + sa * Lr * v + ca * w_) for v, w_ in prof] + [(x0 + ca * Lr * v + sa * w_, y0 + sa * Lr * v - ca * w_) for v, w_ in reversed(prof)]
            d.polygon(poly, fill=kd[1] + (fa,)); d.line([(x0, y0), (x0 + ca * Lr * 0.9, y0 + sa * Lr * 0.9)], fill=(40, 30, 20, int(120 * fa / 255)), width=max(1, int(L * 0.03)))
        return im
    # ---- the raven's motion ----
    # Animated the way a person would: a few strong poses set in time (the KEYS below), the paths between them eased, and every loose part (hand, tail, spine, legs) hung on a spring, so it follows late and overshoots by itself.
    # The wing is a real wing in depth: x along the body, l out to the side, z up from its back. It only ever goes up and down, and the bird only ever rolls; what is seen from the side follows from that, so a wing changing sides grows short and long again and never swings round like the hand of a clock.
    FOLD = ((-19.5, 2.0, 2.7), (10.6, 4.0, -1.9), (-73.8, 3.0, -1.0))                                                                      # elbow, wrist and tip of the folded wing
    PATH = ((-830, -8), (-640, -42), (-460, -22), (-306, 58), (-204, 100), (-122, 74), (-72, 2), (-39, -46), (-12, -29), (0, 0))              # the swoop, in pixels from the perch: a lift before the dive, down, round the bottom, up past the S, over, and down onto it
    SPEED = (225, 225, 290, 480, 590, 510, 370, 178, 255, 430)                                                                             # how fast it goes at each of those points, pixels a second: it hangs where it is high and hurries where it is low
    def flight(s):                                                   # works the whole performance out once, 240 steps a second, and keeps it
        if getattr(s, '_ft', None) is not None: return s._ft
        from scipy.interpolate import CubicSpline, PchipInterpolator as PC
        P = np.array(s.PATH, float); c = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T) ** 0.75)]); cs = CubicSpline(c, P); q = np.linspace(0, c[-1], 3000); XY = cs(q); S = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(XY, axis=0).T))])
        V = np.sqrt(np.maximum(1.0, PC(np.interp(c, q, S), np.array(s.SPEED, float) ** 2)(S))); T = np.concatenate([[0], np.cumsum(np.diff(S) * 2 / (V[1:] + V[:-1]))]); tp = 3.75; t0 = tp - float(T[-1]); tk = [float(np.interp(c_, q, T)) - float(T[-1]) for c_ in c]      # tk: when it passes each point, counted from the landing
        dt = 1 / 240; t = np.arange(tk[0], 5.35, dt); n = len(t); x, y = (np.interp(t, T - T[-1], XY[:, j]) for j in (0, 1)); sm = lambda v: np.clip(v, 0, 1) ** 2 * (3 - 2 * np.clip(v, 0, 1))
        K = lambda *k: PC([a for a, _ in k], [b for _, b in k], extrapolate=False)(np.clip(t, k[0][0], k[-1][0]))                              # eased between keys: slow out of a pose, slow into the next
        def spring(goal, hz, z, v0=0.0, at=None):                     # something loose, hung on goal: hz is how quickly it answers, z how soon it stops swinging
            w = 2 * math.pi * hz; p, v, out = float(goal[0]), 0.0, np.empty(n); hit = -1 if at is None else int((at - t[0]) / dt)
            for i in range(n):
                if i == hit: v += v0
                v += (w * w * (goal[i] - p) - 2 * z * w * v) * dt; p += v * dt; out[i] = p
            return out
        d = lambda a: np.gradient(a, dt); A1, DV, BT, UPP, FL, TOP = tk[1], tk[2], tk[4], tk[5], tk[6], tk[7]; deg = np.degrees
        vx, vy = d(x), d(y); way = deg(np.unwrap(np.arctan2(vy, vx))); turn = np.gradient(np.radians(way), dt) * np.hypot(vx, vy) / 1000 * (t < TOP - 0.06)      # turn: how hard the path is bending, which the whole bird feels as weight
        ar = sm((t - UPP + 0.20) / (FL - UPP + 0.26)); body = way * (1 - ar) * (t < TOP) + ar * K((BT, -14), (UPP, -42), (FL, -60), (TOP - 0.02, -68), (-0.12, -54), (0.0, -40), (0.14, -11), (0.24, -16), (0.42, -38), (0.60, -29), (0.80, -34), (1.0, -32), (1.5, -32), (1.64, -34.5), (2.4, -34.5), (2.6, -30), (4.06, -30), (4.24, -32.5), (5.3, -32.5)); body = np.where(t < TOP, np.maximum(body, -80), body)
        body = spring(body, 5.0, 0.78)                                                                                                       # the angle of the body: along the path, thrown back to brake, tipped forward by the landing, rocked back, settled
        look = K((tk[0], 6), (A1, 12), (DV, 34), (BT - 0.10, 4), (UPP, -24), (FL, -4), (TOP, 20), (-0.06, 30), (0.10, 24), (0.30, -7), (0.52, 5), (0.80, 0), (1.45, 0), (1.55, -9), (2.35, -9), (2.46, 7), (4.0, 7), (4.12, -1), (5.3, -1)); look = spring(look, 5.0, 0.62)      # where the head looks, on screen: it leads the body into every turn and watches the perch all the way down
        # the wings. arm, 0 level, 90 straight up; opn, 0 swept back and 1 spread; roll, how far its back is turned to us
        arm = K((tk[0], 10), (DV - 0.32, 8), (DV - 0.13, 20), (DV + 0.12, 8), (BT - 0.05, 5), (UPP, 26), (FL, 50), (TOP + 0.02, 70), (-0.10, 26), (0.06, -24), (0.15, -18), (0.35, 62), (0.55, 2), (0.75, 40), (0.96, 4), (1.16, -8), (1.4, -8))
        opn = K((tk[0], 0.92), (DV - 0.15, 1.0), (DV + 0.05, 0.45), (DV + 0.20, 0.34), (tk[3] - 0.03, 0.42), (BT, 0.97), (UPP, 1.0), (TOP, 1.0), (0.06, 0.92), (0.22, 0.62), (0.36, 1.0), (0.56, 0.95), (0.66, 0.6), (0.76, 0.9), (1.0, 0.7), (1.2, 0.4))
        roll = K((tk[0], 47), (A1, 44), (DV, 40), (BT - 0.05, 56), (UPP - 0.06, 48), (FL + 0.08, 12), (TOP, 9), (0.0, 8), (1.0, 8), (1.3, 0))
        cup = K((UPP, -4), (FL - 0.02, -14), (TOP + 0.03, 20), (-0.15, 10), (-0.02, -12), (0.12, 4), (0.27, 6), (0.5, 0)); cuph = spring(cup, 5.0, 0.6)                    # reared back, the wings reach up over the head and then press down on the air
        load = spring(np.clip(-turn, -4, 4), 5.0, 0.6); fore = spring(arm + 2 * load, 7.5, 0.7); hand = spring(arm + 5 * load, 4.8, 0.52)                       # the forearm follows the arm, the hand follows the forearm, and the weight of the bird bows the wing upward
        fdF, fdN = (sm((t - a_) / 0.36) for a_ in (0.90, 0.98))                                                                                                 # folding, the far wing first
        ra = np.radians
        def wing(sg, fd, lag):
            j = int(lag / dt); L_ = lambda a: np.concatenate([np.full(j, a[0]), a[:n - j]]) if j else a; o = L_(opn); pts, p = [], np.zeros((n, 3))
            for ln, a, sw in ((20, L_(arm), -44 + 34 * o + 0.5 * cup), (30, L_(fore), 6 + 18 * o + 0.8 * cup), (57, L_(hand), -84 + 72 * o + 1.1 * L_(cuph))):
                e, w = ra(np.clip(a, -75, 88) + sg * roll), ra(sw); p = p + ln * np.stack([np.sin(w), np.cos(w) * np.cos(e), np.cos(w) * np.sign(e) * np.abs(np.sin(e)) ** 0.8], 1); pts.append(p)
            fe, fw, ft_ = sm(fd * 1.35), sm(fd * 1.15 - 0.05), sm(fd * 1.2 - 0.2); return np.stack([pts[i] * (1 - f_[:, None]) + np.array(s.FOLD[i]) * f_[:, None] for i, f_ in enumerate((fe, fw, ft_))], 1), o * 0.75 * (1 - ft_) + 0.25 * (1 - ft_)
        WF, oF = wing(1, fdF, 0.025); WN, oN = wing(-1, fdN, 0.0); lagv = lambda W_: spring(np.clip(np.gradient(W_[:, 2, 2], dt) / 620, -1.1, 1.1), 7.0, 0.6)
        # the rest of it: body, tail, legs
        bow = spring(np.clip(1.5 * load - 1.3 * np.exp(-((t - 0.02) / 0.05) ** 2), -3.4, 3.4), 4.6, 0.42, 60, 0.0); ess = spring(np.clip(-d(body) / 210, -2.4, 2.4), 5.0, 0.5)
        stretch = 1 + spring(K((tk[0], 0), (A1, -0.02), (DV + 0.06, 0.15), (tk[3], 0.13), (BT + 0.02, -0.02), (UPP, 0.09), (FL, 0.02), (-0.05, 0.03), (0.0, 0)), 5.5, 0.6)
        squash = 1 + spring(K((TOP, 0), (-0.03, 0.07), (0.0, 0.02), (0.02, 0)), 2.3, 0.34, -2.7, 0.0) * np.where(t > 1.0, np.maximum(0, 1 - (t - 1.0) / 0.3), 1)
        fan = K((tk[0], 0.35), (DV, 0.10), (BT - 0.06, 0.25), (UPP, 0.8), (TOP, 1.6), (0.02, 1.5), (0.3, 0.7), (0.6, 0.45), (1.0, 0.12), (1.3, 0.0)); droop = spring(K((tk[0], 7), (DV, 8), (BT, 10), (UPP, 14), (TOP, 28), (0.0, 26), (0.1, -4), (0.28, -20), (0.5, 8), (0.75, -4), (1.0, 0)) - np.clip(d(body) / 28, -14, 14), 4.2, 0.45)
        legs = sm((t - UPP + 0.02) / 0.16); reach = K((UPP, 0), (TOP, 6), (-0.05, 12), (0.0, 10)); reach = np.where(t < 0, reach, 0) ; crouch = spring(np.where(t < 0, 0.0, 0.0), 2.3, 0.42, -215, 0.0); leg = np.where(t < 0, reach, np.maximum(-9, crouch + 10 * np.exp(-np.maximum(t, 0) / 0.045)))
        swing = K((UPP, -4), (TOP, 6), (-0.04, 11), (0.0, 10), (0.05, 6), (0.16, 0)); feet = (t >= 0).astype(float); size = 1 + 0.34 * (1 - sm((t - tk[0] - 0.25) / (FL - tk[0] - 0.25)))
        blink = ((t > 0.0) & (t < 0.10)) | ((t > 1.47) & (t < 1.58)) | ((t > 2.38) & (t < 2.48)) | ((t > 4.02) & (t < 4.12)); air = (t < 0.95).astype(float)
        i0 = int(np.argmin(np.abs(t))); a_ = ra(body[i0] + 32); gx, gy = 1.3 * squash[i0] ** -0.6, 1.3 * squash[i0]; qx, qy = swing[i0] + 8, leg[i0 - 1] + 40; w = np.clip((t - UPP) / -UPP, 0, 1); w = w ** 2 * (t < 0)      # the path leads the body to just where it will stand when the feet touch, so nothing jumps at the landing
        x = x * (t < 0) + w * (10.4 - (qx * math.cos(a_) - qy * math.sin(a_)) * gx); y = y * (t < 0) + w * (52 - (qx * math.sin(a_) + qy * math.cos(a_)) * gy)
        s._ch = dict(x=x, y=y, body=body, look=look, WF=WF, WN=WN, oF=oF, oN=oN, vF=lagv(WF), vN=lagv(WN), fdF=fdF, fdN=fdN, bow=bow, ess=ess, st=stretch, sy=squash, fan=fan, droop=droop, legs=legs, leg=leg, swing=swing, feet=feet, size=size, blink=blink.astype(float), air=air, hf=1 - sm((t - UPP) / (-UPP)), aura=1 - sm((t - UPP) / 0.3)); s._t = t; s._ft = (t0, tk, dt, None, None, None, tp)
        return s._ft
    def dip(s, u):                                                   # the top of the S gives under the bird and springs back: how far down it is, in pixels
        tau = u - s.flight()[6]; return 15.0 * math.exp(-4.6 * tau) * math.sin(14 * tau) if tau > 0 else 0.0
    def act(s, u):                                                   # the raven at u seconds into the end card, read from the performance. It glides in without a wingbeat, lifts a little before it dives, swoops, throws itself back to brake with its wings high, pushes down once on the air and drops onto the S; it goes down into its legs, the S gives, it nearly tips over, catches itself with two wingbeats, folds, and sits
        f = s.flight(); tau = u - f[6]; t = s._t
        if tau < t[0] + 0.02: return None
        i = min(len(t) - 1.001, (tau - t[0]) / f[2]); j = int(i); r = i - j; A = {k_: v_[j] * (1 - r) + v_[j + 1] * r for k_, v_ in s._ch.items()}; th = math.radians(A['body'] + 32); q_ = max(0.0, min(1.0, (tau - 1.0) / 0.6))
        A['off'] = (A['x'], A['y']); A['th'] = th; A['hd'] = max(-0.96, min(0.80, math.radians(A['look']) - th)); A['sy'] += 0.009 * q_ * math.sin(2.1 * tau)                                         # once it sits it breathes
        return A
    def pose(s, u, px, py):                                           # the bird at u with the top of the S at (px, py) on the frame: its picture, and the whole pixel its corner goes on
        A = s.act(u); w = [None if A['fd' + c_] > 0.985 else (A['W' + c_], A['o' + c_], A['v' + c_]) for c_ in 'FN']; g = 1.3 * A['size']; gx, gy = g * A['sy'] ** -0.6, g * A['sy']; ct, st_ = math.cos(A['th']), math.sin(A['th']); kf, lf = A['feet'], A['legs']
        qx, qy = A['swing'] * lf + 8, A['leg'] * lf + 40; X_ = px + A['off'][0] - 142 * gx - 10.4 * (1 - kf) - (qx * ct - qy * st_) * gx * kf; Y_ = py + A['off'][1] - 195 * gy - 50 * (1 - kf) + (2 + s.dip(u)) * kf - (qx * st_ + qy * ct) * gy * kf; ix, iy = math.floor(X_), math.floor(Y_)      # in the air it is placed by the middle of its body, on the S by its feet
        dr = lambda w_: s.raven(u, A['th'], tuple(w_), lf, 0.0, 0.0, 0.0, A['sy'], (A['fan'], A['droop']), (A['bow'], A['ess']), 0.0, A['st'], A['hd'], A['hf'], leg=(A['swing'], A['leg']), size=A['size'], blink=A['blink'] > 0.5, frac=(X_ - ix, Y_ - iy))[0]
        rv = dr(w); k_ = clamp((A['fdN'] - 0.90) / 0.085); return (Image.blend(rv, dr((None, None)), k_) if 0 < k_ < 1 else rv), ix, iy
    def shot(s, u, px, py):                                          # one frame of film: where it moves fast it leaves a short brushed trail, as a hand-drawn fast frame does, so the swoop flows and does not flicker
        A, B = s.act(u), s.act(u - 1 / 30); far = 0.0
        if B: far = max(math.hypot(A['off'][0] - B['off'][0], A['off'][1] - B['off'][1]), 1.3 * float(np.abs(A['WN'][2] - B['WN'][2]).max()) if A['fdN'] < 0.9 else 0.0)
        rv, ix, iy = s.pose(u, px, py); n = min(5, int(far * 0.5 / 2.4))
        if n < 2: return rv, ix, iy, A['aura']
        P = [s.pose(v, px, py) for v in (u - 0.5 / 30 * (i + 1) / n for i in range(n)) if s.act(v)]; Q = P + [(rv, ix, iy)]; x0, y0 = min(p[1] for p in Q), min(p[2] for p in Q); W_, H_ = max(p[1] + p[0].width for p in Q) - x0, max(p[2] + p[0].height for p in Q) - y0; acc = np.zeros((H_, W_, 4), 'float32')
        for i, (im, jx, jy) in enumerate(P): a = np.array(im, 'float32'); a[..., :3] *= a[..., 3:] / 255; acc[jy - y0:jy - y0 + im.height, jx - x0:jx - x0 + im.width] += a * 0.8 * (1 - i / len(P)) / max(1e-6, sum(1 - j / len(P) for j in range(len(P))))
        a = np.array(rv, 'float32'); a[..., :3] *= a[..., 3:] / 255; reg = acc[iy - y0:iy - y0 + rv.height, ix - x0:ix - x0 + rv.width]; reg *= 1 - a[..., 3:] / 255; reg += a                                                         # the drawing itself stays sharp; the brush is dragged a little behind it
        acc[..., :3] /= np.maximum(acc[..., 3:], 1e-3) / 255; return Image.fromarray(np.clip(acc, 0, 255).astype('uint8'), 'RGBA'), x0, y0, A['aura']
    def wake(s, x, y):                                               # the air the bird drags with it: when it passes the point (x, y) of the wordmark, in pixels, and how strongly it is felt there
        if getattr(s, '_wk', None) is None: f = s.flight(); c = s._ch; m = s._t < 0; s._wk = (s._t[m][::6] + f[6], c['x'][m][::6] + s.perch[0], c['y'][m][::6] + s.perch[1] - 50)
        T_, X_, Y_ = s._wk; r = np.hypot(X_ - x, Y_ - y); i = int(np.argmin(r)); return float(T_[i]), math.exp(-(float(r[i]) / 150) ** 2)
    def stir(s, n_, x, y, u):                                         # how far a leaf or blossom is turned, in degrees, by the bird going past and by the S giving under it
        if s.perch is None or u > 20: return 0.0
        if not hasattr(s, '_st'): s._st = {}
        if n_ not in s._st: s._st[n_] = s.wake(x, y) + (math.hypot(x - s.perch[0], y - s.perch[1]),)
        tw, g, far = s._st[n_]; a, b = u - tw, u - s.flight()[6] - far / 1600; return (24 * g * math.exp(-2.4 * a) * math.sin(9 * a) if a > 0 else 0.0) + (22 * math.exp(-far / 190) * math.exp(-2.8 * b) * math.sin(12 * b) if b > 0 else 0.0)
    def raven(s, u, th=0.0, wings=(None, None), lf=1.0, caw=0.0, puff=0.0, ht=0.0, sy=1.0, tail=(0.0, 0.0), bend=(0.0, 0.0), neck=0.0, st=1.0, hd=None, hf=0.0, leg=(0.0, 0.0), size=1.0, blink=None, frac=(0.0, 0.0), fine=False):       # a raven of our own, drawn feather by feather, side on and facing along the word. th turns the body; wings are two poses (far, near), each the elbow, wrist and tip in depth, how open the fan is and how fast the tip is rising, or None for folded; leg moves the feet forward and down from the body; size draws it nearer or farther; blink shuts the eye; lf lets the legs down; caw opens the beak; puff lifts the feathers; ht tips the head; sy squashes or stretches it. Returns the picture, where the middle of its body is in it, and where its feet are
        z = 3.3; W_, H_, ax, ay, C = 300, 330, 150, 235, (-8, -40); im = Image.new('RGBA', (int(W_ * z), int(H_ * z)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); P = lambda pts: [((ax + x) * z, (ay + y) * z) for x, y in pts]
        ct, st_ = math.cos(th), math.sin(th); U = lambda v: (v[0] * ct + v[1] * st_, -v[0] * st_ + v[1] * ct)                                  # a direction on screen, as it has to be drawn before the whole bird is turned
        hb = (math.radians(5 * math.sin(1.1 * u) + 4 * math.sin(0.43 * u + 1)) * (1.0 if wings[0] is None and wings[1] is None else 0.25) - 0.75 * th + ht) if hd is None else hd + ht; ch, sh = math.cos(hb), math.sin(hb)      # hd aims the head; without it the head keeps itself level
        AX, NX = (0.848, -0.530), (0.530, 0.848); Sx = lambda p: (C[0] + AX[0] * ((p[0] - C[0]) * AX[0] + (p[1] - C[1]) * AX[1]) * st + NX[0] * ((p[0] - C[0]) * NX[0] + (p[1] - C[1]) * NX[1]) / st ** 0.5, C[1] + AX[1] * ((p[0] - C[0]) * AX[0] + (p[1] - C[1]) * AX[1]) * st + NX[1] * ((p[0] - C[0]) * NX[0] + (p[1] - C[1]) * NX[1]) / st ** 0.5)      # st stretches the body along its own length and thins it, or the other way about
        hpx, hpy, htx, hty = 10 + 12 * hf, -58 - 14 * hf, 7 * hf + AX[0] * (neck + 42 * (st - 1)), 4 * hf + AX[1] * (neck + 42 * (st - 1))                                               # in the air the head turns about its own middle and is carried forward, in line with the body
        Hr = lambda pts: [(hpx + (x - hpx) * ch - (y - hpy) * sh + htx, hpy + (x - hpx) * sh + (y - hpy) * ch + hty) for x, y in pts]
        air_ = wings[0] is not None or wings[1] is not None
        K0, K1, K2, K3, KE, FAR = (15, 18, 30), (21, 25, 41), (28, 33, 54), (36, 43, 68), (62, 75, 112), (11, 13, 22); nrm = lambda v: (v[0] / (math.hypot(*v) + 1e-6), v[1] / (math.hypot(*v) + 1e-6)); pm = 1 + 0.6 * puff; SE = (38 + int(30 * puff), 46 + int(34 * puff), 72 + int(40 * puff))
        def spl(pts, m=7):                                            # a smooth closed outline through the points
            n_, out = len(pts), []
            for i_ in range(n_):
                p0, p1, p2, p3 = pts[i_ - 1], pts[i_], pts[(i_ + 1) % n_], pts[(i_ + 2) % n_]
                for t_ in np.linspace(0, 1, m, endpoint=False): out.append(tuple(0.5 * (2 * p1[c] + (p2[c] - p0[c]) * t_ + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t_ * t_ + (3 * p1[c] - p0[c] - 3 * p2[c] + p3[c]) * t_ ** 3) for c in (0, 1)))
            return out
        def feather(b, ang, L, wd, col, tf=None, edge=KE, bend=0.0):  # one feather: a blade from its base, pointing along ang (degrees on screen), round at the tip, with one edge catching the light; bend curves it, as air does to a moving wing
            ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang)); vs = np.linspace(0, 1, 10); hw = [wd * math.sin(math.pi * v ** 0.62) ** 0.7 for v in vs]; cl = [(b[0] + ca * L * v - sa * bend * L * v * v, b[1] + sa * L * v + ca * bend * L * v * v) for v in vs]
            lt = [(c_[0] - sa * h, c_[1] + ca * h) for c_, h in zip(cl, hw)]; rt = [(c_[0] + sa * h, c_[1] - ca * h) for c_, h in zip(cl, hw)]
            if tf: lt, rt = tf(lt), tf(rt)
            d.polygon(P(lt + rt[::-1]), fill=col + (255,))
            if fine:                                                  # close to, a feather has a pale leading vane, a dark trailing one, a shaft, and barbs that catch the light
                mid = tf(cl) if tf else cl; up_ = tuple(min(255, int(v_ * 1.28 + 5)) for v_ in col); d.polygon(P(rt + mid[::-1]), fill=up_ + (255,)); hi_ = tuple(min(255, int(v_ * 1.75 + 14)) for v_ in col)
                if L > 12:
                    for q_ in np.linspace(0.16, 0.90, int(L / 2.6)): k_ = min(8, int(q_ * 9)); f_ = q_ * 9 - k_; m_ = (mid[k_][0] + (mid[k_ + 1][0] - mid[k_][0]) * f_, mid[k_][1] + (mid[k_ + 1][1] - mid[k_][1]) * f_); k2 = min(9, k_ + 1); d.line(P([m_, rt[k2]]), fill=tuple(int(v_ * 1.5 + 8) for v_ in col) + (255,), width=1); d.line(P([m_, lt[k2]]), fill=tuple(int(v_ * 0.72) for v_ in col) + (255,), width=1)
                d.line(P(mid[:-1]), fill=hi_ + (255,), width=max(1, int(0.5 * z)))
            if edge and L * wd > 6: d.line(P(rt[2:]), fill=edge + (255,), width=max(1, int(0.45 * z)))
        def spread(pose, off, far):                                   # an open wing: upper arm, forearm and hand; long flight feathers fanned from the hand, shorter ones along the arm, two rows of small ones over their roots. It is worked out in depth and drawn as seen from the side: a feather pointing at us is short, a wing seen edge on is thin. Every feather leans away from the way the wing is moving, and curves
            J, sp, vel = pose; D = lambda v_: (v_[0] * 0.848 - v_[2] * 0.530, -v_[0] * 0.530 - v_[2] * 0.848); S = (2 + off[0], -50 + off[1]); tf = lambda pts: [(S[0] + p[0], S[1] + p[1]) for p in pts]; E, W, T = (D(p) for p in J)
            h3 = np.array(J[2]) - np.array(J[1]); h3 = h3 / (np.linalg.norm(h3) + 1e-6); a3 = np.array(J[1]); a3 = a3 / (np.linalg.norm(a3) + 1e-6); b3 = np.array((-1.0, 0.0, 0.0)) + np.array((0.0, 0.0, -0.62 * vel)); face = 0.42 + 0.58 * min(1.0, abs(h3[2]) + 0.35 * abs(h3[0])); facea = 0.55 + 0.45 * min(1.0, abs(a3[2]) + 0.5 * abs(a3[0]))
            c0, c1, c2, c3 = (FAR, (14, 17, 28), (18, 21, 34), (22, 26, 42)) if far else (K1, K2, K3, (44, 52, 82)); eg = (34, 41, 64) if far else KE; deg = lambda v_: math.degrees(math.atan2(v_[1], v_[0]))
            def blade(b, d3, L, wd, col, cv=1.0):                      # one feather of the wing, from its direction in depth
                d3 = d3 / (np.linalg.norm(d3) + 1e-6); v_ = D(d3); ln = math.hypot(*v_); a_ = deg(v_); up = (-0.530, -0.848); cr = -v_[1] * up[0] + v_[0] * up[1]; feather(b, a_, L * max(0.30, ln), wd, col, tf, eg, -0.34 * cv * vel * cr / max(0.3, ln))
            along = lambda pts, k_: (lambda n_, f_: (pts[n_][0] + (pts[n_ + 1][0] - pts[n_][0]) * f_, pts[n_][1] + (pts[n_ + 1][1] - pts[n_][1]) * f_))(min(len(pts) - 2, int(k_ * (len(pts) - 1))), k_ * (len(pts) - 1) - min(len(pts) - 2, int(k_ * (len(pts) - 1))))
            curve = lambda pts, m=5: [tuple(0.5 * (2 * b_[c] + (c_[c] - a_[c]) * t_ + (2 * a_[c] - 5 * b_[c] + 4 * c_[c] - d_[c]) * t_ * t_ + (3 * b_[c] - a_[c] - 3 * c_[c] + d_[c]) * t_ ** 3) for c in (0, 1)) for a_, b_, c_, d_ in zip([pts[0]] + list(pts[:-2]), pts[:-1], pts[1:], list(pts[2:]) + [pts[-1]]) for t_ in np.linspace(0, 1, m, endpoint=False)] + [pts[-1]]      # an arm of flesh and feather has no corners
            if fine: along0 = along; along = lambda pts, k_: along0(curve(pts), k_)
            for i_ in range(9): w_ = (i_ / 8) * (0.3 + 0.7 * sp); k_ = 0.92 * (1 - i_ / 9); blade((W[0] + (T[0] - W[0]) * k_, W[1] + (T[1] - W[1]) * k_), h3 * (1 - w_) + b3 * w_, (52 - 2.2 * i_ if fine else 42 - 1.3 * i_), ((5.2 + 0.2 * i_) if fine else 6.4) * face, c0 if i_ % 2 else c1, 1.3 - 0.05 * i_)
            for j_ in range(8): blade(along((W, E, (0, 0)), j_ / 8), b3 + h3 * 0.22 * (1 - j_ / 8) * sp, (43 if fine else 38) - 1.5 * j_, 7.2 * facea, c1 if j_ % 2 else c0)
            for j_ in range(11): blade(along(((0, 0), E, W, (W[0] + (T[0] - W[0]) * 0.5, W[1] + (T[1] - W[1]) * 0.5)), j_ / 10), b3 + h3 * 0.3 * j_ / 10 * sp, 16, 5.6 * facea, c2, 0.5)
            for j_ in range(8): blade(along(((2, 0), E, W), j_ / 7), b3, 9.5, 4.4 * facea, c3, 0.0)
            if fine:
                arm = curve([(5, 2), E, W, (W[0] + (T[0] - W[0]) * 0.5, W[1] + (T[1] - W[1]) * 0.5), (W[0] + (T[0] - W[0]) * 0.92, W[1] + (T[1] - W[1]) * 0.92)], 8); n_a = len(arm) - 1; lt_, rt_ = [], []
                for i_, p_ in enumerate(arm): q_ = arm[min(n_a, i_ + 1)]; o_ = arm[max(0, i_ - 1)]; dx_, dy_ = q_[0] - o_[0], q_[1] - o_[1]; l_ = math.hypot(dx_, dy_) + 1e-6; w_ = 4.6 * (1 - i_ / n_a) ** 0.7 + 0.5; lt_.append((p_[0] - dy_ / l_ * w_, p_[1] + dx_ / l_ * w_)); rt_.append((p_[0] + dy_ / l_ * w_, p_[1] - dx_ / l_ * w_))
                d.polygon(P(tf(lt_ + rt_[::-1])), fill=c2 + (255,))
                for i_ in range(2, n_a, 2): blade(arm[i_], b3 + h3 * 0.5 * i_ / n_a, 8.5, 3.4, c3 if i_ % 4 else c2, 0.0)
            else: d.line(P(tf([(5, 1), E, W, (W[0] + (T[0] - W[0]) * 0.8, W[1] + (T[1] - W[1]) * 0.8)])), fill=c3 + (255,), width=max(2, int(5.5 * z)), joint='curve')
        if wings[0] is not None: spread(wings[0], (9, 2), True)
        for i_, a_ in enumerate((146, 151, 156, 161, 166)): feather(Sx((-40, -23 + 0.6 * i_)), a_ - tail[1] + (i_ - 2) * 9 * tail[0] + (2.6 * math.sin(7 * u - 0.8 * i_) if air_ else 0.0), 50 - abs(i_ - 2) * 2.5, 6.6 + 1.4 * tail[0], K0 if i_ % 2 else K1, None, KE, 0.05 * math.sin(7 * u - 0.8 * i_ - 1) if air_ else 0.0)                 # the tail: it fans to brake and to show off
        for n_, lx in enumerate((7, -3)):                             # legs: tucked back under the belly in flight, let down to land; the far one first
            fx_, fy_ = lx + 3.5 * lf - 8 * (1 - lf) + leg[0] * lf, -1.5 * lf - 13 * (1 - lf) + leg[1] * lf; lc = (26, 24, 30) if n_ else (20, 19, 24); d.line(P([(lx + 2.5, -13), (fx_, fy_)]), fill=lc + (255,), width=int((2.3 + 0.07 * max(0.0, leg[1])) * z))
            if lf > 0.5:
                for tx, ty in ((9.5, 1.6), (7, 3.0), (-6.5, 2.4)): d.line(P([(fx_, fy_ - 0.6), (fx_ + tx * 0.6, fy_ + ty * 0.2), (fx_ + tx, fy_ + ty)]), fill=lc + (255,), width=int(1.7 * z), joint='curve')
        bs = 1 + 0.07 * puff; d.polygon(P(spl([Sx((C[0] + (x - C[0]) * bs, C[1] + (y - C[1]) * bs)) for x, y in ((8, -72), (-4, -66), (-18, -55), (-32, -41), (-44, -28), (-49, -19), (-38, -14), (-20, -12), (-4, -14), (10, -20), (22, -32), (29, -46), (31, -60), (24, -70))])), fill=K0 + (255,))     # the body: plump, leaning forward
        for bx_, by_, ba in ((20, -40, 118), (13, -31, 124), (22, -50, 110), (5, -24, 132), (-6, -20, 140), (14, -42, 120)): feather(Sx((bx_, by_)), ba - 14 * puff, 10 * pm, 4.6, K0, None, SE)                               # soft breast feathers
        if fine:                                                      # the body is feathers too: small ones, in rows like tiles, from the rump up to the neck
            inside = lambda x, y: ((x + 6) * 0.848 - (y + 42) * 0.530) ** 2 / 45 ** 2 + ((x + 6) * 0.530 + (y + 42) * 0.848) ** 2 / 19 ** 2 < 0.94
            for r_ in range(15):
                for c_ in range(9):
                    u_, v_ = -42 + r_ * 6.0, -17 + (c_ + 0.5 * (r_ % 2)) * 4.3; x_, y_ = -6 + u_ * 0.848 + v_ * 0.530, -42 - u_ * 0.530 + v_ * 0.848
                    if inside(x_, y_): k_ = 0.82 + 0.36 * ((r_ * 7 + c_ * 13) % 10) / 10; feather(Sx((x_, y_)), 148 + 1.3 * v_, 10.5, 3.6, tuple(int(q_ * k_) for q_ in K0), None, None)
        if puff > 0.05:
            for bx_, by_, ba in ((0, -66, 222), (-11, -58, 218), (-22, -48, 214), (-33, -37, 210), (-42, -27, 204)): feather((bx_, by_), ba, 11 * puff, 4.4, K0, None, SE)                                             # shaken out, the feathers of the back stand up
        for lx in (7, -3): feather(Sx((lx + 1.5, -21)), 84 + 62 * (1 - lf), 13.5 * (1 + 0.25 * puff), 5.6, K0, None, SE)                                                   # feathered thighs
        if wings[1] is None:                                          # the folded wing: long feathers lying over the tail, shorter ones in rows towards the shoulder
            for i_ in range(5): feather((-20 - 3 * i_, -31 + 2.6 * i_), 150 + 2.5 * i_, 45 - 4 * i_, 5.2, K1 if i_ % 2 else K2)
            for j_ in range(6): feather((7 - 6 * j_, -47 + 3.2 * j_), 141 + 3 * j_ - 6 * puff, 30, 6.2, K2 if j_ % 2 else K1)
            for j_ in range(6): feather((13 - 5 * j_, -55 + 2.4 * j_), 128 + 4 * j_ - 10 * puff, 15.5, 5.6, K2 if j_ % 2 else K3)
            for j_ in range(4): feather((14 - 5 * j_, -58 + 1.6 * j_), 118 + 6 * j_ - 12 * puff, 9.5, 4.6, K3)
        else: spread(wings[1], (0, 0), False)
        for hx, hy, ha in ((29, -64, 66), (25, -59, 80), (19, -57, 98)): feather((hx, hy), ha + (158 - ha) * hf - 10 * puff - 14 * caw, 13.5 * pm * (1 - 0.5 * hf), 4.6 * (1 - 0.3 * hf), K1, Hr)                 # the shaggy throat, which stands out when it calls
        d.polygon(P(Hr(spl([(6, -66), (5, -77), (12, -86), (23, -89.5), (33, -85), (36, -76), (34, -67), (28, -58), (16, -56)]))), fill=K0 + (255,))
        cj, sj = math.cos(math.radians(24 * caw)), math.sin(math.radians(24 * caw)); Jw = lambda pts: [(35 + (x - 35) * cj - (y + 69) * sj, -69 + (x - 35) * sj + (y + 69) * cj) for x, y in pts]              # the lower beak drops open
        if caw > 0.05: d.polygon(P(Hr([(35, -70)] + Jw([(54, -69.6)]) + [(55, -70.6)])), fill=(92, 34, 44, 255))
        d.polygon(P(Hr(Jw([(34, -71.5), (47, -71), (55, -70), (46, -66.6), (35, -66)]))), fill=(20, 21, 30, 255)); d.polygon(P(Hr(spl([(32, -84), (43, -84), (52, -80), (58, -73.6), (57.4, -70.2), (48, -71), (33, -70.5)], 6))), fill=(27, 29, 40, 255))        # the heavy beak
        d.line(P(Hr([(39, -83.3), (47, -82.2), (53, -78.6), (56.8, -74.2)])), fill=(98, 106, 134, 255), width=max(1, int(0.6 * z)), joint='curve')
        if caw <= 0.05: d.line(P(Hr([(37, -70.9), (55.5, -70.3)])), fill=(8, 8, 12, 255), width=max(1, int(0.5 * z)))
        feather((29, -80.5), 6, 16, 4.4, K1, Hr); feather((27, -84), 2, 12, 3.6, K2, Hr)                                                         # bristles over the base of the beak
        for cx_, cy_, ca_ in ((16, -84, 200), (10, -78, 215), (9, -70, 230)): feather((cx_, cy_), ca_ + 12 * puff, 9 * pm, 4.0, K0, Hr, SE)              # the nape
        if fine:
            for r_ in range(6):                                       # and the head: finer still
                for c_ in range(6):
                    x_, y_ = 31 - r_ * 4.6, -84 + c_ * 4.6 + (r_ % 2) * 2.2
                    if ((x_ - 20) / 15.0) ** 2 + ((y_ + 73) / 13.5) ** 2 < 0.9 and math.hypot(x_ - 28.5, y_ + 77.5) > 5.5: k_ = 0.85 + 0.35 * ((r_ * 3 + c_ * 7) % 5) / 5; feather((x_, y_), 172 + 5 * (c_ - 2.5) * -1, 7.0, 2.4, tuple(int(q_ * k_) for q_ in K0), Hr, None)
            return np.array(im, 'float32'), P(Hr([(28.5, -77.5)]))[0]
        a = np.array(im, 'float32'); m = a[..., 3] / 255; inn = np.array(Image.fromarray((m * 255).astype('uint8')).filter(ImageFilter.MinFilter(5)), 'float32') / 255
        line = np.clip(m - inn, 0, 1)[..., None]; rim = np.clip(m - np.roll(np.roll(m, 5, axis=0), -2, axis=1), 0, 1)[..., None]                    # a drawn outline, and moonlight along the top of the head, the back and the wings
        yy = np.linspace(0, 1, a.shape[0], dtype='float32')[:, None, None]; rgb = a[..., :3] * (1.12 - 0.22 * yy); rgb = rgb * (1 - 0.8 * line) + np.array([58, 70, 108], 'float32') * 0.8 * line; rgb = rgb * (1 - 0.85 * rim) + np.array([132, 156, 212], 'float32') * 0.85 * rim
        out = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), m * 255]).astype('uint8'), 'RGBA'); de = ImageDraw.Draw(out); e_ = P(Hr([(28.5, -77.5)]))[0]
        if (not blink) if blink is not None else (u % 3.4) > 0.14: de.ellipse([e_[0] - 3.9 * z, e_[1] - 3.9 * z, e_[0] + 3.9 * z, e_[1] + 3.9 * z], fill=(84, 96, 134, 255)); de.ellipse([e_[0] - 3.1 * z, e_[1] - 3.1 * z, e_[0] + 3.1 * z, e_[1] + 3.1 * z], fill=(9, 9, 13, 255)); de.ellipse([e_[0] - 0.1 * z, e_[1] - 2.2 * z, e_[0] + 1.8 * z, e_[1] - 0.3 * z], fill=(236, 242, 255, 255)); de.ellipse([e_[0] - 1.9 * z, e_[1] + 0.7 * z, e_[0] - 1.0 * z, e_[1] + 1.6 * z], fill=(120, 134, 176, 255))
        else: de.arc([e_[0] - 3.6 * z, e_[1] - 3.2 * z, e_[0] + 3.6 * z, e_[1] + 3.2 * z], 20, 160, fill=(84, 96, 134, 255), width=int(0.9 * z))
        if abs(bend[0]) > 0.03 or abs(bend[1]) > 0.03:                # the whole bird bends along its length like something alive: a bow (head and tail both one way) and an S (head one way, tail the other)
            from scipy import ndimage as ndi
            arr = np.array(out, 'float32'); YY, XX = np.mgrid[0:arr.shape[0], 0:arr.shape[1]].astype('float32'); sl = ((XX - (ax + C[0]) * z) * 0.848 - (YY - (ay + C[1]) * z) * 0.530) / z / 50.0; dsp = (bend[0] * sl ** 2 + bend[1] * sl ** 3) * z
            co = [YY - dsp * 0.848, XX - dsp * 0.530]; out = Image.fromarray(np.clip(np.dstack([ndi.map_coordinates(arr[..., c_], co, order=1, mode='constant') for c_ in range(4)]), 0, 255).astype('uint8'), 'RGBA')
        if abs(th) > 0.003: out = out.rotate(-math.degrees(th), resample=Image.BICUBIC, center=((ax + C[0]) * z, (ay + C[1]) * z))
        g = 1.3 * size; sx = sy ** -0.6; gx, gy = g * sx, g * sy; nw, nh = int(W_ * gx), int(H_ * gy); out = out.resize((nw, nh), Image.LANCZOS, box=None if not (frac[0] or frac[1]) else (max(0.0, (1 - frac[0]) * z / gx), max(0.0, (1 - frac[1]) * z / gy), min(out.width, (1 - frac[0] + nw - 1) * z / gx), min(out.height, (1 - frac[1] + nh - 1) * z / gy)))      # frac slides the picture by part of a pixel
        px_, py_ = leg[0] * lf - C[0], leg[1] * lf - C[1]; fx_, fy_ = px_ * ct - py_ * st_, px_ * st_ + py_ * ct                                        # where the feet are once the body is turned
        return out, ((ax + C[0]) * gx, (ay + C[1]) * gy), ((ax + C[0] + fx_) * gx, (ay + C[1] + fy_) * gy)
    def mark(s, size=84, tone=(230, 236, 242)):                      # the corner mark, made the way a broadcaster makes one: one flat pale tone, no detail that a phone cannot show, everything inside one circle. The moon is the shape; the raven and its branch are cut out of it, so the picture shows through them. The raven is drawn here as an outline of its own (a heavy beak, a flat crown, a long wedge of tail) and looks into the frame
        z = 6; S = size * z; yy_, xx_ = np.mgrid[0:S, 0:S]; disc = np.hypot(xx_ - S / 2 + 0.5, yy_ - S / 2 + 0.5) <= 0.488 * S; cut = Image.new('L', (S, S), 0); d = ImageDraw.Draw(cut)
        by = lambda v: 0.712 - 0.050 * math.sin(math.pi * (0.08 + 0.80 * v)) + 0.035 * (v - 0.5)
        for v in np.linspace(0, 1, 160):                                # the branch comes in from the frame's edge, thick there and fine at its tip, with a slow bend
            x_, y_ = v * S, by(v) * S; w_ = S * (0.034 + 0.046 * v); d.ellipse([x_ - w_ / 2, y_ - w_ / 2, x_ + w_ / 2, y_ + w_ / 2], fill=255)
        for v in np.linspace(0, 1, 40):                                 # one small twig, so it reads as a branch and not as a line
            x_, y_ = (0.36 - 0.135 * v) * S, (by(0.36) + 0.004 + 0.100 * v ** 1.25) * S; w_ = S * (0.030 - 0.016 * v); d.ellipse([x_ - w_ / 2, y_ - w_ / 2, x_ + w_ / 2, y_ + w_ / 2], fill=255)
        P = [(0.180, 0.398, 1), (0.235, 0.348, 0), (0.292, 0.318, 0), (0.325, 0.282, 0), (0.380, 0.258, 0), (0.440, 0.272, 0), (0.492, 0.322, 0), (0.555, 0.400, 0), (0.632, 0.490, 0), (0.708, 0.574, 0), (0.785, 0.655, 0), (0.872, 0.748, 1), (0.842, 0.776, 1),
             (0.758, 0.720, 0), (0.690, 0.676, 0), (0.610, 0.672, 0), (0.525, 0.668, 0), (0.442, 0.634, 0), (0.382, 0.572, 0), (0.350, 0.500, 0), (0.336, 0.456, 1), (0.312, 0.436, 0), (0.262, 0.420, 0)]
        for _ in range(4):                                              # round the outline, keeping the beak tip, the throat and the tail corners sharp
            Q = []
            for i_ in range(len(P)):
                a_, b_ = P[i_], P[(i_ + 1) % len(P)]; Q.append(a_ if a_[2] else (0.75 * a_[0] + 0.25 * b_[0], 0.75 * a_[1] + 0.25 * b_[1], 0)); Q.append(b_ if b_[2] else (0.25 * a_[0] + 0.75 * b_[0], 0.25 * a_[1] + 0.75 * b_[1], 0))
            P = Q
        d.polygon([(x_ * S, y_ * S) for x_, y_, _ in P], fill=255)
        for x_ in (0.535, 0.595): d.line([(x_ * S, 0.655 * S), ((x_ + 0.004) * S, (by(x_) + 0.004) * S)], fill=255, width=int(0.017 * S))      # two legs
        d.ellipse([(0.350 - 0.0135) * S, (0.318 - 0.0135) * S, (0.350 + 0.0135) * S, (0.318 + 0.0135) * S], fill=0)                             # a glint for an eye, seen only when the mark is large
        gr = np.clip(1.0 - 0.34 * np.hypot(xx_ - 0.30 * S, yy_ - 0.26 * S) / S, 0.6, 1.0)                # a little brighter towards the upper left, so the moon is a lit ball and not a flat sticker
        al = Image.fromarray((disc * gr * (255 - np.array(cut, 'float32'))).clip(0, 255).astype('uint8')).resize((size, size), Image.LANCZOS); im = Image.new('RGBA', (size, size), tone + (0,)); im.putalpha(al); return im
    def emblem(s, size=512):                                         # the mark without the word: the raven on a branch against the moon. It stands in the corner of every frame, and the whole name is kept for the ending
        z = 4; S = size * z; im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); mr = 0.37 * S; mo = s.moon.resize((int(s.moon.width * mr / 128), int(s.moon.height * mr / 128)), Image.LANCZOS); yy_, xx_ = np.mgrid[0:mo.height, 0:mo.width]; ma_ = np.array(mo.getchannel('A'), 'float32') * np.clip((1.13 - np.hypot(xx_ - mo.width / 2, yy_ - mo.height / 2) / mr) / 0.11, 0, 1); mo.putalpha(Image.fromarray(ma_.astype('uint8'))); lay = Image.new('RGBA', (S, S), (0, 0, 0, 0)); lay.paste(mo, (int(0.56 * S - mo.width / 2), int(0.42 * S - mo.height / 2))); im = Image.alpha_composite(im, lay)      # the halo is trimmed so the mark has no square edge
        d = ImageDraw.Draw(im); ink = (244, 226, 184, 255); pts = [((0.05 + 0.90 * v) * S, (0.75 - 0.14 * math.sin(math.pi * (0.12 + 0.82 * v)) + 0.012 * math.sin(9 * v)) * S) for v in np.linspace(0, 1, 70)]
        for i_ in range(len(pts)): w_ = S * (0.056 - 0.032 * i_ / len(pts)) * (1 + 0.12 * math.sin(1.7 * i_)); d.ellipse([pts[i_][0] - w_ / 2, pts[i_][1] - w_ / 2, pts[i_][0] + w_ / 2, pts[i_][1] + w_ / 2], fill=ink)      # the branch: thick where it starts, fine at its tip, a little uneven
        for (bx, by), ang, L_, col in ((pts[-1], -38, 0.11, (120, 186, 108, 255)), (pts[50], 62, 0.085, (232, 168, 84, 255))):                                                                            # two leaves
            ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang)); pf = [(v, 0.3 * math.sin(math.pi * v) ** 0.9 * (1 - 0.35 * v)) for v in np.linspace(0, 1, 14)]
            d.polygon([(bx + (ca * v - sa * w) * L_ * S, by + (sa * v + ca * w) * L_ * S) for v, w in pf] + [(bx + (ca * v + sa * w) * L_ * S, by + (sa * v - ca * w) * L_ * S) for v, w in reversed(pf)], fill=col)
        rv, ctr, ft = s.raven(1.0); k_ = 0.42 * S / 123.0; rv = rv.resize((int(rv.width * k_), int(rv.height * k_)), Image.LANCZOS); px_, py_ = pts[30]; lay = Image.new('RGBA', (S, S), (0, 0, 0, 0)); lay.paste(rv, (int(px_ - ft[0] * k_), int(py_ - S * 0.02 - ft[1] * k_))); im = Image.alpha_composite(im, lay)
        return im.resize((size, size), Image.LANCZOS)
    def small(s, h):
        b = s.final.crop(s.bbox); return b.resize((int(b.width * h / b.height), h), Image.LANCZOS)
    def put(s, fr, u, cx, cy):
        k = s.k; x0 = int(cx - s.w1 / 2); y0 = int(cy - s.h1 / 2); front = (u - s.T0) / s.TW
        if s.moon is not None:                                        # the moon comes up behind the top of the S, before the pen starts
            ma = ease((u - 0.1) / 1.7); mo = s.moon; mp_ = getattr(s, 'moonat', None) or s.perch; fr.paste(mo, (int(x0 + mp_[0] + 36 - mo.width / 2), int(y0 + mp_[1] - 60 + 16 * (1 - ma) - mo.height / 2)), mo.getchannel('A').point(lambda v_: int(v_ * ma)))
        dp = s.dip(u) if s.perch is not None else 0.0
        if front > 0:
            ar_ = s.art(front, u); mx_ = getattr(s, 'mix', None); ar_ = Image.blend(ar_, mx_[0].art(front, u), mx_[1]) if mx_ and mx_[1] > 0.004 else ar_; im = ar_.resize((s.w1, s.h1), Image.LANCZOS)
            if abs(dp) >= 0.5:                                        # the letter gives where the bird came down, most at the perch and less to either side
                a_ = np.array(im).astype('float32'); shv = dp * np.exp(-((np.arange(s.w1) - s.perch[0]) / 170.0) ** 2); shi = np.floor(shv).astype(int); yy_ = np.arange(s.h1)[:, None]; a_[..., :3] *= a_[..., 3:]; cc_ = np.arange(s.w1)[None, :]; f_ = (shv - shi)[None, :, None]
                a_ = a_[np.clip(yy_ - shi[None, :], 0, s.h1 - 1), cc_] * (1 - f_) + a_[np.clip(yy_ - shi[None, :] - 1, 0, s.h1 - 1), cc_] * f_; a_[..., :3] /= np.maximum(a_[..., 3:], 1e-3); a_ = np.clip(a_, 0, 255).astype('uint8')
                im = Image.fromarray(a_, 'RGBA')
            fr.paste(im, (x0, y0), im)
        if s.perch is not None and s.act(u):
            rv, ix, iy, aura = s.shot(u, x0 + s.perch[0], y0 + s.perch[1])
            if aura > 0.02: gl_ = Image.new('RGBA', rv.size, (118, 148, 214, 0)); gl_.putalpha(rv.getchannel('A').filter(s.F.GaussianBlur(11)).point(lambda v_: int(v_ * 0.34 * aura))); fr.paste(gl_, (ix, iy), gl_)     # out in the dark, a little moonlight round it so its shape reads
            fr.paste(rv, (ix, iy), rv)
        ox, oy = 360, 220; buf = np.zeros((s.h1 + 2 * oy, s.w1 + 2 * ox, 3), 'float32')
        th = s.th + s.om * u; sx = s.cx + s.r0 * np.cos(th); sy = s.cy + s.r0 * 0.5 * np.sin(th); e = np.clip((u - (s.ta - 0.7)) / 0.7, 0, 1); e = e * e * (3 - 2 * e)
        px = sx + (s.tx - sx) * e; py = sy + (s.ty - sy) * e; al = np.clip((u - s.d0) / 0.7, 0, 1) * (1 - np.clip((u - s.ta - 0.05) / 0.25, 0, 1)) * (0.5 + 0.5 * np.sin(4 * u + s.ph) ** 2)
        warm = np.array([1.0, 0.80, 0.48], 'float32'); cream = np.array(s.ink, 'float32') / 255; col = warm[None, :] * (1 - e[:, None]) + cream[None, :] * e[:, None]
        xi = np.clip((px + ox).astype(int), 0, buf.shape[1] - 1); yi = np.clip((py + oy).astype(int), 0, buf.shape[0] - 1); np.add.at(buf, (yi, xi), col * (al * 0.75)[:, None])
        if 0 < front < 1:                                            # the nib: a small bright light at the point of writing
            m = int(np.searchsorted(s.nt, front)); m = min(m, len(s.nt) - 1); nx, ny = int(s.nx[m] / k + ox), int(s.ny[m] / k + oy); buf[max(0, ny - 2):ny + 3, max(0, nx - 2):nx + 3] += np.array([3.0, 2.6, 1.8], 'float32')
        img = Image.fromarray((np.clip(buf, 0, 1) * 255).astype('uint8')); glow = np.array(img.filter(s.F.GaussianBlur(3.4)), 'float32') * 2.4 + np.array(img.filter(s.F.GaussianBlur(1.0)), 'float32') * 1.6
        reg = (x0 - ox, y0 - oy); base_ = np.array(fr.crop((reg[0], reg[1], reg[0] + buf.shape[1], reg[1] + buf.shape[0])), 'float32'); fr.paste(Image.fromarray(np.clip(base_ + glow, 0, 255).astype('uint8')), reg)
        d = ImageDraw.Draw(fr, 'RGBA')
        for n_ in range(len(s.fx)):
            q = (u - 1.7 - 0.08 * n_) / 0.4
            if q <= 0: continue
            fx = x0 + s.fx[n_] + 16 * math.sin(0.8 * u + s.fp[n_]); fy = y0 + s.fy[n_] + 10 * math.cos(1.1 * u + 2 * s.fp[n_]); br = min(1.0, q) * (0.6 + 0.4 * math.sin(2.2 * u + s.fp[n_]) ** 2); r2 = s.fr[n_]
            for m_, al_ in ((3.4, 20), (2.2, 44), (1.3, 110), (0.7, 255)): d.ellipse([fx - r2 * m_, fy - r2 * m_, fx + r2 * m_, fy + r2 * m_], fill=(255, 216, 132, int(al_ * br)))
        tk = u - s.flight()[6] if s.perch is not None else -1.0
        if 0 < tk < 1.1:                                              # a few petals shaken loose where it landed
            for i_, (px_, vx_) in enumerate(((-34, -46), (-8, -14), (22, 30), (46, 58))):
                xx = x0 + s.perch[0] + px_ + vx_ * tk + 6 * math.sin(7 * tk + i_); yy = y0 + s.perch[1] + 8 - 50 * tk + 190 * tk * tk; fa = int(215 * clamp(tk / 0.06) * clamp((1.1 - tk) / 0.35)); d.ellipse([xx - 4.2, yy - 2.6, xx + 4.2, yy + 2.6], fill=(255, 208, 224, fa))
        for (ax, ay, av, ap, ar), ac, t0_, kn in (s.air or []):
            a_ = clamp((u - t0_) / 1.0); span = s.h1 * 0.86
            if a_ <= 0: continue
            for i_ in range(len(ax)):
                yy = (ay[i_] + av[i_] * u) % span; xx = ax[i_] + (7 if kn == 2 else 15) * math.sin(0.9 * u + ap[i_]) + (5 * u if kn == 0 else 0)
                if kn == 0 and s.perch is not None:                    # the petals are swept along behind the bird as it goes by
                    tp_, k_ = s.wake(ax[i_] + 15 * math.sin(1.8 + ap[i_]) + 10, (ay[i_] + av[i_] * 2.0) % span); w_ = max(0.0, u - tp_); k_ *= (1 - math.exp(-3.5 * w_)) * math.exp(-0.35 * w_); xx += 85 * k_; yy -= 46 * k_
                fd = a_ * min(1.0, yy / 40) * min(1.0, (span - yy) / 60); rx = ar[i_] * (1 if kn == 2 else 1.5)
                d.ellipse([x0 + xx - rx, y0 + yy - ar[i_], x0 + xx + rx, y0 + yy + ar[i_]], fill=ac + (int((215 if kn == 2 else 190) * fd),))
        return fr
class LogoAged:
    """The name written in the smooth hand, which then grows old: the same wordmark built at several ages, shown one after another with each melting into the next."""
    def __init__(s, ages=(0.0, 0.17, 0.33, 0.5, 0.67, 0.83, 1.0), t0=4.9, dur=2.3, **kw): s.L = [Logo5(age=a_, **kw) for a_ in ages]; s.t0, s.dur = t0, dur
    def __getattr__(s, k): return getattr(s.L[-1], k)
    def put(s, fr, u, cx, cy):
        a_ = clamp((u - s.t0) / s.dur); a_ = a_ * a_ * (3 - 2 * a_) * (len(s.L) - 1); i_ = min(len(s.L) - 2, int(a_)); f_ = a_ - i_; A, B = s.L[i_], s.L[i_ + 1]; p0 = A.perch
        A.mix = (B, f_); A.perch = (p0[0] + (B.perch[0] - p0[0]) * f_, p0[1] + (B.perch[1] - p0[1]) * f_); A.moonat = s.L[-1].perch      # the perch moves a little as the S grows old, and the raven rides it; the moon does not: it hangs where it will be at the end
        try: return A.put(fr, u, cx, cy)
        finally: A.perch = p0; A.mix = None; A.moonat = None
LOGO_STYLE = _LS                                                 # 'v8', called "Four Seasons", is the one in use (the author's choice, 28 Dec 2026); the earlier ones are kept and can be asked for by LOGO_STYLE
if LOGO_STYLE == 'v2' and not os.path.exists('/tmp/fonts/Fraunces.ttf'): LOGO_STYLE = 'v1'; END = 4.8          # without its typeface, fall back to version 1
if LOGO_STYLE == 'v3': LOGO = Logo3(); SIG = LOGO.small(54)
elif LOGO_STYLE == 'v4': LOGO = Logo4(); SIG = LOGO.small(60)
elif LOGO_STYLE == 'v5': LOGO = Logo5(); SIG = LOGO.small(70)
elif LOGO_STYLE in ('v6', 'v7', 'v8'): LOGO = LogoAged(px=384, font='AlexBrush', gnarl=True, baroque=True, seasons=True, spell=True) if _AGE == 'time' else Logo5(px=384, font=os.environ.get('LOGO_FONT', 'AlexBrush'), gnarl=True, baroque=LOGO_STYLE != 'v6', seasons=LOGO_STYLE == 'v8', spell=_SPELL, age=(_AGE if _SPELL else 1.0)); _CN = os.environ.get('CORNER', 'mark') if LOGO.moon is not None else 'word'; SIG = LOGO.small(70) if _CN == 'word' else LOGO.emblem(104) if _CN == 'emblem' else LOGO.mark(84)      # in the corner: the raven on its branch in the moon; CORNER=word puts the written name there instead
else: LOGO = Logo(style=LOGO_STYLE); _lg = LOGO.draw(); _lg = _lg.crop(_lg.getbbox()); SIG = _lg.resize((int(_lg.width * 44 / _lg.height), 44), Image.LANCZOS)
if os.environ.get('EMBLEM_OUT') and hasattr(LOGO, 'emblem'): LOGO.emblem(1024).save(os.environ['EMBLEM_OUT'])
if os.environ.get('MARK_OUT') and hasattr(LOGO, 'mark'): LOGO.mark(1024).save(os.environ['MARK_OUT'])
SIG.putalpha(SIG.getchannel('A').point(lambda v_: int(v_ * (0.48 if globals().get('_CN', '') == 'mark' else 0.8)))); SIGXY = (W - 110 - SIG.width, 956 - SIG.height // 2) if globals().get('_CN', '') == 'mark' else (W - 110 - SIG.width, 1052 - SIG.height)      # the mark stands on the caption's own line, as far from the right edge as the caption is from the left; strong enough to read, weak enough not to pull the eye   # the only standing mark on a frame: the wordmark, small and quiet
DUR = {'big': 0.8, 'dots': 0.8, 'curve': 1.4, 'icon': 1.5}; ICS = {'i': -1, 'c': {}}; LOOP = 3.6; NST = 108
def put(fr, sp, x, y, a):
    if a <= 0.004: return
    if a >= 0.996: fr.paste(sp, (int(x), int(y)), sp)
    else: fr.paste(sp, (int(x), int(y)), sp.getchannel('A').point(lambda v: int(v * a)))
GLOW = blob(640, (224, 142, 56), 120 if LOGO_STYLE == 'v3' else 110) if LOGO_STYLE in ('v2', 'v3', 'v4', 'v5', 'v6', 'v7', 'v8') else None
if LOGO_STYLE == 'v3': GLOW = GLOW.resize((2300, 760), Image.BICUBIC)      # a low, wide light along the ground: a small sunrise behind the tree
FIN = [None]
def endcard(u, t):
    if not isinstance(LOGO, LogoAged) or os.environ.get('END_FLAT'): return endcard_flat(u, t)      # END_FLAT=1 gives the plain drawing without the lit scene
    try: import finale                                             # finale.py, beside this file: the lit shot
    except ImportError as e_: FIN[0] = FIN[0] or print('NOTE: the lit ending could not be loaded (%s), so the plain one is used' % e_) or 'none'; return endcard_flat(u, t)
    if FIN[0] == 'none': return endcard_flat(u, t)
    if FIN[0] is None: FIN[0] = finale.Finale(LOGO, (F('Spectral-Regular.ttf', 116), F('IBMPlexMono-Medium.ttf', 48)), 'Directed by ' + DIRECTOR, AI_NOTE)
    ground = lambda t_: (lambda g_: (g_.paste(B1, (int(1380 + 150 * math.sin(t_ * 0.21) - 560), int(300 + 90 * math.cos(t_ * 0.17) - 560)), B1), g_.paste(B2, (int(360 + 160 * math.sin(t_ * 0.13 + 2) - 460), int(840 + 70 * math.cos(t_ * 0.19) - 460)), B2), g_)[2])(BASE.copy())
    gr_ = np.asarray(ground(t), 'float32'); pic = None
    if u < 1.7 and not os.environ.get('END_ALONE'):               # the last picture, still moving, with its words: the ending takes it apart into its own points of light
        try:
            def pict(u_, t_): VIZ.acc, VIZ.mono = np.array(ACC, 'float32') / 255, mono; return np.asarray(VIZ.layer(ground(t_), len(plan) - 1, plan[-1]['D'] + u_, t_), 'float32') if VIZ else np.asarray(ground(t_), 'float32')
            if len(FIN) < 2: e_ = 1 / FPS; keep = globals()['SIG']; globals()['SIG'] = Image.new('RGBA', keep.size, (0, 0, 0, 0)); whole = np.asarray(frame(TOTAL - e_), 'float32'); globals()['SIG'] = keep; FIN.append(np.clip(whole - pict(-e_, TOTAL - e_), 0, 255))      # what stands on the last frame besides the picture: the words, the line along the top
            pic = np.clip(pict(u, t) + FIN[1], 0, 255)
        except Exception as e_: print('NOTE: the last picture could not be taken apart (%s)' % e_); pic = None
    return FIN[0].frame(u, gr_, pic)
def endcard_flat(u, t):                                               # the channel's ident, the same at the end of every video: the name grows out of the ground letter by letter, bounces, and puts out leaves
    fr = BASE.copy(); warm = LOGO_STYLE in ('v2', 'v3', 'v4', 'v5', 'v6', 'v7', 'v8'); v3 = LOGO_STYLE == 'v3'; v4 = LOGO_STYLE in ('v4', 'v5', 'v6', 'v7', 'v8'); v5 = LOGO_STYLE in ('v5', 'v6', 'v7', 'v8')
    fr.paste(B1, (int(1380 + 150 * math.sin(t * 0.21) - 560), int(300 + 90 * math.cos(t * 0.17) - 560)), B1)
    fr.paste(B2, (int(360 + 160 * math.sin(t * 0.13 + 2) - 460), int(840 + 70 * math.cos(t * 0.19) - 460)), B2)
    if VIZ and u < 0.7:
        try: VIZ.acc, VIZ.mono = np.array(ACC, 'float32') / 255, mono; fr = VIZ.layer(fr, len(plan) - 1, plan[-1]['D'] + u, t)
        except Exception: pass
    fr = Image.blend(fr, Image.new('RGB', (W, H), (22, 15, 12) if warm else INK2), 0.2 + 0.8 * ease(u / 0.6))             # the last picture clears away, so the ident plays on the same ground every time
    if warm: g_ = (ease((u - 0.9) / 2.2) if v3 else ease((u - (0.5 if v4 else 0.2)) / (2.0 if v4 else 1.6))) * (0.94 + 0.06 * math.sin(1.7 * u)); fr.paste(GLOW, (W // 2 - GLOW.width // 2, (470 if v3 else 430) - GLOW.height // 2), GLOW.getchannel('A').point(lambda v_: int(v_ * g_)))      # lamplight behind the name; in v3 it comes up like a dawn as the tree grows
    if v3: fr = LOGO.put(fr, u, W // 2, 330)
    elif v4: fr = LOGO.put(fr, u, W // 2, 380 if v5 else 400)
    else: lg = LOGO.draw(u); fr.paste(lg, ((W - lg.width) // 2, 400 - lg.height // 2), lg)
    d = ImageDraw.Draw(fr); ground = (64, 42, 24) if warm else INK2
    mixc = lambda c, k: tuple(int(b + (v - b) * k) for v, b in zip(c, ground)); tb = 3.0 if v3 else ((3.6 if v5 else 3.0) if v4 else (2.6 if warm else 2.2))
    b_ = ease((u - tb) / 0.5)
    if warm and not v3 and not v4 and b_ > 0: d.line([(W / 2 - 150 + 300 * b_ * q / 30, 560 + 16 * math.sin(math.pi * b_ * q / 30)) for q in range(31)], fill=mixc((244, 196, 96), min(1.0, b_ * 2)), width=4, joint='curve')      # a small smile of an underline
    elif not warm: d.rectangle([W / 2 - 80 * b_, 566, W / 2 + 80 * b_, 569], fill=mixc(LEAF, b_))
    if DIRECTOR and u > tb - 0.2 + 0.12:
        c_ = ease((u - tb - 0.2) / 0.6); f3 = body(50); l3 = 'Directed by ' + DIRECTOR; w3 = d.textlength(l3, font=f3); d.text(((W - w3) / 2, 604 + (1 - c_) * 10), l3, font=f3, fill=mixc((250, 236, 214) if warm else SOFT, c_))
    e_ = ease((u - tb - 0.5) / 0.6); f2 = mono(22); w2 = swidth(AI_NOTE, f2, 3)
    if e_ > 0.03: spaced(d, ((W - w2) / 2, 720), AI_NOTE, f2, mixc((170, 150, 128) if warm else AHEAD, e_), 3)
    return fr
def frame(t):
    if t >= TOTAL - 1e-6: return endcard(t - TOTAL, t)
    i = max(k for k, p in enumerate(plan) if p['t0'] <= t + 1e-6); P = plan[i]; tau = t - P['t0']
    fr = BASE.copy()
    fr.paste(B1, (int(1380 + 150 * math.sin(t * 0.21) - 560), int(300 + 90 * math.cos(t * 0.17) - 560)), B1)
    fr.paste(B2, (int(360 + 160 * math.sin(t * 0.13 + 2) - 460), int(840 + 70 * math.cos(t * 0.19) - 460)), B2)
    if VIZ: VIZ.acc, VIZ.mono = np.array(ACC, 'float32') / 255, mono; fr = VIZ.layer(fr, i, tau, t)
    d = ImageDraw.Draw(fr); q = clamp((tau - (P['D'] - 0.30)) / 0.26) if i < len(plan) - 1 else 0.0; out = 1 - ease(q)
    for it in P['items']:
        if it['r'] is None or tau < it['r2']: continue
        p = (tau - it['r2']) / 0.6; e = ease(p / 0.8); el = it['el']
        if el['t'] == 'bars':
            pr = [0.0 if r is None or tau < r else clamp((tau - r) / 0.7) for r in it['rows']]
            sp = it['final'] if all(v >= 1 for v in pr) else sprite(el, it['mw'], pr)
        elif el['t'] in DUR and (tau - it['r2']) < DUR[el['t']]: sp = sprite(el, it['mw'], clamp((tau - it['r2']) / DUR[el['t']]))
        elif el.get('reveal') == 'words' and (tau - it['r2']) < 0.26 * len(el['text'].split()): sp = sprite(el, it['mw'], clamp((tau - it['r2']) / (0.26 * len(el['text'].split()))), it['big'])
        elif el['t'] == 'icon':                                                   # after it has drawn itself, the drawing keeps moving in a loop
            if ICS['i'] != i: ICS['i'] = i; ICS['c'] = {}
            k_ = int((tau - it['r2'] - DUR['icon']) / LOOP * NST) % NST; key = (id(el), k_)
            if key not in ICS['c']: ICS['c'][key] = icon_sprite(el, 1.0, k_ / NST)
            sp = ICS['c'][key]
        else: sp = it['final']
        later = [o['r2'] for o in P['items'] if o['r'] is not None and o['r2'] > it['r2'] + 0.3 and o['r2'] <= tau and o['pane'] == 'left']
        dim = 1 - 0.5 * ease((tau - max(later)) / 0.4) if (later and it['pane'] == 'left' and el['t'] not in ('title', 'icon')) else 1.0
        dx = (1 - e) * 46 if it['r'] == 0 else 0; dy = 0 if it['r'] == 0 else (1 - e) * 24
        if el['t'] == 'icon': dy += (2 if el.get('small') else 6) * math.sin(t * 0.9 + it['x'] * 0.01); it_x = it['x'] + (0 if it['pane'] == 'left' else (it['mw'] - sp.width) // 2)
        else: it_x = it['x']
        put(fr, sp, it_x + dx - 40 * (1 - out), it['y'] + dy, e * dim * out)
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
    put(fr, SIG, SIGXY[0], SIGXY[1], clamp((t - 0.5) / 1.2) * clamp((TOTAL - t) / 0.7))      # it comes up quietly once the video has begun and is gone before the ending, where the whole name is written
    return fr

# ---- sound: the voice, plus soft cues made here (a tick when something appears, a breath of air between scenes) ----
track, sfx, srt, sr = [], [], [], None
for P in plan:
    x, sr = sf.read(O + P['sc']['id'] + ('.cut.wav' if P['sc'].get('skip') else '.wav'), dtype='float32'); n = int(round(P['D'] * sr)); a = np.zeros(n, 'float32'); i0 = int(LEAD * sr); a[i0:i0 + len(x)] = x[:n - i0]; track.append(a)
    for s0, s1, text in P['tm']['sentences']: srt.append((P['t0'] + LEAD + s0, P['t0'] + LEAD + s1 + 0.25, text))
voice = np.concatenate(track + [np.zeros(int(round(END * sr)), 'float32')]); cue = np.zeros(len(voice), 'float32'); rng = np.random.default_rng(7)
def add(t, y):
    i = int(t * sr); y = y[:max(0, len(cue) - i)]; cue[i:i + len(y)] += y
nn = int(0.60 * sr); AIR = np.convolve(rng.standard_normal(nn), np.ones(160) / 160, 'same') * np.hanning(nn) * 0.045      # a low, slow breath; no tick on each line
for k, P in enumerate(plan):
    if k: add(P['t0'] - 0.22, AIR.astype('float32'))
sf.write(O + 'narration.wav', voice, sr); sf.write(O + 'cues.wav', cue, sr)
stamp = lambda t: '%02d:%02d:%02d,%03d' % (t // 3600, t % 3600 // 60, t % 60, round(t % 1 * 1000) % 1000)
open(O + name + '.srt', 'w').write(''.join('%d\n%s --> %s\n%s\n\n' % (i + 1, stamp(a), stamp(b), txt) for i, (a, b, txt) in enumerate(srt)))

if os.environ.get('STILLS'): print('PLAN', [(p['sc']['id'], round(p['t0'], 2), round(p['D'], 2)) for p in plan], round(TOTAL, 2))
if os.environ.get('STILLS'):                                     # a few frames only, to look at before a full render
    for t in [float(v) for v in os.environ['STILLS'].split(',')]: frame(t).save(O + 'v2_%07.2f.jpg' % t, quality=88)
    sys.exit(0)
_NF = int(round((TOTAL + END) * FPS)); _Z0 = max(0, int(round(TOTAL * FPS)) - 6); _EC = os.environ.get('END_CRF', '14')      # the ending (dark sky, glow, fine points of light) is what a low data rate damages first: only its frames are written at a higher quality (END_CRF; 0 or 'off' leaves it like the rest). About 10 MB more per video.
_ENDZ = ['-x264-params', 'zones=%d,%d,crf=%s' % (_Z0, _NF - 1, _EC)] if _EC not in ('0', 'off', '') and _NF - 1 > _Z0 else []
enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-',
                        '-c:v', 'libx264', '-crf', os.environ.get('BODY_CRF', '23' if LOOK else '19'), '-preset', os.environ.get('BODY_PRESET', 'faster' if LOOK else 'veryfast'), '-pix_fmt', 'yuv420p'] + _ENDZ + [O + 'silent2.tmp.mp4'], stdin=subprocess.PIPE)
for k in range(int(round((TOTAL + END) * FPS))): enc.stdin.write(frame(k / FPS).tobytes())
enc.stdin.close(); assert enc.wait() == 0; os.replace(O + 'silent2.tmp.mp4', O + 'silent2.mp4')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', O + 'narration.wav', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', str(sr), O + 'voice_n.wav'], check=True)
vn, _ = sf.read(O + 'voice_n.wav', dtype='float32'); mix = np.zeros(len(voice), 'float32'); mix[:min(len(vn), len(mix))] = vn[:len(mix)]; mix += cue
sf.write(O + 'mix.wav', np.clip(mix, -0.98, 0.98), sr)             # the voice at broadcast loudness, with the cues added underneath
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', O + 'silent2.mp4', '-i', O + 'mix.wav', '-map', '0:v', '-map', '1:a',
                '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', O + name + '.tmp.mp4'], check=True)
os.replace(O + name + '.tmp.mp4', O + name + '.mp4')
th = BASE.copy(); th.paste(B1, (1380 - 560, 300 - 560), B1); th.paste(B2, (360 - 460, 840 - 460), B2); dth = ImageDraw.Draw(th)
q_ = next((e['text'] for e in scenes[0]['screen'] if e['t'] == 'title'), name); fz = 132
while len(wrap(q_, serif(fz), 1000 if LOOK else (1120 if (ICON_LIST or scenes[0].get('icon')) else 1640))) > 4 and fz > 70: fz -= 8
for k_, l_ in enumerate(wrap(q_, serif(fz), 1000 if LOOK else (1120 if (ICON_LIST or scenes[0].get('icon')) else 1640))): dth.text((110, 540 - fz * 1.12 * len(wrap(q_, serif(fz), 1000 if LOOK else (1120 if (ICON_LIST or scenes[0].get('icon')) else 1640))) / 2 + k_ * fz * 1.12), l_, font=serif(fz), fill=WHITE)
spaced(dth, (110, 92), scenes[0].get('series', 'RESEARCH LOG'), mono(30), ACC, 5); dth.rectangle([0, 0, W, 8], fill=ACC)
if VIZ: VIZ.cfgs[0] = dict(VIZ.cfgs[0], c=[1480, 560], R=330, zoom=[1, 1]); th = VIZ.layer(th, 0, plan[0]['D'] * scenes[0].get('thumb_at', 0.7), plan[0]['D'] * scenes[0].get('thumb_at', 0.7)); dth = ImageDraw.Draw(th)
TH_ = None if LOOK else (scenes[0].get('icon') or (ICON_LIST[0] if ICON_LIST else None))
if TH_: ic = icon_sprite({'name': TH_, 'size': 560}, 1.0, 0.3); th.paste(ic, (1290, 260), ic)
_sg = ImageOps.mirror(SIG) if globals().get('_CN', '') == 'mark' else SIG; th.paste(_sg, (110, 1040 - SIG.height), _sg)      # on the left of the thumbnail the raven is turned, so it still looks into the picture
th.resize((1280, 720), Image.LANCZOS).save(O + name + '.thumb.jpg', quality=90)
print('built', name, '%.1fs' % (TOTAL + END))
