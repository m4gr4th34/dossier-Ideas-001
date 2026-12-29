"""Idea 78 first look: is the single-author paper coming back in quantum physics?

Written BEFORE any author count was seen (the request and the parsing were tested once on an unrelated category, number
theory, for five papers of January 2025). One run. Everything printed is reported.

Data: the arXiv API (export.arxiv.org). For each October from 2019 to 2026, every paper in the category quant-ph by date of
first submission in that month, and the number of authors listed on it. No name is kept or printed: only the count per paper.
October is used because it is a whole month in every year and is at least eight weeks old at the time of the run.
The category includes papers cross-listed into quant-ph. An author list is what the submitter typed: a collaboration
entered as one name counts as one author.

The bet: if language models let one person do what took a small team, more papers should carry a single name.

Predictions and pass marks:
  P1  The share of single-author papers in October 2026 is higher than in October 2024.
  P2  It is higher by at least 1.0 percentage point.
  P3  The mean number of authors per paper in October 2026 is not higher than in October 2024.
  P4  The number of single-author papers in October 2026 is at least 1.5 times the number in October 2024.
"""
import re, time, urllib.request, urllib.parse, statistics
print(__doc__)
def fetch(q, start, n):
    url = 'https://export.arxiv.org/api/query?' + urllib.parse.urlencode({'search_query': q, 'start': start, 'max_results': n, 'sortBy': 'submittedDate', 'sortOrder': 'ascending'})
    for attempt in range(6):
        try:
            x = urllib.request.urlopen(url, timeout=120).read().decode(); tot = int(re.search(r'<opensearch:totalResults[^>]*>(\d+)<', x).group(1)); ents = x.split('<entry>')[1:]
            if ents or tot == 0 or start >= tot: return tot, [len(re.findall(r'<author>', e)) for e in ents]
        except Exception as e: pass
        time.sleep(10)
    raise SystemExit('no answer for ' + q)
rows = {}
for y in range(2019, 2027):
    q = 'cat:quant-ph AND submittedDate:[%d10010000 TO %d10312359]' % (y, y); counts, start, tot = [], 0, None
    while tot is None or start < tot:
        tot, c = fetch(q, start, 1000); counts += c; start += 1000; time.sleep(3.2)
        if not c: break
    solo = sum(1 for c in counts if c == 1); rows[y] = (tot, len(counts), solo, statistics.mean(counts), statistics.median(counts), sum(1 for c in counts if c >= 10))
    print('October %d  papers %5d (read %5d)  single-author %4d  share %.2f percent  mean authors %.2f  median %s  with ten or more %3d' % (y, tot, len(counts), solo, 100.0 * solo / len(counts), rows[y][3], rows[y][4], rows[y][5]), flush=True)
s = lambda y: 100.0 * rows[y][2] / rows[y][1]
print('single-author share, October 2024: %.2f percent; October 2026: %.2f percent; difference %+.2f points' % (s(2024), s(2026), s(2026) - s(2024)))
print('single-author papers, October 2024: %d; October 2026: %d; ratio %.2f' % (rows[2024][2], rows[2026][2], rows[2026][2] / rows[2024][2]))
print('mean authors, October 2024: %.2f; October 2026: %.2f' % (rows[2024][3], rows[2026][3]))
print('P1 share higher in 2026 than 2024: %s' % ('MET' if s(2026) > s(2024) else 'NOT MET'))
print('P2 higher by at least 1.0 point: %s' % ('MET' if s(2026) - s(2024) >= 1.0 else 'NOT MET'))
print('P3 mean authors not higher in 2026: %s' % ('MET' if rows[2026][3] <= rows[2024][3] else 'NOT MET'))
print('P4 single-author papers at least 1.5 times: %s' % ('MET' if rows[2026][2] >= 1.5 * rows[2024][2] else 'NOT MET'))
print('papers read against papers reported, all years: %d of %d' % (sum(r[1] for r in rows.values()), sum(r[0] for r in rows.values())))
