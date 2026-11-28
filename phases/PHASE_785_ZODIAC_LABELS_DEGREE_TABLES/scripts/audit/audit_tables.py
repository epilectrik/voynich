"""Audit: structure of the primary table rows (no label form is read). Writes audit_tables.txt beside this file.

Reports, per table: identical rows across the ten signs, run counts, category-profile agreement between rows,
same-degree agreement between rows, and how both depend on sign distance in the manuscript order used by zl785.
"""
import sys
from itertools import combinations
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import zl785 as z  # noqa: E402

out = []
p = out.append
T = z.load_tables()
p(f'signs (row order): {z.SIGNS}')
for name, R in T.items():
    K = R.max() + 1
    p(f'\n== {name}: K {K}, shape {R.shape}')
    # identical rows
    groups = {}
    for s in range(z.NS):
        groups.setdefault(tuple(R[s]), []).append(z.SIGNS[s])
    dup = [g for g in groups.values() if len(g) > 1]
    p(f'  distinct rows {len(groups)}; identical groups {dup}')
    # within-sign partitions identical across signs? (same partition up to relabelling)
    parts = set()
    for s in range(z.NS):
        eq = tuple(tuple(np.where(R[s] == R[s, k])[0]) for k in range(30))
        parts.add(eq)
    p(f'  distinct within-sign partitions of the 30 degrees: {len(parts)}')
    runs = [int(1 + (np.diff(R[s]) != 0).sum()) for s in range(z.NS)]
    p(f'  runs per row {runs}')
    prof = np.array([[np.mean(R[s] == c) for c in range(K)] for s in range(z.NS)])
    A = prof @ prof.T                                         # all-degree-pairs agreement
    Dg = np.array([[np.mean(R[a] == R[b]) for b in range(z.NS)] for a in range(z.NS)])  # same-degree agreement
    # within-sign same-category share per row
    ws = [float((prof[s] ** 2).sum()) for s in range(z.NS)]
    p('  within-sign same-category share per row ' + ' '.join(f'{x:.3f}' for x in ws))
    for lab, M in (('all-pairs agreement A', A), ('same-degree agreement', Dg)):
        byd = {}
        for a, b in combinations(range(z.NS), 2):
            byd.setdefault(b - a, []).append(M[a, b])
        p(f'  {lab}: mean off-diagonal {M[np.triu_indices(z.NS, 1)].mean():.3f}; by list distance ' +
          ' '.join(f'd{d}:{np.mean(v):.3f}' for d, v in sorted(byd.items())))
        p('    min/max off-diag ' + f'{M[np.triu_indices(z.NS, 1)].min():.3f} / {M[np.triu_indices(z.NS, 1)].max():.3f}')
(HERE / 'audit_tables.txt').write_text('\n'.join(out) + '\n')
print('\n'.join(out))
