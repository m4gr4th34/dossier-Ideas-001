#!/usr/bin/env python3
"""Idea 73 follow-up, NOT BLIND: written after the first run was seen.

The first run mixed in search tables (axions, hidden photons, sterile neutrinos, the photon mass) whose rows are
not repeated statements about one quantity. A look at the exceeded limits showed these dominate the 95% rows.
This re-run keeps only branching fractions and branching ratios (PDG data types starting with B), where a limit
and a later measurement do refer to the same quantity. Same definitions as limits.py. No pass marks.
Usage:  python3 -I limits_followup.py /path/to/pdg.sqlite
"""
import sqlite3, sys, math, random
from collections import defaultdict
c = sqlite3.connect('file:%s?mode=ro' % sys.argv[1], uri=True)
dt = dict(c.execute("select pdgid, data_type from pdgid"))
q = """select m.pdgid, r.publication_year, v.limit_type, v.value, v.error_positive, v.error_negative, m.confidence_level
       from pdgmeasurement m join pdgmeasurement_values v on v.pdgmeasurement_id = m.id
       join pdgreference r on r.id = m.pdgreference_id
       where v.column_name = 'VALUE' and v.value is not null and r.publication_year is not null"""
meas = defaultdict(list); lims = defaultdict(list)
for pid, yr, lt, val, ep, en, cl in c.execute(q):
    if not (dt.get(pid) or '').startswith('B'): continue
    if lt is None and ep is not None:
        e = (abs(ep) + abs(en if en is not None else ep)) / 2.0
        if e > 0: meas[pid].append((yr, val, e))
    elif lt == 'U' and cl is not None:
        lims[pid].append((yr, val, round(cl)))
props = {}; ratios = []
for p in lims:
    if p not in meas: continue
    ms = meas[p]; first = min(m[0] for m in ms)
    w = [1 / m[2] ** 2 for m in ms]; sw = sum(w); mean = sum(wi * m[1] for wi, m in zip(w, ms)) / sw
    red = sum(wi * (m[1] - mean) ** 2 for wi, m in zip(w, ms)) / (len(ms) - 1) if len(ms) > 1 else 0.0
    err = math.sqrt(1 / sw) * max(1.0, math.sqrt(red))
    pre = sorted(l for l in lims[p] if l[0] < first)
    if pre:
        props[p] = [(yr, cl, mean > L, mean - 2 * err > L) for yr, L, cl in pre]
        last90 = [l for l in pre if l[2] == 90]
        if last90 and mean > 0: ratios.append(last90[-1][1] / mean)
print("branching-fraction properties with a limit published before the first measurement: %d" % len(props))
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
ratios.sort(); n = len(ratios)
print("last 90%% limit divided by today's best value, %d properties: median %.2f; within a factor 2 above: %d; within a factor 2 above or below 1: %d"
      % (n, ratios[n // 2], sum(1 <= r <= 2 for r in ratios), sum(0.5 <= r <= 2 for r in ratios)))
near = [r for r in ratios if r <= 2]
print("of the %d last limits no more than twice today's value, exceeded: %d = %.1f%%" % (len(near), sum(r < 1 for r in near), 100.0 * sum(r < 1 for r in near) / max(1, len(near))))
