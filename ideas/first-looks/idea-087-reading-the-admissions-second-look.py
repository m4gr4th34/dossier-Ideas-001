# Idea 87, second look (30 Dec 2026): are the comments the wording rule marked as ERROR really admissions of an error?
# WRITTEN BEFORE THE COMMENTS WERE READ (30 Dec 2026, about 16:45 PT). One reading, by the AI drafter.
# The first look marked 28 revised papers (24 in quant-ph, 4 in cs.LG) whose latest comment has error wording.
# Step 1 (mode "fetch"): fetch those 28 comments and write them, numbered, to a scratch file OUTSIDE the repository
#   (comments can name people; they are not published). Step 2: the drafter reads each once and gives one label:
#     A  the comment admits an error in an EARLIER VERSION OF THE SAME PAPER, now fixed
#     T  the error word belongs to the paper's topic or to something else (not an admission)
#     O  an error admitted in other work (an erratum to a different paper, a comment on someone else's error) or unclear
#   and, for each A, whether the comment says WHERE the error was (a theorem, lemma, equation, proof, figure, table, section).
# Step 3 (mode "score"): count.
#   R1 (probability 55%): at least 15 of the 28 are A.
#   R2 (probability 60%): in quant-ph at least 5 of the 24 are T: the wording rule over-counts where "error" is a topic word.
#   R3 (probability 50%): at least 5 of the A comments say where the error was.
#   SINK: fewer than 5 A in all.
# Known limits: one reader, the AI that proposed the idea, and it can see which field each comment is from; 28 comments.
import re, sys, os, json, time, urllib.request, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__)); IDS = json.load(open(os.path.join(HERE, 'idea-087-error-comment-papers.json')))
LAB = os.path.join(HERE, 'idea-087-admission-labels.txt'); SCRATCH = '/tmp/idea087-comments.txt'
rows = [(cat, i) for cat in ('quant-ph', 'cs.LG') for i in IDS[cat]]
if sys.argv[1:] == ['fetch']:
    url = 'https://export.arxiv.org/api/query?' + urllib.parse.urlencode({'id_list': ','.join(i for c, i in rows), 'max_results': 100})
    x = urllib.request.urlopen(url, timeout=120).read().decode(); got = {}
    for e in x.split('<entry>')[1:]:
        i = re.search(r'<id>http://arxiv.org/abs/([^<]+?)v\d+</id>', e).group(1); c = re.search(r'<arxiv:comment[^>]*>(.*?)</arxiv:comment>', e, re.S)
        got[i] = re.sub(r'\s+', ' ', c.group(1)) if c else ''
    with open(SCRATCH, 'w') as f:
        for n, (cat, i) in enumerate(rows, 1): f.write('%d | %s | %s\n' % (n, cat, got.get(i, '(missing)')))
    print('wrote %d comments to the scratch file' % len(rows))
else:
    lab = [l.split() for l in open(LAB) if l.strip() and not l.startswith('#')]; assert len(lab) == len(rows), (len(lab), len(rows))
    A = [(rows[k][0], l) for k, l in enumerate(lab) if l[1] == 'A']; T = [(rows[k][0], l) for k, l in enumerate(lab) if l[1] == 'T']; O = len(lab) - len(A) - len(T)
    where = sum(1 for c, l in A if len(l) > 2 and l[2] == 'where'); Tq = sum(1 for c, l in T if c == 'quant-ph'); Aq = sum(1 for c, l in A if c == 'quant-ph'); Ac = len(A) - Aq
    print('comments read: %d | A, admits an error in its own earlier version: %d (quant-ph %d, cs.LG %d) | T, topic word or other use: %d (quant-ph %d) | O, other work or unclear: %d' % (len(lab), len(A), Aq, Ac, len(T), Tq, O))
    print('of the %d admissions, %d say where the error was' % (len(A), where))
    print('corrected rates: quant-ph %d of 847 revised = %.1f in 100; cs.LG %d of 827 revised = %.1f in 100; both %d of 1674 = %.2f in 100' % (Aq, 100 * Aq / 847, Ac, 100 * Ac / 827, len(A), 100 * len(A) / 1674))
    print('at the corrected rate, 100,000 revised papers would hold about %d author-labelled errors' % round(1e5 * len(A) / 1674))
    print('R1 at least 15 of 28 are A: %s' % ('MET' if len(A) >= 15 else 'NOT MET'))
    print('R2 at least 5 of the quant-ph 24 are T: %s' % ('MET' if Tq >= 5 else 'NOT MET'))
    print('R3 at least 5 admissions say where: %s' % ('MET' if where >= 5 else 'NOT MET'))
    print('SINK (fewer than 5 A): %s' % ('SINKS' if len(A) < 5 else 'does not sink'))
