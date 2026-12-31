#!/usr/bin/env python3
"""Idea 89: which parts of physics turned first? A first look, run once.

Question: when papers began to say an AI tool helped, did the fields whose work is symbols on a page (theory) turn before
the fields whose work is equipment and observation (bench)? If AI help is declared first where the work is reasoning on
paper, the order of the turn is a map of where these tools are already credited as useful and where they are not.

Data: Epoch AI, "AI use in research", file ai_research_use_monthly.csv (one row per field, subfield and month: papers
examined, papers acknowledging language-model use). Downloaded once on 31 December 2026 from
https://epoch.ai/data/ai_research_use_monthly.csv ; sha256 begins 5824d5107344f546. The file is not copied into this
repository; give its path as the first argument. The figures are what Epoch AI reports: a model reads the passages and
decides, and a paper is filed under its primary category.

WRITTEN BEFORE ANY ROW OUTSIDE quant-ph WAS READ. What the drafter had seen: the header, eight rows of mathematics from
2023, the list of category NAMES, the quant-ph rows (40.4 percent in November 2026) and Epoch's published figure for
mathematics (25 percent in August 2026). Nothing else.

The two lists, sorted by category name alone:
  THEORY (the work is mainly reasoning and calculation on paper)
  BENCH  (the work is mainly instruments, experiments or observations)
Everything else is left unsorted on purpose (computational, mixed and general categories).

Predictions, each with the drafter's probability; "share" is acknowledged / examined in November 2026; a category counts in
a median or a ranking only if at least 100 of its papers were examined that month.
  A1 (0.80) hep-th's share is above hep-ex's.
  A2 (0.70) nucl-th's share is above nucl-ex's.
  A3 (0.65) the median share of the THEORY list is at least 1.5 times the median of the BENCH list.
  A4 (0.60) hep-th first reaches 10 percent at least one month before hep-ex does (met too if hep-ex has not reached it).
  A5 (0.55) mathematics as a whole is above physics as a whole.
  A6 (0.60) the physics category with the highest share is on the THEORY list.
  A7 (0.70) instruments and detectors (physics.ins-det) is below physics as a whole.
  A8 (0.60) quant-ph is among the five highest physics categories.
SINK: the idea sinks if the BENCH median is at or above the THEORY median.
Run once: python3 idea-089-who-turned-first.py /path/to/ai_research_use_monthly.csv
"""
import csv, sys, statistics as st
THEORY = ["hep-th", "gr-qc", "math-ph", "quant-ph", "nucl-th", "hep-ph", "cond-mat.stat-mech", "cond-mat.str-el",
          "cond-mat.dis-nn"]
BENCH = ["hep-ex", "nucl-ex", "physics.ins-det", "physics.acc-ph", "astro-ph.IM", "astro-ph.SR", "astro-ph.EP",
         "astro-ph.GA", "physics.optics", "physics.app-ph", "cond-mat.mtrl-sci", "physics.atom-ph", "physics.med-ph",
         "physics.ao-ph", "physics.geo-ph", "physics.space-ph"]
NOV, MIN = "2026-11", 100
rows = [r for r in csv.DictReader(open(sys.argv[1])) if r["source"] == "arxiv"]
D = {}
for r in rows: D[(r["field"], r["subfield"], r["period"])] = (int(r["examined"]), int(r["acknowledged"]))
def share(field, sub, per=NOV):
    ex, ack = D.get((field, sub, per), (0, 0)); return (ack / ex if ex else None), ex, ack
def first_at(field, sub, level):
    for per in sorted(p for (f, s, p) in D if f == field and s == sub and p >= "2026-01"):
        ex, ack = D[(field, sub, per)]
        if ex >= 30 and ack / ex >= level: return per
    return None
phys = sorted({s for (f, s, p) in D if f == "physics" and s})
tab = []
for s in phys:
    sh, ex, ack = share("physics", s)
    if sh is not None: tab.append((sh, s, ex, ack))
tab.sort(reverse=True)
big = [t for t in tab if t[2] >= MIN]
print("November 2026, physics categories with at least %d papers examined (%d of %d), highest share first:" % (MIN, len(big), len(tab)))
for sh, s, ex, ack in big:
    tag = "THEORY" if s in THEORY else "BENCH " if s in BENCH else "      "
    print("  %-20s %s %4d of %5d = %4.1f percent   first month at 10 percent: %s   at 20 percent: %s" % (s, tag, ack, ex, 100*sh, first_at("physics", s, .10) or "not yet", first_at("physics", s, .20) or "not yet"))
small = [t for t in tab if t[2] < MIN]
print("left out of medians and rankings (fewer than %d examined): %s" % (MIN, ", ".join("%s (%d of %d)" % (s, ack, ex) for sh, s, ex, ack in small)))
th = [t[0] for t in big if t[1] in THEORY]; be = [t[0] for t in big if t[1] in BENCH]
mth, mbe = st.median(th), st.median(be)
print("THEORY list: %d categories counted, median %.1f percent | BENCH list: %d counted, median %.1f percent | ratio %.2f" % (len(th), 100*mth, len(be), 100*mbe, mth/mbe if mbe else float('inf')))
pth = sum(t[3] for t in big if t[1] in THEORY) / sum(t[2] for t in big if t[1] in THEORY)
pbe = sum(t[3] for t in big if t[1] in BENCH) / sum(t[2] for t in big if t[1] in BENCH)
print("pooled: THEORY %.1f percent, BENCH %.1f percent" % (100*pth, 100*pbe))
M = share("math", "")[0]; P = share("physics", "")[0]; S = share("stat", "")[0]
print("whole fields, November 2026: mathematics %.1f percent, physics %.1f percent, statistics %.1f percent" % (100*M, 100*P, 100*S))
for f in ("math", "physics", "stat"):
    print("  %s by month 2026: %s" % (f, " ".join("%.1f" % (100*D[(f, "", "2026-%02d" % m)][1]/D[(f, "", "2026-%02d" % m)][0]) for m in range(1, 12))))
ht, hx = share("physics", "hep-th")[0], share("physics", "hep-ex")[0]; nt, nx = share("physics", "nucl-th")[0], share("physics", "nucl-ex")[0]
f_t, f_x = first_at("physics", "hep-th", .10), first_at("physics", "hep-ex", .10)
def months_before(a, b): return (int(b[:4])*12+int(b[5:])) - (int(a[:4])*12+int(a[5:]))
a4 = (f_t is not None) and (f_x is None or months_before(f_t, f_x) >= 1)
top5 = [t[1] for t in big[:5]]; ins = share("physics", "physics.ins-det")[0]
res = [("A1 hep-th above hep-ex", ht > hx, "%.1f against %.1f percent" % (100*ht, 100*hx)),
       ("A2 nucl-th above nucl-ex", nt > nx, "%.1f against %.1f percent" % (100*nt, 100*nx)),
       ("A3 THEORY median at least 1.5 times BENCH median", mth >= 1.5*mbe, "ratio %.2f" % (mth/mbe)),
       ("A4 hep-th reaches 10 percent at least a month before hep-ex", a4, "hep-th %s, hep-ex %s" % (f_t or "not yet", f_x or "not yet")),
       ("A5 mathematics above physics", M > P, "%.1f against %.1f percent" % (100*M, 100*P)),
       ("A6 highest physics category is on the THEORY list", big[0][1] in THEORY, big[0][1]),
       ("A7 instruments and detectors below physics as a whole", ins < P, "%.1f against %.1f percent" % (100*ins, 100*P)),
       ("A8 quant-ph among the five highest", "quant-ph" in top5, "top five: " + ", ".join(top5))]
for name, ok, why in res: print("%s: %s (%s)" % (name, "MET" if ok else "NOT MET", why))
print("predictions met: %d of %d" % (sum(1 for r in res if r[1]), len(res)))
print("SINK (BENCH median at or above THEORY median): %s" % ("SINKS" if mbe >= mth else "does not sink"))
