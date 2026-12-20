#!/usr/bin/env python3
"""Idea 69 control, the 'cheapest death' test named on its page.

Same data (oeis/oeisdata, commit 8946454, all of seq/). Did signed comments and formulas
rise in 2026 as much as notes of newly computed terms did? If so, the 2026 wave is
attention to the site and not computing.
Units: a line of type %C (comment) or %F (formula) that ends with a signature and date,
'- _Name_, Mon DD YYYY'. Year = year of that signature. Newcomer = first year the name
signs a line of that type.
PREDICTION, written on the idea's page before this script existed: computed terms rose by
a larger multiple than comments and formulas did. Made precise here, before running:
 C1. the 2026 count of signed comments+formulas is under 1.5 times its 2021-2024 mean
     (the extension notes were 1.95 times);
 C2. the 2026 number of distinct signers of comments+formulas is under 1.6 times its
     2021-2024 mean (extension-note signers were 2.75 times).
Only counts are printed; no names.
"""
import sys, os, glob, re, collections
root=sys.argv[1]
SIG=re.compile(r"- _([^_]+)_,? ([A-Z][a-z]{2}) (\d{1,2}),? (\d{4})\s*\)?\s*$")
cnt={t:collections.Counter() for t in ('C','F')}; who={t:collections.defaultdict(set) for t in ('C','F')}; first={t:{} for t in ('C','F')}
for d in sorted(os.listdir(os.path.join(root,'seq'))):
    for f in glob.glob(os.path.join(root,'seq',d,'*.seq')):
        for line in open(f,encoding='utf-8',errors='replace'):
            t=line[1:2]
            if line[:1]!='%' or t not in cnt: continue
            m=SIG.search(line.rstrip())
            if not m: continue
            y=int(m.group(4)); n=m.group(1)
            cnt[t][y]+=1; who[t][y].add(n); first[t][n]=min(first[t].get(n,9999),y)
print("year  comments signers new | formulas signers new")
for y in range(2018,2027):
    row=[]
    for t in ('C','F'):
        new=sum(1 for n in who[t][y] if first[t][n]==y); row.append(f"{cnt[t][y]:6d} {len(who[t][y]):5d} {new:4d}")
    print(y, ' | '.join(row))
tot=lambda y: cnt['C'][y]+cnt['F'][y]
sg=lambda y: len(who['C'][y]|who['F'][y])
b=sum(tot(y) for y in range(2021,2025))/4; bs=sum(sg(y) for y in range(2021,2025))/4
print(f"C1 comments+formulas 2026: {tot(2026)}; mean 2021-2024: {b:.1f}; ratio {tot(2026)/b:.2f}  (extension notes: 1.95)")
print(f"C2 distinct signers 2026: {sg(2026)}; mean 2021-2024: {bs:.1f}; ratio {sg(2026)/bs:.2f}  (extension-note signers: 2.75)")
