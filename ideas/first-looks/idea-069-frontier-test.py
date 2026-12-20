#!/usr/bin/env python3
"""Idea 69 first look: is the frontier of computed terms moving faster in 2026?

Data: github.com/oeis/oeisdata, commit 8946454 (19 Dec 2026), every file under seq/.
Unit: an EXTENSION NOTE, a line of type %E that says new terms were added and is signed
and dated: 'a(21)-a(26) from _Name_, Apr 19 2017' or 'More terms from _Name_, ...'.
The year is the year in that signature. Three directories (A100, A200, A300) were looked
at to write the pattern; the count below runs over every directory, once.

PREDICTIONS, written before the count was run:
 P1. Extension notes dated 2026 number at least 1.5 times the yearly mean of 2021-2024.
 P2. Among entries tagged 'hard' or 'more' (few terms known, more wanted), the 2026 count is
     a larger multiple of the 2021-2024 mean than among other entries, by a factor of 1.3.
 P3. The number of distinct signers of extension notes in 2026 is at least 1.3 times the
     yearly mean of 2021-2024.
2026 is not quite complete (the snapshot is 19 December) and notes still awaiting editors
are not in the files, so 2026 is, if anything, undercounted.
Only counts are printed; no names.
"""
import sys, os, glob, re, collections
root=sys.argv[1]
PAT=re.compile(r"((a\(\d+\)[^.;]{0,60})|more terms|terms|extended|extension)[^.;]{0,30}\bfrom _([^_]+)_,? ([A-Z][a-z]{2}) (\d{1,2}),? (\d{4})", re.I)
allc=collections.Counter(); hard=collections.Counter(); other=collections.Counter(); signers=collections.defaultdict(set); nfiles=0
for d in sorted(os.listdir(os.path.join(root,'seq'))):
    for f in glob.glob(os.path.join(root,'seq',d,'*.seq')):
        nfiles+=1; notes=[]; kw=''
        for line in open(f,encoding='utf-8',errors='replace'):
            c=line[:2]
            if c=='%E':
                for m in PAT.finditer(line): notes.append((int(m.group(6)), m.group(3)))
            elif c=='%K': kw=line[11:].strip()
        if not notes: continue
        ks=set(kw.split(','))
        ishard=bool(ks & {'hard','more'})
        for y,who in notes:
            allc[y]+=1; (hard if ishard else other)[y]+=1; signers[y].add(who)
print(f"{nfiles} files; extension notes found: {sum(allc.values())}")
print("year  all  hard_or_more  other  distinct_signers")
for y in range(2010,2027): print(f"{y} {allc[y]:6d} {hard[y]:8d} {other[y]:8d} {len(signers[y]):6d}")
base=lambda c: sum(c[y] for y in range(2021,2025))/4
print(f"P1 2026 all: {allc[2026]}; mean 2021-2024: {base(allc):.1f}; ratio {allc[2026]/base(allc):.2f}")
rh=hard[2026]/base(hard); ro=other[2026]/base(other)
print(f"P2 hard or more: 2026 {hard[2026]}, mean {base(hard):.1f}, ratio {rh:.2f}; other: 2026 {other[2026]}, mean {base(other):.1f}, ratio {ro:.2f}; ratio of ratios {rh/ro:.2f}")
bs=sum(len(signers[y]) for y in range(2021,2025))/4
print(f"P3 distinct signers 2026: {len(signers[2026])}; mean 2021-2024: {bs:.1f}; ratio {len(signers[2026])/bs:.2f}")
