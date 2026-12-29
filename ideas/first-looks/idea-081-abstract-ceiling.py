"""Idea 81 first look: are abstracts piling up against arXiv's length limit?

Written on 29 December 2026 BEFORE any abstract length was seen (the parsing was tested on number theory, five papers of
January 2025). One run. Everything printed is reported.

The bet: a language model asked for an abstract fills the space it is given. arXiv allows 1,920 characters. If more
abstracts are drafted or polished by models, more of them should sit just under that limit, and abstracts should grow
more alike in length.

Data: arXiv's public query interface (export.arxiv.org). For each October from 2019 to 2026, every paper listed in quant-ph
by date of first submission whose home category is quant-ph, and its abstract as the interface returns it, with runs of
white space counted as one character. No abstract is read by anyone; only its length is kept.

Predictions, each with the drafter's probability, and pass marks:
  P1 (65 percent)  The mean abstract is at least 10 words longer in October 2026 than in October 2022.
  P2 (60 percent)  The share of abstracts of 1,700 characters or more in October 2026 is at least twice the share in
                   October 2022.
  P3 (55 percent)  Abstracts are more alike in length: the standard deviation of the word count divided by its mean is
                   lower in October 2026 than in October 2022.
  P4 (70 percent)  From October 2019 to October 2022 the mean word count changes by less than 8 words.
"""
import re, sys, statistics
from _arxiv_common import month, home
def pick(e):
    s = re.search(r'<summary>(.*?)</summary>', e, re.S); t = ' '.join(s.group(1).split()) if s else ''
    return (home(e), len(t), len(t.split()))
if len(sys.argv) > 1 and sys.argv[1] == 'test':
    print('test, number theory, January 2025 (home, characters, words):', month('cat:math.NT AND submittedDate:[202501010000 TO 202501012359]', pick)[1][:5]); raise SystemExit
print(__doc__)
R = {}; tr = tt = 0
for y in range(2019, 2027):
    tot, got = month('cat:quant-ph AND submittedDate:[%d10010000 TO %d10312359]' % (y, y), pick); tr += len(got); tt += tot
    hm = [(c, w) for h, c, w in got if h == 'quant-ph' and w > 0]; ch = [c for c, w in hm]; wd = [w for c, w in hm]
    R[y] = dict(n=len(hm), mean=statistics.mean(wd), med=statistics.median(wd), cv=statistics.pstdev(wd) / statistics.mean(wd), near=100.0 * sum(1 for c in ch if c >= 1700) / len(ch), over=100.0 * sum(1 for c in ch if c > 1920) / len(ch), maxc=max(ch), short=100.0 * sum(1 for w in wd if w < 100) / len(wd))
    r = R[y]; print('October %d  home papers %5d  mean %.1f words  median %s  spread over mean %.3f  1,700 characters or more %.2f percent  over 1,920 characters %.2f percent  longest %d characters  under 100 words %.1f percent' % (y, r['n'], r['mean'], r['med'], r['cv'], r['near'], r['over'], r['maxc'], r['short']), flush=True)
print('mean words, October 2022: %.1f; October 2026: %.1f; difference %+.1f' % (R[2022]['mean'], R[2026]['mean'], R[2026]['mean'] - R[2022]['mean']))
print('1,700 characters or more, October 2022: %.2f percent; October 2026: %.2f percent; ratio %.2f' % (R[2022]['near'], R[2026]['near'], R[2026]['near'] / max(1e-9, R[2022]['near'])))
print('P1 mean at least 10 words longer in 2026 than 2022: %s' % ('MET' if R[2026]['mean'] - R[2022]['mean'] >= 10 else 'NOT MET'))
print('P2 share at 1,700 characters or more at least doubled: %s' % ('MET' if R[2026]['near'] >= 2 * R[2022]['near'] else 'NOT MET'))
print('P3 spread over mean lower in 2026 than 2022: %s' % ('MET' if R[2026]['cv'] < R[2022]['cv'] else 'NOT MET'))
print('P4 mean changes by less than 8 words from 2019 to 2022: %s' % ('MET' if abs(R[2022]['mean'] - R[2019]['mean']) < 8 else 'NOT MET'))
print('papers read against papers reported, all years: %d of %d' % (tr, tt))
