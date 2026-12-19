# Follow-up to the failed positive control, written before looking at any result.
# QUESTION: is the naked-eye record partly habit? The star-count method returns table values such as
# 5.85 or 6.19; an observer who writes 6.0 or 6.5 may be writing an expectation.
# Classes of reported limiting magnitude: R = multiple of 0.5; T = other multiples of 0.1;
# C = two-decimal values that are not multiples of 0.1 ("counted").
# PREDICTION (fixed in advance): the solar-cycle coefficient (limit vs 81-day F10.7 per 100 units, within
# observer-at-one-site, moon-poor nights, linear year term) is negative with a 95% interval excluding zero
# in class C, and closer to zero in class R.
import pyreadr, glob, re, sys, warnings
import numpy as np, pandas as pd
import spaceweather as sw
warnings.filterwarnings('ignore')
base = sys.argv[1]; frames = []
for f in sorted(glob.glob(base + '/rate[0-9][0-9].rda')):
    r = pyreadr.read_r(f); df = r[list(r.keys())[0]]
    yy = int(re.search(r'rate(\d\d)\.rda', f).group(1)); yr = 1900 + yy if yy > 50 else 2000 + yy
    d = pd.DataFrame({'obs': df['IMOcode'].astype(str), 'site': pd.to_numeric(df['sitecode'], errors='coerce'),
                      'day': pd.to_numeric(df['day'], errors='coerce'), 'month': pd.to_numeric(df['month'], errors='coerce'),
                      'start': pd.to_numeric(df['start'], errors='coerce'), 'lmg': pd.to_numeric(df['lmg'], errors='coerce')})
    d['year'] = yr; frames.append(d)
a = pd.concat(frames, ignore_index=True).dropna(subset=['lmg', 'site', 'day', 'month'])
a = a[(a.lmg >= 2.0) & (a.lmg <= 7.5)].drop_duplicates(subset=['obs', 'site', 'year', 'month', 'day', 'start'])
h = np.round(a.lmg * 100).astype(int)
a['cls'] = np.where(h % 50 == 0, 'R', np.where(h % 10 == 0, 'T', 'C'))
print('share of all count periods by class:', a.cls.value_counts(normalize=True).round(3).to_dict(), 'n', len(a))
by = a.groupby([pd.cut(a.year, [1983, 1989, 1994, 1999, 2004, 2011]), 'cls']).size().unstack().fillna(0)
print((by.div(by.sum(1), axis=0)).round(3).to_string())
a['date'] = pd.to_datetime(dict(year=a.year, month=a.month, day=a.day), errors='coerce'); a = a.dropna(subset=['date'])
age = ((a.date - pd.Timestamp('2000-01-06 18:14')).dt.total_seconds() / 86400.0) % 29.530588
a = a[(age < 9.5) | (age > 20.0)]
a['f'] = sw.sw_daily(update=False)['f107_81ctr_obs'].reindex(a.date.values).values / 100.0
a = a.dropna(subset=['f']); a['t'] = (a.year - 2000.0) / 10.0; a['key'] = a.obs + '|' + a.site.astype(int).astype(str)
def fit(d, label):
    d = d[d.groupby('key').year.transform(lambda x: x.max() - x.min()) >= 5].copy()
    if d.obs.nunique() < 20: print(label, 'too few observers', d.obs.nunique()); return
    for c in ('lmg', 'f', 't'): d[c + 'w'] = d[c] - d.groupby('key')[c].transform('mean')
    y = d.lmgw.values; X = np.column_stack([d.fw.values, d.tw.values]); b, *_ = np.linalg.lstsq(X, y, rcond=None)
    rng = np.random.default_rng(11); obs = d.obs.unique(); idx = {o: np.flatnonzero(d.obs.values == o) for o in obs}; bs = []
    for _ in range(500):
        ii = np.concatenate([idx[o] for o in rng.choice(obs, len(obs))]); bb, *_ = np.linalg.lstsq(X[ii], y[ii], rcond=None); bs.append(bb[0])
    lo, hi = np.percentile(bs, [2.5, 97.5])
    print(f'{label}: periods={len(d)} observers={d.obs.nunique()} pairs={d.key.nunique()} coef={b[0]:+.3f} per 100 sfu (95% {lo:+.3f} to {hi:+.3f}); year term {b[1]:+.3f}/decade; within-pair SD of limit {d.lmgw.std():.3f}')
fit(a[a.cls == 'C'], 'C counted (two-decimal)')
fit(a[a.cls == 'T'], 'T tenths')
fit(a[a.cls == 'R'], 'R round (x.0, x.5)')
