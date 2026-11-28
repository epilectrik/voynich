"""Audit: does the page / ring layout alone favour the real row-to-sign pairing? No labels at all.

For each layout-tied structure, a noise-free 'similarity' matrix S is built from slot positions only (S_ij = 1 if the
pair is linked by the structure, else 0; or a decaying kernel) and the PHASE_785 omnibus is run on S exactly as on
label similarities. A small p means: labels whose similarity followed this layout structure, with no relation to any
table, would push the test towards a call. Writes audit_geometry.txt beside this file.
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import zl785 as z  # noqa: E402

slots = z.load_slots(with_forms=False)
tables = z.load_tables()
des = z.Design(slots, tables)
use = des.use
n = len(use)
sl = [slots[i] for i in use]
pos = z.positions(slots)[:, use]
# within-ring index in ZL order (counting unreadable slots)
cnt, ridx = {}, {}
for i, s in enumerate(slots):
    k = (s['page'], s['ring'])
    ridx[i] = cnt.get(k, 0)
    cnt[k] = ridx[i] + 1
ri = np.array([ridx[i] for i in use])
page = np.array([s['page'] for s in sl])
sign = np.array([s['sign'] for s in sl])
ring = np.array([s['ring'] for s in sl])
PAGE_ORDER = ['f70v2', 'f70v1', 'f71r', 'f71v', 'f72r1', 'f72r2', 'f72r3', 'f72v3', 'f72v2', 'f72v1', 'f73r', 'f73v']
pidx = np.array([PAGE_ORDER.index(p) for p in page])
UNIT = {'f70v2': 'f70v', 'f70v1': 'f70v', 'f71r': 'f71', 'f71v': 'f71', 'f72r1': 'f72r', 'f72r2': 'f72r',
        'f72r3': 'f72r', 'f72v3': 'f72v', 'f72v2': 'f72v', 'f72v1': 'f72v', 'f73r': 'f73', 'f73v': 'f73'}
unit = np.array([UNIT[p] for p in page])


def eq(v):
    return (v[:, None] == v[None, :]).astype(float)


def done(M):
    M = M.astype(float).copy()
    np.fill_diagonal(M, 0)
    return M


structures = {
    'same_page': done(eq(page)),
    'same_sign_ring': done(eq(np.char.add(sign.astype(str), ring.astype(str)))),
    'same_ring_index_zodiacwide': done(eq(ring)),
    'same_index_within_ring': done(eq(ri)),
    'ring_and_index_within_ring': done(eq(ri) * eq(ring)),
    'adjacent_in_ring_tau1.5': done(eq(np.char.add(page.astype(str), ring.astype(str))) *
                                    np.exp(-np.abs(ri[:, None] - ri[None, :]) / 1.5)),
    'outer_vs_inner_class': done(eq((ring >= 2).astype(int))),
    'same_physical_unit': done(eq(unit)),
    'page_distance_tau2': done(np.exp(-np.abs(pidx[:, None] - pidx[None, :]) / 2.0)),
}
for g0 in range(len(z.CONVENTIONS)):
    structures[f'same_degree_g{g0}_' + '/'.join(z.CONVENTIONS[g0])] = done(eq(pos[g0]))
lines = [f'n readable {n}; omnibus on noise-free layout similarity (5000 permutations); per-test p in order {z.TESTS}']
rng = np.random.default_rng(78512)
for name, S in structures.items():
    B, tot = des.blocks(S), des.totals(S)
    r = z.omnibus(des, B, tot, rng, 5000)
    lines.append(f'{name:42s} omnibus p {r["p_omnibus"]:.4f}  tests ' +
                 ' '.join(f'{t["p"]:.3f}' for t in r['tests']) + f'  best {r["best_test"]}')
    print(lines[-1], flush=True)
(HERE / 'audit_geometry.txt').write_text('\n'.join(lines) + '\n')
