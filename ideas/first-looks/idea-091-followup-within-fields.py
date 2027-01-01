#!/usr/bin/env python3
"""Idea 91 follow-up, NOT BLIND (written after the first result was seen): the rank correlation of 0.90 mixes mathematics
(high share, high growth) with physics and statistics. Does the relation hold INSIDE each field? Same file, same windows,
same rule for which categories count. No pass marks. Run: python3 idea-091-followup-within-fields.py /path/to/file.csv"""
import csv, sys, importlib.util, os
spec = importlib.util.spec_from_file_location("m", os.path.join(os.path.dirname(os.path.abspath(__file__)), "idea-091-flood-and-declaration.py"))
src = open(spec.origin).read().split("rows.sort(reverse=True)")[0]; ns = {}
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(compile(src, "m", "exec"), ns)
rows, spearman = ns["rows"], ns["spearman"]
for f in ("math", "physics", "stat"):
    r = [x for x in rows if x[3] == f]
    print("%-8s %2d categories: rank correlation of share against growth %s" % (f, len(r), ("%.2f" % spearman([x[0] for x in r], [x[1] for x in r])) if len(r) >= 5 else "too few to say"))
m = ns["whole"] if "whole" in ns else None
