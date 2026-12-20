#!/usr/bin/env python3
"""Idea 71 first look: how much of the author's earlier dossiers is still unverified, and
how much of that could be given a one-hour, pre-registered look at public data?

Data: the claim ledgers (claim_ledger.csv) of 15 public dossier repositories under
github.com/m4gr4th34, fetched on 20 December 2026 at their latest commit. The ideas dossier
itself is left out. Every row with a status is counted. A row is OPEN if its status contains
OPEN, EXPLORATORY, TO-OUR-KNOWLEDGE, FLAGGED, FORECAST or CONJECTURE (any case).

PREDICTIONS, written before the ledgers were read:
 P1. At least 25% of all ledger rows are OPEN.
 P2. Of 30 OPEN rows drawn at random (seed 71) and read by the AI drafter, at least 8 could be
     given a first look within an hour using data that are public and free.
P2 rests on one reader's judgment and is reported as such.
"""
import csv, glob, os, re, random, collections, sys
OPEN=re.compile(r"OPEN|EXPLORATORY|TO-OUR-KNOWLEDGE|FLAGGED|FORECAST|CONJECTURE", re.I)
rows=[]; per=collections.OrderedDict()
for f in sorted(glob.glob('/tmp/dossiers/*/claim_ledger.csv')):
    name=f.split('/')[-2]; c=collections.Counter(); n=0
    for r in csv.DictReader(open(f,encoding='utf-8',errors='replace')):
        st=(r.get('status') or '').strip()
        if not st: continue
        n+=1; o=bool(OPEN.search(st)); c['open' if o else 'other']+=1
        if o: rows.append((name,r.get('id',''),r.get('type',r.get('category','')),st,(r.get('claim') or '')[:330]))
    per[name]=(n,c['open'])
tot=sum(n for n,_ in per.values()); op=sum(o for _,o in per.values())
print("dossier  rows  open  share")
for k,(n,o) in per.items(): print(f"{k:45s} {n:4d} {o:4d} {100*o/max(1,n):5.1f}%")
print(f"P1 all dossiers: {op} OPEN of {tot} rows ({100*op/tot:.1f}%)")
print("OPEN rows by status:", collections.Counter(re.sub(r'[^A-Z-]+.*','',r[3].upper()) for r in rows).most_common(8))
random.seed(71); random.shuffle(rows)
k=int(sys.argv[1]) if len(sys.argv)>1 else 0
for r in rows[:k]: print('---',r[0],r[1],'|',r[2],'|',r[3][:40],'\n   ',r[4])
