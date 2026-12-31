# Idea 87, third look (30 Dec 2026): where does mathematics sit? Same rule, same reading, one more field.
# WRITTEN BEFORE THE RUN (30 Dec 2026, about 17:00 PT). One run, one reading by the AI drafter.
# The first two looks found author-admitted errors in 21 of 847 revised quant-ph papers (2.5 in 100) and 3 of 827 revised
# cs.LG papers (0.4 in 100). Mathematics is where others have already mined such notes. Sample: the first 1,500 papers listed
# in math.CO (combinatorics) submitted from 1 October 2024, in order of submission; the same wording rule on the latest
# comment of revised papers; then every marked comment read once and labelled A, T or O as in the second look, with "where".
#   M1 (probability 60%): the wording rule marks at least 2.8 in 100 revised math.CO papers (the quant-ph share or more).
#   M2 (probability 55%): at least 8 in 10 of the marked comments are A (mathematics has no "error" topic word).
#   M3 (probability 50%): at least half of the A comments say where the error was.
#   SINK: fewer than 5 marked comments.
# Known limits: one subfield stands for mathematics; one reader, the AI that proposed the idea; latest comment only.
import re, sys, os, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from _arxiv_common import fetch
src = open(os.path.join(HERE, 'idea-087-what-authors-say-they-fixed.py')).read()
ns = {'re': re}; exec(src.split('from _arxiv_common import fetch')[1].split('def pick')[0], ns)      # the first look's wording rule, unchanged
TOPIC, ERROR = ns['TOPIC'], ns['ERROR']; IDS = os.path.join(HERE, 'idea-087-math-error-comment-papers.json'); LAB = os.path.join(HERE, 'idea-087-math-admission-labels.txt'); SCRATCH = '/tmp/idea087-math-comments.txt'
def pick(e):
    i = re.search(r'<id>http://arxiv.org/abs/([^<]+?)v(\d+)</id>', e); c = re.search(r'<arxiv:comment[^>]*>(.*?)</arxiv:comment>', e, re.S)
    return i.group(1), int(i.group(2)), re.sub(r'\s+', ' ', c.group(1)) if c else ''
if sys.argv[1:] == ['fetch']:
    q = 'cat:math.CO AND submittedDate:[202410010000 TO 202412312359]'
    tot, a = fetch(q, 0, 1000, pick); time.sleep(3.2); tot, b = fetch(q, 1000, 500, pick); rows = a + b
    rev = [(i, c) for i, v, c in rows if v >= 2]; got = [(i, c) for i, c in rev if ERROR.search(TOPIC.sub(' ', c))]
    json.dump({'read': len(rows), 'revised': len(rev), 'marked': [i for i, c in got]}, open(IDS, 'w'))
    with open(SCRATCH, 'w') as f:
        for n, (i, c) in enumerate(got, 1): f.write('%d | %s\n' % (n, c))
    print('math.CO first %d papers from 1 October 2024: revised %d (%.1f%%); error wording in %d (%.1f in 100 revised)' % (len(rows), len(rev), 100 * len(rev) / len(rows), len(got), 100 * len(got) / len(rev)))
else:
    d = json.load(open(IDS)); lab = [l.split() for l in open(LAB) if l.strip() and not l.startswith('#')]; assert len(lab) == len(d['marked'])
    A = [l for l in lab if l[1] == 'A']; T = sum(l[1] == 'T' for l in lab); O = sum(l[1] == 'O' for l in lab); where = sum(len(l) > 2 and l[2] == 'where' for l in A); m = len(lab); R = d['revised']
    print('math.CO first %d papers from 1 October 2024: revised %d; error wording in %d (%.1f in 100 revised)' % (d['read'], R, m, 100 * m / R))
    print('comments read: %d | A, admits an error in its own earlier version: %d | T: %d | O: %d | of the A, %d say where' % (m, len(A), T, O, where))
    print('admissions per 100 revised papers: math.CO %.1f (quant-ph 2.5, cs.LG 0.4 from the first two looks)' % (100 * len(A) / R))
    print('M1 rule marks at least 2.8 in 100 revised: %s' % ('MET' if 100 * m / R >= 2.8 else 'NOT MET'))
    print('M2 at least 8 in 10 marked are A: %s' % ('MET' if len(A) >= 0.8 * m else 'NOT MET'))
    print('M3 at least half of the A say where: %s' % ('MET' if where >= 0.5 * len(A) else 'NOT MET'))
    print('SINK (fewer than 5 marked): %s' % ('SINKS' if m < 5 else 'does not sink'))
