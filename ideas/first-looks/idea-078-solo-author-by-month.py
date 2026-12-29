"""Idea 78, second look, part B: in which month did the single-author share turn?

Written on 29 December 2026 AFTER the October counts split by home category were seen (idea-078-solo-author-second-look.py)
and BEFORE any monthly count was seen. One run. Everything printed is reported. This is the idea's own "days 1 to 3" step.

Why: the October counts put the jump between October 2025 and October 2026. A preprint on the growth of arXiv
(arXiv:2610.34449, abstract read) dates a break in submissions outside computer science to between December 2025 and
February 2026. If the turn in quant-ph falls in the same months, the two counts agree; if it falls elsewhere, they do not.

Data: the arXiv API (export.arxiv.org), every month from January 2024 to November 2026, papers listed in quant-ph by date of
first submission; counted here: papers whose home category is quant-ph, and how many of those list one author.

Predictions, each with the drafter's probability, and pass marks:
  M1 (60 percent)  The first month from January 2025 on in which the single-author share of home papers is 13.0 percent or
                   more falls between December 2025 and March 2026, both included.
  M2 (75 percent)  Every month from June 2026 to November 2026 has a higher share than every month of 2024.
  M3 (70 percent)  No month of 2024 has a share of 13.0 percent or more.
"""
import re, time, calendar, urllib.request, urllib.parse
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
print(__doc__)
months = [(y, m) for y in (2024, 2025, 2026) for m in range(1, 13) if (y, m) <= (2026, 11)]; share = {}; tr = tt = 0
for y, m in months:
    q = 'cat:quant-ph AND submittedDate:[%d%02d010000 TO %d%02d%02d2359]' % (y, m, y, m, calendar.monthrange(y, m)[1]); got, start, tot = [], 0, None
    while tot is None or start < tot:
        tot, c = fetch(q, start, 1000); got += c; start += 1000; time.sleep(3.2)
        if not c: break
    home = [a for a, p in got if p == 'quant-ph']; hs = sum(1 for a in home if a == 1); share[(y, m)] = 100.0 * hs / max(1, len(home)); tr += len(got); tt += tot
    print('%d-%02d  listed %5d (read %5d)  home %5d  single-author %4d  share %.2f percent' % (y, m, tot, len(got), len(home), hs, share[(y, m)]), flush=True)
first = next((k for k in months if k >= (2025, 1) and share[k] >= 13.0), None)
print('first month from January 2025 with a share of 13.0 percent or more: %s' % ('%d-%02d' % first if first else 'none'))
print('M1 that month is between December 2025 and March 2026: %s' % ('MET' if first and (2025, 12) <= first <= (2026, 3) else 'NOT MET'))
hi24 = max(share[k] for k in months if k[0] == 2024); lo26 = min(share[(2026, m)] for m in range(6, 12))
print('highest month of 2024: %.2f percent; lowest month of June to November 2026: %.2f percent' % (hi24, lo26))
print('M2 every month June to November 2026 above every month of 2024: %s' % ('MET' if lo26 > hi24 else 'NOT MET'))
print('M3 no month of 2024 at 13.0 percent or more: %s' % ('MET' if hi24 < 13.0 else 'NOT MET'))
print('papers read against papers reported, all months: %d of %d' % (tr, tt))
