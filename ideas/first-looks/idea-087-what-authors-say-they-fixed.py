# Idea 87, first look (30 Dec 2026): when a paper is revised, how often does its author say what was wrong?
# WRITTEN BEFORE THE RUN (30 Dec 2026, about 16:35 PT). Run once. Data: arXiv's public query interface.
# Why: an AI that referees papers needs examples of real errors with labels. A revision whose comment says "corrected an error
# in Lemma 2" is one: the earlier version holds the error, the later version the fix, and the author wrote the label.
# Samples: the first 1,500 papers listed in quant-ph and the first 1,500 listed in cs.LG submitted from 1 October 2024, in
# order of submission. Read for each: the version number and the comment field of the latest version. Abstracts are not
# read. No author names are read or printed; the comments are not saved, only counts and paper numbers.
# Classes, by fixed wording, for REVISED papers (two or more versions):
#   STATUS : the comment gives a publication status: accepted, published, to appear, camera-ready, journal or final version.
#   CHANGE : the comment speaks of the revision itself: a version number (v2, version 2), revised, updated, added, extended,
#            rewritten, improved, expanded, changes, corrections.
#   TYPO   : typos, misprints, minor changes or minor corrections.
#   ERROR  : the comment admits something was wrong: error, mistake, incorrect, flaw, bug, erratum, wrong, "gap in the
#            proof", or "fixed/corrected a/an/the/some ..." unless what follows is a typo, a reference, a title, an author
#            line, a link or the like (tightened on made-up test comments before any data was fetched). Topic phrases are
#            removed first, so that a field's own
#            vocabulary does not count: error correction/correcting, error mitigation, error bars, error rate(s), error
#            bound(s), error analysis, error detection, error model(s), error budget, error propagation, trial and error.
#   F1 (probability 60%): at least 40 in 100 revised papers have a comment that is STATUS or CHANGE.
#   F2 (probability 65%): fewer than 5 in 100 revised papers have an ERROR comment.
#   F3 (probability 55%): at least 10 revised papers in the two samples have an ERROR comment.
#   F4 (probability 55%): TYPO comments outnumber ERROR comments by at least 3 to 1.
#   SINK: no ERROR comment at all: authors do not label their own errors in this field, and the idea has no data.
# Known limits, stated first: most revisions say nothing, and silence is not "no error"; a comment can admit an error in
# someone else's work; "corrected" can mean a typo; the comment is the latest version's only, so a note written at
# version 2 and removed at version 3 is missed; two fields, one start date.
import re, math, sys, os, json, time
sys.path.insert(0, os.path.dirname(__file__))
from _arxiv_common import fetch
TOPIC = re.compile(r'error[- ](correct\w*|mitigat\w*|bars?|rates?|bounds?|analysis|detect\w*|models?|budget|propagation|suppress\w*|thresholds?|floor|free|resilien\w*|robust\w*|toleran\w*)|trial[- ]and[- ]error|(quantum|bit[- ]flip|phase|pauli|logical|gate|measurement|readout|generalization|approximation|estimation|prediction|test|training|mean squared|squared|absolute|classification) errors?', re.I)
STATUS = re.compile(r'accepted|published|to appear|camera[- ]ready|journal version|final version|in press|proceedings of', re.I)
CHANGE = re.compile(r'\bv\d\b|\bversion \d|revised|revision|updated|\badded\b|extended|rewritten|improved|expanded|\bchanges?\b|corrections?|corrected|\bfixed\b|new (section|appendix|results?|experiments?|figure|references?)', re.I)
TYPO = re.compile(r'typos?\b|typographical|misprints?|minor (changes|corrections|revisions?|edits|modifications|updates|fixes)', re.I)
ERROR = re.compile(r'\berrors?\b|\bmistakes?\b|\bincorrect\w*|\bflaw\w*|\bbugs?\b|\berrat(um|a)\b|\bwrong\b|gap in (the|a) proof|(fixed|fixes|fixing|corrected|corrects|correcting) (an?|the|some|several|two|three) (?!typo|misprint|minor|small|reference|citation|title|author|affiliation|acknowledg|format|link|url|metadata|abstract|layout|spelling|gramma|notation|wording)', re.I)
def pick(e):
    i = re.search(r'<id>http://arxiv.org/abs/([^<]+?)v(\d+)</id>', e); c = re.search(r'<arxiv:comment[^>]*>(.*?)</arxiv:comment>', e, re.S)
    return i.group(1), int(i.group(2)), re.sub(r'\s+', ' ', c.group(1)) if c else ''
tot_all = {k: 0 for k in ('revised', 'status_or_change', 'typo', 'error', 'no_comment')}; found = {}
for cat in ('quant-ph', 'cs.LG'):
    q = 'cat:%s AND submittedDate:[202410010000 TO 202412312359]' % cat
    tot, a = fetch(q, 0, 1000, pick); time.sleep(3.2); tot, b = fetch(q, 1000, 500, pick); time.sleep(3.2); rows = a + b; n = len(rows)
    rev = [(i, c) for i, v, c in rows if v >= 2]; nr = len(rev); sc = ty = er = nc = 0; got = []
    for i, c in rev:
        t = TOPIC.sub(' ', c)
        if not c: nc += 1
        if STATUS.search(c) or CHANGE.search(c): sc += 1
        if TYPO.search(c): ty += 1
        if ERROR.search(t): er += 1; got.append(i)
    found[cat] = got
    for k, v in zip(('revised', 'status_or_change', 'typo', 'error', 'no_comment'), (nr, sc, ty, er, nc)): tot_all[k] += v
    pe = er / nr if nr else 0; se = math.sqrt(pe * (1 - pe) / nr) if nr else 0
    print('%-8s first %d papers from 1 October 2024: revised %d (%.1f%%)' % (cat, n, nr, 100 * nr / n))
    print('   of the revised: no comment at all %d | STATUS or CHANGE %d (%.1f%%) | TYPO %d | ERROR %d (%.1f%%, 95%% %.1f to %.1f)' % (nc, sc, 100 * sc / nr, ty, er, 100 * pe, 100 * max(0, pe - 1.96 * se), 100 * (pe + 1.96 * se)))
R = tot_all['revised']; E_ = tot_all['error']
print('both samples: revised %d | STATUS or CHANGE %d (%.1f%%) | TYPO %d | ERROR %d (%.2f%%) | no comment %d' % (R, tot_all['status_or_change'], 100 * tot_all['status_or_change'] / R, tot_all['typo'], E_, 100 * E_ / R, tot_all['no_comment']))
print('at this rate, 100,000 revised papers would hold about %d author-labelled errors' % round(1e5 * E_ / R))
print('F1 at least 40 in 100 revised have STATUS or CHANGE: %s' % ('MET' if tot_all['status_or_change'] / R >= 0.40 else 'NOT MET'))
print('F2 fewer than 5 in 100 revised have ERROR: %s' % ('MET' if E_ / R < 0.05 else 'NOT MET'))
print('F3 at least 10 ERROR comments: %s' % ('MET' if E_ >= 10 else 'NOT MET'))
print('F4 TYPO at least 3 times ERROR: %s' % ('MET' if tot_all['typo'] >= 3 * E_ else 'NOT MET'))
print('SINK (no ERROR comment): %s' % ('SINKS' if E_ == 0 else 'does not sink'))
json.dump(found, open(os.path.join(os.path.dirname(__file__), 'idea-087-error-comment-papers.json'), 'w'))
