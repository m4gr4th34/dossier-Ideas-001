# Idea 82, a described table (29 Dec 2026, about 16:53 PT): the share of sporadic meteors still counted, by how much limit the Moon takes.
# NO PREDICTION: this is the picture behind the first look's single factor, made so that the fall can be shown as points and not
# only as a fitted curve. Same tables, filters, Moon model, vision curve, controls and observer-site constants as the first look.
# Moon-up periods are put in bins of predicted loss of limit; each bin gets its own term in the same count model; the share is the
# bin's count relative to Moon-down periods of the same watcher at the same site, hour of night and month. Run once.
# Usage: python3 idea-082-binned-described.py <MetFns 1.0 data folder>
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

from scipy.optimize import minimize
def setup(df):
    D = pd.get_dummies(df.hb, prefix='h', drop_first=True).values.astype(float); M = pd.get_dummies(df.month.astype(int), prefix='m', drop_first=True).values.astype(float)
    pc, _ = pd.factorize(df.pair); oc, on = pd.factorize(df.obs); return dict(ctl=np.hstack([D, M]), pc=pc, oc=oc, no=len(on), y=df.spo.values.astype(float), T=df.expo.values, n=pc.max() + 1, df=df)
def fit(S, x, wt, b0=None):
    X = np.column_stack([x, S['ctl']]); yw = S['y'] * wt; Tw = S['T'] * wt; pc = S['pc']; Yp = np.bincount(pc, weights=yw, minlength=S['n']); Xty = X.T @ yw
    def f(b):
        eta = X @ b; w = Tw * np.exp(eta); Sp = np.bincount(pc, weights=w, minlength=S['n']); ok = Yp > 0
        return -(yw @ eta - (Yp[ok] * np.log(Sp[ok])).sum()), -(Xty - X.T @ (w * np.where(Sp[pc] > 0, Yp[pc] / np.maximum(Sp[pc], 1e-300), 0.0)))
    return minimize(f, np.zeros(X.shape[1]) if b0 is None else b0, jac=True, method='L-BFGS-B').x
def first_stage(S, wt):
    pc = S['pc']; X = np.column_stack([S['df'].z.values, S['ctl']]); Y = S['df'].lmg.values; sw = np.bincount(pc, weights=wt, minlength=S['n'])
    dm = lambda v: v - (np.bincount(pc, weights=v * wt, minlength=S['n']) / np.maximum(sw, 1e-12))[pc]
    Xd = np.column_stack([dm(X[:, j]) for j in range(X.shape[1])]) * np.sqrt(wt)[:, None]; return np.linalg.lstsq(Xd, dm(Y) * np.sqrt(wt), rcond=None)[0][0]

edges = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.3, 9.0]; loss = -a.z.values; up = a.B.values > 0; S = setup(a); cols = []; info = []
for lo, hi in zip(edges[:-1], edges[1:]):
    m = up & (loss > lo) & (loss <= hi); cols.append(m.astype(float)); info.append((lo, hi, int(m.sum()), float(loss[m].mean()) if m.any() else float('nan')))
X = np.column_stack(cols); one = np.ones(len(a)); b = fit(S, X, one); rng = np.random.default_rng(82); R = []
for k in range(40):
    wt = np.bincount(rng.integers(0, S['no'], S['no']), minlength=S['no']).astype(float)[S['oc']]; R.append(np.exp(fit(S, X, wt, b)[:len(cols)]))
R = np.array(R)
print('predicted loss of limit (mag) | periods | mean loss | share of meteors still counted (95%) | share a factor of 2.35 gives | share a factor of 3 gives')
for j, (lo, hi, n_, ml) in enumerate(info):
    print('%.1f to %s | %d | %.2f | %.3f (%.3f to %.3f) | %.3f | %.3f' % (lo, ('%.1f' % hi) if hi < 9 else 'more', n_, ml, math.exp(b[j]), np.percentile(R[:, j], 2.5), np.percentile(R[:, j], 97.5), 2.35 ** -(0.97 * ml), 3.0 ** -(0.97 * ml)))
