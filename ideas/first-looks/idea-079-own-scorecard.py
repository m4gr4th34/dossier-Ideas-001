"""Idea 79 first look: how often are the AI drafter's own written-first predictions right?

Written BEFORE the tally was made. The drafter had seen the cards of the ideas one at a time while making them, and
remembered that idea 77 met one of four; it had not added them up. One run. Everything printed is reported.

Data: this repository. Every ideas/idea-NNN.json that has a card, as of 28 December 2026 before idea 78 was added. A card
records how many predictions were written down before the first look (`of`) and how many were met (`met`). Each idea also
carries the drafter's four scores (upside, novelty, data speed, solo fit, 1 to 5 each). Ideas whose card has no written
predictions (`of` is 0) are listed and left out of the shares.

The bet: a drafter that writes predictions it expects to pass, and is honest, should pass most of them. If it passes about
half or fewer, its confidence is not telling it much.

Predictions and pass marks:
  P1  Fewer than half of all the predictions written first were met.
  P2  Ideas with a total score of 15 or more met a larger share of their predictions than ideas scoring under 15.
  P3  The daily-engine ideas (74 and up) met a larger share than the sprint ideas (73 and below).
  P4  At least one idea met every one of its predictions, and at least one met none.
"""
import json, glob
print(__doc__)
rows = []
for f in sorted(glob.glob('ideas/idea-*.json')):
    d = json.load(open(f)); c = d.get('card')
    if not c or d['n'] >= 78: continue
    rows.append((d['n'], sum(d['scores'].values()), c['met'], c['of'], c['answer']))
for n, sc, met, of, ans in rows: print('idea %2d  total score %2d  predictions met %d of %d  card answer %s' % (n, sc, met, of, ans))
used = [r for r in rows if r[3] > 0]; share = lambda rs: (100.0 * sum(r[2] for r in rs) / sum(r[3] for r in rs)) if rs and sum(r[3] for r in rs) else float('nan')
tm, to = sum(r[2] for r in used), sum(r[3] for r in used); hi = [r for r in used if r[1] >= 15]; lo = [r for r in used if r[1] < 15]; eng = [r for r in used if r[0] >= 74]; spr = [r for r in used if r[0] <= 73]
print('ideas with a card: %d; with written predictions: %d; without: %d' % (len(rows), len(used), len(rows) - len(used)))
print('predictions met: %d of %d, %.1f percent' % (tm, to, 100.0 * tm / to))
print('ideas scoring 15 or more: %d ideas, %d of %d met, %.1f percent' % (len(hi), sum(r[2] for r in hi), sum(r[3] for r in hi), share(hi)))
print('ideas scoring under 15: %d ideas, %d of %d met, %.1f percent' % (len(lo), sum(r[2] for r in lo), sum(r[3] for r in lo), share(lo)))
print('daily-engine ideas (74 and up): %d ideas, %d of %d met, %.1f percent' % (len(eng), sum(r[2] for r in eng), sum(r[3] for r in eng), share(eng)))
print('sprint ideas (73 and below): %d ideas, %d of %d met, %.1f percent' % (len(spr), sum(r[2] for r in spr), sum(r[3] for r in spr), share(spr)))
allm = [r[0] for r in used if r[2] == r[3]]; none = [r[0] for r in used if r[2] == 0]
print('ideas that met every prediction: %s; ideas that met none: %s' % (allm or 'none', none or 'none'))
print('card answers: Yes %d, No %d' % (sum(1 for r in rows if r[4] == 'Yes'), sum(1 for r in rows if r[4] == 'No')))
print('P1 fewer than half met: %s' % ('MET' if tm / to < 0.5 else 'NOT MET'))
print('P2 higher-scored ideas met a larger share: %s' % ('MET' if share(hi) > share(lo) else 'NOT MET'))
print('P3 engine ideas met a larger share than sprint ideas: %s' % ('MET' if share(eng) > share(spr) else 'NOT MET'))
print('P4 at least one met all and at least one met none: %s' % ('MET' if allm and none else 'NOT MET'))
