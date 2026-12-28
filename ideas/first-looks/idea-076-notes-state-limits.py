"""Idea 76 first look: do AI-written research notes say what they do not show?

Written BEFORE any count was made. One run. Everything printed is reported.

Data: the README of every note in the public repository github.com/anthropics/crypto-notes (commit a9d52cd of 22 December 2026):
223 folders of research notes written by an AI system, many with machine-checked proofs. Critics of the release say its
"proved in Lean" labels outrun what the proofs establish. This test asks a narrower question that a script can answer: does each
note's own front page carry a section on its limits? What the drafter had seen before writing this: the list of folder names and
four READMEs (000000, 000140, 000220, 000221), three of which have a "Limits" heading. The drafter is an AI system of the same
family as the notes' author. It is a count of headings and words, not a judgment of whether the limits stated are the right ones.

Definitions (fixed before the run; case-insensitive):
  LIMITS = a markdown heading line containing "limit", "not claimed", "caveat", "what this does not" or "scope"
  LEAN   = the word "Lean" appears anywhere in the README
  PAPER  = the README names an outside paper by arXiv number (four digits, a dot, four or five digits) or the word "ePrint"

Predictions and pass marks:
  P1  At least 80 percent of the READMEs have a LIMITS heading.
  P2  At least 60 percent mention Lean.
  P3  Among READMEs that mention Lean, at least 85 percent have a LIMITS heading.
  P4  At most 30 percent name an outside paper (PAPER).
"""
import re, sys, glob, os, statistics
print(__doc__)
root = sys.argv[1]; files = sorted(glob.glob(os.path.join(root, 'notes', '*', 'README.md'))); n = len(files)
LIM = re.compile(r'^#{1,6}\s.*(limit|not claimed|caveat|what this does not|scope)', re.I | re.M); LEAN = re.compile(r'\bLean\b'); PAPER = re.compile(r'\b\d{4}\.\d{4,5}\b|eprint', re.I)
rows = []
for f in files:
    s = open(f, encoding='utf-8', errors='replace').read(); m = LIM.search(s); lw = 0
    if m:
        rest = s[m.end():]; nxt = re.search(r'^#{1,6}\s', rest, re.M); lw = len((rest[:nxt.start()] if nxt else rest).split())
    rows.append((bool(m), bool(LEAN.search(s)), bool(PAPER.search(s)), len(s.split()), lw))
pc = lambda a, b: 100.0 * a / b if b else float('nan')
lim = sum(r[0] for r in rows); lean = sum(r[1] for r in rows); both = sum(r[0] and r[1] for r in rows); pap = sum(r[2] for r in rows); nolean = n - lean; lim_nolean = sum(r[0] and not r[1] for r in rows)
print('READMEs read: %d' % n)
print('with a limits heading: %d of %d = %.1f percent' % (lim, n, pc(lim, n)))
print('mentioning Lean: %d of %d = %.1f percent' % (lean, n, pc(lean, n)))
print('of those mentioning Lean, with a limits heading: %d of %d = %.1f percent' % (both, lean, pc(both, lean)))
print('of those not mentioning Lean, with a limits heading: %d of %d = %.1f percent' % (lim_nolean, nolean, pc(lim_nolean, nolean)))
print('naming an outside paper: %d of %d = %.1f percent' % (pap, n, pc(pap, n)))
print('median README length: %d words; median length of the limits section where there is one: %d words' % (statistics.median(r[3] for r in rows), statistics.median([r[4] for r in rows if r[0]] or [0])))
print('limits sections under 30 words: %d of %d' % (sum(1 for r in rows if r[0] and r[4] < 30), lim))
print()
print('P1 at least 80 percent have a limits heading:        %s' % ('MET' if pc(lim, n) >= 80 else 'NOT MET'))
print('P2 at least 60 percent mention Lean:                 %s' % ('MET' if pc(lean, n) >= 60 else 'NOT MET'))
print('P3 at least 85 percent of Lean notes state limits:   %s' % ('MET' if pc(both, lean) >= 85 else 'NOT MET'))
print('P4 at most 30 percent name an outside paper:         %s' % ('MET' if pc(pap, n) <= 30 else 'NOT MET'))
