#!/usr/bin/env python3
"""Idea 62 follow-up, written after the first run was read (so not blind to it).

The first run weighted by pairs, and one prefix group (entries that start like the
natural numbers, it is assumed; not checked) held 18% to 59% of all pairs at each step.
Two other weightings, same data, same test fold, informative prefixes only:
 A. pairs, with the largest prefix group at each step left out;
 B. groups: every prefix group of two or more entries counts once, with its own hazard.
PREDICTION, written before this script was run: in both A and B the mean of
hazard*(j+2) over j = 5..40 is above 1 (breaks are more common than Laplace's rule says),
and the slope of log hazard on log(j+2) is negative.
"""
import sys, os, glob, hashlib, math, collections
root=sys.argv[1]; seqs=[]
for d in sorted(os.listdir(os.path.join(root,'seq'))):
    for f in glob.glob(os.path.join(root,'seq',d,'*.seq')):
        t=[]; dead=False
        for line in open(f,encoding='utf-8',errors='replace'):
            c=line[:2]
            if c in ('%S','%T','%U'): t.append(line[11:].strip())
            elif c=='%K' and 'dead' in line[11:].split(','): dead=True
        if dead: continue
        terms=[x for x in ''.join(t).split(',') if x!='']
        if len(terms)<4: continue
        if int(hashlib.md5(','.join(terms[:3]).encode()).hexdigest(),16)%5!=0: seqs.append(terms)
print(len(seqs),'entries (test fold)')
c2=lambda m: m*(m-1)//2
A={};B={};NG={};TOP={}
for j in range(4,61):
    groups=collections.defaultdict(collections.Counter)
    for t in seqs:
        if len(t)<j+1 or len(set(t[:j]))<4: continue
        groups[','.join(t[:j])][t[j]]+=1
    gs=[(k,g) for k,g in groups.items() if sum(g.values())>=2]
    gs.sort(key=lambda kg: -sum(kg[1].values()))
    TOP[j]=(gs[0][0][:40], sum(gs[0][1].values()))
    rest=gs[1:]
    n=sum(c2(sum(g.values())) for _,g in rest); a=sum(c2(m) for _,g in rest for m in g.values())
    A[j]=1-a/n
    hz=[1-sum(c2(m) for m in g.values())/c2(sum(g.values())) for _,g in gs]
    B[j]=sum(hz)/len(hz); NG[j]=len(gs)
print(' j  groups  A:hazard  A*(j+2)  B:hazard  B*(j+2)   largest group (size, start)')
for j in (4,5,6,8,10,12,15,20,25,30,35,40,50,60):
    print(f"{j:3d} {NG[j]:6d}   {A[j]:.4f}   {A[j]*(j+2):5.2f}    {B[j]:.4f}   {B[j]*(j+2):5.2f}    {TOP[j][1]} {TOP[j][0]}")
for name,H in (('A',A),('B',B)):
    xs=[math.log(j+2) for j in range(5,41)]; ys=[math.log(H[j]) for j in range(5,41)]
    mx=sum(xs)/len(xs); my=sum(ys)/len(ys)
    slope=sum((x-mx)*(y-my) for x,y in zip(xs,ys))/sum((x-mx)**2 for x in xs)
    lv=[H[j]*(j+2) for j in range(5,41)]
    print(f"{name}: slope {slope:+.2f}; hazard*(j+2) over j=5..40: mean {sum(lv)/len(lv):.2f}, min {min(lv):.2f}, max {max(lv):.2f}")
