# Idea 83, first look (29 Dec 2026): how often does a machine-learning abstract point to its code, and has that changed?
# WRITTEN BEFORE THE RUN (29 Dec 2026, about 16:16 PT). Run once. Data: arXiv's public query interface.
# Sample: the first 1,000 papers listed in cs.LG (machine learning) submitted from 1 October, for 2018, 2020, 2022, 2024 and 2026,
# in order of submission. An abstract is the only text read. Three counts per year:
#   LINK    : the abstract names a code host (github, gitlab, huggingface, bitbucket).
#   SAYS    : LINK, or the abstract says code, an implementation, a repository or software is available, released, public or open source.
#   PROMISE : among SAYS, the wording is about the future ("will be released", "upon acceptance", "upon publication", "to be released").
#   Q1 (probability 90%): the LINK share is higher in October 2026 than in October 2018.
#   Q2 (probability 50%): the LINK share in October 2026 is at least 20%.
#   Q3 (probability 45%): the LINK share rises at every step (2018 < 2020 < 2022 < 2024 < 2026).
#   Q4 (probability 40%): in October 2026, PROMISE is at least 10% of SAYS.
# Known limits, stated first: an abstract can omit a link that the paper gives; a link is not working code; 1,000 papers are the
# first two to five days of a month; cs.LG includes papers cross-listed from other fields.
import re, sys, math
sys.path.insert(0, __import__('os').path.dirname(__file__))
from _arxiv_common import fetch
LINK = re.compile(r'github\.com|github\.io|gitlab\.com|huggingface\.co|bitbucket\.org', re.I)
SAYS = re.compile(r'\b(code|codes|implementation|implementations|repository|software|source code|codebase)\b[^.]{0,80}\b(available|released|release|public|publicly|open[- ]sourced?)\b|\bopen[- ]source[d]?\b[^.]{0,40}\b(code|implementation|library|toolkit|framework|package)\b|\bwe (release|open[- ]source)\b', re.I)
PROM = re.compile(r'will be (made )?(publicly |openly )?(available|released|open[- ]sourced)|upon (acceptance|publication)|to be released|will (release|open[- ]source)', re.I)
pick = lambda e: re.sub(r'\s+', ' ', re.search(r'<summary>(.*?)</summary>', e, re.S).group(1))
rows = []
for yr in (2018, 2020, 2022, 2024, 2026):
    tot, ab = fetch('cat:cs.LG AND submittedDate:[%d10010000 TO %d10312359]' % (yr, yr), 0, 1000, pick); n = len(ab)
    link = sum(bool(LINK.search(a)) for a in ab); says = sum(bool(LINK.search(a) or SAYS.search(a)) for a in ab); prom = sum(bool((LINK.search(a) or SAYS.search(a)) and PROM.search(a)) for a in ab)
    se = math.sqrt(link / n * (1 - link / n) / n); rows.append((yr, tot, n, link, says, prom))
    print('October %d: %d papers listed in the month, first %d read | LINK %d (%.1f%%, 95%% %.1f to %.1f) | SAYS %d (%.1f%%) | PROMISE %d (%.1f%% of SAYS)' % (yr, tot, n, link, 100 * link / n, 100 * (link / n - 1.96 * se), 100 * (link / n + 1.96 * se), says, 100 * says / n, prom, 100 * prom / max(says, 1)))
sh = [r[3] / r[2] for r in rows]
print('Q1 LINK share higher in 2026 than in 2018:', 'MET' if sh[-1] > sh[0] else 'NOT MET')
print('Q2 LINK share in 2026 at least 20%:', 'MET' if sh[-1] >= 0.20 else 'NOT MET')
print('Q3 LINK share rises at every step:', 'MET' if all(sh[i] < sh[i + 1] for i in range(4)) else 'NOT MET')
print('Q4 PROMISE at least 10% of SAYS in 2026:', 'MET' if rows[-1][5] / max(rows[-1][4], 1) >= 0.10 else 'NOT MET')
