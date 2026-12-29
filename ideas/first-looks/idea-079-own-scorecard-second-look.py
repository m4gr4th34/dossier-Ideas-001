"""Idea 79 second look: can the drafter's record be traced to its printed outputs, and do its stated probabilities mean anything?

Written on 29 December 2026 BEFORE this script was run. What the drafter already knew when writing it, and so does NOT
count as prediction: the first tally (44 of 78); roughly how many verdicts each printed output holds (it had counted the
lines, with the verdicts hidden); and the hit counts of the looks that carry probabilities (9 of 13, 2 of 4, 3 of 4,
4 of 4, 4 of 4), so that their overall hit rate and the direction of any under-confidence were known. What it had not
seen: which verdicts sit in which file, the hit rate by stated probability, any Brier score. One run. Everything printed
is reported.

Data: this repository. (1) Every ideas/idea-NNN.json with a card and a number below 78: the card's count of predictions
written (`of`) and met (`met`). (2) Every printed output ideas/first-looks/idea-NNN-*.out.txt, except the one named
first-run-with-error: each verdict is the word MET, or the words NOT MET, in capitals. (3) Every script there whose
predictions carry a probability, written as a label, then "(NN percent)"; its verdict is the output line that starts
with the same label.

Predictions, each with the drafter's probability, and pass marks:
  A1 (60 percent)  Traceable: in every idea below 78 whose outputs print as many verdicts as its card counts
                   predictions, the number printed as MET equals the card's number met.
  B2 (50 percent)  Predictions given 60 percent or more were met more often than predictions given less than 60 percent.
  D1 (55 percent)  Among outputs with two or more verdicts, the first verdict is MET more often than the last.
  E1 (50 percent)  Under-confident in both groups: among predictions given 60 percent or more, and among those given
                   less, the share met is above the mean probability stated.
"""
import json, glob, re, os, collections
print(__doc__)
tok = re.compile(r'NOT MET|MET')
outs = [f for f in sorted(glob.glob('ideas/first-looks/idea-*.out.txt')) if 'first-run-with-error' not in f and 'own-scorecard-second-look' not in f]
per = collections.defaultdict(list); files = {}
for f in outs:
    v = tok.findall(open(f).read()); n = int(re.search(r'idea-(\d+)', f).group(1)); per[n] += v; files[f] = v
print('A. Cards against printed verdicts (ideas below 78 with written predictions)')
same_of = agree = 0; rows = []
for f in sorted(glob.glob('ideas/idea-*.json')):
    d = json.load(open(f)); c = d.get('card')
    if not c or d['n'] >= 78 or c['of'] == 0: continue
    v = per.get(d['n'], []); pm = sum(1 for x in v if x == 'MET'); ok_of = len(v) == c['of']; same_of += ok_of; agree += ok_of and pm == c['met']; rows.append((d['n'], c['met'], c['of'], pm, len(v)))
    print('idea %2d  card %d of %d  printed %d of %d  %s' % (d['n'], c['met'], c['of'], pm, len(v), 'same count, same met' if ok_of and pm == c['met'] else ('same count, DIFFERENT met' if ok_of else 'verdicts not all printed in this form')))
print('ideas whose outputs print as many verdicts as the card counts: %d of %d; of those, met counts agree: %d' % (same_of, len(rows), agree))
print('card totals in those ideas: %d of %d; printed totals: %d of %d' % (sum(r[1] for r in rows if r[4] == r[2]), sum(r[2] for r in rows if r[4] == r[2]), sum(r[3] for r in rows if r[4] == r[2]), sum(r[4] for r in rows if r[4] == r[2])))
allv = [x for v in files.values() for x in v]
print('every printed verdict in every output, ideas 49 to 81, all looks: %d of %d MET, %.1f percent' % (sum(x == 'MET' for x in allv), len(allv), 100.0 * sum(x == 'MET' for x in allv) / len(allv)))
late = [x for f, v in files.items() if int(re.search(r'idea-(\d+)', f).group(1)) >= 78 for x in v]
print('of which ideas 78 to 81, all looks: %d of %d MET, %.1f percent' % (sum(x == 'MET' for x in late), len(late), 100.0 * sum(x == 'MET' for x in late) / len(late)))
print('B. Predictions that carry a probability')
P = []
for s in sorted(glob.glob('ideas/first-looks/idea-*.py')):
    if 'own-scorecard-second-look' in s: continue
    lab = dict((m.group(1), int(m.group(2)) / 100.0) for m in re.finditer(r'^\s+([A-Z]\d)\s+\((\d+) percent\)', open(s).read(), re.M)); o = s[:-3] + '.out.txt'
    if not lab or not os.path.exists(o): continue
    got = 0
    for line in open(o):
        m = re.match(r'([A-Z]\d) .*?(NOT MET|MET)\s*$', line.strip())
        if m and m.group(1) in lab: P.append((os.path.basename(s), m.group(1), lab[m.group(1)], m.group(2) == 'MET')); got += 1
    print('%-52s predictions with a probability %d, verdicts found %d' % (os.path.basename(s), len(lab), got))
n = len(P); hit = sum(h for *_, h in P); mp = sum(p for _, _, p, _ in P) / n; brier = lambda q: sum(((q(p)) - h) ** 2 for _, _, p, h in P) / n
print('predictions with a probability and a verdict: %d; met %d, %.1f percent; mean probability stated %.1f percent' % (n, hit, 100.0 * hit / n, 100.0 * mp))
print('Brier score (lower is better): stated probabilities %.3f; always 56.4 percent %.3f; always 50 percent %.3f; always this group\'s own hit rate %.3f' % (brier(lambda p: p), brier(lambda p: 0.564), brier(lambda p: 0.5), brier(lambda p: hit / n)))
for pv in sorted(set(p for _, _, p, _ in P)):
    g = [h for _, _, p, h in P if p == pv]; print('   stated %2.0f percent: %d predictions, %d met' % (100 * pv, len(g), sum(g)))
hi = [(p, h) for _, _, p, h in P if p >= 0.6]; lo = [(p, h) for _, _, p, h in P if p < 0.6]; sh = lambda g: 100.0 * sum(h for _, h in g) / len(g); mpg = lambda g: 100.0 * sum(p for p, _ in g) / len(g)
print('given 60 percent or more: %d predictions, %.1f percent met, mean stated %.1f | given less: %d predictions, %.1f percent met, mean stated %.1f' % (len(hi), sh(hi), mpg(hi), len(lo), sh(lo), mpg(lo)))
print('D. First verdict against last, outputs with two or more verdicts')
two = [v for v in files.values() if len(v) >= 2]; f1 = sum(v[0] == 'MET' for v in two); l1 = sum(v[-1] == 'MET' for v in two)
print('outputs: %d; first verdict MET in %d; last verdict MET in %d' % (len(two), f1, l1))
print('A1 every traceable idea agrees with its card: %s' % ('MET' if same_of and agree == same_of else 'NOT MET'))
print('B2 60 percent or more met more often than under 60: %s' % ('MET' if sh(hi) > sh(lo) else 'NOT MET'))
print('D1 first verdict MET more often than the last: %s' % ('MET' if f1 > l1 else 'NOT MET'))
print('E1 share met above mean stated probability in both groups: %s' % ('MET' if sh(hi) > mpg(hi) and sh(lo) > mpg(lo) else 'NOT MET'))
print('done')
