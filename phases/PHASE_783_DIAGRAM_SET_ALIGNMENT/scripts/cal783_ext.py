#!/usr/bin/env python3
"""PHASE_783 calibration extension: the K8 drift_B null at 2,000 fresh replicates (new seed).

Reason: in cal783.json this cell gave 2 ORDERED CORRESPONDENCE calls in 300 (0.67%, Wilson upper bound 2.4%), which
fails the pre-stated bar (rate <= 1%, upper bound <= 2%). At n = 300 that bar fails 44% of the time when the true
rate is the nominal 0.5%, so the cell is re-measured at a size that can tell 0.5% from 2%. The bar is applied to
these 2,000 replicates alone (not pooled with the first 300). Also prints the per-pair detection of two K12 pair
cells from cal783.json. No real label is compared.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dia783 as d  # noqa: E402
from cal783 import wilson  # noqa: E402

PHASE = Path(__file__).resolve().parents[1]
SEED, N = 7833, 2000


def main():
    t0 = time.time()
    rng = np.random.default_rng(SEED)
    pool = d.zodiac_pool()
    name_pool = sorted({w for w in pool if len(d.units(w)) >= 4})
    btext = d.b_paragraph_text()
    sizes = {n: [len(it) for it in items] for n, items in d.load_family('K8').items()}
    k = fires = 0
    p05 = {'minP': 0, 'Fisher': 0}
    for i in range(N):
        sets, _ = d.simulate(sizes, pool, name_pool, rng, 'drift', texts=btext)
        r = d.family_test(sets, rng)
        v, guarded, fired = d.verdict(r)
        k += v == d.CORR
        fires += bool(fired)
        for t in p05:
            p05[t] += r[t] < 0.05
        if (i + 1) % 250 == 0:
            print(f'{i + 1}: CORR {k}  fired {fires}  [{time.time() - t0:.0f}s]', flush=True)
    cal = json.loads((PHASE / 'results/cal783.json').read_text())
    by_pair = {c: cal['scenarios'][c]['by_pair'] for c in ('K12|pair|phi0.5|lam0.0', 'K12|pair|phi0.67|lam1.0',
                                                          'K12|pair|phi1.0|lam1.0')}
    out = {'seed': SEED, 'cell': 'K8|drift_B', 'n': N, 'correspondence': k, 'rate': k / N, 'wilson95': wilson(k, N),
           'fired': fires, 'p_lt_0.05': {t: c / N for t, c in p05.items()},
           'bar_passed': bool(k / N <= 0.01 and wilson(k, N)[1] <= 0.02), 'k12_pair_detection_by_pair': by_pair,
           'runtime_s': time.time() - t0}
    (PHASE / 'results/cal783_ext.json').write_text(json.dumps(out, indent=1))
    print(f'K8 drift_B: {k}/{N} = {k / N:.4f}, Wilson {wilson(k, N)}, bar passed {out["bar_passed"]}')
    for c, bp in by_pair.items():
        print(c)
        for pair, (n, hit) in sorted(bp.items()):
            print(f'   {pair:48s} {hit}/{n}')


if __name__ == '__main__':
    main()
