# -*- coding: utf-8 -*-
"""Diagnose PHASE_808's P3 bias on surrogate orders (no manuscript order used): surrogate kind x null group."""
import importlib.util
import sys
from pathlib import Path

import numpy as np

P = Path(__file__).resolve().parent / 'state808.py'   # pre-lock diagnostic (surrogate orders only)
spec = importlib.util.spec_from_file_location('s808', P)
m = importlib.util.module_from_spec(spec)
sys.modules['s808'] = m
spec.loader.exec_module(m)
m.idle()
new = m.build_new(m.b_tokens(False))
D = m.Data(new, m.Parser('registered'))
rng = np.random.default_rng(11)
sim = m.zsim(D, list(range(len(m.F17))))
N, R = 100, 300
pairs = D.pairs[1]
for skind in ('EXCH-F random', 'class-preserving'):
    for mode in ('EXCH-F', 'EXCH-S'):
        e1, e3, p3 = [], [], []
        for i in range(N):
            occ = (D.perms(D.slot_par, rng, 1, 'EXCH-F')[0] if skind == 'EXCH-F random'
                   else m.plant_route(D, rng, sim, 0.0))
            TR, IR, _, HsT, HsI = D.residualize(occ)
            rho = m.rho_pairs(TR, IR, occ[None], pairs)[0]
            null = m.fl_null(D, occ, TR, IR, HsT, HsI, pairs, rng, R, mode)
            e1.append(rho.mean() - null.mean(1).mean())
            e3.append(rho[m.K_IDX].mean() - null[:, m.K_IDX].mean(1).mean())
            p3.append(m.p_two(null[:, m.K_IDX].mean(1), rho[m.K_IDX].mean()))
        e1, e3, p3 = map(np.array, (e1, e3, p3))
        print(f'{skind:18s} null {mode}: P1 excess {e1.mean():+.4f} ({e1.std() / np.sqrt(N):.4f})  '
              f'P3 excess {e3.mean():+.4f} ({e3.std() / np.sqrt(N):.4f})  P3 reject@0.05 {np.mean(p3 < 0.05):.2f}',
              flush=True)
# per-feature position association: mean residual by class (registered positions)
TR, IR, coefs, _, _ = D.residualize(D.slot_par)
for nm, M in (('term', TR), ('init', IR)):
    for c in (0, 1, 2):
        sel = D.slot_cls == c
        print(nm, 'class', c, 'k/e/h residual means', np.round(M[sel][:, m.K_IDX].mean(0), 4))
