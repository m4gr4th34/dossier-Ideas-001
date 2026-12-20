#!/usr/bin/env python3
"""Idea 73 first look: when a particle-physics upper limit was later followed by a measurement, did the limit hold?

Data: the SQLite file shipped inside the Particle Data Group's own Python package `pdg` (PyPI, version 2026.0,
2026 edition, licence CC BY 4.0). Usage:  python3 -I limits.py /path/to/pdg.sqlite

WRITTEN BEFORE ANY RESULT WAS COMPUTED (only the table layout and row counts had been looked at):

An upper limit = a row of the VALUE column with limit type U, a number, a reference year and a stated
confidence level. A measurement = a VALUE row that is a number with an error bar and is not a limit.
Today's best value of a property = inverse-variance weighted mean of all its listed measurements, error
multiplied by the PDG-style scale factor max(1, sqrt(chi2/(n-1))).
Only limits published BEFORE the year of the property's first listed measurement are used (the limit came
first, the detection later). A property is dropped if its limit and measurement rows do not share one unit.
A limit is EXCEEDED if today's best value is above it; CLEARLY exceeded if best value minus 2 errors is above it.
  P1: at most 10% of 90%-confidence limits are exceeded (the label holds overall).
  P2: the LAST 90% limit before the first measurement is exceeded in more than 10% of properties
      (the label fails where the limit sits closest to the truth).
  P3: at most 3% of 90% limits are clearly exceeded.
  P4: 95% limits are exceeded less often than 90% limits.
Intervals: bootstrap over properties, 1,000 resamples, seed 73. One run. Everything printed is reported.
"""
import sqlite3, sys, math, random
from collections import defaultdict
c = sqlite3.connect('file:%s?mode=ro' % sys.argv[1], uri=True)
q = """select m.pdgid, r.publication_year, v.limit_type, v.value, v.error_positive, v.error_negative,
              coalesce(v.unit_text,''), m.confidence_level
       from pdgmeasurement m join pdgmeasurement_values v on v.pdgmeasurement_id = m.id
       join pdgreference r on r.id = m.pdgreference_id
       where v.column_name = 'VALUE' and v.value is not null and r.publication_year is not null"""
meas = defaultdict(list); lims = defaultdict(list); units = defaultdict(set)
for pid, yr, lt, val, ep, en, unit, cl in c.execute(q):
    if lt is None and ep is not None:
        e = (abs(ep) + abs(en if en is not None else ep)) / 2.0
        if e > 0: meas[pid].append((yr, val, e)); units[pid].add(unit)
    elif lt == 'U' and cl is not None:
        lims[pid].append((yr, val, round(cl))); units[pid].add(unit)
both = [p for p in lims if p in meas]
mixed = [p for p in both if len(units[p]) > 1]
props = {}
for p in both:
    if p in mixed: continue
    ms = meas[p]; first = min(m[0] for m in ms)
    w = [1 / m[2] ** 2 for m in ms]; sw = sum(w); mean = sum(wi * m[1] for wi, m in zip(w, ms)) / sw
    red = sum(wi * (m[1] - mean) ** 2 for wi, m in zip(w, ms)) / (len(ms) - 1) if len(ms) > 1 else 0.0
    err = math.sqrt(1 / sw) * max(1.0, math.sqrt(red))
    pre = sorted(l for l in lims[p] if l[0] < first)
    if pre: props[p] = [(yr, cl, mean > L, mean - 2 * err > L) for yr, L, cl in pre]
print("properties with an upper limit and a measurement: %d; dropped for mixed units: %d; with a limit published before the first measurement: %d"
      % (len(both), len(mixed), len(props)))
def boot(stat):
    rnd = random.Random(73); keys = list(props); out = []
    for _ in range(1000):
        s = stat([props[rnd.choice(keys)] for _ in keys])
        if s is not None: out.append(s)
    out.sort(); return out[25], out[974]
def rate(sample, cl, idx, last=False):
    xs = []
    for ls in sample:
        sel = [l for l in ls if l[1] == cl]
        if not sel: continue
        xs += [sel[-1][idx]] if last else [l[idx] for l in sel]
    return (100.0 * sum(xs) / len(xs), sum(xs), len(xs)) if xs else None
for cl in (90, 95):
    for name, idx, last in (("exceeded", 2, False), ("clearly exceeded", 3, False),
                            ("last limit before the first measurement, exceeded", 2, True),
                            ("last limit before the first measurement, clearly exceeded", 3, True)):
        r = rate(props.values(), cl, idx, last)
        if r is None: print("%d%% limits, %s: none" % (cl, name)); continue
        lo, hi = boot(lambda s: (rate(s, cl, idx, last) or (None,))[0])
        print("%d%% limits, %s: %d of %d = %.1f%% (95%% interval %.1f to %.1f)" % (cl, name, r[1], r[2], r[0], lo, hi))
