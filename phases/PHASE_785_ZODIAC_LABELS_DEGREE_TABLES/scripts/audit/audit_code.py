"""Audit: code checks on PHASE_785 (no statistic relating real label forms to tables is computed; real forms are
read only for a boolean equality check between two loaders, never printed, never scored).

1. load_slots vs zod772.load_labels(include_unreadable=True) vs PHASE_773 nymph_slots.json (positions only).
2. similarity() vs a plain Levenshtein on random unit strings.
3. Design.blocks / totals / stats vs a brute-force D on a random similarity matrix, random permutations, all keep sets.
4. positions(): per-ring order checks (clock monotonicity in written order; the noon start).
Writes audit_code.txt beside this file.
"""
import json
import random
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import zl785 as z  # noqa: E402

ROOT = z.ROOT
sys.path.insert(0, str(ROOT / 'phases/PHASE_772_ZODIAC_LABEL_INVENTORY/scripts'))
import zod772  # noqa: E402

out = []
p = out.append

# 1 ---------------------------------------------------------------------------------------------- loaders
a = z.load_slots(with_forms=True)
b = zod772.load_labels(include_unreadable=True)
p(f'zl785 slots {len(a)} readable {sum(s["readable"] for s in a)}; zod772 slots {len(b)} '
  f'readable {sum(s["readable"] for s in b)}')
same_pos = all(x['page'] == y['folio'] and x['ring'] == y['ring'] and abs(x['clock'] - y['clock']) < 1e-9 and
               x['readable'] == y['readable'] for x, y in zip(a, b)) and len(a) == len(b)
same_form = all((x['form'] == y['form']) for x, y in zip(a, b) if x['readable'])
p(f'  same page/ring/clock/readable in order: {same_pos}; same readable forms (boolean only): {same_form}')
del a, b
slots = z.load_slots(with_forms=False)
n773 = json.loads((ROOT / 'phases/PHASE_773_ZODIAC_DEGREE_TABLES/data/nymph_slots.json').read_text(encoding='utf-8'))
p(f'PHASE_773 slots {len(n773)}')
ok773 = len(n773) == len(slots) and all(
    x['page'] == y['page'] and x['ring'] == int(y['ring']) for x, y in zip(slots, n773))
p(f'  same page and ring sequence as PHASE_773: {ok773}')
per = {}
for s in slots:
    per.setdefault(s['sign'], []).append((s['page'], s['ring'], s['readable']))
for sign, v in per.items():
    rings = {}
    for pg, r, rd in v:
        rings.setdefault((pg, r), [0, 0])
        rings[(pg, r)][0] += 1
        rings[(pg, r)][1] += (not rd)
    p(f'  {sign:12s} n {len(v)} unreadable {sum(not x[2] for x in v)}  rings ' +
      ' '.join(f'{pg}:r{r}={n}(u{u})' for (pg, r), (n, u) in rings.items()))

# 2 ---------------------------------------------------------------------------------------------- similarity
def lev(x, y):
    d = list(range(len(y) + 1))
    for i in range(1, len(x) + 1):
        prev, d[0] = d[0], i
        for j in range(1, len(y) + 1):
            cur = min(d[j] + 1, d[j - 1] + 1, prev + (x[i - 1] != y[j - 1]))
            prev, d[j] = d[j], cur
    return d[-1]


rng = random.Random(5)
alpha = list('aoydlrksteqpfmnhc') + ['ch', 'sh', 'ckh', 'iin', 'ee']
forms = [''.join(rng.choice(alpha) for _ in range(rng.randint(1, 12))) for _ in range(150)]
S = z.similarity(forms)
U = [z.d783.units(z.d783.n1(f)) for f in forms]
err = 0.0
for i in range(len(forms)):
    for j in range(i + 1, len(forms)):
        ref = 1.0 - lev(U[i], U[j]) / max(len(U[i]), len(U[j]))
        err = max(err, abs(ref - S[i, j]))
p(f'similarity vs plain Levenshtein on 150 random forms: max abs diff {err:.2e}; symmetric '
  f'{np.allclose(S, S.T)}; zero diagonal {np.all(np.diag(S) == 0)}')

# 3 ---------------------------------------------------------------------------------------------- block algebra
tables = z.load_tables()
des = z.Design(slots, tables)
nr = len(des.use)
R = np.random.default_rng(3).random((nr, nr))
R = (R + R.T) / 2
np.fill_diagonal(R, 0)
B, tot = des.blocks(R), des.totals(R)
pos = z.positions(slots)[:, des.use]
sg = np.array([z.SIGNS.index(slots[i]['sign']) for i in des.use])
nrg = np.random.default_rng(4)


def brute(name, kind, g, perm, keep):
    T = tables[name]
    row = {k: perm[j] for j, k in enumerate(keep)}            # sign keep[j] reads row perm[j]
    same, nsame, tot_, n_ = 0.0, 0, 0.0, 0
    for i in range(nr):
        for j in range(i + 1, nr):
            si, sj = sg[i], sg[j]
            if si not in row or sj not in row:
                continue
            if (kind == 'within') != (si == sj):
                continue
            c = T[row[si], pos[g, i]] == T[row[sj], pos[g, j]]
            tot_ += R[i, j]; n_ += 1
            if c:
                same += R[i, j]; nsame += 1
    return same / nsame - (tot_ - same) / (n_ - nsame)


maxerr = 0.0
for keep in (np.arange(z.NS), np.array([x for x in range(z.NS) if x != 3]), np.array([x for x in range(z.NS) if x != 0])):
    perms = np.vstack([keep] + [nrg.permutation(keep) for _ in range(3)])
    D = des.stats(B, tot, perms, keep)
    for ti, (name, kind) in enumerate(des.tests):
        for g in (0, 5, 15):
            for k in range(len(perms)):
                maxerr = max(maxerr, abs(D[ti, g, k] - brute(name, kind, g, perms[k], keep)))
p(f'Design.stats vs brute force (3 keep sets x 4 perms x 8 tests x 3 conventions): max abs diff {maxerr:.2e}')

# 4 ---------------------------------------------------------------------------------------------- ring order
for pg in [pg for ps in z.PAGES.values() for pg in ps]:
    for r in sorted({s['ring'] for s in slots if s['page'] == pg}):
        cl = [s['clock'] for s in slots if s['page'] == pg and s['ring'] == r]
        back = [k for k in range(1, len(cl)) if cl[k] < cl[k - 1] - 1e-9]
        wraps = len(back)
        k = min(range(len(cl)), key=lambda j: (cl[j], j))
        first_after_wrap = back[0] if back else 0
        flag = '' if (wraps <= 1 and (r == 0 or k == first_after_wrap)) else '  <-- check'
        p(f'  {pg:6s} ring {r} n {len(cl):2d} backward steps {wraps} at {back}; noon index (argmin) {k}, '
          f'first after wrap {first_after_wrap}{flag}')
(HERE / 'audit_code.txt').write_text('\n'.join(out) + '\n')
print('\n'.join(out))
