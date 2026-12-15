"""Development check (controls only): G-EDGE2 size of R under F1(t) coarsened top-5 + OTHER vs full F1(t), S2/S3,
M = 20, K = 200, R only. Single process (oracle light hold)."""
import importlib.util, sys, json
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
def imp(n, p):
    s = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(s); sys.modules[n] = m; s.loader.exec_module(m); return m
G = imp('g823', HERE / 'g823.py'); GEN = imp('gen823', HERE / 'gen823.py')
import psutil; psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
GEN.init_controls()
res = {}
for kind in ('G-EDGE2', 'G-EDGE'):
    for m in range(20):
        raw = GEN.control_member(kind, 823_950_000 + m)
        T = G.pair_table(G.corpus_from_lines(raw['lines'], raw['page'], raw['ltype'], G.units_glyph))
        rng = np.random.default_rng(m)
        for f1mode in ('top5', 'full', 'top10'):
            f1c = {'top5': G.topk_map(T['F1t'], 5), 'top10': G.topk_map(T['F1t'], 10), 'full': G.dense(T['F1t'])[0]}[f1mode]
            for lev in ('S2', 'S3'):
                st = G.strata(T, lev, f1c)
                base, perm = G.repairings(st, 200, rng)
                r = G.r_stat(T['L1'], T['L2'], T['F1n'], G.apply_perm(T['F1n'], base, perm))
                res.setdefault(f'{kind}|{f1mode}|{lev}', []).append((r['R'], r['p'], (np.bincount(st) == 1).sum() / T['n']))
for k, v in res.items():
    v = np.array(v)
    print(k, 'mean R %.5f se %.5f  share p<0.05 %.2f  singleton %.3f' % (v[:, 0].mean(), v[:, 0].std(ddof=1) / np.sqrt(len(v)), (v[:, 1] < 0.05).mean(), v[:, 2].mean()))
json.dump({k: [list(map(float, x)) for x in v] for k, v in res.items()}, open(HERE.parent / 'results/devcheck823_f1c.json', 'w'), indent=1)
