#!/usr/bin/env python3
"""Idea 72 first look: do particle-physics values move more than their error bars say, and can you tell which ones will?

Data: the SQLite file shipped inside the Particle Data Group's own Python package `pdg` (PyPI, version 2026.0,
2026 edition, licence CC BY 4.0). Usage:  python3 -I watchlist.py /path/to/pdg.sqlite

WRITTEN BEFORE ANY RESULT WAS COMPUTED (only the table layout and row counts had been looked at):

A measurement = one row of the VALUE column that is a number with an error bar and is not a limit, with the
publication year of its reference. Error = mean of the upper and lower error. A property is dropped if its rows
do not share one unit. All listed measurements are used, whether or not the PDG uses them in today's average,
because today's choice of what to use was made with hindsight.
An average = inverse-variance weighted mean; its error is multiplied by the PDG-style scale factor
S = max(1, sqrt(chi2/(n-1))).

TEST 1, the next measurement. For every measurement that has at least 3 measurements of the same property
published in earlier years: z = (new - average of the earlier ones) / sqrt(new error^2 + (S x average error)^2).
  P1: at least 10% of these have |z| > 2 (a normal distribution gives 4.6%).
  P2: at least 3% have |z| > 3 (a normal distribution gives 0.27%).

TEST 2, the watch list. Cut year 2000. Properties with at least 3 measurements published up to 2000 and at
least 2 published after 2000. z = (average of the later ones - average of the earlier ones) / combined scaled error.
A property MOVED if |z| > 2.
  P3: properties whose pre-2001 measurements were in tension (chi2/(n-1) > 1.5) moved at least 1.5 times as
      often as the rest, even though their error was already inflated by S.
  P4: properties whose pre-2001 measurements all carry one technique code moved at least 1.3 times as often
      as properties with two or more codes.
Secondary, declared now, no pass marks: cut years 1990 and 2010; the same tests using only measurements the PDG
uses in today's averages. Intervals: bootstrap over properties, 1,000 resamples, seed 72.
One run. Everything printed is reported.
"""
import sqlite3, sys, math, random
from collections import defaultdict

db = sys.argv[1]
c = sqlite3.connect('file:%s?mode=ro' % db, uri=True)
rows = c.execute("""select m.pdgid, r.publication_year, m.sort, v.value, v.error_positive, v.error_negative,
                           coalesce(v.unit_text,''), coalesce(m.technique,''), coalesce(v.used_in_average,0)
                    from pdgmeasurement m join pdgmeasurement_values v on v.pdgmeasurement_id = m.id
                    join pdgreference r on r.id = m.pdgreference_id
                    where v.column_name = 'VALUE' and v.limit_type is null and v.value is not null
                      and v.error_positive is not null and r.publication_year is not null""").fetchall()
groups = defaultdict(list); bad_err = 0
for pid, yr, srt, val, ep, en, unit, tech, used in rows:
    e = (abs(ep) + abs(en if en is not None else ep)) / 2.0
    if not (e > 0) or not math.isfinite(val):
        bad_err += 1; continue
    groups[pid].append((yr, srt, val, e, unit, tech.strip(), used))
mixed = [p for p, g in groups.items() if len({x[4] for x in g}) > 1]
for p in mixed: del groups[p]
for g in groups.values(): g.sort()
print("edition:", c.execute("select value from pdginfo where name='edition'").fetchone()[0])
print("measurements read: %d; dropped for a zero or missing error: %d; properties: %d; dropped for mixed units: %d"
      % (len(rows), bad_err, len(groups) + len(mixed), len(mixed)))
print("measurements kept: %d in %d properties" % (sum(len(g) for g in groups.values()), len(groups)))

def avg(ms):
    w = [1.0 / (m[3] ** 2) for m in ms]; sw = sum(w)
    mean = sum(wi * m[2] for wi, m in zip(w, ms)) / sw
    chi2 = sum(wi * (m[2] - mean) ** 2 for wi, m in zip(w, ms))
    red = chi2 / (len(ms) - 1) if len(ms) > 1 else 0.0
    return mean, math.sqrt(1.0 / sw) * max(1.0, math.sqrt(red)), red

def boot(items, stat, n=1000):
    rnd = random.Random(72); keys = list(items); out = []
    for _ in range(n):
        s = stat([items[rnd.choice(keys)] for _ in keys])
        if s is not None: out.append(s)
    out.sort()
    return (out[int(0.025 * len(out))], out[int(0.975 * len(out)) - 1]) if out else (float('nan'), float('nan'))

def test1(groups, label):
    per = {}
    for p, g in groups.items():
        zs = []
        for i, m in enumerate(g):
            prior = [x for x in g if x[0] < m[0]]
            if len(prior) < 3: continue
            mean, err, _ = avg(prior)
            zs.append(abs(m[2] - mean) / math.sqrt(m[3] ** 2 + err ** 2))
        if zs: per[p] = zs
    allz = [z for zs in per.values() for z in zs]
    print("\nTEST 1 (%s): %d new measurements in %d properties" % (label, len(allz), len(per)))
    for k, normal in ((1, 31.7), (2, 4.55), (3, 0.27), (5, 0.00006)):
        f = lambda sample, k=k: (100.0 * sum(z > k for zs in sample for z in zs) / max(1, sum(len(zs) for zs in sample)))
        lo, hi = boot(per, f)
        print("  |z| > %d: %5.1f%%  (95%% interval %4.1f to %4.1f; normal distribution %s%%)"
              % (k, f(per.values()), lo, hi, normal))
    return per

def test2(groups, cut, label):
    recs = {}
    for p, g in groups.items():
        a = [x for x in g if x[0] <= cut]; b = [x for x in g if x[0] > cut]
        if len(a) < 3 or len(b) < 2: continue
        m1, e1, red = avg(a); m2, e2, _ = avg(b)
        z = abs(m2 - m1) / math.sqrt(e1 ** 2 + e2 ** 2)
        techs = {x[5] for x in a}
        recs[p] = (z > 2, red > 1.5, (len(techs) == 1 and '' not in techs), '' in techs)
    n = len(recs); moved = sum(r[0] for r in recs.values())
    print("\nTEST 2 (%s, cut %d): %d properties; moved (|z| > 2): %d = %.1f%%" % (label, cut, n, moved, 100.0 * moved / max(1, n)))
    def ratio(sel, sample):
        a = [r for r in sample if sel(r) is True]; b = [r for r in sample if sel(r) is False]
        if not a or not b: return None
        ra = sum(r[0] for r in a) / len(a); rb = sum(r[0] for r in b) / len(b)
        return (ra / rb) if rb > 0 else None
    for name, sel in (("in tension before the cut vs not", lambda r: r[1]),
                      ("one technique code vs two or more", lambda r: None if r[3] else r[2])):
        a = [r for r in recs.values() if sel(r) is True]; b = [r for r in recs.values() if sel(r) is False]
        if not a or not b: print("  %s: a group is empty" % name); continue
        ra = 100.0 * sum(r[0] for r in a) / len(a); rb = 100.0 * sum(r[0] for r in b) / len(b)
        lo, hi = boot(recs, lambda s, sel=sel: ratio(sel, s))
        rt = ratio(sel, list(recs.values()))
        print("  %s: %d of %d moved (%.1f%%) vs %d of %d (%.1f%%); ratio %s (95%% interval %.2f to %.2f)"
              % (name, sum(r[0] for r in a), len(a), ra, sum(r[0] for r in b), len(b), rb,
                 ("%.2f" % rt) if rt else "n/a", lo, hi))

test1(groups, "all listed measurements; PRIMARY, P1 and P2")
test2(groups, 2000, "all listed measurements; PRIMARY, P3 and P4")
print("\n-- secondary, no pass marks --")
test2(groups, 1990, "all listed measurements")
test2(groups, 2010, "all listed measurements")
used = {p: [x for x in g if x[6]] for p, g in groups.items()}
used = {p: g for p, g in used.items() if g}
test1(used, "only measurements used in today's averages")
test2(used, 2000, "only measurements used in today's averages")
