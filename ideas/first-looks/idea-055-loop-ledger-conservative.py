"""Idea 55, the most cautious reading: description only, NO prediction.

Written on 29 December 2026 after the second and third looks. The drafter could work this out roughly from numbers it had
already seen, so nothing here is a prediction. Two choices in the first look make the ledger look large: it counts the
recorded results of simplifications, which the project tests only for doing no harm and never claims as gains; and it
includes the two and a half years when the ledger's tests and the yardstick used different kinds of openings.
This prints the ratio with both choices reversed: changes tested as gains only, and only the intervals in which both kinds
of test used the same kind of openings (to the end of 2020, and after 29 June 2023).
Data and parsing as in the first look. One run, seed 1, 5,000 resamples of intervals.
"""
import sys, io, contextlib
src = open('ideas/first-looks/idea-055-loop-ledger-test.py').read().split("r = r.dropna(subset=['ci']).sort_values('ci'); iv = []")[0]
print(__doc__)
with contextlib.redirect_stdout(io.StringIO()) as first: exec(src)
r = r.dropna(subset=['ci']).sort_values('ci'); iv = []
for base, g in r.groupby('base', sort=False):
    g = g.sort_values('ci')
    for a, b in zip(g.itertuples(), g.iloc[1:].itertuples()):
        if b.ci <= a.ci: continue
        seg = c[(c.i > a.ci) & (c.i <= b.ci)]
        iv.append(dict(end=b.date, measured=b.elo - a.elo, rec_all=seg.ltc.sum(), rec_gain=seg[seg.gain].ltc.sum(), n_gain=int((seg.ltc.notna() & seg.gain).sum()), n_other=int((seg.ltc.notna() & ~seg.gain).sum())))
v = pd.DataFrame(iv); rng = np.random.default_rng(1)
def ratio(s, col):
    val = s[col].sum() / s.measured.sum(); bs = []
    for _ in range(5000):
        t = s.iloc[rng.integers(0, len(s), len(s))]; m = t.measured.sum(); bs.append(t[col].sum() / m if m > 0 else np.nan)
    return val, np.nanpercentile(bs, 2.5), np.nanpercentile(bs, 97.5)
m = v[(v.end <= '2020-12-31') | (v.end > '2023-06-29')]
for name, s, col in (('whole record, all tested changes', v, 'rec_all'), ('whole record, gains only', v, 'rec_gain'), ('same kind of openings, all tested changes', m, 'rec_all'), ('same kind of openings, gains only', m, 'rec_gain')):
    x = ratio(s, col); print('%-44s intervals %3d  measured %.1f  recorded %.1f  ratio %.2f (95 percent %.2f to %.2f)' % (name, len(s), s.measured.sum(), s[col].sum(), x[0], x[1], x[2]))
print('changes inside the intervals: tested as gains %d (recorded %.1f, mean %.2f); other tested changes %d (recorded %.1f, mean %.2f)' % (v.n_gain.sum(), v.rec_gain.sum(), v.rec_gain.sum() / v.n_gain.sum(), v.n_other.sum(), v.rec_all.sum() - v.rec_gain.sum(), (v.rec_all.sum() - v.rec_gain.sum()) / v.n_other.sum()))
print('measured progress per change tested as a gain, whole record: %.2f rating points' % (v.measured.sum() / v.n_gain.sum()))
print('done')
