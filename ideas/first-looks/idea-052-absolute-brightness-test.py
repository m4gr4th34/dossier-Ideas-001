# Idea 52 second test: can moonlight give the ABSOLUTE brightness of the moonless sky at observers' sites?
# Same data and Moon model as idea-052-moonlight-test.py. WRITTEN BEFORE THE RUN (19 Dec 2026, about 14:25 PT). Run once.
# Model: reported limit = pair constant - g * 2.5 log10(1 + B_moon / B_dark). B_moon comes from the Moon model in absolute units,
# so with g fixed from published contrast-threshold relations (0.426 or 0.3834), the response curve fixes B_dark, with no
# calibration of any observer. Grid search over the dark-sky brightness mu_dark (18.5 to 23.5 mag/arcsec2, step 0.05).
# P4: with g = 0.426, the common mu_dark comes out between 20.0 and 22.0 mag/arcsec2.
# P5 (the test that matters): observer-site pairs whose Moon-DOWN median limit is 6.3 or fainter come out at least
#     0.5 mag/arcsec2 darker than pairs whose Moon-down median is below 5.8, 95% interval of the difference excluding zero.
#     (Groups are defined from Moon-down periods only; mu_dark is inferred from how the limit falls when the Moon is up.)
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
alpha = np.degrees(np.arccos(np.clip(2 * a.lit.values - 1, -1, 1)))
Istar = 10 ** (-0.4 * (3.84 + 0.026 * alpha + 4e-9 * alpha ** 4)); rho = np.degrees(sep)
fs = 10 ** 5.36 * (1.06 + np.cos(sep) ** 2) + 10 ** (6.15 - rho / 40.0)
Xo = (1 - 0.96 * np.sin(np.pi / 2 - falt) ** 2) ** -0.5; Xm = (1 - 0.96 * np.sin(np.pi / 2 - a.malt.values) ** 2) ** -0.5
a['B'] = np.where(a.malt.values > 0, fs * Istar * 10 ** (-0.4 * 0.25 * Xm) * (1 - 10 ** (-0.4 * 0.25 * Xo)), 0.0)
a = a[(a.maltd < -5) | (a.maltd > 0)].copy()
med = a[a.maltd < -5].groupby('pair').lmg.median(); a['dmed'] = a.pair.map(med)
grid = np.round(np.arange(18.5, 23.5001, 0.05), 2)
def infer(df, g, label, reps=200):
    d = df.copy(); d['yw'] = d.lmg - d.groupby('pair').lmg.transform('mean')
    codes, obs = pd.factorize(d.obs); S = np.zeros((len(obs), len(grid)))
    for j, mu in enumerate(grid):
        x = 2.5 * np.log10(1 + d.B.values / (34.08 * np.exp(20.7233 - 0.92104 * mu)))
        xw = x - pd.Series(x, index=d.index).groupby(d.pair).transform('mean').values
        S[:, j] = np.bincount(codes, weights=(d.yw.values + g * xw) ** 2, minlength=len(obs))
    best = grid[S.sum(0).argmin()]; rng = np.random.default_rng(1)
    bs = np.array([grid[S[rng.integers(0, len(obs), len(obs))].sum(0).argmin()] for _ in range(reps)])
    print(f'{label}: mu_dark {best:.2f} (95% {np.percentile(bs,2.5):.2f} to {np.percentile(bs,97.5):.2f}) mag/arcsec2; periods {len(d)}, Moon-up periods {int((d.B>0).sum())}, observers {len(obs)}')
    return best, bs
print('== P4')
for g in (0.426, 0.3834):
    b, _ = infer(a, g, f'all pairs, g={g}')
    if g == 0.426: print('P4 (20.0 to 22.0):', 'MET' if 20.0 <= b <= 22.0 else 'NOT MET')
print('== P5')
for g in (0.426, 0.3834):
    bd, sd = infer(a[a.dmed >= 6.3], g, f'dark pairs (Moon-down median >= 6.3), g={g}')
    bm, sm = infer(a[(a.dmed >= 5.8) & (a.dmed < 6.3)], g, f'middle pairs, g={g}')
    bb, sb = infer(a[a.dmed < 5.8], g, f'bright pairs (Moon-down median < 5.8), g={g}')
    diff = sd - sb; lo, hi = np.percentile(diff, [2.5, 97.5])
    print(f'dark minus bright, g={g}: {bd-bb:+.2f} (95% {lo:+.2f} to {hi:+.2f}) mag/arcsec2')
    if g == 0.426: print('P5 (at least +0.5, interval excludes zero):', 'MET' if (bd - bb >= 0.5 and lo > 0) else 'NOT MET')
print('Moon-down median limit by group: dark %.2f, middle %.2f, bright %.2f' % (a[(a.dmed>=6.3)&(a.maltd<-5)].lmg.median(), a[(a.dmed>=5.8)&(a.dmed<6.3)&(a.maltd<-5)].lmg.median(), a[(a.dmed<5.8)&(a.maltd<-5)].lmg.median()))
