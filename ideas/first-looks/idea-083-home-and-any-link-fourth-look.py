# Idea 83, fourth look (29 Dec 2026): two ordinary explanations for the fall in code links, tested on the whole of October.
# WRITTEN BEFORE THE RUN (29 Dec 2026, about 16:49 PT). Run once. Data: arXiv's public query interface; every abstract listed in
# cs.LG in October 2024 and October 2026, as in the third look (13.1 percent against 8.5 percent name a code host).
#   Explanation A, the mix: more papers from other fields are cross-listed into cs.LG, and they link code less.
#     W1 (probability 55%): among papers whose HOME category is cs.LG the share naming a code host also fell, by at least 3 points.
#   Explanation B, the links moved: abstracts now point to project pages or other hosts instead.
#     W2 (probability 50%): the share of abstracts with ANY web address (http, https or www) also fell, by at least 2 points.
# If W1 fails, the fall is mostly a change in which papers are listed. If W2 fails, the links moved; they did not go away.
import re, sys, math
sys.path.insert(0, __import__('os').path.dirname(__file__))
from _arxiv_common import month, home
LINK = re.compile(r'github\.com|github\.io|gitlab\.com|huggingface\.co|bitbucket\.org', re.I); ANY = re.compile(r'https?://|\bwww\.', re.I)
def pick(e):
    s = re.search(r'<summary>(.*?)</summary>', e, re.S).group(1); return (home(e), 1 if LINK.search(s) else 0, 1 if ANY.search(s) else 0)
out = {}
for yr in (2024, 2026):
    tot, got = month('cat:cs.LG AND submittedDate:[%d10010000 TO %d10312359]' % (yr, yr), pick); n = len(got); h = [g for g in got if g[0] == 'cs.LG']; o = [g for g in got if g[0] != 'cs.LG']
    f = lambda L, k: 100.0 * sum(g[k] for g in L) / max(len(L), 1); out[yr] = (f(h, 1), f(o, 1), f(got, 2), len(h), n)
    print('October %d: %d read | home cs.LG %d (%.1f%% of all): code host %.1f%% | home elsewhere %d: code host %.1f%% | any web address, all papers %.1f%%' % (yr, n, len(h), 100.0 * len(h) / n, f(h, 1), len(o), f(o, 1), f(got, 2)))
print('fall among home cs.LG papers: %.1f points | fall in any web address: %.1f points' % (out[2024][0] - out[2026][0], out[2024][2] - out[2026][2]))
print('W1 home cs.LG share fell by at least 3 points:', 'MET' if out[2024][0] - out[2026][0] >= 3.0 else 'NOT MET')
print('W2 any-web-address share fell by at least 2 points:', 'MET' if out[2024][2] - out[2026][2] >= 2.0 else 'NOT MET')
