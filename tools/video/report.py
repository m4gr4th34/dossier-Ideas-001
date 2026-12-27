import sys, re, difflib
for e in sys.argv[1:]:
    L = open('/tmp/recap/eps/%s.check.txt' % e).read().split('\n'); norm = lambda s: re.sub(r'[^a-z0-9 ]', '', s.lower())
    print('==', e, '|', [l for l in L if l.startswith('take pitch')][0], '| pitches', ' '.join(l.split()[2] for l in L if re.match(r's\d  pitch', l)), '| no-pause cuts:', sum('NO PAUSE' in l for l in L))
    for i, l in enumerate(L):
        if l.startswith('   script:'):
            a, b = norm(l[10:]), norm(L[i + 1][10:]); r = difflib.SequenceMatcher(None, a.split(), b.split()).ratio()
            if r < 0.9: print('   %.2f S: %s\n        H: %s' % (r, l[11:], L[i + 1][11:]))
