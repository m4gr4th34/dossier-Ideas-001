"""Idea 81 second look: when did abstracts start to fill up, and is it the single-author papers?

Written on 29 December 2026 AFTER the eight Octobers of the first look were seen (idea-081-abstract-ceiling.py) and BEFORE
any monthly figure or any split by number of authors was seen. One run. Everything printed is reported.

Why: idea 78's second look found that the share of single-author papers in quant-ph stays up from December 2025. If the
longer abstracts come from the same change, they should turn in the same months; and if people working alone with a model
are behind them, single-author abstracts should sit nearer the limit than the rest. Either check could separate the two.

Data: arXiv's public query interface, every month from January 2024 to November 2026, papers listed in quant-ph by date of
first submission whose home category is quant-ph: the abstract's length and the number of authors. Nothing is read.

Predictions, each with the drafter's probability, and pass marks:
  M1 (60 percent)  Every month from December 2025 to November 2026 has a larger share of abstracts of 1,700 characters or
                   more than every month of 2024.
  M2 (65 percent)  The mean abstract of November 2026 has more words than that of every month of 2024 and 2025.
  M3 (55 percent)  In October 2026 the share of abstracts of 1,700 characters or more is higher among single-author papers
                   than among papers with two or more authors.
  M4 (55 percent)  From October 2024 to October 2026 the mean word count rises more among single-author papers than among
                   the rest.
"""
import re, calendar, statistics
from _arxiv_common import month, home
def pick(e):
    s = re.search(r'<summary>(.*?)</summary>', e, re.S); t = ' '.join(s.group(1).split()) if s else ''
    return (home(e), len(re.findall(r'<author>', e)), len(t), len(t.split()))
print(__doc__)
months = [(y, m) for y in (2024, 2025, 2026) for m in range(1, 13) if (y, m) <= (2026, 11)]; near = {}; mean = {}; keep = {}; tr = tt = 0
for y, m in months:
    tot, got = month('cat:quant-ph AND submittedDate:[%d%02d010000 TO %d%02d%02d2359]' % (y, m, y, m, calendar.monthrange(y, m)[1]), pick); tr += len(got); tt += tot
    hm = [(a, c, w) for h, a, c, w in got if h == 'quant-ph' and w > 0]; near[(y, m)] = 100.0 * sum(1 for a, c, w in hm if c >= 1700) / len(hm); mean[(y, m)] = statistics.mean(w for a, c, w in hm)
    if m == 10 and y in (2024, 2026): keep[y] = hm
    print('%d-%02d  home papers %5d  mean %.1f words  1,700 characters or more %.2f percent  under 100 words %.1f percent' % (y, m, len(hm), mean[(y, m)], near[(y, m)], 100.0 * sum(1 for a, c, w in hm if w < 100) / len(hm)), flush=True)
hi24 = max(near[k] for k in months if k[0] == 2024); lo = min(near[k] for k in months if k >= (2025, 12))
print('largest share at 1,700 characters or more in a month of 2024: %.2f percent; smallest from December 2025 on: %.2f percent' % (hi24, lo))
print('M1 every month from December 2025 above every month of 2024: %s' % ('MET' if lo > hi24 else 'NOT MET'))
print('M2 November 2026 mean above every month of 2024 and 2025: %s' % ('MET' if mean[(2026, 11)] > max(mean[k] for k in months if k[0] < 2026) else 'NOT MET'))
S = {}
for y in (2024, 2026):
    solo = [(c, w) for a, c, w in keep[y] if a == 1]; team = [(c, w) for a, c, w in keep[y] if a >= 2]
    S[y] = (100.0 * sum(1 for c, w in solo if c >= 1700) / len(solo), 100.0 * sum(1 for c, w in team if c >= 1700) / len(team), statistics.mean(w for c, w in solo), statistics.mean(w for c, w in team), len(solo), len(team))
    print('October %d  single-author %d papers: %.2f percent at 1,700 characters or more, mean %.1f words | two or more authors %d papers: %.2f percent, mean %.1f words' % (y, S[y][4], S[y][0], S[y][2], S[y][5], S[y][1], S[y][3]))
print('M3 single-author share near the limit higher than the rest in October 2026: %s' % ('MET' if S[2026][0] > S[2026][1] else 'NOT MET'))
print('M4 mean rises more among single-author papers: %s' % ('MET' if (S[2026][2] - S[2024][2]) > (S[2026][3] - S[2024][3]) else 'NOT MET'))
print('papers read against papers reported, all months: %d of %d' % (tr, tt))
