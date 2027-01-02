"""Idea 94, first look (1 Jan 2027). ONE COUNT.
Question: a proof checker certifies that a proof proves a STATEMENT. Whether that statement means what the paper's
theorem means depends on the definitions the statement is written in. Definitions from the shared library (Mathlib) have
been read by many people. Definitions written for the occasion have not. So: in a large public release of machine-written
mathematics with machine-checked statements, how many home-made declarations stand in front of each checked statement?

Data: github.com/openai/math at commit a2bbc6fd79ca59f967fa6599169d1e688ca75185 (state of 31 December 2026), fetched
1 Jan 2027 by idea-094-fetch.sh into a local folder (not kept in this repository): CONTENTS.md, every page lean/docs/NNN.md
that CONTENTS.md links, and every file those pages link under lean/ComparatorChallenges/ (each page has a table
"Comparator links" giving, for each result, a file and the line range of its statement). This script runs no proof and
compares no statement with any paper. It counts text.

WHAT IS COUNTED, fixed before any file was opened by a script:
  A STATEMENT = one link of the form  ComparatorChallenges/<file>.lean#L<a>-L<b>  (or #L<a>) in a page's table.
  BEFORE IT   = lines 1 to a-1 of that file.
  A HOME-MADE DECLARATION = a line in that stretch that, after optional leading spaces, attributes (@[...]) and the words
      private / protected / noncomputable / unsafe / partial, begins with one of:
      def, abbrev, structure, class, inductive, instance, opaque, axiom.
      (theorem and lemma are not counted: they add no new vocabulary.)
  STATEMENT LENGTH = b - a + 1 lines (1 for a single-line link).
  LIBRARY-ONLY FILE = every line starting with "import " names a module beginning with Mathlib, Lean, Std, Init,
      Batteries, Aesop, Qq, Plausible or ProofWidgets.
  A family's value = the median over its statements. DECEMBER / SEPTEMBER-ONLY and NAMES A CONJECTURE are taken from
  CONTENTS.md exactly as in idea 92's script.

What I had seen before writing the guesses (so the reader can discount them): the layout of the page for family 387 and
its eleven line ranges (they begin at lines 626, 185, 153, 223, 11, 30, 180, 270, 302, 158 and 761); that one comparator
file is 648 bytes long; the titles of the pages 388 to 391. Not seen: the inside of any .lean file, any other page, the
comparator's own README, any count.

GUESSES AND PASS MARKS (probability that the pass mark is met):
 G1 (0.60) Over all statements, the median number of home-made declarations before a statement is 3 or more.
 G2 (0.55) Fewer than 30 percent of statements have none before them.
 G3 (0.60) The median family value among DECEMBER families is at least twice that among SEPTEMBER-ONLY families
           (if the September value is 0, the December value must be 2 or more).
 G4 (0.55) The median family value among families that name a conjecture is higher than among those that name none.
 G5 (0.50) At least 80 percent of comparator files are library-only.
 G6 (0.65) The median statement is 8 lines long or shorter.
Expected met: 3.45 of 6.
WHAT WOULD SINK THE IDEA: 70 percent or more of statements with nothing home-made before them AND 80 percent or more of
files library-only. Then checked statements mostly stand directly on the shared library and the worry has little to bite on.
THE DRAFTER'S OWN BET: G2 will be met, and the largest piles will sit under the most famous claims.
A count of declarations is a proxy: a short home-made definition can be harmless and a single one can change a meaning.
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
stm = []; missing_pages = 0; missing_files = set(); fams_with = 0
for num, f in sorted(fam.items()):
    if not f['doc']: continue
    p = D + 'docs/' + f['doc'] + '.md'
    if not os.path.exists(p): missing_pages += 1; continue
    page = open(p, encoding='utf-8').read(); got = 0
    for m in re.finditer(r'\]\(\.\./ComparatorChallenges/([^)#\s]+\.lean)#L(\d+)(?:-L(\d+))?\)', page):
        name, a, b = m.group(1), int(m.group(2)), int(m.group(3) or m.group(2)); L = lean(name)
        if L is None: missing_files.add(name); continue
        before = L[:a - 1]; stm.append(dict(num=num, file=name, a=a, n=b - a + 1, decl=sum(1 for x in before if DECL.match(x)))); got += 1
    fams_with += got > 0
print('families in CONTENTS.md:', len(fam), '; with a Lean page linked:', sum(1 for f in fam.values() if f['doc']), '; pages missing locally:', missing_pages)
print('statements counted:', len(stm), 'in', len(set(s['file'] for s in stm)), 'files, from', fams_with, 'families; files missing locally:', len(missing_files))
if len(stm) < 200: print('Fewer than 200 statements: the run does not count.'); sys.exit()
d = sorted(s['decl'] for s in stm); n = len(d); med = st.median(d); zero = sum(1 for x in d if x == 0)
print('home-made declarations before a statement: median %s, mean %.1f, quartiles %s and %s, largest %d' % (med, sum(d) / n, d[n // 4], d[3 * n // 4], d[-1]))
print('statements with none before them: %d of %d = %.1f percent; with 10 or more: %d = %.1f percent; with 50 or more: %d = %.1f percent' % (zero, n, 100.0 * zero / n, sum(1 for x in d if x >= 10), 100.0 * sum(1 for x in d if x >= 10) / n, sum(1 for x in d if x >= 50), 100.0 * sum(1 for x in d if x >= 50) / n))
ln = sorted(s['n'] for s in stm); print('statement length in lines: median %s, quartiles %s and %s, longest %d' % (st.median(ln), ln[n // 4], ln[3 * n // 4], ln[-1]))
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
G4 = cj[0] > nc[0]; G5 = 100.0 * lib / len(used) >= 80; G6 = st.median(ln) <= 8
met = [G1, G2, G3, G4, G5, G6]; print('G1..G6 met:', met, '=', sum(met), 'of 6; expected 3.45')
print('SINK MARK (70 percent or more with none before them AND 80 percent or more library-only):', 'REACHED' if (100.0 * zero / n >= 70 and 100.0 * lib / len(used) >= 80) else 'not reached')
