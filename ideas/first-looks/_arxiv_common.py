"""Shared fetch for the first looks of ideas 80 and 81: one call per 1,000 papers to arXiv's public query interface."""
import re, time, urllib.request, urllib.parse
def fetch(q, start, n, pick):
    url = 'https://export.arxiv.org/api/query?' + urllib.parse.urlencode({'search_query': q, 'start': start, 'max_results': n, 'sortBy': 'submittedDate', 'sortOrder': 'ascending'})
    for attempt in range(6):
        try:
            x = urllib.request.urlopen(url, timeout=120).read().decode(); tot = int(re.search(r'<opensearch:totalResults[^>]*>(\d+)<', x).group(1)); ents = x.split('<entry>')[1:]
            if ents or tot == 0 or start >= tot: return tot, [pick(e) for e in ents]
        except Exception as e: pass
        time.sleep(10)
    raise SystemExit('no answer for ' + q)
def month(q, pick):
    got, start, tot = [], 0, None
    while tot is None or start < tot:
        tot, c = fetch(q, start, 1000, pick); got += c; start += 1000; time.sleep(3.2)
        if not c: break
    return tot, got
def home(e):
    m = re.search(r'<arxiv:primary_category[^>]*term="([^"]+)"', e); return m.group(1) if m else '?'
