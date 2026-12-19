# First look: limiting magnitudes in IMO Visual Meteor Database rate tables shipped with
# old versions of the R package MetFns (GitHub mirror cran/MetFns, tag 1.0, 2014-09-27).
import pyreadr, glob, re, sys
import numpy as np, pandas as pd
base = sys.argv[1]
frames = []
for f in sorted(glob.glob(base + '/rate[0-9][0-9].rda')):
    r = pyreadr.read_r(f); df = r[list(r.keys())[0]]
    yy = int(re.search(r'rate(\d\d)\.rda', f).group(1)); yr = 1900 + yy if yy > 50 else 2000 + yy
    d = pd.DataFrame({'obs': df['IMOcode'].astype(str), 'site': pd.to_numeric(df['sitecode'], errors='coerce'),
                      'lat': pd.to_numeric(df['lat'], errors='coerce'), 'ns': df['NS'].astype(str),
                      'day': pd.to_numeric(df['day'], errors='coerce'), 'month': pd.to_numeric(df['month'], errors='coerce'),
                      'start': pd.to_numeric(df['start'], errors='coerce'), 'lmg': pd.to_numeric(df['lmg'], errors='coerce')})
    d['year'] = yr; frames.append(d)
a = pd.concat(frames, ignore_index=True)
n_raw = len(a)
a = a.dropna(subset=['lmg', 'site', 'day', 'month'])
a = a[(a.lmg >= 2.0) & (a.lmg <= 7.5)]
a = a.drop_duplicates(subset=['obs', 'site', 'year', 'month', 'day', 'start'])
print('rows raw', n_raw, 'count periods kept', len(a), 'years', a.year.min(), '-', a.year.max(), 'n years', a.year.nunique())
print('observers', a.obs.nunique(), 'sites', a.site.nunique())
# crude moon phase: days since a known new moon (2000-01-06 18:14 UT), synodic month 29.530588 d
jd = pd.to_datetime(dict(year=a.year, month=a.month, day=a.day), errors='coerce')
a = a[jd.notna()]; jd = jd[jd.notna()]
age = ((jd - pd.Timestamp('2000-01-06 18:14')).dt.total_seconds() / 86400.0) % 29.530588
a['moon_age'] = age.values
a['dark'] = (a.moon_age < 9.5) | (a.moon_age > 20.0)   # outside roughly +-5 days of full moon
g = a.groupby('year').agg(n=('lmg', 'size'), observers=('obs', 'nunique'), median=('lmg', 'median'), mean=('lmg', 'mean'))
print(g.round(2).to_string())
def ols(y, X):
    X = np.column_stack(X); b, *_ = np.linalg.lstsq(X, y, rcond=None); res = y - X @ b
    return b, res
def slope_cluster(df, fe_cols, extra=None, label=''):
    d = df.copy(); d['t'] = d.year - 2000.0
    cols = ['lmg', 't'] + (extra or [])
    if fe_cols:
        key = d[fe_cols].astype(str).agg('|'.join, axis=1); d['key'] = key
        d = d[d.groupby('key').t.transform(lambda s: s.max() - s.min()) >= 5]
        for c in cols: d[c + '_w'] = d[c] - d.groupby('key')[c].transform('mean')
        y = d['lmg_w'].values; X = [d['t_w'].values] + [d[c + '_w'].values for c in (extra or [])]
    else:
        y = d['lmg'].values; X = [np.ones(len(d)), d['t'].values] + [d[c].values for c in (extra or [])]
    b, res = ols(y, X)
    # bootstrap by observer for an interval on the year slope
    rng = np.random.default_rng(1); obs = d.obs.unique(); idx = {o: np.flatnonzero(d.obs.values == o) for o in obs}
    Xm = np.column_stack(X); k = 0 if fe_cols else 1; bs = []
    for _ in range(300):
        pick = rng.choice(obs, len(obs)); ii = np.concatenate([idx[o] for o in pick])
        bb, *_ = np.linalg.lstsq(Xm[ii], y[ii], rcond=None); bs.append(bb[k])
    lo, hi = np.percentile(bs, [2.5, 97.5])
    print(f'{label}: n={len(d)} observers={d.obs.nunique()} slope={b[k]*10:+.3f} mag/decade (95% {lo*10:+.3f} to {hi*10:+.3f})' + (f' extra={np.round(b[k+1:]*10,3)} per decade' if extra else ''))
    return b[k] * 10, lo * 10, hi * 10, len(d), d.obs.nunique()
first = a.groupby('obs').year.transform('min'); a['tenure'] = a.year - first
for name, df in (('all nights', a), ('moon-poor nights', a[a.dark])):
    print('==', name)
    slope_cluster(df, None, label='A pooled, no controls')
    slope_cluster(df, ['site'], label='B within site')
    slope_cluster(df, ['site'], extra=['tenure'], label='C within site, with years since the observer first reported')
    slope_cluster(df, ['obs', 'site'], label='D within observer at one site')
# how often do two observers share a site and night?
k = a.groupby(['site', 'year', 'month', 'day']).obs.nunique()
print('site-nights', len(k), 'with 2+ observers', int((k >= 2).sum()))
sp = a.groupby(['site', 'year', 'month', 'day', 'obs']).lmg.mean().reset_index()
sp['dev'] = sp.lmg - sp.groupby(['site', 'year', 'month', 'day']).lmg.transform('mean')
m = sp.groupby(['site', 'year', 'month', 'day']).obs.transform('size') >= 2
print('SD of observers around the shared-night mean', round(sp[m].dev.std(), 3))
long = a.groupby(['obs', 'site']).year.agg(lambda s: s.max() - s.min())
print('observer-site pairs spanning 10+ years', int((long >= 10).sum()), '20+ years', int((long >= 20).sum()))
