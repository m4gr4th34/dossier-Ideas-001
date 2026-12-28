# Idea 76 follow-up, NOT blind (run after the first result was seen): the first run looked only for headings with a few words.
# Here: which headings do the READMEs use, and how many READMEs speak of limits in running text without such a heading?
import re, sys, glob, os, collections
files = sorted(glob.glob(os.path.join(sys.argv[1], 'notes', '*', 'README.md'))); heads = collections.Counter(); prose = 0; anyh = 0; first = re.compile(r'^#{1,6}\s.*(limit|not claimed|caveat|what this does not|scope)', re.I | re.M)
WORDS = re.compile(r'not (been )?(proved|proven|verified|checked|claimed|shown|established)|does not (prove|show|establish|claim|cover)|unverified|conjectur|heuristic|assum(e|es|ed|ing|ption)|open (problem|question)|not peer|caveat|limitation', re.I)
for f in files:
    s = open(f, encoding='utf-8', errors='replace').read(); hs = re.findall(r'^#{1,6}\s+(.+?)\s*$', s, re.M)
    for h in set(re.sub(r'[^a-z ]', '', x.lower()).strip() for x in hs[1:]): heads[h] += 1
    if not first.search(s):
        anyh += 1; prose += bool(WORDS.search(s))
print('READMEs: %d' % len(files)); print('most common headings (READMEs using each):')
for h, c in heads.most_common(14): print('   %3d  %s' % (c, h))
print('READMEs with no limits heading: %d; of those, with limiting words in the running text (not proved, does not show, assumes, conjecture, open problem, heuristic, caveat): %d = %.1f percent' % (anyh, prose, 100.0 * prose / anyh))
