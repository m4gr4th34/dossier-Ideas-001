# Idea 82, first look (29 Dec 2026): does the Moon give the exponent in the meteor watchers' standard correction for sky conditions?
# WRITTEN BEFORE THE RUN (29 Dec 2026, about 16:15 PT). Run once. Data: the same visual meteor tables as idea 52 (MetFns 1.0, 1984-2011).
# Meteor watchers correct a count for the sky by multiplying it by r ** (6.5 - limit), where "limit" is the faintest star the watcher
# reports and r, the population index, says how many more meteors there are for each magnitude fainter. For sporadic meteors r is
# taken to be about 3. If that is right, a watcher's sporadic count per hour should fall by a factor r for each magnitude of limit lost.
# Two ways to read r off the reports, both inside observer-site pairs, with the hour of the night and the month held fixed:
#   PLAIN: count against the limit the watcher wrote down, whatever made it change (haze, tiredness, twilight, the Moon).
#   MOON : count against the fall in the limit that the Moon model and the vision curve predict for that hour (dark sky 21.3
#          mag/arcsec2, the all-pairs reading of idea 52), scaled by how much the written limit actually moves per predicted magnitude.
# A written limit is a noisy reading. Noise in it should weaken the PLAIN estimate and leave the MOON one alone.
#   P1 (probability 85%): PLAIN r lies between 2.0 and 4.0.
#   P2 (probability 55%): PLAIN r lies between 2.5 and 3.5.
#   P3 (probability 60%): the written limit moves 0.8 to 1.2 magnitudes for each magnitude the Moon model predicts.
#   P4 (probability 70%): MOON r is larger than PLAIN r.
#   P5 (probability 50%): MOON r lies between 2.0 and 4.0.
# Model: sporadic count ~ Poisson(exposure * exp(pair constant + b * x + hour-of-night and month terms)), exposure = effective hours
# divided by the cloud factor; the pair constants are profiled out. r = exp(b). Intervals: 80 resamplings of observers.
# Note: the first attempt stopped at a naming slip (a column called T) before any result was printed; this is the first run that produced numbers.
# Usage: python3 idea-082-moon-and-the-meteor-law.py <MetFns 1.0 data folder>
import gzip, os, subprocess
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
                      'start': num('start'), 'stop': num('stop'), 'lmg': num('lmg'), 'fra': num('fovRA'), 'fdec': num('fovDEC'), 'spo': num('SPO'), 'teff': num('Teff'), 'cf': num('F')})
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

from scipy.optimize import minimize
NL = 3.183e-6
def m0(Bnl):
    B = np.clip(Bnl * NL, 1e-5, 3.426e-2)
    return -2.5 * np.log10((6.505e-4 * B ** 0.25 - 8.461e-4 * B ** 0.5) ** 2)
Bd = 34.08 * np.exp(20.7233 - 0.92104 * 21.3); a['z'] = m0(Bd + a.B.values) - m0(Bd)                    # predicted change in the limit: 0 with the Moon down, negative with it up
a['cf'] = a.cf.fillna(1.0); a = a[a.spo.notna() & (a.spo >= 0) & a.teff.between(0.1, 3.0) & a.cf.between(1.0, 2.0)].copy(); a['expo'] = a.teff / a.cf
loc = (a.mid + a.lon / 15.0) % 24; a['hb'] = (((loc - 12) % 24) // 2).astype(int)                           # two-hour blocks of local solar time, counted from noon
print('periods used', len(a), '| observers', a.obs.nunique(), '| pairs', a.pair.nunique(), '| sporadic meteors', int(a.spo.sum()), '| hours', round(a.expo.sum()))
up = a[a.z < -0.5]; dn = a[a.B == 0]
print('sporadic meteors per hour, raw: Moon down %.2f (median limit %.2f) | predicted loss over half a magnitude %.2f (median limit %.2f)' % (dn.spo.sum() / dn.expo.sum(), dn.lmg.median(), up.spo.sum() / up.expo.sum(), up.lmg.median()))
D = pd.get_dummies(a.hb, prefix='h', drop_first=True).values.astype(float); M = pd.get_dummies(a.month.astype(int), prefix='m', drop_first=True).values.astype(float); ctl = np.hstack([D, M])
pc, _ = pd.factorize(a.pair); oc, on = pd.factorize(a.obs); y = a.spo.values.astype(float); T = a['expo'].values; npair = pc.max() + 1
def fit(x, wt, b0=None):
    X = np.column_stack([x, ctl]); yw = y * wt; Tw = T * wt; Yp = np.bincount(pc, weights=yw, minlength=npair); Xty = X.T @ yw
    def f(b):
        eta = X @ b; w = Tw * np.exp(eta); S = np.bincount(pc, weights=w, minlength=npair); ok = Yp > 0
        return -(yw @ eta - (Yp[ok] * np.log(S[ok])).sum()), -(Xty - X.T @ (w * np.where(S[pc] > 0, Yp[pc] / np.maximum(S[pc], 1e-300), 0.0)))
    r_ = minimize(f, np.zeros(X.shape[1]) if b0 is None else b0, jac=True, method='L-BFGS-B'); return r_.x
def first_stage(wt):
    X = np.column_stack([a.z.values, ctl]); Y = a.lmg.values; sw = np.bincount(pc, weights=wt, minlength=npair)
    dm = lambda v: v - (np.bincount(pc, weights=v * wt, minlength=npair) / np.maximum(sw, 1e-12))[pc]
    Xd = np.column_stack([dm(X[:, j]) for j in range(X.shape[1])]) * np.sqrt(wt)[:, None]; Yd = dm(Y) * np.sqrt(wt); return np.linalg.lstsq(Xd, Yd, rcond=None)[0][0]
one = np.ones(len(a)); bp = fit(a.lmg.values, one); bz = fit(a.z.values, one); fs = first_stage(one)
rng = np.random.default_rng(82); R = []
for k in range(80):
    wt = np.bincount(rng.integers(0, len(on), len(on)), minlength=len(on)).astype(float)[oc]
    R.append((np.exp(fit(a.lmg.values, wt, bp)[0]), first_stage(wt), fit(a.z.values, wt, bz)[0]))
R = np.array(R); rp = np.exp(bp[0]); rm = np.exp(bz[0] / fs); Rm = np.exp(R[:, 2] / R[:, 1]); q = lambda v: tuple(np.percentile(v, [2.5, 97.5]))
print('PLAIN r = %.2f (95%% %.2f to %.2f)' % ((rp,) + q(R[:, 0])))
print('written limit per predicted magnitude of moonlight loss = %.2f (95%% %.2f to %.2f)' % ((fs,) + q(R[:, 1])))
print('count against predicted loss alone: factor %.2f per predicted magnitude' % np.exp(bz[0]))
print('MOON r = %.2f (95%% %.2f to %.2f)' % ((rm,) + q(Rm)))
print('MOON r / PLAIN r = %.2f (95%% %.2f to %.2f)' % ((rm / rp,) + q(Rm / R[:, 0])))
print('P1 PLAIN r in 2.0-4.0:', 'MET' if 2.0 <= rp <= 4.0 else 'NOT MET'); print('P2 PLAIN r in 2.5-3.5:', 'MET' if 2.5 <= rp <= 3.5 else 'NOT MET')
print('P3 written limit moves 0.8-1.2 per predicted magnitude:', 'MET' if 0.8 <= fs <= 1.2 else 'NOT MET')
print('P4 MOON r larger than PLAIN r:', 'MET' if rm > rp else 'NOT MET'); print('P5 MOON r in 2.0-4.0:', 'MET' if 2.0 <= rm <= 4.0 else 'NOT MET')
