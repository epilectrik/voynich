"""Development check (controls only, no B statistic, no NL decisive text): R and R_xv on one R2L (two-unit routing
built in) and one R2aL (one-unit routing) PHASE_779 member, and two G-EDGE2 members, at S2/S3, K = 200."""
import importlib.util, sys, time, json
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
def imp(n, p):
    s = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(s); sys.modules[n] = m; s.loader.exec_module(m); return m
G = imp('g823', HERE / 'g823.py'); GEN = imp('gen823', HERE / 'gen823.py')
import psutil; psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
t0 = time.time(); GEN.init_device(); print('device init', round(time.time() - t0, 1), 's', 'kappa', GEN._S['kappa'])
GEN.init_controls()
rng = np.random.default_rng(823_900_000)
out = {}
for kind, seed in (('R2L', 823_910_000), ('R2aL', 823_920_000), ('G-EDGE2', 823_930_000), ('G-EDGE2', 823_930_001)):
    t0 = time.time()
    raw = GEN.control_member(kind, seed)
    tg = time.time() - t0
    T = G.pair_table(G.corpus_from_lines(raw['lines'], raw['page'], raw['ltype'], G.units_glyph))
    cm = G.coarse_maps(T)
    for lev in ('S2', 'S3'):
        r = G.stats_block(T, lev, 200, rng, cm, True)
        key = f'{kind}/{seed}/{lev}'
        out[key] = r
        print(key, 'gen %.1fs' % tg, {k: round(r[k], 4) for k in ('R', 'p', 'Rxv', 'Rxv_p', 'Rxv_null_sd', 'R_coarse', 'p_coarse', 'Rxv_coarse', 'Rxv_coarse_p')})
json.dump(out, open(HERE.parent / 'results/devcheck823.json', 'w'), indent=1)
