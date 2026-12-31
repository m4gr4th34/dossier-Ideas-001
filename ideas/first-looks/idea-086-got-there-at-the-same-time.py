# Idea 86, first look (30 Dec 2026): how often does a paper say that someone else got there at the same time?
# WRITTEN BEFORE THE RUN (30 Dec 2026, about 16:25 PT). Run once. Data: arXiv's public query interface.
# Why now: this month a law of quantum entropy that had been sought for decades was reported twice, a week apart, by two
# separate routes. A paper that knows of such a twin usually says so in its abstract or its comment field.
# Samples: every paper listed in quant-ph, and every paper listed in cs.LG, submitted in October of 2016, 2020 and 2024.
# Read for each: the abstract and the comment field of the latest version. No author names are read out or printed; the
# texts are not saved, only counts and paper numbers.
#   MARKED: the abstract or comment has one of the fixed wordings below, in five families:
#     CONCURRENT   "concurrent work", "concurrent and independent", "concurrently and independently", "independently and concurrently"
#     SIMULTANEOUS "simultaneous(ly) and independent(ly)", "independently and simultaneously", "contemporaneous(ly)"
#     INDEPENDENT  "independent work of/by", "independently of our/this work", "independently obtained/found/proved/derived/discovered by/in",
#                  "similar/same result(s) was/were/have been (independently) obtained/found/reported/proved"
#     WHILE        "while this/our work/paper/manuscript was being prepared/completed/finalised/written" and its variants,
#                  "during the preparation/completion/writing/final stages of this", "after (the) completion/submission of this work/paper"
#     AWARE        "we became aware of", "we were made aware of", "came to our attention", "same arXiv posting/listing", "on the same day",
#                  "appears/appeared on arXiv today/simultaneously/concurrently"
#   (Two patterns were tightened on made-up test sentences before any data was fetched: "concurrent work" no longer matches
#   "concurrent workloads", and a bare "same day" was replaced by "on the same day".)
#   G1 (probability 60%): in quant-ph, October 2024, at least 5 in 1,000 papers are MARKED.
#   G2 (probability 65%): in October 2024 the MARKED rate is higher in quant-ph than in cs.LG.
#   G3 (probability 55%): the MARKED rate is higher in 2024 than in 2016 in BOTH fields.
#   G4 (probability 60%): at least 30 papers are MARKED across the six samples.
#   SINK: fewer than 10 MARKED papers in all: the wording is too rare in abstracts and comments to count anything.
# Known limits, stated first: most such notes sit in the body of a paper, which is not read here, so every rate is a floor;
# older papers have had longer to add a note in a later version, which works AGAINST G3; the wordings can be used for
# other things (a "concurrent" program, a twin paper by the same authors); nothing here says the two works really agree.
import re, math, sys, json, os
sys.path.insert(0, os.path.dirname(__file__))
from _arxiv_common import month
FAM = {
 'CONCURRENT': r'concurrent (work|works|paper|papers|preprint|preprints|study|studies)\b|concurrent and independent|concurrently and independently|independently and concurrently|independent and concurrent',
 'SIMULTANEOUS': r'simultaneous(ly)? and independent(ly)?|independent(ly)? and simultaneous(ly)?|contemporaneous(ly)?',
 'INDEPENDENT': r'independent work (of|by)|independently of (our|this|the present) work|independently (obtained|found|proved|proven|derived|discovered|shown|reported) (by|in)|(similar|same|related) results? (was|were|have been|has been) (also )?(independently )?(obtained|found|reported|proved|proven|derived)( independently)? (by|in)',
 'WHILE': r'while (this|our|the present) (work|paper|manuscript|article|note) was (being |in )?(prepared|preparation|completed|completion|finali[sz]ed|written|under preparation)|while (preparing|completing|finali[sz]ing|writing) (this|our|the present) (work|paper|manuscript|article|note)|during the (preparation|completion|writing|final stages?) of (this|our|the present)|after (the )?(completion|submission) of (this|our|the present) (work|paper|manuscript)',
 'AWARE': r'we (became|were made) aware of|came to our attention|same arxiv (posting|listing)|on the same day|appear(s|ed|ing) (on|in) (the )?arxiv (today|simultaneously|concurrently)'}
RX = {k: re.compile(v, re.I) for k, v in FAM.items()}
def pick(e):
    i = re.search(r'<id>http://arxiv.org/abs/([^<]+?)v(\d+)</id>', e); s = re.search(r'<summary>(.*?)</summary>', e, re.S).group(1)
    c = re.search(r'<arxiv:comment[^>]*>(.*?)</arxiv:comment>', e, re.S); sq = lambda t: re.sub(r'\s+', ' ', t)
    return i.group(1), sq(s), sq(c.group(1)) if c else ''
def mark(a, c):
    fams = [k for k, r in RX.items() if r.search(a) or r.search(c)]
    where = ('abstract' if any(r.search(a) for r in RX.values()) else '') + ('+comment' if any(r.search(c) for r in RX.values()) else '')
    return fams, where
res = {}; ids = {}; famtot = {k: 0 for k in FAM}; wheretot = {}
for cat in ('quant-ph', 'cs.LG'):
    for yr in (2016, 2020, 2024):
        tot, rows = month('cat:%s AND submittedDate:[%d10010000 TO %d10312359]' % (cat, yr, yr), pick); n = len(rows); m = 0; got = []
        for i, a, c in rows:
            fams, where = mark(a, c)
            if fams:
                m += 1; got.append([i, fams, where])
                for f in fams: famtot[f] += 1
                wheretot[where] = wheretot.get(where, 0) + 1
        p = m / n if n else 0; se = math.sqrt(p * (1 - p) / n) if n else 0
        res[(cat, yr)] = (tot, n, m, p); ids['%s %d' % (cat, yr)] = got
        print('%-8s October %d: %5d listed, %5d read, MARKED %3d = %.1f in 1,000 (95%% %.1f to %.1f)' % (cat, yr, tot, n, m, 1000 * p, 1000 * max(0, p - 1.96 * se), 1000 * (p + 1.96 * se)))
allm = sum(v[2] for v in res.values()); alln = sum(v[1] for v in res.values())
print('all six samples: %d papers read, MARKED %d = %.1f in 1,000' % (alln, allm, 1000 * allm / max(1, alln)))
print('by family (a paper can be in more than one): ' + ', '.join('%s %d' % kv for kv in famtot.items()))
print('where the wording sits: ' + ', '.join('%s %d' % kv for kv in sorted(wheretot.items())))
r = lambda c, y: res[(c, y)][3]
print('G1 quant-ph 2024 at least 5 in 1,000: %s' % ('MET' if 1000 * r('quant-ph', 2024) >= 5 else 'NOT MET'))
print('G2 quant-ph above cs.LG in 2024: %s' % ('MET' if r('quant-ph', 2024) > r('cs.LG', 2024) else 'NOT MET'))
print('G3 higher in 2024 than in 2016 in both fields: %s' % ('MET' if r('quant-ph', 2024) > r('quant-ph', 2016) and r('cs.LG', 2024) > r('cs.LG', 2016) else 'NOT MET'))
print('G4 at least 30 MARKED in all: %s' % ('MET' if allm >= 30 else 'NOT MET'))
print('SINK (fewer than 10 MARKED): %s' % ('SINKS' if allm < 10 else 'does not sink'))
json.dump(ids, open(os.path.join(os.path.dirname(__file__), 'idea-086-marked-papers.json'), 'w'))
