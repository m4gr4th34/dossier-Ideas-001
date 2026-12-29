"""Idea 55 third look: a second yardstick, and whether mismatched opening books explain the gap.

Written on 29 December 2026 AFTER the second look (the gap does not shrink just after a release: 3.49 in the closer
half of the intervals, 3.34 in the farther half) and BEFORE this was run.

Part 1, predictions. Since December 2018 the project's regression table carries a second column: the same match played
with 8 threads instead of 1. It is a second yardstick the drafter has not looked at. If the 8-thread yardstick measured
far MORE progress than the 1-thread one, the 1-thread yardstick would be the odd one out and the ledger less inflated
than it looks.
  Y1 (60 percent)  Over the intervals that have both, the 8-thread yardstick measures less progress than the 1-thread one.
  Y2 (70 percent)  Against the 8-thread yardstick too, the ledger records at least 2.0 times the measured progress.

Part 2, description only, NO prediction: the drafter already knew the ratios by period from the first look (2.12, 3.58,
5.70, 4.44), so it could have guessed these. The wiki states which opening book the yardstick used: a balanced book
until 29 June 2023 and unbalanced ones after. The ledger's own tests show when they moved to unbalanced openings: the
draw rate of accepted long tests falls from about 0.7 to about 0.5 at the start of 2021. So the two kinds of test used
the same kind of openings before 2021 and after 29 June 2023, and different kinds in between. The intervals are grouped
that way by their end date.

Data and parsing as in the first look (its code is run from its own file). One run, seed 1, 5,000 resamples.
"""
import sys, io, contextlib
src = open('ideas/first-looks/idea-055-loop-ledger-test.py').read().split("r = r.dropna(subset=['ci']).sort_values('ci'); iv = []")[0]
print(__doc__)
with contextlib.redirect_stdout(io.StringIO()) as first: exec(src)
e8 = []
for line in txt.splitlines():
    if not line.startswith('| 20'): continue
    cells = line.split('|'); mb = re.search(r'vs \[([^\]]+)\]', cells[2]); mt = re.search(r'Bench: \d+`<br>(.*?)<br>', cells[2]); me = re.search(r'Elo: \[(-?[\d.]+)\]', cells[3]) if len(cells) > 3 else None
    if mb and mt and me:
        m8 = re.search(r'Elo: \[(-?[\d.]+)\]', cells[4]) if len(cells) > 4 else None; e8.append(float(m8.group(1)) if m8 else np.nan)
assert len(e8) == len(r); r['elo8'] = e8
r = r.dropna(subset=['ci']).sort_values('ci'); iv = []
for base, g in r.groupby('base', sort=False):
    g = g.sort_values('ci')
    for a, b in zip(g.itertuples(), g.iloc[1:].itertuples()):
        if b.ci <= a.ci: continue
        seg = c[(c.i > a.ci) & (c.i <= b.ci)]
        iv.append(dict(end=b.date, measured=b.elo - a.elo, m8=b.elo8 - a.elo8, rec_all=seg.ltc.sum()))
v = pd.DataFrame(iv); rng = np.random.default_rng(1)
def ratio(s, col='measured'):
    val = s.rec_all.sum() / s[col].sum(); bs = []
    for _ in range(5000):
        t = s.iloc[rng.integers(0, len(s), len(s))]; m = t[col].sum(); bs.append(t.rec_all.sum() / m if m > 0 else np.nan)
    return val, np.nanpercentile(bs, 2.5), np.nanpercentile(bs, 97.5)
print('intervals %d | measured %.1f | recorded %.1f' % (len(v), v.measured.sum(), v.rec_all.sum()))
print('Part 1. The second yardstick')
b = v[v.m8.notna()]; r1 = ratio(b); r8 = ratio(b, 'm8')
print('intervals with both yardsticks: %d, from %s to %s | recorded %.1f | 1-thread yardstick %.1f | 8-thread yardstick %.1f' % (len(b), b.end.min(), b.end.max(), b.rec_all.sum(), b.measured.sum(), b.m8.sum()))
print('ledger over 1-thread yardstick, these intervals: %.2f (95 percent %.2f to %.2f) | ledger over 8-thread yardstick: %.2f (95 percent %.2f to %.2f)' % (r1 + r8))
print('Y1 the 8-thread yardstick measures less progress: %s' % ('MET' if b.m8.sum() < b.measured.sum() else 'NOT MET'))
print('Y2 ledger at least 2.0 times the 8-thread yardstick: %s' % ('MET' if r8[0] >= 2.0 else 'NOT MET'))
print('Part 2. Same kind of openings, or not (description)')
c2 = c[c.ltc.notna() & c.gain].copy(); body = None
for name, s in (('both balanced openings (to end of 2020)', v[v.end <= '2020-12-31']), ('ledger unbalanced, yardstick balanced (2021 to 29 June 2023)', v[(v.end > '2020-12-31') & (v.end <= '2023-06-29')]), ('both unbalanced openings (after 29 June 2023)', v[v.end > '2023-06-29'])):
    x = ratio(s); print('%-60s intervals %3d  measured %.1f  recorded %.1f  ratio %.2f (95 percent %.2f to %.2f)' % (name, len(s), s.measured.sum(), s.rec_all.sum(), x[0], x[1], x[2]))
m = v[(v.end <= '2020-12-31') | (v.end > '2023-06-29')]; x = ratio(m); print('%-60s intervals %3d  measured %.1f  recorded %.1f  ratio %.2f (95 percent %.2f to %.2f)' % ('same kind of openings, both periods together', len(m), m.measured.sum(), m.rec_all.sum(), x[0], x[1], x[2]))
print('done')
