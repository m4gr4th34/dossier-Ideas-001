# Idea 52, fourth look (29 Dec 2026): how far from the recorded spot would the watchers have had to stand for the map to agree?
# WRITTEN BEFORE THE RUN (29 Dec 2026, about 14:58 PT). Run once. Same reports, Moon model, atlas and vision curve as the third look.
# Re-reading the dossier's own record: a follow-up of 19 Dec (idea-053-darkest-point-follow-up) already gave each place the DARKEST
# atlas point in its 0.1-degree square, with the fixed slope, and the gap at the brightest places only fell from 1.01 to 0.88.
# So "they stood in the darkest corner of their square" had been tested once and had not closed the gap. Here it is asked with the
# full curve and with wider circles. Groups are the same five atlas groups (by the median of each place's square). The reading of a
# group does not change; only the atlas value it is compared with changes: the darkest atlas point within a distance of each place.
#   T1 (probability 90%): darkest point in the recorded square (0.05 degrees each way): the brightest group's gap stays above 1.0.
#   T2 (probability 55%): darkest point within 0.15 degrees (about 17 km) each way: the gap is still above 0.5.
#   T3 (probability 40%): darkest point within 0.30 degrees (about 33 km) each way: the gap is still above 0.5.
# Usage: python3 idea-052-how-far-fourth-look.py <MetFns 1.0 data folder> <atlas tile cache folder>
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
a['fsI'] = np.where(a.malt.values > 0, fs * Istar, 0.0); a['Xo'] = Xo; a['Xm'] = Xm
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
def infer(df):
    d = df.copy(); d['yw'] = d.lmg - d.groupby('pair').lmg.transform('mean'); S = np.zeros(len(grid))
    for j, mu in enumerate(grid):
        x = m0(34.08 * np.exp(20.7233 - 0.92104 * mu) + d.B.values); xw = x - pd.Series(x, index=d.index).groupby(d.pair).transform('mean').values; S[j] = ((d.yw.values - xw) ** 2).sum()
    return grid[S.argmin()]
def darkest(lon, lat, rad, step):
    best = -1.0
    for dy in np.arange(-rad, rad + 1e-9, step):
        for dx in np.arange(-rad, rad + 1e-9, step):
            lo = (lon + dx + 180.0) % 360.0; la = lat + dy + 65.0; tx = int(lo // 5) + 1; ty = int(la // 5) + 1
            if not (1 <= ty <= 28): continue
            tl = tile(tx, ty)
            if tl is None: continue
            ix = int(round(120.0 * (lo - 5.0 * (tx - 1) + 1 / 240.0))); iy = int(round(120.0 * (la - 5.0 * (ty - 1) + 1 / 240.0)))
            if 1 <= ix <= 600 and 1 <= iy <= 600:
                v = 22.0 - 2.5 * math.log10(1.0 + (5.0 / 195.0) * (math.exp(0.0195 * float(tl[iy - 1, ix - 1])) - 1.0)); best = max(best, v)
    return best if best > 0 else np.nan
br = a[a.atlas < 20.0].copy(); dk = a[a.atlas >= 21.8].copy(); rb = infer(br); rd = infer(dk)
print('brightest atlas group: reading with the full curve %.2f, atlas (median of the square) %.2f, gap %+.2f | places %d' % (rb, br.atlas.median(), rb - br.atlas.median(), br[['lon', 'lat']].drop_duplicates().shape[0]))
print('darkest atlas group  : reading with the full curve %.2f, atlas (median of the square) %.2f, gap %+.2f' % (rd, dk.atlas.median(), rd - dk.atlas.median()))
pl = br[['lon', 'lat']].drop_duplicates().copy(); gaps = {}
for rad, step, km in ((0.05, 1 / 120.0, 6), (0.15, 1 / 40.0, 17), (0.30, 1 / 40.0, 33)):
    pl['dv'] = [darkest(lo, la, rad, step) for lo, la in pl.itertuples(index=False)]; v = br.merge(pl, on=['lon', 'lat'], how='left').dv.median(); gaps[rad] = rb - v
    print('brightest group, darkest atlas point within %.2f degrees (about %d km) each way: atlas %.2f, gap %+.2f' % (rad, km, v, rb - v)); pl = pl.drop(columns='dv')
print('T1 (square: gap stays above 1.0):', 'MET' if gaps[0.05] > 1.0 else 'NOT MET')
print('T2 (0.15 degrees: gap still above 0.5):', 'MET' if gaps[0.15] > 0.5 else 'NOT MET')
print('T3 (0.30 degrees: gap still above 0.5):', 'MET' if gaps[0.30] > 0.5 else 'NOT MET')
