#!/usr/bin/env python3
"""PHASE_811 placement (PRE_REGISTRATION section 7: "the observed (G2, ASYM, G2L2) z-scores are placed against the
C1/C1b, C2, C3 and C0c families, descriptively"). Written AFTER the locked run, because the calibration did not
store G2L2. Descriptive; no call.

Families (B; plants on null-resampled bases as in cal811; 500 null draws; same evaluate()):
  C1 / C1b full plants (four languages), C2 gamma 15, C3 eps 0.75, C0c ^3 (as cal811), and one family not in the
  pre-registration:
  M1  a first-order chain with B's OWN observed interior transition table (post hoc model fitted to the real data):
      each interior is redrawn from its observed first start by the fitted row probabilities. A directional
      lag-1 process with no message, to show what lag 2 looks like when only lag 1 is built in.
Output: results/posthoc/place811.json, place811_log.txt.
"""
import json
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lsq811 as Q  # noqa: E402
import cal811 as C  # noqa: E402

PH = Q.HERE.parent
OUT = PH / 'results' / 'posthoc'
NREP = 60
OBS = {'G2': 6.38, 'ASYM': 3.76, 'G2L2': -0.26}     # results/run811.json, ZL_B, N


def m1_plant(seqs, d, rng):
    """First-order chain over raw codes with B's observed interior transitions (diagonal as observed)."""
    K = len(d['names'])
    T = np.full((K, K), 0.1)
    for s in seqs:
        for a, b in zip(s[:-1], s[1:]):
            if a >= 0 and b >= 0:
                T[a, b] += 1
    P = T / T.sum(1, keepdims=True)
    lab = np.concatenate(seqs)
    marg = np.bincount(lab[lab >= 0], minlength=K) / np.sum(lab >= 0)
    out = []
    for s in seqs:
        t = np.empty(len(s), dtype=np.int64)
        x = s[0] if s[0] >= 0 else rng.choice(K, p=marg)
        for i in range(len(s)):
            t[i] = x
            x = rng.choice(K, p=P[x])
        t[s < 0] = -1
        out.append(t)
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    fh = open(OUT / 'place811_log.txt', 'w', encoding='utf-8')

    def log(m):
        print(m, flush=True)
        fh.write(m + '\n')
        fh.flush()
    rng = np.random.default_rng(8115)
    paras = Q.L6.load_zl()
    d = Q.interior_corpus(paras, 'B')
    seqs = d['seqs']
    code = {v: k for k, v in d['names'].items()}
    target = Counter(int(x) for x in np.concatenate(seqs) if x >= 0)
    lens = [len(s) for s in seqs]
    streams = {k: Q.letter_stream(C.P810 / f'{v}.json') for k, v in C.LANGS.items()}
    lf = {k: Counter(s) for k, s in streams.items()}
    pools = {}
    for lg, s in streams.items():
        pool, tried = [], 0
        while len(pool) < 100 and tried < 20000:
            m = Q.greedy_map(lf[lg], target, rng, jitter=(0.3, 1.0, 2.0)[tried % 3])
            tried += 1
            if C.B_RATIO_CI[0] <= Q.mapped_same_ratio_para(s, m, lens, rng) <= C.B_RATIO_CI[1]:
                pool.append(m)
        pools[lg] = pool
    sl = C.slopes(seqs)
    w0 = {code[g]: v ** 3 for g, v in C.L3.items() if g in code}
    wl = {code[g]: v ** 3 for g, v in C.LL.items() if g in code}
    fams = {}
    for lg in C.LANGS:
        fams[f'C1 {lg} 1.0'] = lambda lg=lg: Q.plant_message(Q.resample_null(seqs, rng), streams[lg],
                                                             Q.greedy_map(lf[lg], target, rng, jitter=0.3), 1.0, rng)[0]
        fams[f'C1b {lg} 1.0'] = lambda lg=lg: Q.plant_message(Q.resample_null(seqs, rng), streams[lg],
                                                              pools[lg][int(rng.integers(len(pools[lg])))], 1.0, rng)[0]
    fams['C2 gamma 15'] = lambda: Q.plant_drift(Q.resample_null(seqs, rng), sl, rng, 15.0)
    fams['C3 eps 0.75'] = lambda: Q.plant_reversible(seqs, 0.75, rng)
    fams['C0c ^3'] = lambda: Q.plant_interior_ends(Q.resample_null(seqs, rng), w0, wl, rng)
    fams['M1 (post hoc: B fitted chain)'] = lambda: m1_plant(seqs, d, rng)
    res = {'observed_ZL_B_N': OBS, 'families': {}}
    log(f'observed ZL B: z G2 {OBS["G2"]:+.2f}, z ASYM {OBS["ASYM"]:+.2f}, z G2L2 {OBS["G2L2"]:+.2f}')
    for name, mk in fams.items():
        t0 = time.time()
        Z = []
        while len(Z) < NREP:
            try:
                e = Q.evaluate(mk(), d, rng, nnull=500, lag2=True)
            except Q.SlowSampler:
                continue
            Z.append((e['G2']['z'], e['ASYM']['z'], e['G2L2']['z']))
        Z = np.array(Z)
        q = lambda j: [float(x) for x in np.quantile(Z[:, j], (0.1, 0.5, 0.9))]  # noqa: E731
        # replicates with G2 z within 2 of the observed value
        near = np.abs(Z[:, 0] - OBS['G2']) <= 2
        f = {'n': len(Z), 'G2_z_q10_50_90': q(0), 'ASYM_z_q10_50_90': q(1), 'G2L2_z_q10_50_90': q(2),
             'share_G2L2_z_le_obs': float(np.mean(Z[:, 2] <= OBS['G2L2'])),
             'n_G2_near_obs': int(near.sum()),
             'share_G2L2_z_le_obs_among_G2_near': float(np.mean(Z[near, 2] <= OBS['G2L2'])) if near.any() else None,
             'median_G2L2_z_among_G2_near': float(np.median(Z[near, 2])) if near.any() else None}
        res['families'][name] = f
        log(f"{name:<30s} n {len(Z)}  zG2 {f['G2_z_q10_50_90'][1]:+.1f} [{f['G2_z_q10_50_90'][0]:+.1f},{f['G2_z_q10_50_90'][2]:+.1f}]  "
            f"zASYM {f['ASYM_z_q10_50_90'][1]:+.1f}  zG2L2 {f['G2L2_z_q10_50_90'][1]:+.2f} [{f['G2L2_z_q10_50_90'][0]:+.2f},"
            f"{f['G2L2_z_q10_50_90'][2]:+.2f}]  share zG2L2 <= obs {f['share_G2L2_z_le_obs']:.2f}; among zG2 within 2 of obs "
            f"(n {f['n_G2_near_obs']}): {f['share_G2L2_z_le_obs_among_G2_near']}  ({time.time() - t0:.0f} s)")
        (OUT / 'place811.json').write_text(json.dumps(res, indent=1), encoding='utf-8')
    fh.close()


if __name__ == '__main__':
    main()
