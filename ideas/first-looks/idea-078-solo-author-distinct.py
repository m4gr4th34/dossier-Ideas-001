"""Idea 78, second look, part D: is the rise a few people posting many papers?

Written on 29 December 2026 AFTER parts A, B and C were seen and BEFORE any count of distinct authors was seen (the
parsing was tested once on number theory, five papers of January 2025). One run. Everything printed is reported.
Names are turned into a one-way code inside the script, used only to tell whether two papers have the same author name,
and are never kept or printed. Two people with the same name count as one; one person writing under two forms of a name
counts as two.

Why: if a handful of prolific posters wrote most of the single-author papers of October 2026, the rise says little
about how the field works. This check could sink the reading "more people work alone".

Data: the arXiv API, papers listed in quant-ph in October 2024 and October 2026 whose home category is quant-ph and
which list one author.

Predictions, each with the drafter's probability, and pass marks:
  D1 (70 percent)  In October 2026 the five most prolific single-author names account for less than 15 percent of the
                   single-author home papers.
  D2 (65 percent)  In October 2026 there are fewer than 1.30 single-author home papers per distinct name.
  D3 (60 percent)  The number of distinct single-author names in October 2026 is at least 2.0 times the number in
                   October 2024.
"""
import re, sys, time, hashlib, collections, urllib.request, urllib.parse
def fetch(q, start, n):
    url = 'https://export.arxiv.org/api/query?' + urllib.parse.urlencode({'search_query': q, 'start': start, 'max_results': n, 'sortBy': 'submittedDate', 'sortOrder': 'ascending'})
    for attempt in range(6):
        try:
            x = urllib.request.urlopen(url, timeout=120).read().decode(); tot = int(re.search(r'<opensearch:totalResults[^>]*>(\d+)<', x).group(1)); ents = x.split('<entry>')[1:]
            if ents or tot == 0 or start >= tot:
                out = []
                for e in ents:
                    m = re.search(r'<arxiv:primary_category[^>]*term="([^"]+)"', e); names = re.findall(r'<author>\s*<name>(.*?)</name>', e, re.S)
                    out.append((len(names), m.group(1) if m else '?', hashlib.sha1(' '.join(names[0].lower().split()).encode()).hexdigest() if len(names) == 1 else None))
                return tot, out
        except Exception as e: pass
        time.sleep(10)
    raise SystemExit('no answer for ' + q)
if len(sys.argv) > 1 and sys.argv[1] == 'test':
    tot, out = fetch('cat:math.NT AND submittedDate:[202501010000 TO 202501312359]', 0, 5); print('test, number theory, January 2025 (authors, home, code present):', [(a, p, h is not None) for a, p, h in out]); raise SystemExit
print(__doc__)
R = {}
for y in (2024, 2026):
    q = 'cat:quant-ph AND submittedDate:[%d10010000 TO %d10312359]' % (y, y); got, start, tot = [], 0, None
    while tot is None or start < tot:
        tot, c = fetch(q, start, 1000); got += c; start += 1000; time.sleep(3.2)
        if not c: break
    solo = [h for a, p, h in got if p == 'quant-ph' and a == 1]; cnt = collections.Counter(solo); top = sorted(cnt.values(), reverse=True)
    R[y] = dict(papers=len(solo), names=len(cnt), top5=sum(top[:5]), most=top[0], multi=sum(1 for v in top if v >= 2), multipapers=sum(v for v in top if v >= 2))
    r = R[y]; print('October %d  listed %d (read %d)  single-author home papers %d  distinct names %d  papers per name %.2f  most by one name %d  five most prolific names %d papers (%.1f percent)  names with two or more papers %d (%d papers)' % (
        y, tot, len(got), r['papers'], r['names'], r['papers'] / r['names'], r['most'], r['top5'], 100.0 * r['top5'] / r['papers'], r['multi'], r['multipapers']), flush=True)
a, b = R[2024], R[2026]
print('distinct names: October 2024 %d, October 2026 %d, ratio %.2f' % (a['names'], b['names'], b['names'] / a['names']))
print('D1 five most prolific names under 15 percent of the papers in October 2026: %s' % ('MET' if 100.0 * b['top5'] / b['papers'] < 15 else 'NOT MET'))
print('D2 fewer than 1.30 papers per name in October 2026: %s' % ('MET' if b['papers'] / b['names'] < 1.30 else 'NOT MET'))
print('D3 distinct names at least 2.0 times October 2024: %s' % ('MET' if b['names'] >= 2.0 * a['names'] else 'NOT MET'))
