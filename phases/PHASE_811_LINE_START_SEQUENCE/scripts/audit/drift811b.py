#!/usr/bin/env python3
"""PHASE_811 design check 2: false-positive rates of G2 and ASYM (alpha 0.01, 0.05) under drift-only plants."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import lsq811 as Q  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent))
from drift811 import slopes, sl, d  # noqa: E402
rng = np.random.default_rng(8114)
for gamma in (0, 5, 10):
    for size in (1000, 4):
        P = []
        for _ in range(100):
            base = Q.resample_null(d['seqs'], rng, size=1000)
            pl = Q.plant_drift(base, sl, rng, gamma) if gamma else base
            e = Q.evaluate(pl, d, rng, nnull=300, size=size)
            P.append((e['G2']['p_high'], e['ASYM']['p_high']))
        P = np.array(P)
        print(f'gamma {gamma:>2} null block {size:>4}: rejection G2 {np.mean(P[:,0] <= .01):.2f}/{np.mean(P[:,0] <= .05):.2f}  '
              f'ASYM {np.mean(P[:,1] <= .01):.2f}/{np.mean(P[:,1] <= .05):.2f}  (alpha .01/.05)', flush=True)
