#!/usr/bin/env python3
"""Idea 62 first look: is Laplace's rule of succession true of integer sequences?

Data: github.com/oeis/oeisdata, commit 8946454 (19 Dec 2026), every file under seq/.
Terms are the displayed terms (%S, %T, %U lines). Entries with keyword 'dead' are dropped.

Question. Take two different entries whose first j displayed terms agree. How often do
they part at term j+1? Call that the hazard h(j). Laplace's rule of succession says that
after j agreements the chance of a break is 1/(j+2).

Units. Pairs of entries that agree on the first j terms and both display at least j+1
terms. PRIMARY: informative prefixes only (the first j terms hold at least 4 distinct
values), so that runs of padding zeros and ones do not dominate. SECONDARY: all prefixes.
Split: entries are put in a development fold (about one fifth) or the test fold by a hash
of their first three terms, so every agreeing pair lies inside one fold. The development
fold was used only to check that the code runs. The test fold was read once.

PREDICTIONS, written before either fold was read (primary units, test fold):
 P1 shape.  The slope of log h(j) against log(j+2), for j = 5..40, lies between -1.5 and -0.5.
 P2 level.  h(j) * (j+2) lies between 1/3 and 3 for every j from 5 to 40.
 P3 survival. Of pairs that agree on 10 terms and both display at least 41, the share
            still agreeing through term 40 lies between 0.13 and 0.54 (the rule says 11/41 = 0.27).
 P4 not memoryless. The mean hazard over j = 30..40 is under one third of the mean over j = 5..9.
Run once; report everything, including the secondary units.
"""
import sys, os, glob, hashlib, math, collections
root, mode = sys.argv[1], sys.argv[2]
seqs=[]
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
        fold=int(hashlib.md5(','.join(terms[:3]).encode()).hexdigest(),16)%5
        if (fold==0)==(mode=='dev'): seqs.append(terms)
print(f"mode {mode}: {len(seqs)} entries")
c2=lambda m: m*(m-1)//2
def hazards(informative):
    out={}
    for j in range(3,61):
        groups=collections.defaultdict(lambda: collections.Counter())
        for t in seqs:
            if len(t)<j+1: continue
            if informative and len(set(t[:j]))<4: continue
            groups[','.join(t[:j])][t[j]]+=1
        n=sum(c2(sum(g.values())) for g in groups.values())
        a=sum(c2(m) for g in groups.values() for m in g.values())
        big=max((c2(sum(g.values())) for g in groups.values()), default=0)
        out[j]=(n,a,big)
    return out
def survival(informative,j0=10,j1=40):
    g0=collections.defaultdict(lambda: collections.Counter())
    for t in seqs:
        if len(t)<j1+1: continue
        if informative and len(set(t[:j0]))<4: continue
        g0[','.join(t[:j0])][','.join(t[:j1])]+=1
    n=sum(c2(sum(g.values())) for g in g0.values()); a=sum(c2(m) for g in g0.values() for m in g.values())
    return n,a
for name,inf in (('PRIMARY informative prefixes',True),('SECONDARY all prefixes',False)):
    H=hazards(inf); print('==',name)
    print(' j  pairs_agreeing  hazard  hazard*(j+2)  largest_group_share')
    for j in (3,4,5,6,8,10,12,15,20,25,30,35,40,50,60):
        n,a,big=H[j]; h=1-a/n if n else float('nan')
        print(f"{j:3d} {n:14d}  {h:.4f}   {h*(j+2):6.2f}        {big/max(1,n):.2f}")
    xs=[math.log(j+2) for j in range(5,41) if H[j][0] and H[j][1]<H[j][0]]
    ys=[math.log(1-H[j][1]/H[j][0]) for j in range(5,41) if H[j][0] and H[j][1]<H[j][0]]
    mx=sum(xs)/len(xs); my=sum(ys)/len(ys)
    slope=sum((x-mx)*(y-my) for x,y in zip(xs,ys))/sum((x-mx)**2 for x in xs)
    print(f"P1 slope of log hazard on log(j+2), j=5..40: {slope:+.2f}  ({len(xs)} points)")
    lv=[(1-H[j][1]/H[j][0])*(j+2) for j in range(5,41)]
    print(f"P2 hazard*(j+2), j=5..40: min {min(lv):.2f}, max {max(lv):.2f}; inside 1/3..3 at {sum(1/3<=v<=3 for v in lv)} of {len(lv)} steps")
    n,a=survival(inf); print(f"P3 pairs agreeing on 10 terms with 41 displayed: {n}; still agreeing through 40: {a}; share {a/max(1,n):.3f}  (rule: 0.268)")
    early=sum(1-H[j][1]/H[j][0] for j in range(5,10))/5; late=sum(1-H[j][1]/H[j][0] for j in range(30,41))/11
    print(f"P4 mean hazard j=5..9: {early:.4f}; j=30..40: {late:.4f}; ratio {late/early:.2f}")
