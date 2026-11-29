#!/usr/bin/env python3
"""Lean-expert audit: H-track FORMAT only (placements, paragraph flags, uncertain first words, line order).
No start-glyph statistic is computed."""
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import ls786 as L  # noqa: E402

rows = defaultdict(list)
order = []
with open(L.HFILE, encoding='utf-8') as f:
    for r in csv.DictReader(f, delimiter='\t'):
        if r['transcriber'] != 'H' or not r['placement'].startswith('P'):
            continue
        key = (r['folio'], r['placement'], r['line_number'])
        if key not in rows:
            order.append(key)
        rows[key].append(r)
print('P placements:', Counter(k[1] for k in order).most_common(12))
starts_flag = sum(rows[k][0]['par_initial'].strip() == '1' for k in order)
print('lines', len(order), 'lines with par_initial on first row:', starts_flag)
# placement changes inside a folio (each forces a new paragraph in load_h)
chg = 0
interleave = 0
seen_pl = {}
for a, b in zip(order[:-1], order[1:]):
    if a[0] == b[0] and a[1] != b[1]:
        chg += 1
        if (b[0], b[1]) in seen_pl:
            interleave += 1          # returning to a placement already seen on this folio
    seen_pl[(a[0], a[1])] = 1
print('placement changes within a folio:', chg, ' of which return to an earlier placement:', interleave)
# par_initial set on a non-first row of a line?
mid = sum(any(r['par_initial'].strip() == '1' for r in rows[k][1:]) for k in order)
print('lines with par_initial on a non-first row:', mid)
unc_first = sum(('*' in rows[k][0]['word']) or not rows[k][0]['word'].strip() for k in order)
print('lines whose first row word is uncertain or empty (load_h drops it, shifting the start):', unc_first)
# line numbers out of order within (folio, placement)?
bad = 0
last = {}
for k in order:
    fp = k[:2]
    try:
        n = int(''.join(ch for ch in k[2] if ch.isdigit()) or -1)
    except ValueError:
        continue
    if fp in last and n <= last[fp]:
        bad += 1
    last[fp] = n
print('line numbers not increasing within folio+placement:', bad)
