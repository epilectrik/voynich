#!/usr/bin/env python3
"""Lean-expert audit: examples of non-increasing H line numbers (format only, no start statistic)."""
import csv, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import ls786 as L
rows, order = defaultdict(list), []
with open(L.HFILE, encoding='utf-8') as f:
    for r in csv.DictReader(f, delimiter='\t'):
        if r['transcriber'] != 'H' or not r['placement'].startswith('P'):
            continue
        k = (r['folio'], r['placement'], r['line_number'])
        if k not in rows: order.append(k)
        rows[k].append(r)
last = {}
ex = []
for i, k in enumerate(order):
    fp = k[:2]; n = int(''.join(c for c in k[2] if c.isdigit()) or -1)
    if fp in last and n <= last[fp][0]:
        ex.append((last[fp][1], k, rows[k][0]['par_initial'], rows[k][0]['language']))
    last[fp] = (n, k[2])
for e in ex[:37]:
    print(e)
