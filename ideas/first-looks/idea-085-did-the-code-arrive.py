# Idea 85, first look (30 Dec 2026): when a machine-learning abstract promises code "will be released", does a link ever appear?
# WRITTEN BEFORE THE RUN (30 Dec 2026, about 10:25 PT). Run once. Data: arXiv's public query interface.
# Sample: every paper listed in cs.LG submitted in October 2024 (about 7,000), two years and two months before this count.
# Read for each: the abstract and the comment field of version 1, and of the latest version. No author names are read or printed.
#   LINK    : the text names a code host (github, gitlab, huggingface, bitbucket).
#   PROMISE : the text says code or an implementation will be released or made available, or released upon acceptance or
#             publication (the same wording pattern as idea 83), and version 1 has no LINK.
#   For each paper whose version 1 PROMISES: ARRIVED if the latest version's abstract or comment has a LINK; STILL PROMISING
#   if it has the promise wording and no LINK; SILENT if neither; and whether the paper was ever revised (two or more versions).
#   K1 (probability 60%): fewer than half of the promising papers show a LINK in their latest abstract or comment.
#   K2 (probability 55%): at least 30 in 100 promising papers were never revised.
#   K3 (probability 50%): among promising papers that were revised, at least half show a LINK.
#   K4 (probability 60%): at least 20 promising papers are found in the month.
#   SINK: with fewer than 10 promising papers the count says nothing.
# Known limits, stated first: the link may be in the paper itself and not in the abstract or comment; a link is not working
# code and none was opened; the wording pattern misses other ways of promising; one field, one month.
import re, time, math, urllib.request, urllib.parse, sys
sys.path.insert(0, __import__('os').path.dirname(__file__))
from _arxiv_common import month
LINK = re.compile(r'github\.com|github\.io|gitlab\.com|huggingface\.co|bitbucket\.org', re.I)
PROM = re.compile(r'will be (made )?(publicly |openly |freely )?(available|released|open[- ]sourced)|upon (acceptance|publication)|to be released|will (release|open[- ]source)', re.I)
CODE = re.compile(r'\b(code|codes|implementation|implementations|repository|software|source code|codebase)\b', re.I)
def text(e):
    s = re.search(r'<summary>(.*?)</summary>', e, re.S).group(1); c = re.search(r'<arxiv:comment[^>]*>(.*?)</arxiv:comment>', e, re.S)
    return re.sub(r'\s+', ' ', s + ' || ' + (c.group(1) if c else ''))
def pick(e):
    i = re.search(r'<id>http://arxiv.org/abs/([^<]+?)v(\d+)</id>', e); return i.group(1), int(i.group(2)), text(e)
promise = lambda t: bool(PROM.search(t) and CODE.search(t) and not LINK.search(t))
tot, rows = month('cat:cs.LG AND submittedDate:[202410010000 TO 202410312359]', pick); n = len(rows)
def first_texts(ids):
    out = {}
    for k in range(0, len(ids), 100):
        url = 'https://export.arxiv.org/api/query?' + urllib.parse.urlencode({'id_list': ','.join(i + 'v1' for i in ids[k:k + 100]), 'max_results': 100})
        for attempt in range(6):
            try:
                x = urllib.request.urlopen(url, timeout=120).read().decode(); ents = x.split('<entry>')[1:]
                if ents: break
            except Exception: pass
            time.sleep(10)
        else: raise SystemExit('no answer for version 1 texts')
        for e in ents:
            i = re.search(r'<id>http://arxiv.org/abs/([^<]+?)v1</id>', e)
            if i: out[i.group(1)] = text(e)
        time.sleep(3.2)
    return out
v1 = first_texts([r[0] for r in rows if r[1] >= 2]); missing = sum(1 for r in rows if r[1] >= 2 and r[0] not in v1)
P = []
for i, v, latest in rows:
    first = latest if v == 1 else v1.get(i)
    if first is None: continue
    if promise(first): P.append((v, 'ARRIVED' if LINK.search(latest) else ('STILL PROMISING' if PROM.search(latest) else 'SILENT')))
np_ = len(P); arr = sum(s == 'ARRIVED' for v, s in P); still = sum(s == 'STILL PROMISING' for v, s in P); sil = sum(s == 'SILENT' for v, s in P)
never = sum(v == 1 for v, s in P); revd = [(v, s) for v, s in P if v >= 2]; arr_r = sum(s == 'ARRIVED' for v, s in revd)
linked_v1 = sum(bool(LINK.search(latest if v == 1 else v1.get(i, ''))) for i, v, latest in rows)
print('cs.LG, October 2024: %d papers listed, %d read; %d revised at least once; version 1 text missing for %d' % (tot, n, sum(r[1] >= 2 for r in rows), missing))
print('version 1 already names a code host: %d of %d (%.1f%%)' % (linked_v1, n, 100 * linked_v1 / n))
print('version 1 PROMISES code and gives no link: %d of %d (%.2f%%)' % (np_, n, 100 * np_ / n))
if np_:
    p = arr / np_; se = math.sqrt(p * (1 - p) / np_)
    print('of those %d: ARRIVED %d (%.0f%%, 95%% %.0f to %.0f) | STILL PROMISING %d | SILENT %d' % (np_, arr, 100 * p, 100 * max(0, p - 1.96 * se), 100 * min(1, p + 1.96 * se), still, sil))
    print('never revised: %d of %d (%.0f%%); among the %d revised, ARRIVED %d (%.0f%%)' % (never, np_, 100 * never / np_, len(revd), arr_r, 100 * arr_r / max(len(revd), 1)))
print('K1 fewer than half show a link:', 'MET' if np_ and arr / np_ < 0.5 else 'NOT MET')
print('K2 at least 30 in 100 never revised:', 'MET' if np_ and never / np_ >= 0.30 else 'NOT MET')
print('K3 among revised, at least half show a link:', 'MET' if revd and arr_r / len(revd) >= 0.5 else 'NOT MET')
print('K4 at least 20 promising papers:', 'MET' if np_ >= 20 else 'NOT MET')
print('SINK (fewer than 10 promising papers):', 'SINKS' if np_ < 10 else 'does not sink')
