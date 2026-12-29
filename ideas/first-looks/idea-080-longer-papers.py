"""Idea 80 first look: are quantum physics papers getting longer?

Written on 29 December 2026 BEFORE any page count for the years 2019 to 2023 or 2025 was seen. Two numbers were already
known from idea 78's second look, part C, and are said here so nobody is misled: among papers whose home category is
quant-ph that state a page count, the median single-author paper had 15 pages in October 2024 and 21 in October 2026, and
the median paper with two or more authors 15 and 18. The parsing was tested on number theory, five papers of January 2025.
One run. Everything printed is reported.

The bet: writing got cheap when language models arrived, so papers should have grown longer, and only since then.

Data: arXiv's public query interface (export.arxiv.org). For each October from 2019 to 2026, every paper listed in quant-ph
by date of first submission whose home category is quant-ph, and the page count its submitter typed in the comment field
("12 pages, 3 figures"). No paper is opened. A stated count can include appendices and supplements.

Predictions, each with the drafter's probability, and pass marks:
  P1 (65 percent)  The median stated page count in October 2026 is at least 2 pages above the median in October 2023.
  P2 (60 percent)  The medians of October 2019, 2020, 2021, 2022 and 2023 all lie within 1 page of one another.
  P3 (55 percent)  From October 2023 to October 2026 the 90th percentile rises by more pages than the median does.
  P4 (70 percent)  In every one of the eight Octobers between 55 and 66 percent of home papers state a page count.
"""
import re, statistics
from _arxiv_common import month, home
def pick(e):
    c = re.search(r'<arxiv:comment[^>]*>(.*?)</arxiv:comment>', e, re.S); pg = re.search(r'(\d{1,4})\s*(?:\+\s*\d+\s*)?pages?', c.group(1)) if c else None
    return (home(e), int(pg.group(1)) if pg else None)
import sys
if len(sys.argv) > 1 and sys.argv[1] == 'test':
    print('test, number theory, January 2025 (home, pages):', month('cat:math.NT AND submittedDate:[202501010000 TO 202501012359]', pick)[1][:5]); raise SystemExit
print(__doc__)
R = {}; tr = tt = 0
def pct(v, p): v = sorted(v); return v[min(len(v) - 1, int(p * len(v)))]
for y in range(2019, 2027):
    tot, got = month('cat:quant-ph AND submittedDate:[%d10010000 TO %d10312359]' % (y, y), pick); tr += len(got); tt += tot
    hm = [pg for h, pg in got if h == 'quant-ph']; st = [pg for pg in hm if pg]; R[y] = dict(n=len(hm), stated=100.0 * len(st) / len(hm), med=statistics.median(st), p90=pct(st, 0.9), p25=pct(st, 0.25), mean=statistics.mean(st), short=100.0 * sum(1 for p in st if p <= 6) / len(st), long=100.0 * sum(1 for p in st if p >= 30) / len(st))
    r = R[y]; print('October %d  home papers %5d  state a page count %.1f percent  median %s pages  mean %.1f  quarter under %d  one in ten over %d  six pages or fewer %.1f percent  thirty pages or more %.1f percent' % (y, r['n'], r['stated'], r['med'], r['mean'], r['p25'], r['p90'], r['short'], r['long']), flush=True)
meds = [R[y]['med'] for y in range(2019, 2024)]
print('median, October 2023: %s pages; October 2026: %s pages; one in ten over: %d and %d pages' % (R[2023]['med'], R[2026]['med'], R[2023]['p90'], R[2026]['p90']))
print('P1 median up by at least 2 pages from 2023 to 2026: %s' % ('MET' if R[2026]['med'] - R[2023]['med'] >= 2 else 'NOT MET'))
print('P2 medians of 2019 to 2023 within 1 page of one another: %s' % ('MET' if max(meds) - min(meds) <= 1 else 'NOT MET'))
print('P3 the 90th percentile rose by more pages than the median: %s' % ('MET' if (R[2026]['p90'] - R[2023]['p90']) > (R[2026]['med'] - R[2023]['med']) else 'NOT MET'))
print('P4 between 55 and 66 percent state a count every year: %s' % ('MET' if all(55 <= R[y]['stated'] <= 66 for y in R) else 'NOT MET'))
print('papers read against papers reported, all years: %d of %d' % (tr, tt))
