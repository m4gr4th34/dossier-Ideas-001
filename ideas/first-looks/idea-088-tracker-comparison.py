#!/usr/bin/env python3
"""Idea 88, second step: lay the full-text tracker's monthly series for quantum physics beside the dossier's draw.

The rule was published before the tracker's file was opened (idea 88, commit 9b091f4, 31 December 2026, 08:51 PT):
"If they disagree by more than the draw's range, one of the two instruments is wrong." The file was opened shortly after
09:00 PT the same day. Nothing in the draw, its labels or its predictions was changed after the file was read.

TRACKER rows: Epoch AI, "AI use in research", file ai_research_use_monthly.csv (columns source, field, subfield, period,
examined, acknowledged, acknowledged_v1), rows with subfield quant-ph. Read on 31 December 2026 by an automated reader
that returns a small model's answer about the page, not the page itself; the rows were asked for twice in two different
forms and came back the same both times. No person opened the file. The file ends at November 2026.

The two instruments do not count the same thing, and that is stated, not corrected for:
  tracker: every paper whose PRIMARY category is quant-ph; a model decides; papers that use a language model as part of
           their method are counted too.
  draw:    30 papers a month listed under quant-ph INCLUDING cross-lists; one AI reader decides from passages a wording
           net flagged; method-only papers are not counted.
Run once: python3 idea-088-tracker-comparison.py
Added later the same day, with no change to any count: one more printed line that gives June's range to two decimals,
because the first print rounded it to whole percents and hid how narrow the miss is. The run is deterministic.
"""
from math import comb
TRACKER = {  # period: (examined, acknowledged)
 "2025-12": (1184, 40), "2026-01": (976, 36), "2026-02": (947, 25), "2026-03": (1292, 34), "2026-04": (1320, 69),
 "2026-05": (1358, 93), "2026-06": (1256, 95), "2026-07": (1517, 182), "2026-08": (1344, 289), "2026-09": (1807, 627),
 "2026-10": (1748, 675), "2026-11": (1650, 667)}
DRAW = {"2026-01": 3, "2026-02": 1, "2026-03": 1, "2026-04": 1, "2026-05": 1, "2026-06": 6, "2026-07": 4,
        "2026-08": 9, "2026-09": 6, "2026-10": 9, "2026-11": 13}   # D of 30, from idea-088-dating-the-turn.out.txt
N = 30
def cdf(k, n, p): return sum(comb(n, i) * p**i * (1-p)**(n-i) for i in range(0, k+1))
def exact_range(k, n, a=0.025):          # Clopper-Pearson, by bisection
    def solve(f, lo=0.0, hi=1.0):
        for _ in range(60):
            mid = (lo+hi)/2
            lo, hi = (mid, hi) if f(mid) else (lo, mid)
        return (lo+hi)/2
    low = 0.0 if k == 0 else solve(lambda p: 1-cdf(k-1, n, p) < a)
    high = 1.0 if k == n else solve(lambda p: cdf(k, n, p) > a)
    return low, high
print("month    tracker (primary quant-ph)      draw of 30     draw's 95% range   tracker inside the range?")
outside = []
for m in sorted(DRAW):
    ex, ack = TRACKER[m]; t = ack/ex; k = DRAW[m]; lo, hi = exact_range(k, N)
    ok = lo <= t <= hi
    if not ok: outside.append(m)
    print("%s  %4d of %4d = %4.1f percent    %2d = %2.0f percent   %2.0f to %2.0f percent     %s" % (m, ack, ex, 100*t, k, 100*k/N, 100*lo, 100*hi, "yes" if ok else "NO"))
ex, ack = TRACKER["2025-12"]
print("2025-12  %4d of %4d = %4.1f percent    (idea 77's draw: 8 of 120 = 6.7 percent, range %.0f to %.0f percent)" % ((ack, ex, 100*ack/ex) + tuple(100*x for x in exact_range(8, 120))))
first_t = next(m for m in sorted(DRAW) if TRACKER[m][1]/TRACKER[m][0] >= 0.2)
first_d = next(m for m in sorted(DRAW) if DRAW[m]/N >= 0.2)
print("first month at one in five: tracker %s, draw %s" % (first_t, first_d))
print("months where the tracker's share is outside the draw's range: %d of %d %s" % (len(outside), len(DRAW), outside))
p6 = TRACKER["2026-06"][1]/TRACKER["2026-06"][0]
p6_ = p6
lo6, hi6 = exact_range(DRAW["2026-06"], N)
print("June to two decimals: the draw's range is %.2f to %.2f percent; the tracker's share is %.2f percent; outside by %.2f of a point" % (100*lo6, 100*hi6, 100*p6_, 100*(lo6-p6_)))
print("chance of drawing 6 or more of 30 if June's true share were the tracker's %.1f percent: %.3f" % (100*p6, 1-cdf(5, N, p6)))
steps = sorted(((TRACKER[b][1]/TRACKER[b][0]-TRACKER[a][1]/TRACKER[a][0], a, b) for a, b in zip(sorted(TRACKER), sorted(TRACKER)[1:])), reverse=True)
print("tracker's largest month-to-month rise: %s to %s, %.1f points" % (steps[0][1], steps[0][2], 100*steps[0][0]))
jm = sum(TRACKER[m][1] for m in ("2026-01","2026-02","2026-03","2026-04","2026-05"))/sum(TRACKER[m][0] for m in ("2026-01","2026-02","2026-03","2026-04","2026-05"))
jn = sum(TRACKER[m][1] for m in ("2026-07","2026-08","2026-09","2026-10","2026-11"))/sum(TRACKER[m][0] for m in ("2026-07","2026-08","2026-09","2026-10","2026-11"))
print("tracker, January to May: %.1f percent; July to November: %.1f percent" % (100*jm, 100*jn))
