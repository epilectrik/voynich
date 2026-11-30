#!/usr/bin/env python3
"""Audit 4: X3 (dressed lower first word whose second unit is the upper first unit) under worlds WITHOUT any glyph
put in front: choice (avoid equal starts by whole-line order) and succession (whole-line order with first-unit
succession preferences plus avoidance). Compare the registered plain-shuffle null with a start-preserving exchange
null (lines permuted only among lines of the paragraph with the same first unit). Then power of both on clash worlds.
Worlds are built from SHUFFLED manuscript paragraphs only.

  python a4_x3.py [reps]
"""
import json
import sys
import time
from pathlib import Path

import psutil
psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import ls789 as L  # noqa: E402

NPERM = 1000
REPS = int(sys.argv[1]) if len(sys.argv) > 1 else 60


def exch_perms(st, nperm, rng):
    n = len(st)
    idx_sorted = np.argsort(st, kind='stable')
    keys = rng.random((nperm, n))
    stb = np.broadcast_to(st, (nperm, n))
    pw = np.lexsort((keys, stb), axis=-1)
    P = np.empty((nperm, n), dtype=np.int64)
    P[:, idx_sorted] = pw
    return P


def x3_both(world, V, rng):
    gcode = {}
    obs = 0.0
    nsh = np.zeros(NPERM)
    nex = np.zeros(NPERM)
    same_obs = 0.0
    same_ex_check = 0.0
    for p in world:
        st, se, cl = L.x_arrays(p, V, gcode)
        o = L.x_counts(st, se, cl)
        obs += o[4]
        same_obs += o[0]
        P = L.perms(len(st), NPERM, rng)
        nsh += L.x_counts(st[P], se[P], cl[P])[4]
        Q = exch_perms(st, NPERM, rng)
        c = L.x_counts(st[Q], se[Q], cl[Q])
        nex += c[4]
        same_ex_check += c[0].mean()
    p_sh = (np.sum(nsh >= obs) + 1) / (NPERM + 1)
    p_ex = (np.sum(nex >= obs) + 1) / (NPERM + 1)
    return {'obs': obs, 'ex_sh': obs - nsh.mean(), 'ex_ex': obs - nex.mean(), 'p_sh': p_sh, 'p_ex': p_ex,
            'same_obs': same_obs, 'same_exchange_mean': same_ex_check}


def succession_world(pars, beta, prefs, rng):
    out = []
    for p in pars:
        s = [L.units(l[0])[0] if l and L.readable(l[0]) else None for l in p]
        n = len(p)
        M = np.zeros((n, n))
        for a in range(n):
            for b in range(n):
                if s[a] is None or s[b] is None:
                    continue
                M[a, b] = -1.0 if s[a] == s[b] else prefs.get((s[a], s[b]), 0.0)
        out.append([list(p[i]) for i in L.metropolis(n, M, beta, rng)])
    return out


def main():
    t0 = time.time()
    paras = L.L6.load_zl()
    summ = {}
    for lang in 'AB':
        pars = L.kept(paras, lang)
        V = L.interior_vocab(L.all_lines(paras, lang))
        dress = L.dress_weights(pars, V)
        starts = sorted({L.units(l[0])[0] for p in pars for l in p if l and L.readable(l[0])})
        cells = [('null', 0), ('choice', 1), ('choice', 1.5), ('succ', 1.5), ('succ_strong', 1.5),
                 ('clash', 0.2), ('clash', 0.35), ('clash', 0.6)]
        for ci, (cell, x) in enumerate(cells):
            rows = []
            for rep in range(REPS if cell not in ('clash',) else max(REPS // 2, 20)):
                rng = np.random.default_rng([5151, 'AB'.index(lang), ci, rep])
                if cell == 'null':
                    w = L.shuffled(pars, rng)
                elif cell == 'choice':
                    w = L.world_choice(pars, x, rng)
                elif cell.startswith('succ'):
                    sd = 0.5 if cell == 'succ' else 1.0
                    prefs = {(a, b): float(rng.normal(0, sd)) for a in starts for b in starts if a != b}
                    w = succession_world(pars, x, prefs, rng)
                else:
                    w = L.world_clash(pars, x, rng, dress)
                rows.append(x3_both(w, V, rng))
            a = {k: np.array([r[k] for r in rows]) for k in rows[0]}
            d = {'n': len(rows), 'fires_shuffle': int(np.sum(a['p_sh'] < 0.01)), 'fires_exchange': int(np.sum(a['p_ex'] < 0.01)),
                 'excess_shuffle': [round(float(a['ex_sh'].mean()), 2), round(float(a['ex_sh'].std()), 2)],
                 'excess_exchange': [round(float(a['ex_ex'].mean()), 2), round(float(a['ex_ex'].std()), 2)],
                 'same_obs_eq_exchange': bool(np.allclose(a['same_obs'], a['same_exchange_mean']))}
            summ[f'{lang}|{cell}|{x}'] = d
            print(f'{lang}|{cell}|{x}', d, f'{time.time() - t0:.0f}s', flush=True)
            json.dump(summ, open(HERE / 'a4_x3_out.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
