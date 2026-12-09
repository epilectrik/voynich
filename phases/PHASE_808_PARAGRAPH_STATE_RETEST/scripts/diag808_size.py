# -*- coding: utf-8 -*-
"""Quick size check of PHASE_808's nulls on surrogate orders (beta = 0 routing). No manuscript order used."""
import importlib.util
import sys
import time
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
rng = np.random.default_rng(5)
sim = m.zsim(D, list(range(len(m.F17))))
t0 = time.time()
ps = {t: [] for t in m.PRIMARIES}
ex = {t: [] for t in m.PRIMARIES}
N = 150
for i in range(N):
    occ = m.plant_route(D, rng, sim, 0.0)
    ev = m.evaluate(D, occ, rng, 300)
    for t in m.PRIMARIES:
        ps[t].append(ev[t]['p'])
        ex[t].append(ev[t]['excess'])
for t in m.PRIMARIES:
    p = np.array(ps[t])
    e = np.array(ex[t])
    print(t, f'mean excess {e.mean():+.4f} (se {e.std() / np.sqrt(N):.4f}); reject@{m.ALPHA_STATE:.4f} '
             f'{np.mean(p < m.ALPHA_STATE):.3f}; reject@0.05 {np.mean(p < 0.05):.3f}; '
             f'p deciles {np.round(np.quantile(p, [0.1, 0.5, 0.9]), 3)}')
print('seconds', round(time.time() - t0, 1), 'per evaluate', round((time.time() - t0) / N, 3))
