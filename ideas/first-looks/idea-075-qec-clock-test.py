"""Idea 75 first look: could a straight line drawn at the end of 2023 have predicted the size of 2026's quantum error-correction experiments?

Written BEFORE any result was seen (only the column names, the row count and the number of rows per year had been looked at).
One run. Everything printed is reported.

Data: data/qec_exp.csv from the public list "Awesome Quantum Computing Experiments" (GitHub, MIT licence), commit 629fd87 of
23 December 2026: 95 experiments from 1998 to 2026, each with the year, the code parameters [n,k,d] and, where reported, the
total number of qubits involved. The list is curated by hand and may be incomplete; no person's name is printed.

Method: the record for a year is the largest "total number of qubits involved" in any listed experiment up to and including
that year. A straight line is fitted by least squares to log2(record) against year for 2011 to 2023 (thirteen points), and
extended to 2026. The same is done for the record code distance d (linear in d, not in its logarithm).

Predictions and pass marks:
  P1  The 2023 line predicts the 2026 qubit record to within a factor of 2 (ratio actual/forecast between 0.5 and 2).
  P2  The actual 2026 qubit record is above the line's forecast (progress faster than the old trend).
  P3  The doubling time of the qubit record on the 2011 to 2023 line is between 1.5 and 3.0 years.
  P4  The 2023 line for code distance predicts the 2026 distance record to within 2 (absolute difference at most 2).
"""
import csv, re, math, sys
print(__doc__)
path = sys.argv[1] if len(sys.argv) > 1 else 'data/qec_exp.csv'
rows = list(csv.DictReader(open(path, encoding='utf-8')))
def num(x):
    m = re.search(r'\d+', x or ''); return int(m.group(0)) if m else None
def dist(x):
    m = re.search(r'\[+\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*\]+', x or ''); return int(m.group(3)) if m else None
ex = [(int(r['Year']), num(r['Total number of qubits involved']), dist(r['Code Parameters'])) for r in rows if (r.get('Year') or '').strip().isdigit()]
print('rows read: %d; with a qubit count: %d; with a code distance: %d' % (len(ex), sum(1 for e in ex if e[1]), sum(1 for e in ex if e[2])))
def record(col, y): 
    v = [e[col] for e in ex if e[0] <= y and e[col]]; return max(v) if v else None
def fit(xs, ys):
    n = len(xs); mx = sum(xs) / n; my = sum(ys) / n; b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs); return my - b * mx, b
yrs = list(range(2011, 2024))
print('year, qubit record, distance record:')
for y in range(2011, 2027): print('   %d  %s  %s' % (y, record(1, y), record(2, y)))
a, b = fit(yrs, [math.log2(record(1, y)) for y in yrs]); f26 = 2 ** (a + b * 2026); act = record(1, 2026); dbl = 1 / b if b > 0 else float('inf')
a2, b2 = fit(yrs, [record(2, y) for y in yrs]); d26 = a2 + b2 * 2026; dact = record(2, 2026)
print('qubit record: line gives a doubling time of %.2f years; forecast for 2026 = %.1f qubits; actual 2026 record = %d; ratio actual/forecast = %.2f' % (dbl, f26, act, act / f26))
print('distance record: line gives +%.2f per year; forecast for 2026 = %.1f; actual 2026 record = %d; difference = %.1f' % (b2, d26, dact, dact - d26))
for y in (2024, 2025, 2026):
    e = [x for x in ex if x[0] == y and x[1]]; over = sum(1 for x in e if x[1] > 2 ** (a + b * y)); print('   %d: %d of %d experiments with a count used more qubits than the line allows for that year' % (y, over, len(e)))
print()
print('P1 within a factor of 2:                  %s' % ('MET' if 0.5 <= act / f26 <= 2 else 'NOT MET'))
print('P2 actual above the forecast:             %s' % ('MET' if act > f26 else 'NOT MET'))
print('P3 doubling time between 1.5 and 3 years: %s' % ('MET' if 1.5 <= dbl <= 3.0 else 'NOT MET'))
print('P4 distance within 2 of the forecast:     %s' % ('MET' if abs(dact - d26) <= 2 else 'NOT MET'))
