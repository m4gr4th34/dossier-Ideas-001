"""Idea 55 second look: how much of the gap between the ledger and the yardstick is the yardstick's scale, not luck?

Written on 29 December 2026 BEFORE this was run. Known to the drafter from the first look: over 275 intervals the changes
accepted by a chess engine's testing framework record 2,906.5 rating points and the project's regression tests measure
849.9, a ratio of 3.42. Not seen: anything split by how far ahead of its last release the engine already was.

Why: the first look named a rival to luck and did not test it. The yardstick is a match against the LAST RELEASE. A rating
difference against one fixed opponent is known to shrink as the gap grows: the same real improvement moves the needle
less when the engine is already far ahead. If that is most of the story, the ledger and the yardstick should agree much
better just after a release, when the gap is small. This look could sink the "luck" reading.

Data and parsing: exactly as in the first look (its code is run from its own file, up to the point where the intervals
are built): the engine's commit log and the wiki table of regression tests, both as read on 19 December 2026. For each
interval between two consecutive regression tests against the same release, the gap is the rating difference the earlier
of the two tests reported (how far ahead of the release the engine already was when the interval began).
One run, seed 1, 5,000 resamples of intervals. Everything printed is reported.

Predictions, each with the drafter's probability, and pass marks:
  K1 (60 percent)  The scale does shrink: measured progress per recorded point is lower in the half of the intervals that
                   begin farther ahead of the release than in the half that begin closer.
  K2 (55 percent)  It is not most of the story: in the closer half alone the ledger still records at least 2.0 times the
                   measured progress.
  K3 (55 percent)  But it is part of it: the ratio in the closer half is lower than the 3.42 of the whole record.
  K4 (50 percent)  In the closest quarter of the intervals the ratio is still at least 2.0.
"""
import sys, io, contextlib
src = open('ideas/first-looks/idea-055-loop-ledger-test.py').read().split("r = r.dropna(subset=['ci']).sort_values('ci'); iv = []")[0]
print(__doc__)
with contextlib.redirect_stdout(io.StringIO()) as first: exec(src)
print('first look\'s own lines while parsing:'); print(first.getvalue().strip())
r = r.dropna(subset=['ci']).sort_values('ci'); iv = []
for base, g in r.groupby('base', sort=False):
    g = g.sort_values('ci')
    for a, b in zip(g.itertuples(), g.iloc[1:].itertuples()):
        if b.ci <= a.ci: continue
        seg = c[(c.i > a.ci) & (c.i <= b.ci)]
        iv.append(dict(base=base, start=a.date, gap=a.elo, measured=b.elo - a.elo, rec_all=seg.ltc.sum(), n_ltc=int(seg.ltc.notna().sum())))
v = pd.DataFrame(iv); rng = np.random.default_rng(1)
print('intervals %d | measured %.1f | recorded %.1f | ratio %.2f' % (len(v), v.measured.sum(), v.rec_all.sum(), v.rec_all.sum() / v.measured.sum()))
def ratio(s):
    val = s.rec_all.sum() / s.measured.sum(); bs = []
    for _ in range(5000):
        t = s.iloc[rng.integers(0, len(s), len(s))]; m = t.measured.sum(); bs.append(t.rec_all.sum() / m if m > 0 else np.nan)
    return val, np.nanpercentile(bs, 2.5), np.nanpercentile(bs, 97.5)
med = v.gap.median(); q1 = v.gap.quantile(0.25); near, far, nearest = v[v.gap <= med], v[v.gap > med], v[v.gap <= q1]
print('gap at the start of an interval: median %.1f rating points, lower quartile %.1f, largest %.1f' % (med, q1, v.gap.max()))
out = {}
for name, s in (('closer half', near), ('farther half', far), ('closest quarter', nearest)):
    x = ratio(s); out[name] = x
    print('%-16s intervals %3d  gaps %.1f to %.1f  measured %.1f  recorded %.1f  ratio %.2f (95 percent %.2f to %.2f)  measured per recorded point %.3f' % (name, len(s), s.gap.min(), s.gap.max(), s.measured.sum(), s.rec_all.sum(), x[0], x[1], x[2], s.measured.sum() / s.rec_all.sum()))
print('by quarter of the gap:')
for k, s in v.groupby(pd.qcut(v.gap, 4), observed=True): print('   gap %-18s intervals %3d  measured %.1f  recorded %.1f  ratio %.2f' % (str(k), len(s), s.measured.sum(), s.rec_all.sum(), s.rec_all.sum() / s.measured.sum()))
print('K1 measured per recorded point lower in the farther half: %s' % ('MET' if far.measured.sum() / far.rec_all.sum() < near.measured.sum() / near.rec_all.sum() else 'NOT MET'))
print('K2 ratio in the closer half at least 2.0: %s' % ('MET' if out['closer half'][0] >= 2.0 else 'NOT MET'))
print('K3 ratio in the closer half lower than 3.42: %s' % ('MET' if out['closer half'][0] < 3.42 else 'NOT MET'))
print('K4 ratio in the closest quarter at least 2.0: %s' % ('MET' if out['closest quarter'][0] >= 2.0 else 'NOT MET'))
print('done')
