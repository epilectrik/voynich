"""Smoke test on synthetic forms only (slot positions and tables are real; no real label form is loaded)."""
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import zl785 as z

slots = z.load_slots(with_forms=False)
tables = z.load_tables()
print('slots', len(slots), 'readable', sum(s['readable'] for s in slots))
print({k: (v.shape, int(v.max()) + 1) for k, v in tables.items()})
pos = z.positions(slots)
for sign in z.SIGNS:
    ix = [i for i, s in enumerate(slots) if s['sign'] == sign]
    assert all(sorted(pos[g, ix]) == list(range(len(ix))) for g in range(len(z.CONVENTIONS))), sign
pool = z.a_pool()
name_pool = sorted({w for w in pool if len(z.d783.units(w)) >= 4})
print('pool', len(pool), 'names', len(name_pool))
rng = np.random.default_rng(1)
t0 = time.time()
des = z.Design(slots, tables)
print('design', round(time.time() - t0, 1), 's')
for model, kw in (('null', {}), ('palette', {}), ('name', {'table': 'terms', 'phi': 0.5, 'lam': 1.0}),
                  ('signname', {'table': 'masc_fem', 'phi': 1.0}), ('ending', {'table': 'light_dark', 'phi': 1.0}),
                  ('name', {'table': 'faces', 'phi': 0.5})):
    t0 = time.time()
    forms = z.simulate(slots, tables, pool, name_pool, rng, model, **kw)
    r = z.full_test(des, forms, rng)
    print(model, kw, 'p', r['p_omnibus'], r['verdict'], r['best_test'], f'{time.time() - t0:.1f}s',
          [round(t['p'], 3) for t in r['tests']], r['guard'])
