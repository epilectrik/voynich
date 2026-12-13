"""Coptic SCRIPTORIUM .tt scouting: per lb_n span, list bound groups (orig_group) and line lengths.
Untrusted data; run with python -I. Usage: python -I coptic_tt_lines.py FILE.tt
"""
import re
import statistics
import sys

path = sys.argv[1]
lines = []  # list of lists of orig_group strings
cur = None
open_lb = 0
with open(path, encoding="utf-8") as fh:
    for raw in fh:
        s = raw.strip()
        m = re.match(r'<lb_n lb_n="([^"]*)"', s)
        if m:
            cur = [m.group(1), []]
            lines.append(cur)
            continue
        m = re.match(r'<orig_group orig_group="([^"]*)"', s)
        if m and cur is not None:
            cur[1].append(m.group(1))
n_groups = sum(len(g) for _, g in lines)
lens = [sum(len(x) for x in g) for _, g in lines]
print("lb_n spans:", len(lines), "orig_groups inside spans:", n_groups)
print("chars per line: median", statistics.median(lens), "min", min(lens), "max", max(lens))
print("groups per line: median", statistics.median([len(g) for _, g in lines]))
print("lines with exactly 1 group:", sum(1 for _, g in lines if len(g) == 1))
for n, g in lines[:25]:
    print(n, " | ".join(g))
