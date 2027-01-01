#!/usr/bin/env python3
"""Idea 90: what do they say the AI was used for, and does that differ between theory and bench? A first look, run once.

Idea 89 found that physics categories whose work is reasoning on paper declare help from language models about twice as
often as categories whose work is instruments and observation, and named the test that could sink its reading: if the lead
reflects where the tools help, it should be largest for RESEARCH use and smallest for WRITING; if it is only a habit of
declaring, it should be about the same for both.

Data: Epoch AI, "AI use in research", file ai_research_use_cases_monthly.csv (one row per field, subfield, use case and
month: papers examined, papers acknowledging language-model use for that purpose; a paper reporting several uses counts
under each). Use cases: research, writing, literature_review, code_computation, other, unspecified. Downloaded once on
31 December 2026 from https://epoch.ai/data/ai_research_use_cases_monthly.csv ; sha256 begins 593e739802189922. The file is
not copied into this repository; give its path as the first argument. The figures are what Epoch AI reports; a model reads
the acknowledgements and sorts them.

WRITTEN BEFORE ANY ROW OF THIS FILE WAS READ beyond its header and first line (mathematics, research, January 2023). What
the drafter knew: idea 89's shares by category from the other file; Epoch's report that 6 percent of all mathematics
papers credited AI with a substantial research contribution in August 2026; and, from this dossier's own reading of 54
quantum physics papers, research content named in 30 and wording alone in 14.

The same two lists as idea 89, unchanged:
  THEORY: hep-th, gr-qc, math-ph, quant-ph, nucl-th, hep-ph, cond-mat.stat-mech, cond-mat.str-el, cond-mat.dis-nn
  BENCH:  hep-ex, nucl-ex, physics.ins-det, physics.acc-ph, astro-ph.IM, astro-ph.SR, astro-ph.EP, astro-ph.GA,
          physics.optics, physics.app-ph, cond-mat.mtrl-sci, physics.atom-ph, physics.med-ph, physics.ao-ph,
          physics.geo-ph, physics.space-ph
Month: November 2026. Pooled share for a list and a use = papers acknowledging that use / papers examined, summed over the
list's categories that had at least 100 papers examined. "Lead" for a use = THEORY pooled share / BENCH pooled share.

Predictions, each with the drafter's probability:
  U1 (0.70) the THEORY lead for research use is larger than the THEORY lead for writing use.
  U2 (0.60) the lead for research use is at least 2.5.
  U3 (0.60) the lead for writing use is below 2.0.
  U4 (0.65) in the THEORY list, more papers acknowledge research use than writing use.
  U5 (0.65) in the BENCH list, more papers acknowledge writing use than research use.
  U6 (0.55) code and computation is the one use where BENCH is level with or ahead of THEORY (lead at most 1.2).
  U7 (0.60) for mathematics as a whole, research use is above writing use.
SINK (for idea 89's reading): the lead for research use is no larger than the lead for writing use.
Run once: python3 idea-090-what-for-by-field.py /path/to/ai_research_use_cases_monthly.csv
"""
import csv, sys
THEORY = ["hep-th", "gr-qc", "math-ph", "quant-ph", "nucl-th", "hep-ph", "cond-mat.stat-mech", "cond-mat.str-el",
          "cond-mat.dis-nn"]
BENCH = ["hep-ex", "nucl-ex", "physics.ins-det", "physics.acc-ph", "astro-ph.IM", "astro-ph.SR", "astro-ph.EP",
         "astro-ph.GA", "physics.optics", "physics.app-ph", "cond-mat.mtrl-sci", "physics.atom-ph", "physics.med-ph",
         "physics.ao-ph", "physics.geo-ph", "physics.space-ph"]
NOV, MIN = "2026-11", 100
USES = ["research", "writing", "literature_review", "code_computation", "other", "unspecified"]
D = {}
for r in csv.DictReader(open(sys.argv[1])):
    if r["source"] == "arxiv": D[(r["field"], r["subfield"], r["use_case"], r["period"])] = (int(r["examined"]), int(r["acknowledged"]))
def pooled(lst, use, per=NOV):
    ex = ack = 0; n = 0
    for s in lst:
        e, a = D.get(("physics", s, use, per), (0, 0))
        if e >= MIN: ex += e; ack += a; n += 1
    return ack, ex, n
print("November 2026. Papers acknowledging each use / papers examined, pooled over each list (categories with at least %d examined)." % MIN)
lead = {}; row = {}
for u in USES:
    at, et, nt = pooled(THEORY, u); ab, eb, nb = pooled(BENCH, u)
    st, sb = at/et, ab/eb; lead[u] = st/sb if sb else float("inf"); row[u] = (at, et, ab, eb)
    print("  %-18s THEORY %4d of %5d = %5.1f percent (%d categories) | BENCH %4d of %5d = %5.1f percent (%d categories) | lead %.2f" % (u, at, et, 100*st, nt, ab, eb, 100*sb, nb, lead[u]))
for f in ("math", "physics", "stat"):
    print("  whole field %-8s %s" % (f, "  ".join("%s %d of %d (%.1f%%)" % (u, D[(f, "", u, NOV)][1], D[(f, "", u, NOV)][0], 100*D[(f, "", u, NOV)][1]/D[(f, "", u, NOV)][0]) for u in USES[:4])))
for u in ("research", "writing"):
    print("  quant-ph %-9s by month 2026: %s" % (u, " ".join("%d/%d" % (D[("physics", "quant-ph", u, "2026-%02d" % m)][1], D[("physics", "quant-ph", u, "2026-%02d" % m)][0]) for m in range(1, 12))))
mr, mw = D[("math", "", "research", NOV)][1], D[("math", "", "writing", NOV)][1]
res = [("U1 lead for research larger than lead for writing", lead["research"] > lead["writing"], "%.2f against %.2f" % (lead["research"], lead["writing"])),
       ("U2 lead for research at least 2.5", lead["research"] >= 2.5, "%.2f" % lead["research"]),
       ("U3 lead for writing below 2.0", lead["writing"] < 2.0, "%.2f" % lead["writing"]),
       ("U4 THEORY: research above writing", row["research"][0] > row["writing"][0], "%d against %d papers" % (row["research"][0], row["writing"][0])),
       ("U5 BENCH: writing above research", row["writing"][2] > row["research"][2], "%d against %d papers" % (row["writing"][2], row["research"][2])),
       ("U6 code and computation: lead at most 1.2", lead["code_computation"] <= 1.2, "%.2f" % lead["code_computation"]),
       ("U7 mathematics: research above writing", mr > mw, "%d against %d papers" % (mr, mw))]
for name, ok, why in res: print("%s: %s (%s)" % (name, "MET" if ok else "NOT MET", why))
print("predictions met: %d of %d" % (sum(1 for r in res if r[1]), len(res)))
print("SINK (lead for research no larger than lead for writing): %s" % ("SINKS" if lead["research"] <= lead["writing"] else "does not sink"))
