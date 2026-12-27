# Draws every still of an episode at 1080x1080 (drawn at 2x, then reduced) from the "screen" lists in script.json.
# Each scene's screen is a list of elements laid out top to bottom; an element appears once the scene reaches its "st".
from PIL import Image, ImageDraw, ImageFont
import json, re
S = 2; W = H = 1080 * S; M = 76 * S; MW = W - 2 * M
INK1, INK2 = (27, 46, 53), (15, 27, 32)
TEAL, TEALB, CORAL, AMBER = (12, 143, 134), (54, 196, 184), (236, 150, 118), (224, 178, 92)
# Accent colour per episode: put "theme": "amber" (or violet, blue, rose) in the first scene of script.json. Default teal.
TEAL, TEALB = {'teal': (TEAL, TEALB), 'amber': ((170, 120, 36), (238, 192, 98)), 'violet': ((112, 98, 204), (176, 162, 246)),
               'blue': ((38, 118, 190), (112, 182, 242)), 'rose': ((176, 74, 110), (240, 140, 170))}[json.load(open('script.json'))[0].get('theme', 'teal')]
WHITE, SOFT, DIM, SRC = (255, 255, 255), (214, 224, 222), (70, 92, 98), (132, 158, 162)
COL = {'white': WHITE, 'soft': SOFT, 'dim': DIM, 'teal': TEALB, 'coral': CORAL, 'amber': AMBER, 'src': SRC}
F = lambda n, s: ImageFont.truetype('/tmp/fonts/' + n, int(s * S))
serif = lambda s: F('Spectral-SemiBold.ttf', s); body = lambda s: F('Spectral-Regular.ttf', s); mono = lambda s: F('IBMPlexMono-Medium.ttf', s)
BG = Image.new('RGB', (W, H)); _d = ImageDraw.Draw(BG)
for y in range(H):
    t = y / H; _d.line([(0, y), (W, y)], fill=tuple(int(a * (1 - t) + b * t) for a, b in zip(INK1, INK2)))
scenes = json.load(open('script.json')); N = len(scenes)
SCRATCH = ImageDraw.Draw(Image.new('RGB', (W, H)))

def spaced(d, xy, text, font, fill, sp=2.5):
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=font, fill=fill); x += d.textlength(ch, font=font) + sp * S
    return x
def swidth(d, text, font, sp): return sum(d.textlength(c, font=font) + sp * S for c in text)
def wrap(d, text, font, maxw):
    lines, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=font) <= maxw: cur = t
        else: lines.append(cur); cur = w
    return lines + [cur]
def para(d, xy, text, font, fill, maxw, lh):
    x, y = xy
    for ln in wrap(d, text, font, maxw): d.text((x, y), ln, font=font, fill=fill); y += lh * S
    return y
def chip(d, xy, text, col, size=17):
    f = mono(size); x, y = xy; w = swidth(d, text, f, 1.5)
    d.rounded_rectangle([x, y, x + w + 26 * S, y + (size + 18) * S], radius=(size + 18) * S // 2, outline=col, width=2 * S)
    spaced(d, (x + 13 * S, y + 7 * S), text, f, col, 1.5); return x + w + 26 * S
def base(i, label):
    im = BG.copy(); d = ImageDraw.Draw(im)
    d.rectangle([M, 70 * S, M + 52 * S, 76 * S], fill=TEAL)
    spaced(d, (M, 96 * S), '%d / %d  ·  %s' % (i + 1, N, label), mono(22), TEALB, 3)
    seg = (W - 2 * M - (N - 1) * 10 * S) / N
    for k in range(N):
        x0 = M + k * (seg + 10 * S); d.rounded_rectangle([x0, 968 * S, x0 + seg, 974 * S], radius=3 * S, fill=TEALB if k <= i else DIM)
    chip(d, (M, 996 * S), 'AI-NARRATED  ·  NOT CHECKED BY A PERSON', CORAL)
    return im, d

ease = lambda p: 1 - (1 - p) ** 3
def counted(text, p):
    # a number counts up to its value while it arrives: '+0.10', '18.1%', '7,297', '1.6\u00d7'
    m = re.match(r'^([+\-\u2212]?)(\d[\d,]*)(\.\d+)?(\D*)$', text)
    if not m or p >= 1: return text
    v = float((m.group(2) + (m.group(3) or '')).replace(',', '')) * ease(p); dec = len(m.group(3) or '.') - 1
    body = ('{:,.%df}' % dec).format(v) if ',' in m.group(2) else ('%%.%df' % dec) % v
    return m.group(1) + body + m.group(4)
def element(d, el, y, cur, p=1.0, prev=None):
    t = el['t']; c = COL[el.get('col', 'white')]
    if t == 'title':
        sz = el.get('size', 70); return para(d, (M, y), el['text'], serif(sz), c, MW, sz * 1.17) + 34 * S
    if t == 'para':
        sz = el.get('size', 44); f = (serif if el.get('font') == 'serif' else body)(sz)
        return para(d, (M, y), el['text'], f, COL[el.get('col', 'soft')], MW, sz * 1.3) + 20 * S
    if t == 'tag':
        spaced(d, (M, y), el['text'], mono(20), COL[el.get('col', 'soft')], 2); return y + 42 * S
    if t == 'chips':
        x = M; f = mono(20)
        for text, col in el['items']:
            w = swidth(d, text, f, 1.5) + 26 * S
            if x > M and x + w > W - M: x = M; y += 54 * S
            chip(d, (x, y), text, COL[col], 20); x += w + 16 * S
        return y + 68 * S
    if t == 'big':
        sz = el.get('size', 220); f = serif(sz); d.text((M, y - 0.24 * sz * S), counted(el['text'], p), font=f, fill=c); w = d.textlength(el['text'], font=f)
        cap = el.get('cap', []); cw = max([swidth(d, s, mono(24), 2) for s in cap] or [0]); x = M + w + 44 * S
        if x + cw <= W - M:
            y0 = y + 0.46 * sz * S - len(cap) * 20 * S
            for k, s in enumerate(cap): spaced(d, (x, y0 + k * 40 * S), s, mono(24), SOFT, 2)
            return y + 0.86 * sz * S + 40 * S
        y1 = y + 0.86 * sz * S + 12 * S
        for k, s in enumerate(cap): spaced(d, (M, y1 + k * 40 * S), s, mono(24), SOFT, 2)
        return y1 + len(cap) * 40 * S + 24 * S
    if t == 'bar':
        sz = el.get('size', 52); c = COL[el.get('col', 'teal')]
        y1 = para(d, (M + 36 * S, y), el['text'], serif(sz), c, MW - 36 * S, sz * 1.22)
        d.rectangle([M, y + 10 * S, M + 8 * S, y1 - 4 * S], fill=c); return y1 + 24 * S
    if t == 'rule':
        d.rectangle([M, y + 4 * S, W - M, y + 6 * S], fill=DIM); return y + 34 * S
    if t == 'dots':
        r = 15 * S; x = M
        for k in range(el['of']):
            box = [x, y, x + 2 * r, y + 2 * r]
            if k < el['met'] and (k + 1) / max(1, el['met']) <= ease(p) + 1e-9: d.ellipse(box, fill=TEALB)
            else: d.ellipse(box, outline=SOFT, width=2 * S)
            x += 2 * r + 12 * S
        spaced(d, (x + 14 * S, y + 4 * S), el['text'], mono(20), SOFT, 2); return y + 62 * S
    if t == 'src':
        for ln in el['text'].split(' | '): spaced(d, (M, y), ln, mono(16), SRC, 1.5); y += 28 * S
        return y + 10 * S
    if t == 'gap': return y + el['h'] * S
    if t == 'bars':
        top = max(r[1] for r in el['rows']); full = MW - 230 * S
        for r in el['rows']:
            rst = r[4] if len(r) > 4 else el.get('st', 0); dd = d if rst <= cur else SCRATCH
            grow = ease(p) if (prev is not None and rst > prev) else 1.0          # a bar that has just arrived grows to its length
            spaced(dd, (M, y), r[0], mono(20), SOFT, 2)
            w = max(10 * S, full * r[1] / top * grow); dd.rounded_rectangle([M, y + 36 * S, M + w, y + 82 * S], radius=8 * S, fill=COL[r[2]])
            dd.text((M + w + 18 * S, y + 26 * S), r[3], font=serif(46), fill=WHITE); y += 112 * S
        return y + 6 * S
    return y                                                  # element types only the second renderer knows are skipped here

T = 9                                                   # in-between frames per change of picture (0.3 s at 30 frames a second)
def render(i, sc, st, prev, p, y0):
    im, d = base(i, sc['label']); y = y0
    for el in sc['screen']:
        est = el.get('st', 0)
        if est > st: y = element(SCRATCH, el, y, st); continue
        arriving = prev is not None and est > prev and p < 1
        if arriving and el['t'] != 'bars':                 # rises into place while it fades in; numbers count up, dots fill
            layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); y = element(ImageDraw.Draw(layer), el, y, st, p, prev)
            e = ease(p); layer.putalpha(layer.split()[3].point(lambda v: int(v * e))); im.paste(layer, (0, int((1 - e) * 22 * S)), layer)
        else: y = element(d, el, y, st, p, prev)
    return im, y
for i, sc in enumerate(scenes):
    y = 170 * S
    for el in sc['screen']: y = element(SCRATCH, el, y, 99)                     # measure the full scene, then centre it a little
    y0 = 170 * S + min(120 * S, max(0, (930 * S - y) // 2)); prev = None
    for st in sorted({q[1] for q in sc['parts']}):
        if prev is not None:
            for k in range(T):
                render(i, sc, st, prev, (k + 1) / (T + 1), y0)[0].resize((1080, 1080), Image.LANCZOS).save('/tmp/recap/out/frames/%s_%d_a%d.png' % (sc['id'], st, k))
        im, y = render(i, sc, st, prev, 1.0, y0)
        if y > 962 * S: print('OVERFLOW', sc['id'], st, y / S)
        im.resize((1080, 1080), Image.LANCZOS).save('/tmp/recap/out/frames/%s_%d.png' % (sc['id'], st)); prev = st
sheet = Image.new('RGB', (1620, 1080))
for i, sc in enumerate(scenes):
    st = max(p[1] for p in sc['parts'])
    sheet.paste(Image.open('/tmp/recap/out/frames/%s_%d.png' % (sc['id'], st)).resize((540, 540), Image.LANCZOS), ((i % 3) * 540, (i // 3) * 540))
sheet.save('/tmp/recap/out/sheet.png'); print('ok')
