#!/usr/bin/env python3
"""Audit 6: X3 under a null that keeps each paragraph's number of equal-start adjacent pairs (orders drawn uniformly
among orders with the observed count, by a swap chain started at the observed order). Specificity on choice worlds,
power on clash worlds; also the number of dressing events behind each clash world's deficit.
Worlds from SHUFFLED manuscript paragraphs only.

  python a6_x3_matched.py [reps]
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

NPERM = 200
REPS = int(sys.argv[1]) if len(sys.argv) > 1 else 16


def same_count(st, o):
    s = st[o]
    return int(np.sum((s[1:] == s[:-1]) & (s[1:] >= 0)))


def matched_perms(st, nperm, rng, thin=None):
    """Uniform over orders with the observed equal-start count (swap chain, local updates)."""
    n = len(st)
    s = [int(x) for x in st]
    o = list(range(n))
    thin = thin or 4 * n
    out = np.empty((nperm, n), dtype=np.int64)
    if n < 3:
        out[:] = o
        return out
    rnd = rng.integers(0, n, (nperm, thin, 2)).tolist()

    def local(i, j):
        ks = {i - 1, i, j - 1, j}
        t = 0
        for k in ks:
            if 0 <= k < n - 1:
                a, b = s[o[k]], s[o[k + 1]]
                t += (a >= 0 and a == b)
        return t
    for k in range(nperm):
        for i, j in rnd[k]:
            if i == j:
                continue
            before = local(i, j)
            o[i], o[j] = o[j], o[i]
            if local(i, j) != before:
                o[i], o[j] = o[j], o[i]
        out[k] = o
    return out


def clash_counted(pars, q, rng, dress):
    """world_clash with a count of dressing events."""
    names, w = zip(*dress.items())
    w = np.array(w, dtype=float)
    out, ev = [], 0
    for par in L.shuffled(pars, rng):
        for a in range(len(par) - 1):
            up, lo = par[a][0], par[a + 1][0]
            if L.readable(up) and L.readable(lo) and L.units(up)[0] == L.units(lo)[0] and rng.random() < q:
                pr = np.where(np.array(names) == L.units(up)[0], 0.0, w)
                par[a + 1][0] = names[rng.choice(len(names), p=pr / pr.sum())] + lo
                ev += 1
        out.append(par)
    return out, ev


def main():
    t0 = time.time()
    paras = L.L6.load_zl()
    summ = {}
    for lang in 'AB':
        pars = L.kept(paras, lang)
        V = L.interior_vocab(L.all_lines(paras, lang))
        dress = L.dress_weights(pars, V)
        for ci, (cell, x) in enumerate([('choice', 1.5), ('clash', 0.2), ('clash', 0.35), ('clash', 0.6)]):
            rows = []
            for rep in range(REPS):
                rng = np.random.default_rng([7171, 'AB'.index(lang), ci, rep])
                ev = None
                if cell == 'choice':
                    w = L.world_choice(pars, x, rng)
                else:
                    w, ev = clash_counted(pars, x, rng, dress)
                gcode = {}
                obs, nsh, nm = 0.0, np.zeros(NPERM), np.zeros(NPERM)
                tot_obs, tot_null = 0.0, 0.0
                n_dressed_class = 0
                for p in w:
                    st, se, cl = L.x_arrays(p, V, gcode)
                    o = L.x_counts(st, se, cl)
                    obs += o[4]
                    tot_obs += o[0]
                    P = L.perms(len(st), NPERM, rng)
                    c = L.x_counts(st[P], se[P], cl[P])
                    nsh += c[4]
                    tot_null += c[0].mean()
                    Q = matched_perms(st, NPERM, rng)
                    c2 = L.x_counts(st[Q], se[Q], cl[Q])
                    assert np.all(c2[0] == o[0]), 'matched null changed the equal-start count'
                    nm += c2[4]
                rows.append({'p_sh': (np.sum(nsh >= obs) + 1) / (NPERM + 1), 'p_m': (np.sum(nm >= obs) + 1) / (NPERM + 1),
                             'ex_sh': obs - nsh.mean(), 'ex_m': obs - nm.mean(), 'deficit': tot_null - tot_obs, 'events': ev})
            a = {k: np.array([r[k] for r in rows], dtype=float) for k in rows[0] if rows[0][k] is not None}
            d = {'n': REPS, 'fires_shuffle': int(np.sum(a['p_sh'] < 0.01)), 'fires_matched': int(np.sum(a['p_m'] < 0.01)),
                 'excess_shuffle': [round(float(a['ex_sh'].mean()), 2), round(float(a['ex_sh'].std()), 2)],
                 'excess_matched': [round(float(a['ex_m'].mean()), 2), round(float(a['ex_m'].std()), 2)],
                 'deficit': round(float(a['deficit'].mean()), 1)}
            if 'events' in a:
                d['dressing_events'] = round(float(a['events'].mean()), 1)
            summ[f'{lang}|{cell}|{x}'] = d
            print(f'{lang}|{cell}|{x}', d, f'{time.time() - t0:.0f}s', flush=True)
            json.dump(summ, open(HERE / 'a6_x3_matched_out.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
