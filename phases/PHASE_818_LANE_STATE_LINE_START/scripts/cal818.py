#!/usr/bin/env python3
"""PHASE_818 calibration (controls and plants only; B's own SW is never computed here).

1. Yardstick (descriptive, C549-type, a known measurement): the within-line lane switch excess in ZL B (adjacent lane
   words, words 2..L shuffled within the line, word 1 kept). This sets the "lane strength" the plants are scaled to.
2. CPT check: N_CHK draws in which B's X is first replaced by a null draw; the p values must be near uniform.
3. Size controls (PRE_REGISTRATION §5): N_CTL palette controls and N_CTL drift controls (B's bodies moved between lines
   of the same paragraph; the start sequence kept). Expected conservative.
4. Power: carry-over plants (lane818.plant_switch) at BETAS, N_PLANT each, scored with R_CAL; detection at alpha;
   realised excess in switch points.
Single process, Idle priority. Writes results/cal818.json and _log.txt.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
OUT = HERE.parent / 'results'
import lane818 as LN  # noqa: E402

ALPHA = 0.01
R_CAL = 2000
N_CHK, N_CTL, N_PLANT = 200, 200, 100
BETAS = (0.1, 0.2, 0.3, 0.45, 0.6, 0.8)
SEED = 818_000


def main():
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    OUT.mkdir(parents=True, exist_ok=True)
    fh = open(OUT / 'cal818_log.txt', 'w', encoding='utf-8')

    def log(s):
        print(s, flush=True)
        fh.write(s + '\n')
        fh.flush()
    t0 = time.time()
    zl = LN.L6.load_zl()
    rng = np.random.default_rng(SEED)
    res = {'alpha': ALPHA, 'R': R_CAL}
    ys = LN.within_line_switch(zl, 'B', rng)
    res['yardstick'] = ys
    log(f"yardstick (within-line lane switching, ZL B, words 2..L shuffled): share {ys['share']:.3f} against "
        f"{ys['null_share']:.3f}; excess {ys['excess_points']:+.2f} points (z {ys['z']:+.2f}; {ys['pairs']} pairs)")
    A = LN.arrays(LN.body_pairs(zl, 'B'))
    log(f"ZL B body pairs {A['n_pairs']}; X defined {(A['X'] >= 0).sum()}; eligible (X and Y) "
        f"{((A['X'] >= 0) & (A['Y'] >= 0)).sum()}; strata {A['stratum'].max() + 1}")
    ps = []
    for i in range(N_CHK):
        Xn = LN.perm_X(A['X'], A['stratum'], rng)
        ps.append(LN.evaluate(A, rng, R=R_CAL, X=Xn, descriptive=False)['p_one_sided'])
    ps = np.array(ps)
    res['cpt_check'] = {'n': N_CHK, 'p_le_01': float((ps <= 0.01).mean()), 'p_le_05': float((ps <= 0.05).mean()),
                        'p_le_20': float((ps <= 0.2).mean()), 'mean_p': float(ps.mean())}
    log(f"CPT check: {res['cpt_check']}")
    for name, fn in (('palette', LN.control_palette), ('drift', LN.control_drift)):
        rows = []
        for i in range(N_CTL):
            Ac = LN.arrays(LN.body_pairs(fn(zl, 'B', rng), 'B'))
            e = LN.evaluate(Ac, rng, R=R_CAL, descriptive=False)
            rows.append((e['p_one_sided'], e['z'], e['excess_points']))
        r = np.array(rows)
        res[f'control_{name}'] = {'n': N_CTL, 'p_le_01': float((r[:, 0] <= 0.01).mean()),
                                  'p_le_05': float((r[:, 0] <= 0.05).mean()), 'z_mean': float(r[:, 1].mean()),
                                  'z_sd': float(r[:, 1].std(ddof=1)), 'excess_mean': float(r[:, 2].mean())}
        log(f"control {name}: {res[f'control_{name}']}")
    res['power'] = {}
    for b in BETAS:
        rows = []
        for i in range(N_PLANT):
            Xp = LN.plant_switch(A, b, rng)
            e = LN.evaluate(A, rng, R=R_CAL, X=Xp, descriptive=False)
            rows.append((e['p_one_sided'] <= ALPHA, e['excess_points'], e['z']))
        r = np.array(rows, float)
        res['power'][str(b)] = {'n': N_PLANT, 'detected': float(r[:, 0].mean()), 'excess_mean': float(r[:, 1].mean()),
                                'excess_sd': float(r[:, 1].std(ddof=1)), 'z_mean': float(r[:, 2].mean())}
        log(f"plant beta {b}: detected {r[:, 0].mean():.2f}; excess {r[:, 1].mean():+.2f} points "
            f"(sd {r[:, 1].std(ddof=1):.2f}); z mean {r[:, 2].mean():+.2f}")
    res['runtime_s'] = time.time() - t0
    (OUT / 'cal818.json').write_text(json.dumps(res, indent=1), encoding='utf-8')
    log(f"runtime {res['runtime_s']:.0f} s")


if __name__ == '__main__':
    main()
