# Idea 83, third look (29 Dec 2026): the whole of October, read with the first look's own pattern.
# WRITTEN BEFORE THE RUN (29 Dec 2026, about 16:47 PT). Run once. Data: arXiv's public query interface.
# The second look failed its own check: the interface's abstract search found "github" in 0.5 percent of October 2024 where the
# first look's pattern found a code host in 14.0 percent of the first 1,000, so that search does not see the links. This look
# downloads every abstract listed in cs.LG in October 2024 and October 2026 and applies the first look's LINK pattern unchanged.
#   V1 (probability 60%): over the whole month the LINK share is lower in 2026 than in 2024.
#   V2 (probability 50%): in 2026 the papers after the first 1,000 have a LINK share at least 2 points higher than the first 1,000
#       (a window effect: the first days are unlike the rest of the month).
#   V3 (probability 55%): the whole-month fall from 2024 to 2026 is smaller than the first look's 4.4 points.
import re, sys, math
sys.path.insert(0, __import__('os').path.dirname(__file__))
from _arxiv_common import month
LINK = re.compile(r'github\.com|github\.io|gitlab\.com|huggingface\.co|bitbucket\.org', re.I)
pick = lambda e: 1 if LINK.search(re.search(r'<summary>(.*?)</summary>', e, re.S).group(1)) else 0
out = {}
for yr in (2024, 2026):
    tot, got = month('cat:cs.LG AND submittedDate:[%d10010000 TO %d10312359]' % (yr, yr), pick); n = len(got); a = sum(got[:1000]); b = sum(got[1000:]); p = sum(got) / n; se = math.sqrt(p * (1 - p) / n)
    out[yr] = (p, a / 1000.0, b / max(n - 1000, 1))
    print('October %d: %d reported, %d read | LINK whole month %d (%.1f%%, 95%% %.1f to %.1f) | first 1,000: %.1f%% | the rest (%d): %.1f%%' % (yr, tot, n, sum(got), 100 * p, 100 * (p - 1.96 * se), 100 * (p + 1.96 * se), 100 * a / 1000.0, n - 1000, 100 * b / max(n - 1000, 1)))
fall = 100 * (out[2024][0] - out[2026][0])
print('whole-month fall from 2024 to 2026: %.1f points' % fall)
print('V1 whole month lower in 2026:', 'MET' if out[2026][0] < out[2024][0] else 'NOT MET')
print('V2 in 2026 the rest at least 2 points above the first 1,000:', 'MET' if 100 * (out[2026][2] - out[2026][1]) >= 2.0 else 'NOT MET')
print('V3 whole-month fall smaller than 4.4 points:', 'MET' if fall < 4.4 else 'NOT MET')
