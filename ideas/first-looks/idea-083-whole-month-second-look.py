# Idea 83, second look (29 Dec 2026): is the fall in code links from 2024 to 2026 only an effect of the first days of October?
# WRITTEN BEFORE THE RUN (29 Dec 2026, about 16:50 PT). Run once. Data: arXiv's public query interface, counts only.
# First look: of the first 1,000 cs.LG papers from 1 October, 14.0 percent named a code host in 2024 and 9.6 percent in 2026.
# Here the interface is asked for COUNTS over whole months: papers listed in cs.LG whose abstract contains the word "github",
# against all papers listed in cs.LG, for October and for April of 2022, 2024 and 2026. Nothing is downloaded but the counts.
#   U1 (probability 60%): over the whole of October the "github" share is lower in 2026 than in 2024.
#   U2 (probability 50%): over the whole of April the share is lower in 2026 than in 2024.
#   U3 (probability 50%): the whole-October share for 2024 is within 3 points of the first look's 14.0 percent, which would show
#       that the interface's abstract search finds the links the first look's pattern found.
# If U1 fails, the first look's fall was made by its window. If U3 fails, this look measures something else and settles nothing.
import re, sys, time
sys.path.insert(0, __import__('os').path.dirname(__file__))
from _arxiv_common import fetch
pick = lambda e: 1
def count(q):
    tot, _ = fetch(q, 0, 1, pick); time.sleep(3.2); return tot
res = {}
for mon, last in (('10', '31'), ('04', '30')):
    for yr in (2022, 2024, 2026):
        rng = 'submittedDate:[%d%s010000 TO %d%s%s2359]' % (yr, mon, yr, mon, last); a = count('cat:cs.LG AND ' + rng); g = count('cat:cs.LG AND abs:github AND ' + rng); res[(mon, yr)] = (a, g)
        print('%s %d: %d papers listed in cs.LG, %d with "github" in the abstract, %.1f%%' % ('October' if mon == '10' else 'April', yr, a, g, 100.0 * g / max(a, 1)))
sh = {k: v[1] / max(v[0], 1) for k, v in res.items()}
print('U1 whole October, 2026 lower than 2024:', 'MET' if sh[('10', 2026)] < sh[('10', 2024)] else 'NOT MET')
print('U2 whole April, 2026 lower than 2024:', 'MET' if sh[('04', 2026)] < sh[('04', 2024)] else 'NOT MET')
print('U3 whole October 2024 within 3 points of 14.0%:', 'MET' if abs(100 * sh[('10', 2024)] - 14.0) <= 3.0 else 'NOT MET')
