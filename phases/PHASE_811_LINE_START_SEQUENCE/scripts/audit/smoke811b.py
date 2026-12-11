#!/usr/bin/env python3
"""PHASE_811 smoke 2: block size vs power on full Latin plants (plants on null-resampled B only)."""
import sys
from collections import Counter
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import lsq811 as Q  # noqa: E402
rng = np.random.default_rng(8112)
d = Q.interior_corpus(Q.L6.load_zl(), 'B')
stream = Q.letter_stream(Q.HERE.parents[1] / 'PHASE_810_GLYPH_UNIT_COMPRESSION' / 'data' / 'LAT-EBEN.json')
lf = Counter(stream)
lab = np.concatenate(d['seqs'])
target = Counter(int(x) for x in lab if x >= 0)
for size in (4, 1000):
    res = []
    for k in range(8):
        lmap = Q.greedy_map(lf, target, rng, jitter=0.3)
        base = Q.resample_null(d['seqs'], rng, size=size)
        pl = Q.plant_message(base, stream, lmap, 1.0, rng)
        e = Q.evaluate(pl, d, rng, nnull=300, size=size, lag2=True)
        res.append((e['G2']['z'], e['ASYM']['z'], e['G2L2']['z'], e['G2']['obs'], e['G2']['null_mean']))
    r = np.array(res)
    print(f'block {size}: G2 z {np.round(r[:,0],1)}; ASYM z {np.round(r[:,1],1)}; lag2 z {np.round(r[:,2],1)}; '
          f'G2 obs/null {np.round(r[:,3]).astype(int)} / {np.round(r[:,4]).astype(int)}')
