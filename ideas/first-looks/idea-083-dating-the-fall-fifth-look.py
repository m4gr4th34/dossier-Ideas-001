# Idea 83, fifth look (29 Dec 2026): when did the share of abstracts naming a code host fall?
# WRITTEN BEFORE THE RUN (29 Dec 2026, about 16:50 PT). Run once. Data: arXiv's public query interface.
# Sample: the first 1,000 papers listed in cs.LG in each of nine months, every third month from October 2024 to October 2026.
# The third look found the first 1,000 of a month within about a point of the whole month, so the sample is taken to stand for it.
# Same LINK pattern as before. Whole-month values known from the third look: 13.1 percent (October 2024), 8.5 percent (October 2026).
#   X1 (probability 50%): the share is still 12 percent or more in October 2025, so the fall belongs to the last twelve months.
#   X2 (probability 45%): between two neighbouring sampled months the share drops by 3 points or more, a step and not a slide.
import re, sys, time
sys.path.insert(0, __import__('os').path.dirname(__file__))
from _arxiv_common import fetch
LINK = re.compile(r'github\.com|github\.io|gitlab\.com|huggingface\.co|bitbucket\.org', re.I); ANY = re.compile(r'https?://|\bwww\.', re.I)
pick = lambda e: (lambda s: (1 if LINK.search(s) else 0, 1 if ANY.search(s) else 0))(re.search(r'<summary>(.*?)</summary>', e, re.S).group(1))
last = {1: 31, 4: 30, 7: 31, 10: 31}; rows = []
for yr, mo in ((2024, 10), (2025, 1), (2025, 4), (2025, 7), (2025, 10), (2026, 1), (2026, 4), (2026, 7), (2026, 10)):
    tot, got = fetch('cat:cs.LG AND submittedDate:[%d%02d010000 TO %d%02d%d2359]' % (yr, mo, yr, mo, last[mo]), 0, 1000, pick); time.sleep(3.2); n = len(got); a = 100.0 * sum(g[0] for g in got) / n; b = 100.0 * sum(g[1] for g in got) / n
    rows.append((yr, mo, a)); print('%d-%02d: %d listed, first %d read | code host %.1f%% | any web address %.1f%%' % (yr, mo, tot, n, a, b))
oct25 = [r[2] for r in rows if r[:2] == (2025, 10)][0]; steps = [rows[i][2] - rows[i + 1][2] for i in range(len(rows) - 1)]
print('largest drop between neighbouring sampled months: %.1f points' % max(steps))
print('X1 still 12 percent or more in October 2025:', 'MET' if oct25 >= 12.0 else 'NOT MET'); print('X2 a drop of 3 points or more between neighbours:', 'MET' if max(steps) >= 3.0 else 'NOT MET')
