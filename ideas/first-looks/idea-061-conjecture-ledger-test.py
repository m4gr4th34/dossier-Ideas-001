#!/usr/bin/env python3
"""Idea 61 first look: the conjecture ledger inside the OEIS.

Data: github.com/oeis/oeisdata, commit 8946454 (19 Dec 2026), every fourth
directory under seq/ (A000, A004, ..., A400): 101 directories.
Development set (looked at freely while writing the patterns): A100, A200, A300.
Test set (run once, after the predictions below were written): the other 98.

Unit: a line of type %C, %F, %e or %N that contains 'conjectur' (any case),
does not name a famous conjecture, and is classed by fixed patterns as
PROVED, REFUTED, BOTH or OPEN. The patterns are crude; precision is estimated
afterwards by reading a random sample, and reported next to the raw numbers.

PREDICTIONS, written before the test set was read:
 P1. Of lines with a recorded outcome (PROVED or REFUTED), the REFUTED share
     is between 5% and 25%.
 P2. Among outcome lines whose last signature date can be read, the year 2026
     holds at least twice as many as any earlier single year.
 P3. Outcome lines are at most 25% of all conjecture lines (most stay open).
 P4. The REFUTED share in comment lines (%C) is at least 1.5 times that in
     formula lines (%F).
Pass marks are the stated bounds. Run once; report everything.
"""
import re, sys, glob, os, random, collections
root = sys.argv[1]; mode = sys.argv[2]            # dev | test
DEV = {'A100','A200','A300'}
dirs = sorted(d for d in os.listdir(os.path.join(root,'seq')))
dirs = [d for d in dirs if (d in DEV) == (mode=='dev')]
NAMED = re.compile(r"goldbach|collatz|riemann|twin[- ]prime|andrica|cram[eé]r|legendre|tuples? conjecture|hardy[- ]littlewood|bunyakovsky|schinzel|dickson|polignac|artin|abc conjecture|oppermann|kurepa|firoozbakht|brocard|erd[oöő]s|catalan'?s? conjecture|beal|fermat|poincar|birch|lehmer|carmichael'?s? conjecture|giuga|agoh|singmaster|gilbreath|3x\+1|syracuse|lemoine|levy|grimm|four[- ]colou?r|mertens|p[oó]lya|euler'?s? conjecture|sophie germain|mersenne|bateman|shanks|wolstenholme|landau|waring|ramanujan|baum|sato|hadamard|kummer|vandiver|macmahon|stanley|zeilberger'?s? conjecture|alternating sign", re.I)
REF = re.compile(r"(conjectur\w*\b[^.;]{0,80}\b(is|are|was|were|proved to be|shown to be|turns? out to be|turned out to be)\s+(not true|false|wrong|incorrect|invalid)\b)|(\b(disprove[dns]?|disproven|disproof|refute[ds]?|refutation)\b)|(\bcounter-?examples? (to|for|of) (the|this|that|my|above|conjecture))|(conjectur\w*\b[^.;]{0,60}\b(fails|failed|does not hold|doesn't hold|do not hold|breaks down|is violated))|(\bfalse conjecture)|(\b(erroneous(ly)?|incorrect(ly)?|wrong(ly)?) conjectur)", re.I)
REF_GUARD = re.compile(r"\bno (known |other )?counter-?example|not (yet )?(been )?(disproved|disproven|refuted)|without counter-?example|counter-?example,? if|search(ing|ed)? for (a |any )?counter|there (is|are) no counter|any counter-?example|a counter-?example (must|would|should|has to)", re.I)
PRO = re.compile(r"(conjectur\w*\b[^.;]{0,80}\b(is|are|was|were|has been|have been|is now|are now)\s+(now |indeed |in fact |thus |therefore |also )?(true|correct|proved|proven|confirmed|established|settled|a theorem)\b)|(\bprove[dn] by\b)|(\bproof of (the|this|that|my|above|conjecture))|(\b(proved|proven|confirmed|established) (the|this|that|my|above) conjecture)|(\bformerly (a )?conjectur)|(\bno longer (a )?conjectur)|(\bnow (a )?theorem)|([\(\[]prove[dn]\b)|(\bconjectur\w*[^.;]{0,60}[;,] (later |now |since |subsequently )?prove[dn]\b)", re.I)
PRO_GUARD = re.compile(r"(confirmed|true|checked|holds|proved|proven|correct|established) (up to|for (all )?(n|k|m|p|x|the first|a\(n\)|n ?(<|<=|=)))|for the first \d+|has not been prove|not (yet )?(been )?prove|unproved|unproven|\bif (true|proved|proven|correct)\b|would (be|imply|follow)|trying to prove|remains? (a |an )?(open|unproved|conjecture)|\bif\b[^.]{0,80}conjectur[^.]{0,50}\b(is|are|were|holds?)\b|assuming|provided that|equivalent to|whether|partial(ly)?|conjectur\w* that\b", re.I)
DATE = re.compile(r"_,? ([A-Z][a-z]{2}) (\d{1,2}),? (\d{4})")
rows=[]; nseq=0; seq_with=0
for d in dirs:
    for f in glob.glob(os.path.join(root,'seq',d,'*.seq')):
        nseq+=1; has=False
        for line in open(f,encoding='utf-8',errors='replace'):
            if line[:2] not in ('%C','%F','%e','%N'): continue
            if 'onjectur' not in line and 'ONJECTUR' not in line: continue
            if NAMED.search(line): continue
            has=True
            r = bool(REF.search(line)) and not REF_GUARD.search(line)
            p = bool(PRO.search(line)) and not PRO_GUARD.search(line)
            cls = 'BOTH' if (r and p) else 'REFUTED' if r else 'PROVED' if p else 'OPEN'
            ds = DATE.findall(line); yr = int(ds[-1][2]) if ds else None
            rows.append((line[3:10], line[:2], cls, yr, line.rstrip()))
        seq_with+=has
c = collections.Counter(r[2] for r in rows)
print(f"mode {mode}: {len(dirs)} directories, {nseq} sequences, {seq_with} with a conjecture line ({100*seq_with/nseq:.1f}%)")
print("conjecture lines:", len(rows), dict(c))
res = [r for r in rows if r[2] in ('PROVED','REFUTED')]
share = lambda rs: sum(r[2]=='REFUTED' for r in rs)/max(1,len(rs))
random.seed(61)
bs=[]
for _ in range(2000):
    s=[random.choice(res) for _ in res]; bs.append(share(s))
bs.sort()
print(f"P1 refuted share of outcome lines: {100*share(res):.1f}%  (95% bootstrap {100*bs[50]:.1f} to {100*bs[1949]:.1f}); n = {len(res)}")
yc = collections.Counter(r[3] for r in res if r[3])
top = yc.most_common(6); print("P2 outcome lines by year of last signature (top six):", top, "| with a readable date:", sum(yc.values()))
others = max([v for k,v in yc.items() if k!=2026] or [0]); print(f"   2026: {yc.get(2026,0)}; largest earlier year: {others}; ratio {yc.get(2026,0)/max(1,others):.2f}")
print(f"P3 outcome lines as a share of all conjecture lines: {100*len(res)/len(rows):.1f}%")
for t in ('%C','%F'):
    rs=[r for r in res if r[1]==t]; print(f"P4 {t}: outcome lines {len(rs)}, refuted {sum(r[2]=='REFUTED' for r in rs)}, share {100*share(rs):.1f}%")
by = collections.defaultdict(lambda:[0,0])
for r in res:
    if r[3]: by[(r[3]//5)*5][r[2]=='REFUTED']+=1
print("outcome lines by five-year block of last signature (proved, refuted):", {k:tuple(v) for k,v in sorted(by.items())})
if len(sys.argv)>3:
    random.seed(7)
    for cls in ('REFUTED','PROVED'):
        rs=[r for r in rows if r[2]==cls]; random.shuffle(rs)
        print(f"--- audit sample {cls}")
        for r in rs[:int(sys.argv[3])]: print(r[4][:300])
