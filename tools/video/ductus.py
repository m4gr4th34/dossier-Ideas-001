"""Stroke order for a written wordmark, set by hand the way a penman would write it.

A wordmark that is written on screen needs the order and direction of its strokes. Working that out from the letter shapes alone gets loops
backwards, so for a given typeface and word the order is listed here: each stroke is a run of points along the centre line of the letters, from
where the pen goes down to where it lifts. `route` snaps the points to the centre line and walks the shortest way between them, so a few points
per stroke are enough; a loop needs a point on each side to say which way round it goes. The pen may go back over a line it has drawn.

Points are in pixels of the layout made at the reference size REF = (margin, letter height); they scale with the letter height."""
import numpy as np
from collections import deque
REF = (214, 638)
DUCTUS = {('AlexBrush', 'Skytree'): [
    # S: from the hook at the top, over, down the spine, round the bottom, clockwise round the small loop at the lower left, out along the tail
    [(771, 369), (860, 300), (740, 225), (480, 340), (600, 460), (750, 530), (700, 650), (500, 722), (383, 727), (349, 714), (285, 693), (232, 600), (275, 517), (308, 620), (349, 714), (383, 727), (453, 760)],
    # k: the stem, top to bottom
    [(1037, 322), (925, 470), (854, 584), (807, 695)],
    # k: the bowl, clockwise from the stem, then the leg; on into y: up to its first tip, back down, round the cup, up the right arm, back down into the tail
    [(931, 474), (1050, 440), (1085, 485), (960, 572), (877, 586), (900, 650), (960, 690), (1040, 655), (1094, 621), (1233, 481), (1099, 616), (1095, 660), (1125, 680), (1250, 600), (1320, 559), (1395, 487), (1328, 552),
     (1290, 690), (1180, 820), (1120, 835), (1062, 784)],
    # t: the bar, left to right
    [(1431, 462), (1474, 465), (1515, 452), (1699, 447)],
    # t: the stem from the top, round and up into r; r: its tip, shoulder, and down; each e: along the bar, up, over the top anticlockwise, down the back, out
    [(1555, 395), (1515, 452), (1474, 465), (1410, 620), (1430, 685), (1520, 670), (1640, 580), (1732, 461), (1765, 400), (1732, 461), (1789, 498), (1825, 472), (1789, 498), (1735, 620), (1780, 690), (1860, 660),
     (1912, 633), (1937, 587), (2040, 560), (2105, 488), (2078, 463), (1992, 524), (1937, 587), (1912, 633), (1915, 665), (1960, 692), (2050, 655),
     (2109, 632), (2134, 587), (2237, 560), (2302, 488), (2275, 463), (2189, 524), (2134, 587), (2109, 632), (2112, 665), (2157, 692), (2260, 640), (2355, 553)],
]}
def route(xs, ys, nb, strokes, pad, Hd, lift=0.06, back=0.45):
    """Walk the strokes along the centre line. xs, ys: centre-line pixels; nb: each pixel's neighbours. Returns (first, tfirst, path, tpath, L):
    the pixels in the order the pen first reaches them with the pen's clock at each, the whole path of the nib (going back over lines included) with its clock, and the clock's end value."""
    from scipy.spatial import cKDTree
    tree = cKDTree(np.c_[xs, ys]); sc = Hd / REF[1]; snap = lambda p: int(tree.query((pad + (p[0] - REF[0]) * sc, pad + (p[1] - REF[0]) * sc))[1])
    def walk(a, b):
        if a == b: return [a]
        prev = {a: -1}; q = deque([a])
        while q:
            c = q.popleft()
            if c == b: break
            for j in nb[c]:
                if j not in prev: prev[j] = c; q.append(j)
        if b not in prev: return [a, b]                               # not joined: the pen hops
        out = [b]
        while prev[out[-1]] != -1: out.append(prev[out[-1]])
        return out[::-1]
    seen = np.zeros(len(xs), bool); first, tf, path, tp, L, started = [], [], [], [], 0.0, False
    for st in strokes:
        pts = [snap(p) for p in st]; seq = [pts[0]]
        for b in pts[1:]: seq += walk(seq[-1], b)[1:]
        if started: L += lift * Hd
        started = True
        for i, c in enumerate(seq):
            if i: L += float(np.hypot(xs[c] - xs[seq[i - 1]], ys[c] - ys[seq[i - 1]])) * (back if seen[c] else 1.0)
            path.append(c); tp.append(L)
            if not seen[c]: seen[c] = True; first.append(c); tf.append(L)
    return np.array(first), np.array(tf, 'float32'), np.array(path), np.array(tp, 'float32'), L

# Lettering made for this one word, used by the "spell book" hand. `drop` leaves out strokes of the plain stroke order (here the short bar of
# the t); `extras` are strokes no typeface has, drawn for this word. Each has points in the same reference pixels, a kind ('into': it runs into
# the plain stroke that starts where it ends, and is written just before it; 'after': written after the whole word, in the order listed) and a
# weight (lowest, highest, and how the weight runs: 'swell' is fine at both ends and full in the middle, 'grow' goes from fine to full).
BESPOKE = {('AlexBrush', 'Skytree'): dict(drop=[3], extras=[
    dict(kind='into', w=(0.34, 0.8, 'grow'), pts=[(1118, 262), (1128, 240), (1112, 224), (1090, 238), (1070, 275), (1037, 322)]),                                  # the k begins with a small hook, as tall as the S
    dict(kind='after', w=(0.28, 0.95, 'swell'), pts=[(1062, 784), (1045, 765), (1025, 790), (1040, 830), (1100, 862), (1300, 884), (1700, 856), (2100, 806), (2330, 772)]),   # the tail of the y loops back and runs under 'tree' like a root
    dict(kind='after', w=(0.30, 1.0, 'swell'), pts=[(1385, 476), (1474, 463), (1560, 448), (1700, 426), (1900, 388), (2130, 362), (2310, 366), (2390, 346), (2398, 310), (2366, 296)]),   # last of all the t is crossed with one long bough over 'ree', curled at its end
])}
