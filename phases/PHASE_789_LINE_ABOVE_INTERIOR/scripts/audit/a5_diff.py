#!/usr/bin/env python3
"""Audit 5: is the X2 'dressed minus plain' interval moved by start composition alone? Under choice (whole-line order
avoiding equal starts, first words untouched) both classes are avoided alike start by start, but the classes have
different start mixes. Compare the registered unstratified log ratio with a Mantel-Haenszel contrast stratified by
the lower line's first unit. Worlds from SHUFFLED manuscript paragraphs only.

  python a5_diff.py [reps]
"""
import json
import sys
import time
from collections import defaultdict
from pathlib import Path

import psutil
psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import ls789 as L  # noqa: E402

REPS = int(sys.argv[1]) if len(sys.argv) > 1 else 60
NBOOT = 500


def per_para(world, V, gcode):
    """per paragraph: dict (class, unit) -> [obs, exact]"""
    out = []
    for p in world:
        st, se, cl = L.x_arrays(p, V, gcode)
        n = len(st)
        d = defaultdict(lambda: [0.0, 0.0])
        cnt = defaultdict(int)
        for s in st:
            if s >= 0:
                cnt[s] += 1
        for s, c in zip(st, cl):
            if s >= 0:
                d[(c, s)][1] += (cnt[s] - 1) / n
        for a in range(n - 1):
            if st[a + 1] >= 0 and st[a] == st[a + 1]:
                d[(cl[a + 1], st[a + 1])][0] += 1
        out.append(d)
    return out


def contrasts(pp, units):
    O = np.zeros((len(pp), 3, units)); E = np.zeros((len(pp), 3, units))
    for i, d in enumerate(pp):
        for (c, s), (o, e) in d.items():
            O[i, c, s] += o; E[i, c, s] += e
    return O, E


def stat(O, E):
    od, op = O[:, 1].sum(0), O[:, 0].sum(0)
    ed, ep = E[:, 1].sum(0), E[:, 0].sum(0)
    unstr = np.log((od.sum() + 0.5) / (ed.sum() + 0.5)) - np.log((op.sum() + 0.5) / (ep.sum() + 0.5))
    T = ed + ep
    ok = T > 0
    num = np.sum(od[ok] * ep[ok] / T[ok]); den = np.sum(op[ok] * ed[ok] / T[ok])
    mh = np.log((num + 0.5 * 0.5) / (den + 0.5 * 0.5))
    return unstr, mh


def main():
    t0 = time.time()
    paras = L.L6.load_zl()
    summ = {}
    for lang in 'AB':
        pars = L.kept(paras, lang)
        V = L.interior_vocab(L.all_lines(paras, lang))
        dress = L.dress_weights(pars, V)
        cells = [('null', 0), ('choice', 1), ('choice', 1.5), ('redress', 0.5), ('clash', 0.35)]
        for ci, (cell, x) in enumerate(cells):
            rows = []
            for rep in range(REPS):
                rng = np.random.default_rng([6161, 'AB'.index(lang), ci, rep])
                if cell == 'null':
                    w = L.shuffled(pars, rng)
                elif cell == 'choice':
                    w = L.world_choice(pars, x, rng)
                elif cell == 'redress':
                    w = L.world_redress(pars, x, rng, dress, V)
                else:
                    w = L.world_clash(pars, x, rng, dress)
                gcode = {}
                pp = per_para(w, V, gcode)
                O, E = contrasts(pp, len(gcode) + 1)
                u0, m0 = stat(O, E)
                idx = rng.integers(0, len(pp), (NBOOT, len(pp)))
                bu, bm = np.array([stat(O[k], E[k]) for k in idx]).T
                rows.append((u0, m0, np.percentile(bu, 2.5), np.percentile(bu, 97.5), np.percentile(bm, 2.5), np.percentile(bm, 97.5)))
            a = np.array(rows)
            d = {'n': len(a), 'unstrat_mean': round(float(a[:, 0].mean()), 3), 'mh_mean': round(float(a[:, 1].mean()), 3),
                 'unstrat_excl0_below_above': [int(np.sum(a[:, 3] < 0)), int(np.sum(a[:, 2] > 0))],
                 'mh_excl0_below_above': [int(np.sum(a[:, 5] < 0)), int(np.sum(a[:, 4] > 0))]}
            summ[f'{lang}|{cell}|{x}'] = d
            print(f'{lang}|{cell}|{x}', d, f'{time.time() - t0:.0f}s', flush=True)
            json.dump(summ, open(HERE / 'a5_diff_out.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
