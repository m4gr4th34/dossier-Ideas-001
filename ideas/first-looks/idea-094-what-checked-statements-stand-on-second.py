"""Idea 94, SECOND count (1 Jan 2027). ONE COUNT. The first count (idea-094-what-checked-statements-stand-on.py, kept
beside this file with its output) did not count by its own rule: it took a statement to be a link WITH a line range, found
138 of them in 17 families, and its floor was 200. This file changes one definition and nothing else. The question, the
data, what a home-made declaration is, the six guesses, their probabilities, their pass marks and the sink mark are copied
unchanged from the first file.

What I had seen between the two counts (so the reader can discount this): the first count's three printed lines
(386 families, 258 with a Lean page, 138 statements in 85 files from 17 families) and the FORMS of the links in the pages:
422 links name a file with no line range, 132 give a range and 15 give one line. Still not seen: the inside of any .lean
file, the comparator's own README, any count of declarations.

THE ONE CHANGE:
  A STATEMENT = one link to a file under ComparatorChallenges/ in a page's table, with or without a line range.
  Where the link gives a line a, BEFORE IT = lines 1 to a-1, as in the first count.
  Where it gives none, the statement is taken to begin at the file's FIRST line that, after optional leading spaces,
  attributes and the words private / protected / noncomputable, begins with  theorem  or  lemma ; BEFORE IT = the lines
  above that one. A file with no such line is left out and counted as left out. (If a file states several theorems this
  takes the first, so it can only undercount what stands before a later one.)
  STATEMENT LENGTH is known only for links with a range; G6 is judged on those, and counts only if there are 100 or more.
  The run counts only if 200 or more statements can be placed.

UNCHANGED FROM THE FIRST FILE:
  A HOME-MADE DECLARATION = a line before the statement that, after optional leading spaces, attributes (@[...]) and the
      words private / protected / noncomputable / unsafe / partial, begins with one of:
      def, abbrev, structure, class, inductive, instance, opaque, axiom.  (theorem and lemma are not counted.)
  LIBRARY-ONLY FILE = every line starting with "import " names a module beginning with Mathlib, Lean, Std, Init,
      Batteries, Aesop, Qq, Plausible or ProofWidgets.
  A family's value = the median over its statements. DECEMBER / SEPTEMBER-ONLY and NAMES A CONJECTURE as in idea 92.
 G1 (0.60) Over all statements, the median number of home-made declarations before a statement is 3 or more.
 G2 (0.55) Fewer than 30 percent of statements have none before them.
 G3 (0.60) The median family value among DECEMBER families is at least twice that among SEPTEMBER-ONLY families
           (if the September value is 0, the December value must be 2 or more).
 G4 (0.55) The median family value among families that name a conjecture is higher than among those that name none.
 G5 (0.50) At least 80 percent of comparator files are library-only.
 G6 (0.65) The median statement is 8 lines long or shorter.
Expected met: 3.45 of 6.
WHAT WOULD SINK THE IDEA: 70 percent or more of statements with nothing home-made before them AND 80 percent or more of
files library-only.
THE DRAFTER'S OWN BET: G2 will be met, and the largest piles will sit under the most famous claims.
A count of declarations is a proxy: a short home-made definition can be harmless and a single one can change a meaning.
Data and commit as in the first file; this script runs no proof and compares no statement with any paper. It counts text.
"""
import re, sys, os, glob, statistics as st
D = sys.argv[1] if len(sys.argv) > 1 else '/tmp/i94/'
t = open(D + 'CONTENTS.md', encoding='utf-8').read()
heads = [(m.start(), int(m.group(1)), m.group(2), m.group(3)) for m in re.finditer(r'\*\*(\d{3})\. (.*?)\.\*\* ([^\n]*)', t)]
fam = {}
for k, (pos, num, title, desc) in enumerate(heads):
    end = heads[k + 1][0] if k + 1 < len(heads) else len(t); body = t[pos:end]
    plain = re.sub(r'\(\[Lean\].*', '', desc).strip(); low = (title + ' ' + plain).lower()
    months = set(re.findall(r'-(September|October|November|December)-\d{1,2}-2026', body))
    doc = re.search(r'\[Lean\]\(lean/docs/(\d+)\.md\)', body[:len(desc) + 400])
    fam[num] = dict(when='LATE' if 'December' in months else ('EARLY' if months == {'September'} else 'MID'), conj='conjecture' in low, doc=doc.group(1) if doc else None)
DECL = re.compile(r'^\s*(?:@\[[^\]]*\]\s*)*(?:(?:private|protected|noncomputable|unsafe|partial)\s+)*(def|abbrev|structure|class|inductive|instance|opaque|axiom)\b')
LIB = ('Mathlib', 'Lean', 'Std', 'Init', 'Batteries', 'Aesop', 'Qq', 'Plausible', 'ProofWidgets')
files = {}
def lean(name):
    if name not in files:
        p = D + 'lean/' + name.replace('/', '__')
        files[name] = open(p, encoding='utf-8', errors='replace').read().split('\n') if os.path.exists(p) else None
    return files[name]
THM = re.compile(r'^\s*(?:@\[[^\]]*\]\s*)*(?:(?:private|protected|noncomputable)\s+)*(theorem|lemma)\b')
stm = []; missing_pages = 0; missing_files = set(); fams_with = 0; no_thm = 0; ranged = 0
for num, f in sorted(fam.items()):
    if not f['doc']: continue
    p = D + 'docs/' + f['doc'] + '.md'
    if not os.path.exists(p): missing_pages += 1; continue
    page = open(p, encoding='utf-8').read(); got = 0
    for m in re.finditer(r'\]\(\.\./ComparatorChallenges/([^)#\s]+\.lean)(?:#L(\d+)(?:-L(\d+))?)?\)', page):
        name = m.group(1); L = lean(name)
        if L is None: missing_files.add(name); continue
        if m.group(2): a = int(m.group(2)); b = int(m.group(3) or m.group(2)); n_ = b - a + 1 if m.group(3) else None; ranged += m.group(3) is not None
        else:
            hit = [i for i, x in enumerate(L) if THM.match(x)]
            if not hit: no_thm += 1; continue
            a = hit[0] + 1; n_ = None
        before = L[:a - 1]; stm.append(dict(num=num, file=name, a=a, n=n_, decl=sum(1 for x in before if DECL.match(x)))); got += 1
    fams_with += got > 0
print('families in CONTENTS.md:', len(fam), '; with a Lean page linked:', sum(1 for f in fam.values() if f['doc']), '; pages missing locally:', missing_pages)
print('statements counted:', len(stm), 'in', len(set(s['file'] for s in stm)), 'files, from', fams_with, 'families; files missing locally:', len(missing_files), '; links left out for want of a theorem line:', no_thm, '; links with a line range:', ranged)
if len(stm) < 200: print('Fewer than 200 statements: the run does not count.'); sys.exit()
d = sorted(s['decl'] for s in stm); n = len(d); med = st.median(d); zero = sum(1 for x in d if x == 0)
print('home-made declarations before a statement: median %s, mean %.1f, quartiles %s and %s, largest %d' % (med, sum(d) / n, d[n // 4], d[3 * n // 4], d[-1]))
print('statements with none before them: %d of %d = %.1f percent; with 10 or more: %d = %.1f percent; with 50 or more: %d = %.1f percent' % (zero, n, 100.0 * zero / n, sum(1 for x in d if x >= 10), 100.0 * sum(1 for x in d if x >= 10) / n, sum(1 for x in d if x >= 50), 100.0 * sum(1 for x in d if x >= 50) / n))
ln = sorted(s['n'] for s in stm if s['n']); print('statement length in lines (links with a range only, %d of them): median %s, quartiles %s and %s, longest %d' % (len(ln), st.median(ln), ln[len(ln) // 4], ln[3 * len(ln) // 4], ln[-1]))
print('line at which the statement begins: median %s' % st.median([s['a'] for s in stm]))
fv = {}
for s in stm: fv.setdefault(s['num'], []).append(s['decl'])
fv = {k: st.median(v) for k, v in fv.items()}
def grp(sel): v = sorted(fv[k] for k in fv if sel(fam[k])); return (st.median(v) if v else float('nan')), len(v)
late, early, mid = grp(lambda f: f['when'] == 'LATE'), grp(lambda f: f['when'] == 'EARLY'), grp(lambda f: f['when'] == 'MID')
cj, nc = grp(lambda f: f['conj']), grp(lambda f: not f['conj'])
print('median family value: DECEMBER %s (%d families), SEPTEMBER-ONLY %s (%d), between %s (%d)' % (late[0], late[1], early[0], early[1], mid[0], mid[1]))
print('median family value: names a conjecture %s (%d families), names none %s (%d)' % (cj[0], cj[1], nc[0], nc[1]))
used = sorted(set(s['file'] for s in stm)); lib = 0; nolines = 0
for name in used:
    imps = [x.split()[1] for x in files[name] if x.startswith('import ') and len(x.split()) > 1]
    lib += all(i.split('.')[0] in LIB for i in imps); nolines += not imps
print('comparator files that are library-only: %d of %d = %.1f percent (files with no import line at all: %d)' % (lib, len(used), 100.0 * lib / len(used), nolines))
top = sorted(fv.items(), key=lambda kv: -kv[1])[:8]
print('the eight families with the largest family value (family number, value, December?, names a conjecture?):', [(k, v, fam[k]['when'] == 'LATE', fam[k]['conj']) for k, v in top])
G1 = med >= 3; G2 = 100.0 * zero / n < 30
G3 = (late[0] >= 2 * early[0]) if early[0] > 0 else late[0] >= 2
G4 = cj[0] > nc[0]; G5 = 100.0 * lib / len(used) >= 80; G6 = st.median(ln) <= 8 if len(ln) >= 100 else None
met = [G1, G2, G3, G4, G5, G6]; print('G1..G6 met:', met, '=', sum(1 for x in met if x), 'of', sum(1 for x in met if x is not None), 'judged; expected 3.45 of 6')
print('SINK MARK (70 percent or more with none before them AND 80 percent or more library-only):', 'REACHED' if (100.0 * zero / n >= 70 and 100.0 * lib / len(used) >= 80) else 'not reached')
