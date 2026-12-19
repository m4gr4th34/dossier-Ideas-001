# Idea 52 first test: does moonlight show up in meteor observers' limiting magnitudes, and by how much?
# Data: IMO Visual Meteor Database rate tables 1984-2011 shipped with the R package MetFns 1.0 (GitHub mirror cran/MetFns).
# WRITTEN BEFORE THE RUN (19 Dec 2026, about 14:10 PT). Run once.
# Note: the first run stopped at its last print line because of a typo in a format string; the typo was fixed and the script run again. No number changed.
# Night periods only (Sun lower than -12 degrees at mid-period). Within observer-at-site pairs (fixed effects).
# P1 (pass mark): periods with a bright Moon up (altitude > 10 deg, more than half lit) have a reported limit at least
#     0.30 mag brighter (lower) than periods with the Moon down (altitude < -5 deg), 95% interval excluding zero.
# P2: with the Moon up, the limit falls step by step across four bins of lit fraction (0-25, 25-50, 50-75, 75-100%).
# P3: 'gain' = fall in reported limit per mag/arcsec2 of sky brightening predicted by the Krisciunas & Schaefer (1991)
#     moonlight model (as coded in desihub/specsim), assuming a dark sky of 21.0 mag/arcsec2 and extinction 0.25 mag/airmass,
#     at the recorded field centre when given, else at the zenith. Published contrast-threshold relations imply about 0.38-0.43.
#     Gain between 0.2 and 0.6 is called photometer-like; below 0.1, insensitive.
# The Moon is a signal observers know about, so this measures response, not honesty; the blind test was the solar cycle (idea 50).
import pyreadr, glob, re, sys, math
import numpy as np, pandas as pd, ephem
base = sys.argv[1]
fr = []
for f in sorted(glob.glob(base + '/rate[0-9][0-9].rda')):
    r = pyreadr.read_r(f); df = r[list(r.keys())[0]]
    yy = int(re.search(r'rate(\d\d)\.rda', f).group(1)); yr = 1900 + yy if yy > 50 else 2000 + yy
    num = lambda c: pd.to_numeric(df[c], errors='coerce')
    d = pd.DataFrame({'obs': df['IMOcode'].astype(str), 'site': num('sitecode'), 'lon': num('long'), 'ew': df['EW'].astype(str),
                      'lat': num('lat'), 'ns': df['NS'].astype(str), 'day': num('day'), 'month': num('month'),
                      'start': num('start'), 'stop': num('stop'), 'lmg': num('lmg'), 'fra': num('fovRA'), 'fdec': num('fovDEC')})
    d['year'] = yr; fr.append(d)
a = pd.concat(fr, ignore_index=True)
a = a.dropna(subset=['lmg', 'site', 'day', 'month', 'start', 'stop', 'lon', 'lat'])
a = a[(a.lmg >= 2.0) & (a.lmg <= 7.5)].drop_duplicates(subset=['obs', 'site', 'year', 'month', 'day', 'start'])
a['lon'] = np.where(a.ew.str.upper().str.startswith('W'), -a.lon, a.lon); a['lat'] = np.where(a.ns.str.upper().str.startswith('S'), -a.lat, a.lat)
h0 = (a.start // 100) + (a.start % 100) / 60.0; h1 = (a.stop // 100) + (a.stop % 100) / 60.0
a['mid'] = h0 + ((h1 - h0) % 24) / 2.0
t0 = pd.to_datetime(dict(year=a.year, month=a.month, day=a.day), errors='coerce'); a = a[t0.notna()]; t0 = t0[t0.notna()]
a['t'] = t0 + pd.to_timedelta(a.mid, unit='h')
print('count periods with place and time', len(a))
ob = ephem.Observer(); ob.pressure = 0; moon = ephem.Moon(); sun = ephem.Sun()
key = a[['lon', 'lat', 't']].drop_duplicates(); out = []
for lon, lat, t in key.itertuples(index=False):
    ob.lon = str(lon); ob.lat = str(lat); ob.date = ephem.Date(t.to_pydatetime())
    moon.compute(ob); sun.compute(ob)
    out.append((float(moon.alt), float(moon.az), moon.phase / 100.0, float(sun.alt), float(ob.sidereal_time())))
k = pd.DataFrame(out, columns=['malt', 'maz', 'lit', 'salt', 'lst'], index=key.index)
key = pd.concat([key, k], axis=1); a = a.merge(key, on=['lon', 'lat', 't'], how='left')
D = math.degrees
print('Sun below -12 deg at mid-period: %.1f%% of periods; below 0 deg: %.1f%%' % (100 * (a.salt < math.radians(-12)).mean(), 100 * (a.salt < 0).mean()))
a = a[a.salt < math.radians(-12)].copy()
a['maltd'] = np.degrees(a.malt)
# field centre altitude and separation from the Moon (zenith if no field recorded)
has = a.fra.notna() & a.fdec.notna() & (a.fdec.abs() <= 90) & (a.fra >= 0) & (a.fra <= 360)
lat = np.radians(a.lat.values); ha = a.lst.values - np.radians(a.fra.fillna(0).values); dec = np.radians(a.fdec.fillna(0).values)
falt = np.arcsin(np.clip(np.sin(lat) * np.sin(dec) + np.cos(lat) * np.cos(dec) * np.cos(ha), -1, 1))
faz = np.arctan2(-np.cos(dec) * np.sin(ha), np.sin(dec) * np.cos(lat) - np.cos(dec) * np.sin(lat) * np.cos(ha))
use = has.values & (falt > np.radians(20))
falt = np.where(use, falt, np.pi / 2); faz = np.where(use, faz, 0.0)
sep = np.arccos(np.clip(np.sin(falt) * np.sin(a.malt.values) + np.cos(falt) * np.cos(a.malt.values) * np.cos(faz - a.maz.values), -1, 1))
a['field'] = use
def ks_dmu(mu_dark, kext=0.25):
    alpha = np.degrees(np.arccos(np.clip(2 * a.lit.values - 1, -1, 1)))
    Istar = 10 ** (-0.4 * (3.84 + 0.026 * alpha + 4e-9 * alpha ** 4))
    rho = np.degrees(sep); fs = 10 ** 5.36 * (1.06 + np.cos(sep) ** 2) + 10 ** (6.15 - rho / 40.0)
    Xo = (1 - 0.96 * np.sin(np.pi / 2 - falt) ** 2) ** -0.5; Xm = (1 - 0.96 * np.sin(np.pi / 2 - a.malt.values) ** 2) ** -0.5
    B = fs * Istar * 10 ** (-0.4 * kext * Xm) * (1 - 10 ** (-0.4 * kext * Xo)); B = np.where(a.malt.values > 0, B, 0.0)
    B0 = 34.08 * np.exp(20.7233 - 0.92104 * mu_dark)
    return 2.5 * np.log10(1 + B / B0)
a['pair'] = a.obs + '|' + a.site.astype(int).astype(str)
def fe(df, ycol, xcols, label, reps=300):
    d = df.copy()
    for c in [ycol] + xcols: d[c + '_w'] = d[c] - d.groupby('pair')[c].transform('mean')
    y = d[ycol + '_w'].values; X = d[[c + '_w' for c in xcols]].values
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    rng = np.random.default_rng(1); obs = d.obs.unique(); codes = pd.factorize(d.obs)[0]; order = np.argsort(codes, kind='stable')
    starts = np.searchsorted(codes[order], np.arange(len(obs))); ends = np.append(starts[1:], len(codes)); bs = []
    for _ in range(reps):
        pick = rng.integers(0, len(obs), len(obs)); ii = np.concatenate([order[starts[p]:ends[p]] for p in pick])
        bb, *_ = np.linalg.lstsq(X[ii], y[ii], rcond=None); bs.append(bb)
    lo, hi = np.percentile(np.array(bs), [2.5, 97.5], axis=0)
    for c, v, l, h in zip(xcols, b, lo, hi): print(f'{label} | {c}: {v:+.3f} (95% {l:+.3f} to {h:+.3f})')
    print(f'{label} | periods {len(d)}, observers {d.obs.nunique()}, pairs {d.pair.nunique()}')
    return b, lo, hi
print('night periods', len(a), 'with a usable recorded field centre', int(a.field.sum()))
down = a.maltd < -5; up = a.maltd > 10
print('Moon down', int(down.sum()), 'Moon up >10 deg', int(up.sum()), 'of which more than half lit', int((up & (a.lit > 0.5)).sum()))
print('raw medians: Moon down %.2f ; bright Moon up %.2f' % (a[down].lmg.median(), a[up & (a.lit > 0.5)].lmg.median()))
print('== P1')
p1 = a[down | (up & (a.lit > 0.5))].copy(); p1['bright_moon_up'] = (p1.maltd > 10).astype(float)
b1, lo1, hi1 = fe(p1, 'lmg', ['bright_moon_up'], 'P1')
print('P1 pass mark (<= -0.30 and interval excludes zero):', 'MET' if (b1[0] <= -0.30 and hi1[0] < 0) else 'NOT MET')
print('== P2')
p2 = a[down | up].copy(); names = []
for i, (l, h) in enumerate([(0, .25), (.25, .5), (.5, .75), (.75, 1.01)]):
    n = f'up_lit_{int(l*100)}_{min(int(h*100),100)}'; p2[n] = ((p2.maltd > 10) & (p2.lit >= l) & (p2.lit < h)).astype(float); names.append(n)
    print(n, 'periods', int(p2[n].sum()))
b2, lo2, hi2 = fe(p2, 'lmg', names, 'P2')
print('P2 step-by-step fall:', 'MET' if all(b2[i] > b2[i + 1] for i in range(3)) else 'NOT MET')
print('== P3 gain')
res = {}
for mu in (21.0, 20.5, 21.5):
    a['dmu'] = ks_dmu(mu)
    if mu == 21.0: print('predicted brightening, Moon-up periods: median %.2f, 90th percentile %.2f mag/arcsec2' % (a[a.maltd > 0].dmu.median(), a[a.maltd > 0].dmu.quantile(.9)))
    b3, lo3, hi3 = fe(a, 'lmg', ['dmu'], f'P3 dark sky {mu}', reps=300 if mu == 21.0 else 100); res[mu] = (-b3[0], -hi3[0], -lo3[0])
a['dmu'] = ks_dmu(21.0)
fe(a[a.field | (a.maltd < 0)], 'lmg', ['dmu'], 'P3 only periods with a recorded field centre (or Moon down)', reps=100)
g, glo, ghi = res[21.0]
print('gain %.3f (%.3f to %.3f):' % (g, glo, ghi), 'photometer-like' if 0.2 <= g <= 0.6 else ('insensitive' if g < 0.1 else 'between'))
# what the idea-49 trends would mean in sky brightness at this gain (trend numbers copied from idea 49's printed output)
for lab, t, tl, th in (('idea 49, observer at one site, all nights', -0.020, -0.077, 0.027), ('idea 49, observer at one site, moon-poor nights', 0.030, -0.030, 0.080)):
    conv = lambda x: (10 ** (-0.4 * (x / g) / 10.0) - 1) * 100
    print(f'{lab}: {t:+.3f} mag/decade -> sky brightness {conv(t):+.2f} % per year (from {conv(th):+.2f} to {conv(tl):+.2f}), gain uncertainty not included')
print('for scale: a sky brightening of 9.6 percent per year would lower the limit by {:.2f} mag per decade at this gain'.format(g * 2.5 * math.log10(1.096 ** 10)))
