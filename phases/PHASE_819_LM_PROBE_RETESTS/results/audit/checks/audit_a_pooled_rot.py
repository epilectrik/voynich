#!/usr/bin/env python3
"""PHASE_819 design audit (lean-expert), check C5: the rotation null for the POOLED statistic (C2016's own form).
Rotated corpora only (rot0 = one random within-line rotation, refitted; R further rotations of rot0, refitted).
D_pool = U_pool(rot0) - mean_r U_pool(rot_r), with a paired unit bootstrap of per-unit bin sums. Mean 0 by
exchangeability; this checks the implementation and gives its spread (for the power statement).
Writes audit_a_pooled_rot.json. Idle priority, single process.
"""
import json
import random
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2] / 'scripts'))
import pos819 as A  # noqa: E402
from audit_a_checks import rotate, u_w, unit_boot_mean  # noqa: E402

OUT = HERE / 'audit_a_pooled_rot.json'


def unit_bins(scored, uu):
    ix = {u: i for i, u in enumerate(uu)}
    S = np.zeros((len(uu), 10, 2))
    for u, bits in scored['lines']:
        L = len(bits)
        for i, b in enumerate(bits):
            S[ix[u], min(9, int((i / max(1, L - 1)) * 10))] += (b, 1.0)
    return S


def U_of(S):
    M = S[..., 0] / S[..., 1]
    return (M[..., 0] + M[..., 9]) / 2 - (M[..., 4] + M[..., 5]) / 2


def main():
    try:
        import psutil
        psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    except Exception:
        pass
    R, res = 4, {}
    for name in (A.VOY, 'LAT-691', 'ITA-DANTE', 'GER-BR1500'):
        base = A.load_lines(name)
        rows = []
        for s0 in (3, 4):
            rot0 = rotate(base, random.Random(A.name_seed(5_819_000 + s0, name)))
            sc0 = A.score_corpus(rot0, 'line')
            uu = sorted({u for u, _ in sc0['lines']})
            S0 = unit_bins(sc0, uu)
            Sr = [unit_bins(A.score_corpus(rotate(rot0, random.Random(A.name_seed(5_829_000 + 10 * s0 + r, name))),
                                           'line'), uu) for r in range(R)]
            d_point = float(U_of(S0.sum(0)) - np.mean([U_of(s.sum(0)) for s in Sr]))
            rng = np.random.default_rng(s0)
            draws = rng.integers(0, len(uu), size=(2000, len(uu)))
            Db = U_of(S0[draws].sum(1)) - np.mean([U_of(s[draws].sum(1)) for s in Sr], axis=0)
            ci = [float(np.percentile(Db, 2.5)), float(np.percentile(Db, 97.5))]
            rows.append({'seed0': s0, 'D_pool': d_point, 'D_pool_ci': ci, 'boot_sd': float(Db.std(ddof=1))})
            print(f"C5 {name:<11s} rot0 seed {s0}: D_pool {d_point:+.4f} [{ci[0]:+.4f},{ci[1]:+.4f}] boot sd "
                  f"{Db.std(ddof=1):.4f}", flush=True)
        res[name] = rows
        OUT.write_text(json.dumps(res, indent=1), encoding='utf-8')


if __name__ == '__main__':
    main()
