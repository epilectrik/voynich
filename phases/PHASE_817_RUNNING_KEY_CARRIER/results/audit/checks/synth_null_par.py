"""Audit check: the same synthetic no-key generators as synth_null.py, scored with a candidate fix of the IL null:
line lengths permuted within PARAGRAPH x class (instead of page x class). Positions only; no B token is used.
Usage: python synth_null_par.py <gen> <n_draws> <R> [seed0]"""
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import synth_null as SN  # noqa: E402  (loads skeleton mask + layout)
RK = SN.RK


def build_par(lines, groups):
    B = RK.build(lines, groups)
    par, cls = B['par'], B['cls']
    strata = {}
    for i in range(B['n_lines']):
        strata.setdefault((int(par[i]), int(cls[i])), []).append(i)
    B['st_idx'] = np.concatenate([np.array(v, np.int64) for v in strata.values()])
    B['st_ptr'] = np.zeros(len(strata) + 1, np.int64)
    B['st_ptr'][1:] = np.cumsum([len(v) for v in strata.values()])
    return B


def main():
    kind, nd, R = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    s0 = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    rows = []
    t0 = time.time()
    for d in range(nd):
        rng = np.random.default_rng(10_000 * s0 + d)
        lines = SN.gen(kind, rng)
        res = RK.score(build_par(lines, SN.GROUPS), R=R, seed=d + 1)
        rows.append({a: {'p': v['p'], 'T': v['T'], 'P_hat': v['P_hat'], 'z': v['z'], 'pairs': v['pairs'],
                         'nzero': v['n_P_zero_sd']} for a, v in res.items()})
        (SN.OUT / f'synthpar_{kind}_{s0}.json').write_text(json.dumps(rows), encoding='utf-8')
    for a, (lo, hi) in RK.P_RANGE.items():
        p = np.array([r[a]['p'] for r in rows])
        Z = np.array([r[a]['z'] for r in rows])
        Ps = np.arange(lo, hi + 1)
        zm = Z.mean(0)
        print(f'PAR {kind} {a}: n {len(p)} p<=.05 {np.mean(p <= .05):.3f} p<=.01 {np.mean(p <= .01):.3f} '
              f'| mean z {Z.mean():+.3f} sd(z) {Z.std():.3f} | even {zm[Ps % 2 == 0].mean():+.3f} '
              f'odd {zm[Ps % 2 == 1].mean():+.3f} | max mean z {zm.max():+.2f} at P {Ps[zm.argmax()]} | min '
              f'{zm.min():+.2f} at P {Ps[zm.argmin()]} | {time.time() - t0:.0f} s', flush=True)


if __name__ == '__main__':
    main()
