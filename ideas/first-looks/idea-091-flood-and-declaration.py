#!/usr/bin/env python3
"""Idea 91: did the paper flood of 2026 land where AI help is declared? A first look, run once.

In 2026 the monthly count of new mathematics papers on arXiv more than doubled, and in the same months the share of papers
that acknowledge help from a language model went from a few percent to about half. If the two are one event, then across
arXiv categories the ones that declare the most should be the ones that grew the most, and the growth should sit in the
declaring papers, with the count of papers that declare nothing roughly flat.

Data: Epoch AI, "AI use in research", file ai_research_use_monthly.csv (per field, arXiv category and month: papers
examined, papers acknowledging language-model use), downloaded 31 December 2026, sha256 begins 5824d5107344f546; give its
path as the first argument. The figures are what Epoch AI reports. "Examined" is taken as the count of new papers.

WRITTEN BEFORE ANY CATEGORY'S EARLY-2026 COUNT WAS READ. What the drafter had seen in this file: each physics category's
November 2026 row, the quant-ph rows, and the whole-field rows for January, August, October and November 2026 (mathematics:
69 of 3,647 in January and 4,560 of 8,490 in November, so 3,578 and 3,930 papers that declare nothing: prediction G4 is
made knowing those two months).

Definitions: EARLY = January to March 2026 summed; LATE = September to November 2026 summed. A category counts if it had at
least 150 papers examined in EARLY and 300 in LATE (all physics, mathematics and statistics categories in the file).
  share   = acknowledged / examined in LATE
  growth  = examined LATE / examined EARLY
  silent  = (examined - acknowledged) LATE / (examined - acknowledged) EARLY   (papers that declare nothing)
Predictions, each with the drafter's probability:
  G1 (0.70) Spearman's rank correlation between share and growth across categories is at least 0.30.
  G2 (0.60) the median growth of the top third of categories by share is at least 1.3 times that of the bottom third.
  G3 (0.55) in the top third by share, the median of silent is at most 1.05 (the growth is in the declaring papers).
  G4 (0.65) for mathematics as a whole, silent is between 0.85 and 1.15.
  G5 (0.60) for physics as a whole, silent is between 0.85 and 1.15.
SINK: the rank correlation is zero or negative.
Run once: python3 idea-091-flood-and-declaration.py /path/to/ai_research_use_monthly.csv
"""
import csv, sys, statistics as st
EARLY = ["2026-01", "2026-02", "2026-03"]; LATE = ["2026-09", "2026-10", "2026-11"]
D = {}
for r in csv.DictReader(open(sys.argv[1])):
    if r["source"] == "arxiv": D[(r["field"], r["subfield"], r["period"])] = (int(r["examined"]), int(r["acknowledged"]))
def window(f, s, months):
    ex = sum(D.get((f, s, m), (0, 0))[0] for m in months); ack = sum(D.get((f, s, m), (0, 0))[1] for m in months); return ex, ack
cats = sorted({(f, s) for (f, s, p) in D if s})
rows = []
for f, s in cats:
    e0, a0 = window(f, s, EARLY); e1, a1 = window(f, s, LATE)
    if e0 >= 150 and e1 >= 300: rows.append((a1/e1, e1/e0, (e1-a1)/(e0-a0), f, s, e0, e1, a1))
def ranks(v):
    o = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0]*len(v); i = 0
    while i < len(o):
        j = i
        while j+1 < len(o) and v[o[j+1]] == v[o[i]]: j += 1
        for k in range(i, j+1): r[o[k]] = (i+j)/2 + 1
        i = j+1
    return r
def spearman(x, y):
    rx, ry = ranks(x), ranks(y); mx, my = st.mean(rx), st.mean(ry)
    return sum((a-mx)*(b-my) for a, b in zip(rx, ry)) / (sum((a-mx)**2 for a in rx) * sum((b-my)**2 for b in ry)) ** 0.5
rows.sort(reverse=True); n = len(rows); k = n // 3
rho = spearman([r[0] for r in rows], [r[1] for r in rows])
top, bot = rows[:k], rows[-k:]
print("categories counted: %d (of %d in the file); thirds of %d" % (n, len(cats), k))
print("Spearman rank correlation, share against growth: %.2f" % rho)
print("top third by share:    median share %.1f percent, median growth %.2f, median silent %.2f" % (100*st.median(r[0] for r in top), st.median(r[1] for r in top), st.median(r[2] for r in top)))
print("bottom third by share: median share %.1f percent, median growth %.2f, median silent %.2f" % (100*st.median(r[0] for r in bot), st.median(r[1] for r in bot), st.median(r[2] for r in bot)))
print("five highest by share: " + "; ".join("%s %.0f%% x%.2f silent %.2f" % (r[4], 100*r[0], r[1], r[2]) for r in rows[:5]))
print("five lowest by share:  " + "; ".join("%s %.0f%% x%.2f silent %.2f" % (r[4], 100*r[0], r[1], r[2]) for r in rows[-5:]))
print("five fastest growing:  " + "; ".join("%s x%.2f %.0f%%" % (r[4], r[1], 100*r[0]) for r in sorted(rows, key=lambda r: -r[1])[:5]))
whole = {}
for f in ("math", "physics", "stat"):
    e0, a0 = window(f, "", EARLY); e1, a1 = window(f, "", LATE); whole[f] = (e0, a0, e1, a1)
    print("whole field %-8s EARLY %d papers, %d acknowledging | LATE %d papers, %d acknowledging | growth %.2f | silent %.2f (%d to %d)" % (f, e0, a0, e1, a1, e1/e0, (e1-a1)/(e0-a0), e0-a0, e1-a1))
ms = (whole["math"][2]-whole["math"][3])/(whole["math"][0]-whole["math"][1]); ps = (whole["physics"][2]-whole["physics"][3])/(whole["physics"][0]-whole["physics"][1])
g2 = st.median(r[1] for r in top) / st.median(r[1] for r in bot)
res = [("G1 rank correlation at least 0.30", rho >= 0.30, "%.2f" % rho),
       ("G2 top third grew at least 1.3 times the bottom third", g2 >= 1.3, "%.2f" % g2),
       ("G3 top third: median silent at most 1.05", st.median(r[2] for r in top) <= 1.05, "%.2f" % st.median(r[2] for r in top)),
       ("G4 mathematics: silent between 0.85 and 1.15", 0.85 <= ms <= 1.15, "%.2f" % ms),
       ("G5 physics: silent between 0.85 and 1.15", 0.85 <= ps <= 1.15, "%.2f" % ps)]
for name, ok, why in res: print("%s: %s (%s)" % (name, "MET" if ok else "NOT MET", why))
print("predictions met: %d of %d" % (sum(1 for r in res if r[1]), len(res)))
print("SINK (rank correlation zero or negative): %s" % ("SINKS" if rho <= 0 else "does not sink"))
