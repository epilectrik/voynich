#!/usr/bin/env python3
"""Audit 7: power of the within-pair (Mantel-Haenszel-style) contrast against the registered log ratio on the
calibration's echo plants. Worlds from SHUFFLED manuscript paragraphs only (world_echo shuffles first).

  python a7_mh_power.py [reps]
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

NPERM = 500
REPS = int(sys.argv[1]) if len(sys.argv) > 1 else 10
ALPHA = 0.01 / 3


def both(world, rng):
    coder = L.Coder()
    oc, om, oe = np.zeros(8), np.zeros(3), np.zeros(3)
    nc, nm, ne = np.zeros((8, NPERM)), np.zeros((3, NPERM)), np.zeros((3, NPERM))
    for p in world:
        S = L.pair_matrices(p, coder)
        n = S.shape[1]
        tot = np.maximum(S[0] + S[4], 1)
        E = np.stack([S[0] * (S[1 + i] + S[5 + i]) / tot for i in range(3)])
        O = S[1:4]
        i = np.arange(n - 1)
        oc += S[:, i, i + 1].sum(1); om += O[:, i, i + 1].sum(1); oe += E[:, i, i + 1].sum(1)
        P = L.perms(n, NPERM, rng)
        a, b = P[:, :-1], P[:, 1:]
        nc += S[:, a, b].sum(2); nm += O[:, a, b].sum(2); ne += E[:, a, b].sum(2)
    lc = lambda T: np.array([np.log((T[1 + i] + 0.5) / (T[0] + 1)) - np.log((T[5 + i] + 0.5) / (T[4] + 1)) for i in range(3)])
    lm = lambda O, E: np.log((O + 0.5) / (E + 0.5))
    out = {}
    for k, o, nl in (('cur', lc(oc), lc(nc)), ('mh', lm(om, oe), lm(nm, ne))):
        out[k] = [L.two_sided(o[i], nl[i]) for i in range(3)], [float((o[i] - nl[i].mean()) / nl[i].std()) for i in range(3)]
    return out


def main():
    t0 = time.time()
    paras = L.L6.load_zl()
    summ = {}
    for lang in 'AB':
        pars = L.kept(paras, lang)
        from collections import Counter
        glyphs = [g for g, _ in Counter(L.units(w)[0] for p in pars for l in p for w in L.middle(l) if L.readable(w)).most_common(8)]
        cells = [('copy', 0.01), ('copy', 0.02), ('under', 0.01), ('under', 0.02), ('first', 0.05), ('avoid', 0.25)]
        for ci, (cell, x) in enumerate(cells):
            rows = []
            for rep in range(REPS):
                rng = np.random.default_rng([8181, 'AB'.index(lang), ci, rep])
                w = L.world_echo(pars, cell, x, rng, L.Coder(), glyphs)
                rows.append(both(w, rng))
            rel = {'copy': 1, 'under': 2, 'first': 0, 'avoid': 0}[cell]
            d = {'n': REPS}
            for k in ('cur', 'mh'):
                d[f'{k}_fires_target'] = int(sum(r[k][0][rel] < ALPHA for r in rows))
                d[f'{k}_z_target'] = round(float(np.mean([r[k][1][rel] for r in rows])), 2)
            summ[f'{lang}|{cell}|{x}'] = d
            print(f'{lang}|{cell}|{x}', d, f'{time.time() - t0:.0f}s', flush=True)
            json.dump(summ, open(HERE / 'a7_mh_power_out.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
