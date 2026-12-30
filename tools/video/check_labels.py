#!/usr/bin/env python3
"""check_labels.py [step seconds] : looks at every label in the pictures of the CURRENT script.json, through every scene, and
reports any that leaves the safe area, touches another label, or touches the on-screen words. Draws no frames; about 10 seconds to a minute.
Run split_words.py and your times script first. A line is printed once per problem, at the first moment it happens."""
import os, sys
SRC = '/tmp/recap/src/'; step = float(sys.argv[1]) if len(sys.argv) > 1 else 0.4; sys.argv = ['render2.py', 'test']; sys.path.insert(0, SRC); os.chdir(SRC)
code = open(SRC + 'render2.py').read(); cut = code.index("if os.environ.get('STILLS'): print"); exec(compile(code[:cut], 'render2.py', 'exec'))      # everything up to the point where frames would be drawn
VIZ.acc, VIZ.mono = np.array(ACC, 'float32') / 255, mono; seen = set(); found = 0; BOT = 860; MARK = (SIGXY[0] - 12, SIGXY[1] - 12, SIGXY[0] + SIG.width + 12, SIGXY[1] + SIG.height + 12)
hit = lambda a, b, s=2: a[0] < b[2] - s and b[0] < a[2] - s and a[1] < b[3] - s and b[1] < a[3] - s
def say(key, *w):
    global found
    if key not in seen: seen.add(key); found += 1; print(*w)
for i, P in enumerate(plan):
    sid = P['sc']['id']; words = []
    for it in P['items']:
        bb = it['final'].getbbox()
        if bb and it['r'] is not None: words.append((it['r2'], (it['x'] + bb[0], it['y'] + bb[1], it['x'] + bb[2], it['y'] + bb[3]), it['el'].get('text', it['el']['t'])[:40]))
    tau = 1.6; n = 0
    while tau < P['D'] - 0.4:
        VIZ.state(i, tau, P['t0'] + tau); lsz, lmap = getattr(VIZ, 'lsz', 22), getattr(VIZ, 'lmap', {}); L = []
        for x, y, txt, col, al in getattr(VIZ, 'labxy', []):
            if al < 0.25: continue
            f = mono(lmap.get(txt, lsz)); w = f.getlength(txt); L.append(((x - w / 2, y + 2, x + w / 2, y + f.size * 1.15), txt)); n += 1
        for a, (b, txt) in enumerate(L):
            at = '%s %5.1fs' % (sid, tau); box = 'x %d-%d y %d-%d' % (b[0], b[2], b[1], b[3])
            if b[0] < 40 or b[2] > W - 40: say((sid, txt, 'side'), at, 'NEAR THE FRAME EDGE:', txt, box)
            if b[1] < 40: say((sid, txt, 'top'), at, 'NEAR THE TOP:', txt, box)
            if b[3] > BOT: say((sid, txt, 'bot'), at, 'INTO THE CAPTION BAND (below %d):' % BOT, txt, box)
            if hit(b, MARK): say((sid, txt, 'mark'), at, 'ON THE CORNER MARK:', txt, box)
            for c, t2 in L[:a]:
                if hit(b, c): say((sid, txt, t2), at, 'TWO LABELS TOUCH:', txt, '/', t2)
            for r2, wb, wt in words:
                if tau >= r2 and hit(b, wb): say((sid, txt, 'w', wt), at, 'ON THE SCREEN WORDS:', txt, '/', wt)
        tau += step
    print('%s checked: %d label positions' % (sid, n))
print('%d problem(s)' % found)
