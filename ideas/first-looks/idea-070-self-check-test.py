#!/usr/bin/env python3
"""Idea 70 first look: can the encyclopedia referee itself, with no program run at all?

Data: github.com/oeis/oeisdata, commit 8946454 (19 Dec 2026), every file under seq/.
Some entries are defined purely in terms of another entry: their whole name is
'Partial sums of A000000.' or 'First differences of A000000.' For those, the displayed
terms can be recomputed from the other entry's displayed terms and compared. No code from
the files is executed.

Verdicts: MATCH (every overlapping term agrees, aligned at the first displayed terms);
SHIFT (agrees after moving one sequence by one or two terms, or with a leading zero);
MISMATCH (neither). At least 8 overlapping terms are required.
Three directories (A100, A200, A300) were used to write the parser; they are left out of
the test count below, which was run once.

PREDICTIONS, written before the test count was run:
 P1. At least 90% of testable entries are MATCH.
 P2. At least 97% are MATCH or SHIFT.
 P3. At least 5 entries are MISMATCH, so the referee has something to show an editor.
"""
import sys, os, glob, re, collections
root, mode = sys.argv[1], sys.argv[2]
DEV={'A100','A200','A300'}
NAME=re.compile(r"^(Partial sums of|First differences of) (A\d{6})\.?\s*$")
terms={}; todo=[]
for d in sorted(os.listdir(os.path.join(root,'seq'))):
    for f in glob.glob(os.path.join(root,'seq',d,'*.seq')):
        t=[]; name=''; dead=False; aid=os.path.basename(f)[:7]
        for line in open(f,encoding='utf-8',errors='replace'):
            c=line[:2]
            if c in ('%S','%T','%U'): t.append(line[11:].strip())
            elif c=='%N': name=line[11:].strip()
            elif c=='%K' and 'dead' in line[11:].split(','): dead=True
        if dead: continue
        try: terms[aid]=[int(x) for x in ''.join(t).split(',') if x!='']
        except ValueError: continue
        m=NAME.match(name)
        if m and ((d in DEV)==(mode=='dev')): todo.append((aid,m.group(1),m.group(2)))
def derive(kind,a):
    if kind.startswith('Partial'):
        out=[]; s=0
        for x in a: s+=x; out.append(s)
        return out
    return [a[i+1]-a[i] for i in range(len(a)-1)]
def agree(b,dv):
    n=min(len(b),len(dv))
    return n>=8 and b[:n]==dv[:n]
res=collections.Counter(); mism=[]
for aid,kind,src in todo:
    if src not in terms or aid not in terms: res['source missing']+=1; continue
    b=terms[aid]; a=terms[src]; dv=derive(kind,a)
    if min(len(b),len(dv))<8: res['too short']+=1; continue
    if agree(b,dv): res['MATCH']+=1; continue
    alts=[dv[1:],dv[2:],[0]+dv,b and derive(kind,a[1:]),derive(kind,[0]+a)]
    if any(agree(b,x) for x in alts) or agree(b[1:],dv) or agree(b[2:],dv): res['SHIFT']+=1; continue
    res['MISMATCH']+=1; mism.append((aid,kind,src))
tot=res['MATCH']+res['SHIFT']+res['MISMATCH']
print(f"mode {mode}: {len(todo)} entries named as partial sums or first differences of another entry; testable {tot}")
print(dict(res))
if tot:
    print(f"P1 MATCH share: {100*res['MATCH']/tot:.1f}%")
    print(f"P2 MATCH or SHIFT share: {100*(res['MATCH']+res['SHIFT'])/tot:.1f}%")
    print(f"P3 MISMATCH count: {res['MISMATCH']}")
for aid,kind,src in mism[:40]: print('MISMATCH', aid, kind, src)
