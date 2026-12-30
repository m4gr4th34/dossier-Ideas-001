# Idea 82, third look (29 Dec 2026): what do the same archive's brightness counts say about the index for sporadic meteors?
# WRITTEN BEFORE THE RUN (29 Dec 2026, about 16:28 PT). Run once. Data: the magnitude tables of the same package (MetFns 1.0, 1984-2011):
# for each watch, how many sporadic meteors the watcher put in each whole magnitude class, with the limiting magnitude.
# The index r is the ratio of meteor numbers in successive magnitude classes. Faint meteors are easily missed, so raw ratios near
# the limit read low; the usual analysis corrects for that with perception tables, which this look does not have. So it uses only
# classes at least three magnitudes brighter than the limit, where fewer are missed, and says in advance that what is left of the
# bias still pulls the raw ratio DOWN. A raw ratio of 2.9 or more would therefore contradict the Moon's 2.35; a low one cannot confirm it.
# Watches with limits 6.0 to 6.6. Ratios: class +1 over 0, +2 over +1, +3 over +2, each pooled over all watches; their geometric mean.
#   T1 (probability 70%): the mean raw ratio is below 2.9.
#   T2 (probability 40%): the mean raw ratio lies between 2.1 and 2.6.
# Usage: python3 idea-082-brightness-counts-third-look.py <MetFns 1.0 data folder>
import pyreadr, glob, sys, math
import numpy as np, pandas as pd
fr = []
for f in sorted(glob.glob(sys.argv[1] + '/magn[0-9][0-9].rda')):
    r = pyreadr.read_r(f); fr.append(r[list(r.keys())[0]])
a = pd.concat(fr, ignore_index=True); a = a[a.Shw.astype(str).str.strip() == 'SPO'].copy()
cols = ['m6', 'm5', 'm4', 'm3', 'm2', 'm1', 'zero', 'p1', 'p2', 'p3', 'p4', 'p5', 'p6', 'p7']
for c in cols + ['lmg']: a[c] = pd.to_numeric(a[c], errors='coerce')
a = a[a.lmg.between(6.0, 6.6)].dropna(subset=cols); tot = a[cols].sum()
print('sporadic watches with limits 6.0 to 6.6: %d | observers %d | meteors %d | median limit %.2f' % (len(a), a.IMOcode.nunique(), int(tot.sum()), a.lmg.median()))
print('meteors by magnitude class, -6 to +7:', ' '.join('%d' % round(v) for v in tot.values))
rat = [tot['p1'] / tot['zero'], tot['p2'] / tot['p1'], tot['p3'] / tot['p2']]; gm = math.exp(np.mean(np.log(rat)))
print('raw ratios: +1 over 0 = %.2f, +2 over +1 = %.2f, +3 over +2 = %.2f | geometric mean %.2f' % (rat[0], rat[1], rat[2], gm))
print('for reference, nearer the limit (more are missed): +4 over +3 = %.2f, +5 over +4 = %.2f' % (tot['p4'] / tot['p3'], tot['p5'] / tot['p4']))
print('T1 (mean raw ratio below 2.9):', 'MET' if gm < 2.9 else 'NOT MET'); print('T2 (between 2.1 and 2.6):', 'MET' if 2.1 <= gm <= 2.6 else 'NOT MET')
