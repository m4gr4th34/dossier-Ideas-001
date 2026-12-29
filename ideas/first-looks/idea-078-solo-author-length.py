"""Idea 78, second look, part C: are the single-author papers of October 2026 shorter or longer than those of October 2024?

Written on 29 December 2026 AFTER the counts by home category and by month were seen and BEFORE any page count was seen
(the parsing was tested once on number theory, five papers of January 2025). One run. Everything printed is reported.
This is a first step of the idea's "days 4 to 7": length only, taken from the page count that submitters type in the
comment field ("12 pages, 3 figures"). No paper is opened and no name is kept or printed.

Why: if the new single-author papers are much shorter than before, the rise may be notes and comments, not full papers.

Predictions, each with the drafter's probability, and pass marks:
  C1 (60 percent)  The median stated page count of single-author home papers in October 2026 is within 2 pages of the
                   median in October 2024.
  C2 (65 percent)  In both months at least 60 percent of home papers state a page count.
  C3 (60 percent)  In October 2026 the median single-author home paper is not longer than the median home paper with two or
                   more authors.
"""
import re, sys, time, statistics, urllib.request, urllib.parse
def fetch(q, start, n):
    url = 'https://export.arxiv.org/api/query?' + urllib.parse.urlencode({'search_query': q, 'start': start, 'max_results': n, 'sortBy': 'submittedDate', 'sortOrder': 'ascending'})
    for attempt in range(6):
        try:
            x = urllib.request.urlopen(url, timeout=120).read().decode(); tot = int(re.search(r'<opensearch:totalResults[^>]*>(\d+)<', x).group(1)); ents = x.split('<entry>')[1:]
            if ents or tot == 0 or start >= tot:
                out = []
                for e in ents:
                    m = re.search(r'<arxiv:primary_category[^>]*term="([^"]+)"', e); c = re.search(r'<arxiv:comment[^>]*>(.*?)</arxiv:comment>', e, re.S); pg = re.search(r'(\d{1,4})\s*(?:\+\s*\d+\s*)?pages?', c.group(1)) if c else None
                    out.append((len(re.findall(r'<author>', e)), m.group(1) if m else '?', int(pg.group(1)) if pg else None))
                return tot, out
        except Exception as e: pass
        time.sleep(10)
    raise SystemExit('no answer for ' + q)
if len(sys.argv) > 1 and sys.argv[1] == 'test':
    tot, out = fetch('cat:math.NT AND submittedDate:[202501010000 TO 202501312359]', 0, 5); print('test, number theory, January 2025 (authors, home, pages):', out); raise SystemExit
print(__doc__)
R = {}
for y in (2024, 2026):
    q = 'cat:quant-ph AND submittedDate:[%d10010000 TO %d10312359]' % (y, y); got, start, tot = [], 0, None
    while tot is None or start < tot:
        tot, c = fetch(q, start, 1000); got += c; start += 1000; time.sleep(3.2)
        if not c: break
    home = [(a, pg) for a, p, pg in got if p == 'quant-ph']; solo = [pg for a, pg in home if a == 1 and pg]; team = [pg for a, pg in home if a >= 2 and pg]; stated = sum(1 for a, pg in home if pg)
    R[y] = dict(n=len(home), stated=100.0 * stated / len(home), ms=statistics.median(solo), mt=statistics.median(team), ns=len(solo), nt=len(team), short=100.0 * sum(1 for p in solo if p <= 6) / len(solo))
    r = R[y]; print('October %d  listed %d (read %d)  home %d  page count stated %.1f percent | single-author with a count %d  median %s pages  six pages or fewer %.1f percent | two or more authors with a count %d  median %s pages' % (y, tot, len(got), r['n'], r['stated'], r['ns'], r['ms'], r['short'], r['nt'], r['mt']), flush=True)
print('C1 single-author median within 2 pages of 2024: %s' % ('MET' if abs(R[2026]['ms'] - R[2024]['ms']) <= 2 else 'NOT MET'))
print('C2 at least 60 percent state a page count in both months: %s' % ('MET' if min(R[2024]['stated'], R[2026]['stated']) >= 60 else 'NOT MET'))
print('C3 in October 2026 the single-author median is not longer than the team median: %s' % ('MET' if R[2026]['ms'] <= R[2026]['mt'] else 'NOT MET'))
