# Idea 52, second look (29 Dec 2026): two checks that could sink the first look's headline, and one repair.
# WRITTEN BEFORE THE RUN (29 Dec 2026, about 14:45 PT). Run once. Same reports, Moon model and atlas as the first looks.
#
# What was read first: Crumey (2014), arXiv:1405.4209, the body of the paper this time. Its naked-eye law (Eq. 53) is
#   threshold illuminance = F * (6.505e-4 * B**0.25 - 8.461e-4 * B**0.5)**2, B in cd/m2, valid for 1e-5 <= B <= 3.426e-2.
# The two straight lines the first look borrowed are its fits to that curve: slope 0.3834 for skies of 20 to 22 mag/arcsec2 and
# 0.4260 for 21 to 25. A moonlit sky is brighter than 20, where the curve is flatter still (about 0.29 at 19, 0.20 at 18).
# So the first look used a straight line outside the range its author gave for it.
#
# CHECK A, the repair: replace the fixed slope with the full curve (no free slope; the observer's constant absorbs F).
#   Sites are grouped by the 2016 atlas exactly as before. First look, fixed slope: Moon-inferred minus atlas was
#   -0.89, -0.30, +0.05, +0.17, +1.01 from the darkest group to the brightest.
#   Q1 (probability 70%): in the darkest group the gap shrinks by at least 0.2 (a flatter law needs a darker sky for the same fall).
#   Q2 (probability 20%): in the brightest group the gap shrinks by at least 0.2 (the same reasoning says it should grow).
#   Q3 (probability 10%): with the curve, every group is within 0.5 of the atlas.
# CHECK B, the one that can sink it: the first look's dark and bright groups were defined from the same Moon-down reports that the
#   fit then used, so chance alone could make a "dark" pair show a bigger fall. Here each pair's Moon-down periods are put in time
#   order; the odd-numbered ones define the group and are then thrown away; the fit uses the even-numbered ones and all Moon-up periods.
#   Q4 (probability 70%): fixed slope 0.426 as in the first look, dark pairs (held-out Moon-down median >= 6.3) minus bright pairs
#       (< 5.8) is still at least +0.5 mag/arcsec2 with a 95% interval excluding zero. First look: +1.25.
#       If Q4 fails, the first look's 1.25 was made by the grouping, not by the sky.
#   Q5 (probability 50%): the same observer at two or more sites. Each site is placed relative to that observer's own mean held-out
#       Moon-down median: at least 0.15 fainter ("this observer's darker sites") or at least 0.15 brighter. Darker minus brighter is
#       at least +0.3 with the interval excluding zero. This takes the person's eyesight out of the comparison.
# Usage: python3 idea-052-curved-law-second-look.py <MetFns 1.0 data folder> <atlas tile cache folder>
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
SHA = 'afb94a2627325fc0915b66240050d67b95d12a74'; cache = sys.argv[2]; os.makedirs(cache, exist_ok=True); tiles = {}
def tile(tx, ty):
    if (tx, ty) not in tiles:
        p = f'{cache}/binary_tile_{tx}_{ty}.dat.gz'
        if not os.path.exists(p):
            subprocess.run(['curl', '-sS', '-m', '60', '-o', p, f'https://raw.githubusercontent.com/djlorenz/djlorenz.github.io/{SHA}/astronomy/binary_tiles/2016/binary_tile_{tx}_{ty}.dat.gz'], check=False)
        try:
            d = np.frombuffer(gzip.open(p, 'rb').read(), dtype=np.int8).astype(np.int64)
            first = 128 * d[0] + d[1]; body = d[1:].reshape(600, 600).copy()   # body[r][0] is the change in latitude for row r (r >= 1)
            col0 = first + np.concatenate([[0], np.cumsum(body[1:, 0])]); rows = body.copy(); rows[:, 0] = 0
            tiles[(tx, ty)] = col0[:, None] + np.cumsum(rows, axis=1)     # compressed value at [iy-1, ix-1]
        except Exception as e:
            tiles[(tx, ty)] = None
    return tiles[(tx, ty)]
def atlas_cell(lon, lat):
    vals = []
    for dy in np.arange(-0.05, 0.0501, 1 / 120.0):
        for dx in np.arange(-0.05, 0.0501, 1 / 120.0):
            lo = (lon + dx + 180.0) % 360.0; la = lat + dy + 65.0; tx = int(lo // 5) + 1; ty = int(la // 5) + 1
            if not (1 <= ty <= 28): continue
            t = tile(tx, ty)
            if t is None: continue
            ix = int(round(120.0 * (lo - 5.0 * (tx - 1) + 1 / 240.0))); iy = int(round(120.0 * (la - 5.0 * (ty - 1) + 1 / 240.0)))
            if 1 <= ix <= 600 and 1 <= iy <= 600: vals.append(t[iy - 1, ix - 1])
    if not vals: return np.nan
    ratio = (5.0 / 195.0) * (np.exp(0.0195 * np.array(vals, dtype=float)) - 1.0)
    return float(np.median(22.0 - 2.5 * np.log10(1.0 + ratio)))
places = a[['lon', 'lat']].drop_duplicates().copy(); places['atlas'] = [atlas_cell(lo, la) for lo, la in places.itertuples(index=False)]
print('places', len(places), 'with an atlas value', int(places.atlas.notna().sum()), 'tiles read', sum(v is not None for v in tiles.values()), 'tiles missing', sum(v is None for v in tiles.values()))
print('atlas value over places: min %.2f, median %.2f, max %.2f' % (places.atlas.min(), places.atlas.median(), places.atlas.max()))
a = a.merge(places, on=['lon', 'lat'], how='left'); a = a[a.atlas.notna()].copy()
NL = 3.183e-6
def m0(Bnl):
    B = np.clip(Bnl * NL, 1e-5, 3.426e-2)
    return -2.5 * np.log10((6.505e-4 * B ** 0.25 - 8.461e-4 * B ** 0.5) ** 2)
def infer(df, law, label, reps=300, quiet=False):
    d = df.copy(); d['yw'] = d.lmg - d.groupby('pair').lmg.transform('mean')
    codes, obs = pd.factorize(d.obs); S = np.zeros((len(obs), len(grid)))
    for j, mu in enumerate(grid):
        Bd = 34.08 * np.exp(20.7233 - 0.92104 * mu)
        x = m0(Bd + d.B.values) if law == 'curve' else -0.426 * 2.5 * np.log10(1 + d.B.values / Bd)
        xw = x - pd.Series(x, index=d.index).groupby(d.pair).transform('mean').values
        S[:, j] = np.bincount(codes, weights=(d.yw.values - xw) ** 2, minlength=len(obs))
    best = grid[S.sum(0).argmin()]; rng = np.random.default_rng(1)
    bs = np.array([grid[S[rng.integers(0, len(obs), len(obs))].sum(0).argmin()] for _ in range(reps)])
    if not quiet: print(f'{label}: {best:.2f} (95% {np.percentile(bs,2.5):.2f} to {np.percentile(bs,97.5):.2f}) | periods {len(d)}, Moon-up {int((d.B>0).sum())}, observers {len(obs)}')
    return best, bs
print('slope of the curve (mag per mag/arcsec2) at 22, 21, 20, 19, 18:', ' '.join('%.2f' % ((m0(34.08*np.exp(20.7233-0.92104*(m-0.05))) - m0(34.08*np.exp(20.7233-0.92104*(m+0.05)))) / -0.1) for m in (22, 21, 20, 19, 18)))
print('== CHECK A: fixed slope against the full curve, sites grouped by the atlas')
aa = a[a.atlas.notna()].copy()
bins = [('>= 21.8', 21.8, 99), ('21.5-21.8', 21.5, 21.8), ('21.0-21.5', 21.0, 21.5), ('20.0-21.0', 20.0, 21.0), ('< 20.0', 0, 20.0)]
gf, gc = [], []
for lab, lo, hi in bins:
    d = aa[(aa.atlas >= lo) & (aa.atlas < hi)]; at = d.atlas.median()
    bf, _ = infer(d, 'line', f'atlas {lab} (median {at:.2f}), fixed slope 0.426')
    bc, _ = infer(d, 'curve', f'atlas {lab} (median {at:.2f}), full curve')
    gf.append(bf - at); gc.append(bc - at)
print('Moon-inferred minus atlas, fixed slope:', ' '.join(f'{x:+.2f}' for x in gf))
print('Moon-inferred minus atlas, full curve :', ' '.join(f'{x:+.2f}' for x in gc))
print('Q1 darkest group gap shrinks by at least 0.2:', 'MET' if abs(gf[0]) - abs(gc[0]) >= 0.2 else 'NOT MET', f'({abs(gf[0]):.2f} to {abs(gc[0]):.2f})')
print('Q2 brightest group gap shrinks by at least 0.2:', 'MET' if abs(gf[-1]) - abs(gc[-1]) >= 0.2 else 'NOT MET', f'({abs(gf[-1]):.2f} to {abs(gc[-1]):.2f})')
print('Q3 every group within 0.5 with the curve:', 'MET' if all(abs(x) <= 0.5 for x in gc) else 'NOT MET')
print('== CHECK B: groups defined from held-out Moon-down periods')
dn = a[a.maltd < -5].sort_values(['pair', 't']).copy(); dn['k'] = dn.groupby('pair').cumcount()
hold = dn[dn.k % 2 == 0]; keep = dn[dn.k % 2 == 1]
hmed = hold.groupby('pair').lmg.median()
b = pd.concat([keep.drop(columns='k'), a[a.maltd > 0]], ignore_index=True); b['hmed'] = b.pair.map(hmed); b = b[b.hmed.notna()].copy()
print('pairs with a held-out Moon-down median:', b.pair.nunique(), '| periods kept for the fit:', len(b), '| held-out periods thrown away:', len(hold))
for law in ('line', 'curve'):
    nm = 'fixed slope 0.426' if law == 'line' else 'full curve'
    bd, sd = infer(b[b.hmed >= 6.3], law, f'dark pairs (held-out median >= 6.3), {nm}')
    bb, sb = infer(b[b.hmed < 5.8], law, f'bright pairs (held-out median < 5.8), {nm}')
    lo, hi = np.percentile(sd - sb, [2.5, 97.5]); print(f'dark minus bright, {nm}: {bd-bb:+.2f} (95% {lo:+.2f} to {hi:+.2f})')
    if law == 'line': print('Q4 (at least +0.5, interval excludes zero):', 'MET' if (bd - bb >= 0.5 and lo > 0) else 'NOT MET')
pm = b.groupby('pair').agg(obs=('obs', 'first'), hmed=('hmed', 'first')); n = pm.groupby('obs').hmed.transform('size')
pm = pm[n >= 2].copy(); pm['rel'] = pm.hmed - pm.groupby('obs').hmed.transform('mean'); b['rel'] = b.pair.map(pm.rel)
print('observers with two or more sites:', pm.obs.nunique(), '| their observer-site pairs:', len(pm))
for law in ('line', 'curve'):
    nm = 'fixed slope 0.426' if law == 'line' else 'full curve'
    bd, sd = infer(b[b.rel >= 0.15], law, f"same observer, their darker sites (rel >= +0.15), {nm}")
    bb, sb = infer(b[b.rel <= -0.15], law, f"same observer, their brighter sites (rel <= -0.15), {nm}")
    lo, hi = np.percentile(sd - sb, [2.5, 97.5]); print(f'darker minus brighter, same observers, {nm}: {bd-bb:+.2f} (95% {lo:+.2f} to {hi:+.2f})')
    if law == 'line': print('Q5 (at least +0.3, interval excludes zero):', 'MET' if (bd - bb >= 0.3 and lo > 0) else 'NOT MET')
print('held-out Moon-down median limit, darker and brighter sites of the same observers: %.2f and %.2f' % (pm[pm.rel >= 0.15].hmed.median(), pm[pm.rel <= -0.15].hmed.median()))
