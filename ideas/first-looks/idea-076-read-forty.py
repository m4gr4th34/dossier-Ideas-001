#!/usr/bin/env python3
"""Idea 76, second look: READ forty front pages. Do they say what the result does not show?

The first look (27 December 2026) counted headings: 39 of 223 front pages have a section on limits. A count of headings cannot
tell a note that hides its limits from a note that states them in a sentence. This look reads.

WRITTEN BEFORE ANY PASSAGE WAS READ. What the drafter had seen: the first look's counts (39 of 223 with a limits heading; 160 of
the 184 without one contain limiting words), four front pages read on 27 December (000000, 000140, 000220, 000221), and press
reports of an outside review which say that many of the limits the review lists come from the notes' own documents.

Data: github.com/anthropics/crypto-notes, commit a9d52cd, files notes/*/README.md (the same local copy as the first look).
Draw: 40 of the 222 note folders numbered 000001 to 000222, at random without replacement, seed 76.
For each drawn front page the script keeps its headings and up to four passages of about 90 words around limiting words, each
with its position on the page (percent of the way down). The AI drafter reads the kept passages once and gives each note one label:
  S  states a SPECIFIC limit: names at least one concrete thing the result or proof does not establish (an assumption that is
     not proved, a case not covered, a step not machine-checked, a gap between the formal statement and the claim in the title)
  G  generic hedging only (no concrete thing named)
  N  nothing found in the kept passages
and, for S, where the first specific limit stands: T (top third of the page) or L (later).
For notes that mention Lean, a second mark: K if the page says specifically what is NOT machine-checked or what the Lean
statement leaves out, else k.
The passages are not published (they cite other people's papers by author); the list of drawn notes and the labels are.
The reader is an AI system of the same family as the notes' author: a reader inclined to recognise its own way of hedging.

Predictions, each with the drafter's probability:
  F1 (0.70) at least 28 of the 40 are S.
  F2 (0.60) fewer than half of the S notes have their first specific limit in the top third of the page.
  F3 (0.65) of drawn notes that mention Lean, at least 60 percent are K.
  F4 (0.60) of drawn notes WITHOUT a limits heading, at least 60 percent are S.
  F5 (0.55) at most 4 of the 40 are N.
SINK: fewer than 16 of the 40 are S. Then the first look's headline stands whole and "they say it, in the small print" is false.
Run:  python3 idea-076-read-forty.py draw /path/to/repo   then, after one reading,   python3 idea-076-read-forty.py score /path/to/repo
"""
import re, sys, os, glob, random
LIM = re.compile(r'^#{1,6}\s.*(limit|not claimed|caveat|what this does not|scope)', re.I | re.M)
LEAN = re.compile(r'\bLean\b')
WORDS = re.compile(r'not (been |yet )?(proved|proven|verified|checked|claimed|shown|established|formali[sz]ed|covered|machine)|does not (prove|show|establish|claim|cover|imply|give|address)|do not (prove|show|establish|claim|cover)|unverified|unproved|unproven|conjectur|heuristic|assum(e|es|ed|ing|ption)|open (problem|question)|caveat|limitation|out of scope|outside the scope|left open|\bsorry\b|\baxiom|only (for|when|in the|under|holds)|no claim|not a proof|informal', re.I)
def sample(root):
    dirs = sorted(d for d in os.listdir(os.path.join(root, 'notes')) if re.match(r'\d{6}-', d) and not d.startswith('000000'))
    random.seed(76); return len(dirs), sorted(random.sample(dirs, 40))
def passages(s):
    words = s.split(); out = []; last = -10**9
    # word index of each match
    idx = []; pos = 0; starts = []
    for w in words:
        i = s.find(w, pos); starts.append(i); pos = i + len(w)
    for m in WORDS.finditer(s):
        wi = max(0, sum(1 for st in starts if st <= m.start()) - 1)
        if wi - last < 90: continue
        last = wi; out.append((round(100 * wi / max(1, len(words))), ' '.join(words[max(0, wi - 45):wi + 45])))
    return len(words), out
if __name__ == '__main__':
    mode, root = sys.argv[1], sys.argv[2]; n, picked = sample(root)
    if mode == 'draw':
        print(__doc__); print('note folders to draw from: %d; drawn: %d' % (n, len(picked)))
        keep = open('/tmp/idea076-passages.txt', 'w'); tot = 0
        for d in picked:
            s = open(os.path.join(root, 'notes', d, 'README.md'), encoding='utf-8', errors='replace').read()
            nw, ps = passages(s); heads = re.findall(r'^#{1,6}\s+(.+?)\s*$', s, re.M)
            # spread the kept passages over the page: first, last and two between
            if len(ps) > 4: ps = [ps[0], ps[len(ps)//3], ps[2*len(ps)//3], ps[-1]]
            tot += len(ps)
            print('%s  words %5d  limits-heading %s  lean %s  matches-kept %d' % (d[:6], nw, 'Y' if LIM.search(s) else 'n', 'Y' if LEAN.search(s) else 'n', len(ps)))
            keep.write('=== %s | heading %s | lean %s | words %d\nHEADS: %s\n' % (d, 'Y' if LIM.search(s) else 'n', 'Y' if LEAN.search(s) else 'n', nw, ' / '.join(h[:50] for h in heads[:14])))
            for p, t in ps: keep.write('  ~%d%%~ %s\n' % (p, t))
        print('passages kept for reading: %d (in a scratch file, not published)' % tot)
    else:
        lab = {}
        for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'idea-076-read-forty-labels.txt')):
            if l.strip() and not l.startswith('#'):
                a = l.split(); lab[a[0]] = a[1:]
        rows = []
        for d in picked:
            s = open(os.path.join(root, 'notes', d, 'README.md'), encoding='utf-8', errors='replace').read()
            rows.append((d[:6], bool(LIM.search(s)), bool(LEAN.search(s)), lab[d[:6]]))
        S = [r for r in rows if r[3][0] == 'S']; G = [r for r in rows if r[3][0] == 'G']; N = [r for r in rows if r[3][0] == 'N']
        top = [r for r in S if 'T' in r[3]]; lean = [r for r in rows if r[2]]; K = [r for r in lean if 'K' in r[3]]
        noh = [r for r in rows if not r[1]]; nohS = [r for r in noh if r[3][0] == 'S']; h = [r for r in rows if r[1]]; hS = [r for r in h if r[3][0] == 'S']
        print('read: %d notes. S (states a specific limit) %d; G (generic only) %d; N (nothing found) %d' % (len(rows), len(S), len(G), len(N)))
        print('of the %d S notes, first specific limit in the top third of the page: %d; later: %d' % (len(S), len(top), len(S) - len(top)))
        print('drawn notes that mention Lean: %d; of those, say specifically what is not machine-checked or what the Lean statement leaves out: %d' % (len(lean), len(K)))
        print('with a limits heading: %d, of which S %d; without: %d, of which S %d' % (len(h), len(hS), len(noh), len(nohS)))
        res = [('F1 at least 28 of 40 are S', len(S) >= 28, '%d' % len(S)), ('F2 fewer than half of S in the top third', len(top) * 2 < len(S), '%d of %d' % (len(top), len(S))),
               ('F3 at least 60 percent of Lean notes are K', len(K) >= 0.6 * len(lean), '%d of %d' % (len(K), len(lean))), ('F4 at least 60 percent of notes without a limits heading are S', len(nohS) >= 0.6 * len(noh), '%d of %d' % (len(nohS), len(noh))),
               ('F5 at most 4 of 40 are N', len(N) <= 4, '%d' % len(N))]
        for name, ok, why in res: print('%s: %s (%s)' % (name, 'MET' if ok else 'NOT MET', why))
        print('predictions met: %d of %d' % (sum(1 for r in res if r[1]), len(res)))
        print('SINK (fewer than 16 of 40 are S): %s' % ('SINKS' if len(S) < 16 else 'does not sink'))
