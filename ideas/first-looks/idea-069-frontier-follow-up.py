#!/usr/bin/env python3
"""Idea 69 follow-up, written after the first count was read (so not blind to it).

Same data, same pattern. Who is behind the 2026 rise, in counts only?
PREDICTION, written before this script was run: at least half of the people who signed an
extension note in 2026 had never signed one before, and they account for at least a third
of the 2026 notes. No names are printed.
"""
import sys, os, glob, re, collections
root=sys.argv[1]
PAT=re.compile(r"((a\(\d+\)[^.;]{0,60})|more terms|terms|extended|extension)[^.;]{0,30}\bfrom _([^_]+)_,? ([A-Z][a-z]{2}) (\d{1,2}),? (\d{4})", re.I)
MON={m:i+1 for i,m in enumerate('Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split())}
first={}; by=collections.defaultdict(collections.Counter); month=collections.Counter()
for d in sorted(os.listdir(os.path.join(root,'seq'))):
    for f in glob.glob(os.path.join(root,'seq',d,'*.seq')):
        for line in open(f,encoding='utf-8',errors='replace'):
            if line[:2]!='%E': continue
            for m in PAT.finditer(line):
                y=int(m.group(6)); who=m.group(3); mo=MON.get(m.group(4),0)
                by[y][who]+=1; first[who]=min(first.get(who,9999),y)
                if y>=2025: month[(y,mo)]+=1
for y in (2022,2023,2024,2025,2026):
    s=by[y]; new=[w for w in s if first[w]==y]; tot=sum(s.values())
    top10=sum(v for _,v in s.most_common(10))
    print(f"{y}: signers {len(s)}, new that year {len(new)} ({100*len(new)/len(s):.0f}%), notes by new signers {sum(s[w] for w in new)} of {tot} ({100*sum(s[w] for w in new)/tot:.0f}%), top ten signers' share {100*top10/tot:.0f}%")
print("notes by month, 2025:", [month[(2025,m)] for m in range(1,13)])
print("notes by month, 2026:", [month[(2026,m)] for m in range(1,13)])
