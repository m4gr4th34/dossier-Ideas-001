#!/usr/bin/env python3
"""install_kinds.py <new_kinds_file.py> [viz3.py] : puts the methods in that file into the CURRENT viz3.py, just before k_twin, between two marker lines.
Run it again after every edit: it replaces only its own block, so other people's changes stay. It refuses if a method name is already taken, keeps a dated copy of
viz3.py in /tmp/recap/out, and checks that the result compiles before writing it."""
import os, re, shutil, sys, time
if len(sys.argv) < 2: raise SystemExit(__doc__)
src = sys.argv[1]; viz = sys.argv[2] if len(sys.argv) > 2 else '/tmp/recap/src/viz3.py'; tag = os.path.basename(src); new = open(src).read().rstrip('\n') + '\n'; v = open(viz).read()
A, B = '    # >>> %s\n' % tag, '    # <<< %s\n' % tag
if A in v: i, j = v.index(A), v.index(B) + len(B); rest = v[:i] + v[j:]
else: rest = v
D = re.compile(r'^    def (\w+)\(', re.M); mine = D.findall(new); dup = sorted(set(mine) & set(D.findall(rest))) + sorted({n for n in mine if mine.count(n) > 1})
if dup: raise SystemExit('these names are taken in viz3.py, and would silently change older pictures: %s. Rename yours.' % ', '.join(dup))
if rest.count('    def k_twin(') != 1: raise SystemExit('k_twin not found once in ' + viz)
out = rest.replace('    def k_twin(', A + new + B + '    def k_twin('); compile(out, viz, 'exec')
os.makedirs('/tmp/recap/out', exist_ok=True); shutil.copy2(viz, '/tmp/recap/out/viz3.%s.py' % time.strftime('%m%d-%H%M%S')); open(viz, 'w').write(out); print('installed %d methods from %s' % (len(mine), tag))
