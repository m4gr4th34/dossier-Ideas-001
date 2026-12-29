"""Idea 79 third look: how much of the second look survives the fact that predictions come in clusters?

Written on 29 December 2026 AFTER the second look was run (so the drafter knew: 29 predictions with a probability, 22 met;
Brier score 0.201 for the stated probabilities, 0.221 for always saying 56.4 percent; 69.6 percent met among those given
60 percent or more and 6 of 6 among those given less) and BEFORE any resampling was done. One run, seed 79, 10,000
resamples each. Everything printed is reported.

Why: predictions written for one look rise and fall together, so 29 predictions from 8 looks are worth fewer than 29
independent ones, and 78 predictions from 21 ideas fewer than 78. Whole looks (or whole ideas) are resampled with
replacement; the interval is the middle 95 percent.

Predictions, each with the drafter's probability, and pass marks:
  T1 (70 percent)  The interval for the Brier score of the stated probabilities minus that of always saying 56.4 percent
                   includes zero: the record cannot yet say the stated probabilities beat a constant.
  T2 (60 percent)  The interval for the share met among predictions given 60 percent or more, minus the share among those
                   given less, includes zero.
  T3 (55 percent)  Whichever single look is left out, predictions given 60 percent or more are still not met more often
                   than those given less.
  T4 (65 percent)  For the first tally (78 predictions, 21 ideas), the interval for the share met, resampling whole
                   ideas, includes 50 percent.
"""
import json, glob, re, os, random
print(__doc__)
random.seed(79); looks = {}
for s in sorted(glob.glob('ideas/first-looks/idea-*.py')):
    if 'own-scorecard-second-look' in s or 'own-scorecard-third-look' in s: continue
    lab = dict((m.group(1), int(m.group(2)) / 100.0) for m in re.finditer(r'^\s+([A-Z]\d)\s+\((\d+) percent\)', open(s).read(), re.M)); o = s[:-3] + '.out.txt'
    if not lab or not os.path.exists(o): continue
    for line in open(o):
        m = re.match(r'([A-Z]\d) .*?(NOT MET|MET)\s*$', line.strip())
        if m and m.group(1) in lab: looks.setdefault(os.path.basename(s), []).append((lab[m.group(1)], m.group(2) == 'MET'))
L = list(looks.values()); flat = lambda ls: [x for l in ls for x in l]
def bd(ps): return sum((p - h) ** 2 for p, h in ps) / len(ps) - sum((0.564 - h) ** 2 for p, h in ps) / len(ps)
def gap(ps):
    hi = [h for p, h in ps if p >= 0.6]; lo = [h for p, h in ps if p < 0.6]
    return None if not hi or not lo else 100.0 * sum(hi) / len(hi) - 100.0 * sum(lo) / len(lo)
def interval(vals): v = sorted(vals); return v[int(0.025 * len(v))], v[int(0.975 * len(v)) - 1]
P = flat(L); print('looks with probabilities: %d; predictions: %d; met: %d' % (len(L), len(P), sum(h for p, h in P)))
b = [bd(flat([random.choice(L) for _ in L])) for _ in range(10000)]; lo_, hi_ = interval(b)
print('Brier, stated minus always 56.4 percent: %+.3f (95 percent, whole looks resampled: %+.3f to %+.3f)' % (bd(P), lo_, hi_)); t1 = lo_ <= 0 <= hi_
g = [x for x in (gap(flat([random.choice(L) for _ in L])) for _ in range(10000)) if x is not None]; glo, ghi = interval(g)
print('share met, 60 percent or more minus under 60: %+.1f points (95 percent: %+.1f to %+.1f; %d of 10,000 resamples had both groups)' % (gap(P), glo, ghi, len(g))); t2 = glo <= 0 <= ghi
t3 = True
for k in sorted(looks):
    x = gap(flat([v for kk, v in looks.items() if kk != k])); t3 = t3 and x is not None and x <= 0; print('   without %-45s gap %s' % (k, 'no under-60 group left' if x is None else '%+.1f points' % x))
ideas = []
for f in sorted(glob.glob('ideas/idea-*.json')):
    d = json.load(open(f)); c = d.get('card')
    if c and d['n'] < 78 and c['of'] > 0: ideas.append((c['met'], c['of']))
s = [100.0 * sum(m for m, o in r) / sum(o for m, o in r) for r in ([random.choice(ideas) for _ in ideas] for _ in range(10000))]; slo, shi = interval(s)
print('first tally: %d of %d met, %.1f percent (95 percent, whole ideas resampled: %.1f to %.1f)' % (sum(m for m, o in ideas), sum(o for m, o in ideas), 100.0 * sum(m for m, o in ideas) / sum(o for m, o in ideas), slo, shi)); t4 = slo <= 50 <= shi
print('T1 interval for the Brier difference includes zero: %s' % ('MET' if t1 else 'NOT MET'))
print('T2 interval for the gap in share met includes zero: %s' % ('MET' if t2 else 'NOT MET'))
print('T3 no gain for the 60-or-more group whichever look is left out: %s' % ('MET' if t3 else 'NOT MET'))
print('T4 interval for the first tally includes 50 percent: %s' % ('MET' if t4 else 'NOT MET'))
print('done')
