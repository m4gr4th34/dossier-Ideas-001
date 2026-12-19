# Positive-control test, written before looking at any result.
# PREDICTION (fixed in advance): airglow brightens with solar activity, so the naked-eye
# limiting magnitude at dark sites should FALL as the 10.7 cm solar flux rises.
#   Pass: within observer-at-one-site, moon-poor nights, the coefficient of limiting magnitude
#   on the 81-day mean F10.7 (per 100 solar flux units), with a linear year term, is negative
#   and its 95% bootstrap interval (resampling observers) excludes zero.
#   Dose check: the coefficient is more negative for dark pairs (pair mean limit >= 6.3)
#   than for bright pairs (pair mean limit < 5.8).
#   Expected size (drafter's rough guess): between -0.05 and -0.25 mag per 100 units.
# Data: VMDB rate tables shipped with R package MetFns 1.0 (GitHub mirror cran/MetFns);
#       daily F10.7 bundled in the Python package spaceweather 0.4.2.
import pyreadr, glob, re, sys, warnings
import numpy as np, pandas as pd
import spaceweather as sw
warnings.filterwarnings('ignore')
base = sys.argv[1]
frames = []
for f in sorted(glob.glob(base + '/rate[0-9][0-9].rda')):
    r = pyreadr.read_r(f); df = r[list(r.keys())[0]]
    yy = int(re.search(r'rate(\d\d)\.rda', f).group(1)); yr = 1900 + yy if yy > 50 else 2000 + yy
    d = pd.DataFrame({'obs': df['IMOcode'].astype(str), 'site': pd.to_numeric(df['sitecode'], errors='coerce'),
                      'day': pd.to_numeric(df['day'], errors='coerce'), 'month': pd.to_numeric(df['month'], errors='coerce'),
                      'start': pd.to_numeric(df['start'], errors='coerce'), 'lmg': pd.to_numeric(df['lmg'], errors='coerce')})
    d['year'] = yr; frames.append(d)
a = pd.concat(frames, ignore_index=True).dropna(subset=['lmg', 'site', 'day', 'month'])
a = a[(a.lmg >= 2.0) & (a.lmg <= 7.5)].drop_duplicates(subset=['obs', 'site', 'year', 'month', 'day', 'start'])
a['date'] = pd.to_datetime(dict(year=a.year, month=a.month, day=a.day), errors='coerce'); a = a.dropna(subset=['date'])
age = ((a.date - pd.Timestamp('2000-01-06 18:14')).dt.total_seconds() / 86400.0) % 29.530588
a = a[(age < 9.5) | (age > 20.0)]
s = sw.sw_daily(update=False)['f107_81ctr_obs']
a['f'] = s.reindex(a.date.values).values / 100.0
a = a.dropna(subset=['f']); a['t'] = (a.year - 2000.0) / 10.0
a['key'] = a.obs + '|' + a.site.astype(int).astype(str)
a = a[a.groupby('key').year.transform(lambda x: x.max() - x.min()) >= 5]
a['pair_mean'] = a.groupby('key').lmg.transform('mean')
def fit(d, label):
    d = d.copy()
    for c in ('lmg', 'f', 't'): d[c + 'w'] = d[c] - d.groupby('key')[c].transform('mean')
    y = d.lmgw.values; X = np.column_stack([d.fw.values, d.tw.values])
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    rng = np.random.default_rng(7); obs = d.obs.unique(); idx = {o: np.flatnonzero(d.obs.values == o) for o in obs}; bs = []
    for _ in range(500):
        ii = np.concatenate([idx[o] for o in rng.choice(obs, len(obs))])
        bb, *_ = np.linalg.lstsq(X[ii], y[ii], rcond=None); bs.append(bb[0])
    lo, hi = np.percentile(bs, [2.5, 97.5])
    print(f'{label}: periods={len(d)} observers={d.obs.nunique()} pairs={d.key.nunique()} '
          f'coef={b[0]:+.3f} mag per 100 sfu (95% {lo:+.3f} to {hi:+.3f}); year term {b[1]:+.3f} mag/decade; F range {d.f.min()*100:.0f}-{d.f.max()*100:.0f}')
fit(a, 'ALL pairs spanning 5+ years, moon-poor')
fit(a[a.pair_mean >= 6.3], 'DARK pairs (mean limit >= 6.3)')
fit(a[(a.pair_mean >= 5.8) & (a.pair_mean < 6.3)], 'MIDDLE pairs (5.8 to 6.3)')
fit(a[a.pair_mean < 5.8], 'BRIGHT pairs (mean limit < 5.8)')
