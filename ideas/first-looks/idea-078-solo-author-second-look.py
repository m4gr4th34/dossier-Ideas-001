"""Idea 78 second look: does the rise in single-author papers survive when only papers whose HOME category is quant-ph
are counted?

Written on 29 December 2026 BEFORE any count split by home category was seen (the parsing of the home category was tested
once on an unrelated category, number theory, for five papers of January 2025). One run. Everything printed is reported.
The first look (idea-078-solo-author.py, 28 December 2026), its numbers and its four pass marks are not changed by this.

Why this check: the first look counted every paper LISTED in quant-ph, which includes papers cross-listed from other fields.
The listing grew from 1,300 papers in October 2024 to 2,249 in October 2026. If that growth is mostly cross-listed papers from
fields where one author is common (mathematics, computer science), the headline "more quantum physics papers carry one name"
would be a change in who is listed, not in how quantum physicists work. This check could sink the headline.

Data: the arXiv API (export.arxiv.org), the same eight Octobers, 2019 to 2026, the same query. For each paper: the number of
authors listed and whether its primary category is quant-ph. No name is kept or printed.

Predictions, each with the drafter's probability, and pass marks:
  S1 (70 percent)  Among papers whose home category is quant-ph, the single-author share in October 2026 is higher than in
                   October 2024 by at least 1.0 percentage point. If this fails, the headline of the first look does not hold
                   for quantum physics proper.
  S2 (60 percent)  The rise in the single-author share from October 2024 to October 2026, in percentage points, is larger
                   among cross-listed papers than among home papers.
  S3 (65 percent)  The number of single-author home papers in October 2026 is at least 1.5 times the number in October 2024.
  S4 (85 percent)  The totals reproduce the first look within 2 percent: about 1,300 papers and 141 single-author in October
                   2024, about 2,249 and 356 in October 2026 (papers can be re-listed after the first run).
"""
import re, sys, time, urllib.request, urllib.parse
def fetch(q, start, n):
    url = 'https://export.arxiv.org/api/query?' + urllib.parse.urlencode({'search_query': q, 'start': start, 'max_results': n, 'sortBy': 'submittedDate', 'sortOrder': 'ascending'})
    for attempt in range(6):
        try:
            x = urllib.request.urlopen(url, timeout=120).read().decode(); tot = int(re.search(r'<opensearch:totalResults[^>]*>(\d+)<', x).group(1)); ents = x.split('<entry>')[1:]
            if ents or tot == 0 or start >= tot:
                out = []
                for e in ents:
                    m = re.search(r'<arxiv:primary_category[^>]*term="([^"]+)"', e); out.append((len(re.findall(r'<author>', e)), m.group(1) if m else '?'))
                return tot, out
        except Exception as e: pass
        time.sleep(10)
    raise SystemExit('no answer for ' + q)
if len(sys.argv) > 1 and sys.argv[1] == 'test':                   # the parsing test on an unrelated category: five papers, home category printed, no quant-ph count seen
    tot, out = fetch('cat:math.NT AND submittedDate:[202501010000 TO 202501312359]', 0, 5); print('test, number theory, January 2025:', out); raise SystemExit
print(__doc__)
rows = {}
for y in range(2019, 2027):
    q = 'cat:quant-ph AND submittedDate:[%d10010000 TO %d10312359]' % (y, y); got, start, tot = [], 0, None
    while tot is None or start < tot:
        tot, c = fetch(q, start, 1000); got += c; start += 1000; time.sleep(3.2)
        if not c: break
    home = [a for a, p in got if p == 'quant-ph']; cross = [a for a, p in got if p != 'quant-ph']; unk = sum(1 for a, p in got if p == '?')
    rows[y] = dict(tot=tot, read=len(got), solo=sum(1 for a, p in got if a == 1), hn=len(home), hs=sum(1 for a in home if a == 1), cn=len(cross), cs=sum(1 for a in cross if a == 1), unk=unk)
    r = rows[y]
    print('October %d  listed %5d (read %5d)  single-author %4d (%.2f%%) | home quant-ph %5d  single %4d (%.2f%%) | cross-listed %5d  single %4d (%.2f%%) | home category not found %d' % (
        y, r['tot'], r['read'], r['solo'], 100.0 * r['solo'] / r['read'], r['hn'], r['hs'], 100.0 * r['hs'] / max(1, r['hn']), r['cn'], r['cs'], 100.0 * r['cs'] / max(1, r['cn']), r['unk']), flush=True)
h = lambda y: 100.0 * rows[y]['hs'] / rows[y]['hn']; c = lambda y: 100.0 * rows[y]['cs'] / rows[y]['cn']
print('home papers, single-author share: October 2024 %.2f percent, October 2026 %.2f percent, difference %+.2f points' % (h(2024), h(2026), h(2026) - h(2024)))
print('cross-listed papers, single-author share: October 2024 %.2f percent, October 2026 %.2f percent, difference %+.2f points' % (c(2024), c(2026), c(2026) - c(2024)))
print('single-author home papers: October 2024 %d, October 2026 %d, ratio %.2f' % (rows[2024]['hs'], rows[2026]['hs'], rows[2026]['hs'] / max(1, rows[2024]['hs'])))
print('cross-listed share of the listing: October 2024 %.2f percent, October 2026 %.2f percent' % (100.0 * rows[2024]['cn'] / rows[2024]['read'], 100.0 * rows[2026]['cn'] / rows[2026]['read']))
print('S1 home share higher by at least 1.0 point: %s' % ('MET' if h(2026) - h(2024) >= 1.0 else 'NOT MET'))
print('S2 rise larger among cross-listed than home: %s' % ('MET' if (c(2026) - c(2024)) > (h(2026) - h(2024)) else 'NOT MET'))
print('S3 single-author home papers at least 1.5 times: %s' % ('MET' if rows[2026]['hs'] >= 1.5 * rows[2024]['hs'] else 'NOT MET'))
ok = all(abs(a - b) <= 0.02 * b for a, b in ((rows[2024]['read'], 1300), (rows[2024]['solo'], 141), (rows[2026]['read'], 2249), (rows[2026]['solo'], 356)))
print('S4 totals reproduce the first look within 2 percent: %s' % ('MET' if ok else 'NOT MET'))
print('papers read against papers reported, all years: %d of %d' % (sum(r['read'] for r in rows.values()), sum(r['tot'] for r in rows.values())))
