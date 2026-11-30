#!/usr/bin/env python3
"""Audit 2: why do drift worlds fire arm V, and does line-length similarity of adjacent lines (C1728/C1830) fire it?
Candidate guards: (M) a within-line-pair contrast (overhead matches against the pair's own match rate, pooled
Mantel-Haenszel style); (D) overhead against displacement +-1 only (peak specificity).
Worlds are built only from SHUFFLED manuscript paragraphs.

  python a2_drift.py [reps]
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


def disp_matrices(par, coder):
    """(3 displacements -1, 0, +1) x (pairs, G, W, U) x n x n, as in L.profile."""
    n = len(par)
    S = np.zeros((3, 4, n, n))
    arr = [L.line_arrays(l, coder) for l in par]
    for a, (g, w, r, st) in enumerate(arr):
        m = len(g)
        for b, (g2, w2, r2, st2) in enumerate(arr):
            if a == b or m < 3 or len(g2) < 3:
                continue
            k = np.arange(1, len(g2) - 1)
            ks = np.searchsorted(st, st2[k], side='right') - 1
            for di, d in enumerate((-1, 0, 1)):
                j = ks + d
                ok = (ks >= 1) & (ks <= m - 2) & (j >= 1) & (j <= m - 2)
                if not ok.any():
                    continue
                jj, kk = j[ok], k[ok]
                eg = (g[jj] == g2[kk]) & (g2[kk] >= 0)
                ew = (w[jj] == w2[kk]) & (w2[kk] >= 0)
                eu = (r[jj] == r2[kk]) & (r2[kk] >= 0) & ~eg
                S[di, :, a, b] = [ok.sum(), eg.sum(), ew.sum(), eu.sum()]
    return S


def run_world(world, rng):
    coder = L.Coder()
    mats = [L.pair_matrices(p, coder) for p in world]
    disps = [disp_matrices(p, coder) for p in world]
    obs = {'cur': np.zeros(8), 'mhO': np.zeros(3), 'mhE': np.zeros(3), 'D': np.zeros((3, 4))}
    nul = {'cur': np.zeros((8, NPERM)), 'mhO': np.zeros((3, NPERM)), 'mhE': np.zeros((3, NPERM)), 'D': np.zeros((3, 4, NPERM))}
    for S, Dm in zip(mats, disps):
        n = S.shape[1]
        tot = np.maximum(S[0] + S[4], 1)
        E = np.stack([S[0] * (S[1 + i] + S[5 + i]) / tot for i in range(3)])
        O = S[1:4]
        i = np.arange(n - 1)
        obs['cur'] += S[:, i, i + 1].sum(1)
        obs['mhO'] += O[:, i, i + 1].sum(1); obs['mhE'] += E[:, i, i + 1].sum(1)
        obs['D'] += Dm[:, :, i, i + 1].sum(2)
        P = L.perms(n, NPERM, rng)
        a, b = P[:, :-1], P[:, 1:]
        nul['cur'] += S[:, a, b].sum(2)
        nul['mhO'] += O[:, a, b].sum(2); nul['mhE'] += E[:, a, b].sum(2)
        nul['D'] += Dm[:, :, a, b].sum(3)

    def lam_cur(T):
        return np.array([np.log((T[1 + i] + 0.5) / (T[0] + 1)) - np.log((T[5 + i] + 0.5) / (T[4] + 1)) for i in range(3)])

    def lam_mh(O, E):
        return np.log((O + 0.5) / (E + 0.5))

    def lam_d(D):
        out = []
        for i in range(3):
            r0 = (D[1, 1 + i] + 0.5) / (D[1, 0] + 1)
            r1 = (D[0, 1 + i] + D[2, 1 + i] + 0.5) / (D[0, 0] + D[2, 0] + 1)
            out.append(np.log(r0) - np.log(r1))
        return np.array(out)
    res = {}
    for name, o, nl in (('cur', lam_cur(obs['cur']), lam_cur(nul['cur'])),
                        ('mh', lam_mh(obs['mhO'], obs['mhE']), lam_mh(nul['mhO'], nul['mhE'])),
                        ('pk', lam_d(obs['D']), lam_d(nul['D']))):
        z = (o - nl.mean(1)) / np.maximum(nl.std(1), 1e-12)
        p = np.array([L.two_sided(o[i], nl[i]) for i in range(3)])
        res[name] = (z, p)
    els = (obs['cur'][5:8] / obs['cur'][4]) / (nul['cur'][5:8] / nul['cur'][4]).mean(1)
    return res, els


def lenworld(pars, beta, rng):
    out = []
    for p in pars:
        ln = np.array([len(l) for l in p], dtype=float)
        M = -np.abs(ln[:, None] - ln[None, :])
        out.append([list(p[i]) for i in L.metropolis(len(p), M, beta, rng)])
    return out


def lag1_len_corr(world):
    x, y = [], []
    for p in world:
        ln = [len(l) for l in p]
        x += ln[:-1]; y += ln[1:]
    # remove paragraph means (within-paragraph correlation)
    xx, yy = [], []
    for p in world:
        ln = np.array([len(l) for l in p], dtype=float)
        ln = ln - ln.mean()
        xx += list(ln[:-1]); yy += list(ln[1:])
    return float(np.corrcoef(x, y)[0, 1]), float(np.corrcoef(xx, yy)[0, 1])


def main():
    t0 = time.time()
    paras = L.L6.load_zl()
    summary = {}
    for lang in 'AB':
        pars = L.kept(paras, lang)
        cells = [('null', 0), ('drift', 0.5), ('drift', 1), ('drift', 3), ('len', 0.5), ('len', 1), ('len', 3), ('copy', 0.02)]
        for cell, x in cells:
            rows = []
            for rep in range(REPS):
                rng = np.random.default_rng([4242, 'AB'.index(lang), ['null','drift','len','copy'].index(cell), int(x * 100), rep])
                if cell == 'null':
                    w = L.shuffled(pars, rng)
                elif cell == 'drift':
                    base = L.shuffled(pars, rng)
                    c = L.Coder()
                    w = L.world_drift(base, [L.pair_matrices(p, c) for p in base], x, rng)
                elif cell == 'len':
                    w = lenworld(pars, x, rng)
                else:
                    w = L.world_echo(pars, 'copy', x, rng, L.Coder())
                res, els = run_world(w, rng)
                lc = lag1_len_corr(w)
                rows.append({k: [list(map(float, v[0])), list(map(float, v[1]))] for k, v in res.items()} | {'els': list(map(float, els)), 'lc': lc})
            fires = {k: int(sum(any(pp < 0.01 / 3 for pp in r[k][1]) for r in rows)) for k in ('cur', 'mh', 'pk')}
            zmean = {k: [round(float(np.mean([r[k][0][i] for r in rows])), 2) for i in range(3)] for k in ('cur', 'mh', 'pk')}
            elsm = [round(float(np.mean([r['els'][i] for r in rows])), 3) for i in range(3)]
            lcm = [round(float(np.mean([r['lc'][i] for r in rows])), 3) for i in range(2)]
            key = f'{lang}|{cell}|{x}'
            summary[key] = {'n': REPS, 'fires_any': fires, 'z_mean_GWU': zmean, 'elsewhere_vs_shuffle_GWU': elsm,
                            'lag1_len_corr_raw_within': lcm}
            print(key, summary[key], f'{time.time() - t0:.0f}s', flush=True)
            json.dump(summary, open(HERE / 'a2_drift_out.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
