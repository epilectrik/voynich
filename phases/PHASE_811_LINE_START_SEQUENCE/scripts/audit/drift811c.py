#!/usr/bin/env python3
"""PHASE_811 design: gamma for the constrained drift plant (avoidance kept); realised RMS slope only."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import lsq811 as Q  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cal811 import slopes, rms  # noqa: E402
rng = np.random.default_rng(5)
d = Q.interior_corpus(Q.L6.load_zl(), 'B')
sl = slopes(d['seqs'])
print('observed RMS', round(rms(sl), 3))
for g in (3, 6, 10, 15):
    r, same = [], []
    for _ in range(12):
        pl = Q.plant_drift(Q.resample_null(d['seqs'], rng), sl, rng, g)
        r.append(rms(slopes(pl))); same.append(sum(Q.same_adj(s) for s in pl))
    print(f'gamma {g}: realised RMS {np.mean(r):.3f}, same-start {np.mean(same):.1f}', flush=True)
