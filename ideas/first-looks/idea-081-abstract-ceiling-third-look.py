"""Idea 81 third look: does the pile-up at arXiv's abstract limit survive when the length of the paper is held fixed?

Written on 29 December 2026 AFTER the first and second looks and BEFORE any abstract length was set against a page count
(the parsing was tested on number theory, five papers of January 2025). One run. Everything printed is reported.

Why: the ordinary explanation of the first look is that papers got longer (idea 80: the median stated length went from
11 to 18 pages) and a longer paper needs a longer abstract. If that is the whole story, then among papers of the same
stated length the share of abstracts near the limit should hardly move. This look could sink the bet.

Data: arXiv's public query interface (export.arxiv.org). October 2022 and October 2026, every paper listed in quant-ph by
date of first submission whose home category is quant-ph and whose comment states a page count (the first number
followed by "pages"). Bands: under 10 pages, 10 to 20, over 20. No abstract is read by anyone; only its length is kept.

Predictions, each with the drafter's probability, and pass marks:
  L1 (60 percent)  Among papers stating 10 to 20 pages, the share of abstracts of 1,700 characters or more in October
                   2026 is at least 1.5 times the share in October 2022.
  L2 (50 percent)  The share rises from 2022 to 2026 in each of the three bands.
  L3 (75 percent)  The ordinary explanation's own prediction: within October 2026 the share is higher among papers over
                   20 pages than among papers under 10 pages.
  L4 (55 percent)  With October 2022's mix of the three bands and October 2026's share in each band, the share near the
                   limit is still at least 10 percent.
"""
import re, sys
from _arxiv_common import month, home
def pick(e):
    s = re.search(r'<summary>(.*?)</summary>', e, re.S); t = ' '.join(s.group(1).split()) if s else ''
    c = re.search(r'<arxiv:comment[^>]*>(.*?)</arxiv:comment>', e, re.S); p = re.search(r'(\d{1,4})\s*(?:\+\s*\d+\s*)?pages?', c.group(1)) if c else None
    return (home(e), len(t), int(p.group(1)) if p else None)
if len(sys.argv) > 1 and sys.argv[1] == 'test':
    print('test, number theory, January 2025 (home, characters, pages):', month('cat:math.NT AND submittedDate:[202501010000 TO 202501012359]', pick)[1][:5]); raise SystemExit
print(__doc__)
band = lambda p: 0 if p < 10 else (1 if p <= 20 else 2); names = ['under 10 pages', '10 to 20 pages', 'over 20 pages']; R = {}; tr = tt = 0
for y in (2022, 2026):
    tot, got = month('cat:quant-ph AND submittedDate:[%d10010000 TO %d10312359]' % (y, y), pick); tr += len(got); tt += tot
    hm = [(c, p) for h, c, p in got if h == 'quant-ph' and c > 0]; st = [(c, p) for c, p in hm if p is not None and 0 < p < 1000]
    print('October %d  home papers %d  stating a page count %d  share near the limit, all home papers %.2f percent; those stating a count %.2f percent; those stating none %.2f percent' % (y, len(hm), len(st), 100.0 * sum(c >= 1700 for c, p in hm) / len(hm), 100.0 * sum(c >= 1700 for c, p in st) / len(st), 100.0 * sum(c >= 1700 for c, p in hm if p is None) / max(1, sum(p is None for c, p in hm))))
    R[y] = []
    for b in range(3):
        x = [c for c, p in st if band(p) == b]; k = sum(c >= 1700 for c in x); R[y].append((len(x), k, 100.0 * k / len(x), 100.0 * len(x) / len(st)))
        print('   %-15s  papers %4d (%.1f percent of those stating a count)  at 1,700 characters or more %3d  share %.2f percent  mean %.0f characters' % (names[b], len(x), R[y][b][3], k, R[y][b][2], sum(x) / len(x)))
a, z = R[2022], R[2026]; mix = sum(a[b][3] / 100.0 * z[b][2] for b in range(3))
print('10 to 20 pages: %.2f percent in 2022, %.2f percent in 2026, ratio %.2f' % (a[1][2], z[1][2], z[1][2] / max(1e-9, a[1][2])))
print('2026 shares with the 2022 mix of bands: %.2f percent' % mix)
print('L1 share among 10 to 20 pages at least 1.5 times: %s' % ('MET' if z[1][2] >= 1.5 * a[1][2] else 'NOT MET'))
print('L2 share rises in each of the three bands: %s' % ('MET' if all(z[b][2] > a[b][2] for b in range(3)) else 'NOT MET'))
print('L3 in 2026, over 20 pages higher than under 10 pages: %s' % ('MET' if z[2][2] > z[0][2] else 'NOT MET'))
print('L4 2026 shares with the 2022 mix at least 10 percent: %s' % ('MET' if mix >= 10 else 'NOT MET'))
print('papers read against papers reported: %d of %d' % (tr, tt))
print('done')
