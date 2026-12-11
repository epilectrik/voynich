#!/usr/bin/env python3
"""PHASE_811 design check: start-glyph drift with depth in B interiors (a position-marginal quantity, not an
order statistic), and the false-positive rate of G2/ASYM under drift-only plants for full and block-4 nulls."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import lsq811 as Q  # noqa: E402
rng = np.random.default_rng(8113)
d = Q.interior_corpus(Q.L6.load_zl(), 'B')


def slopes(seqs):
    """within-paragraph slope of 1[start == g] on relative depth (0..1), paragraph-demeaned, per glyph code."""
    out = {}
    lab = np.concatenate(seqs)
    for g in np.unique(lab[lab >= 0]):
        num = den = 0.0
        for s in seqs:
            ok = s >= 0
            if ok.sum() < 2:
                continue
            x = (np.arange(len(s)) / (len(s) - 1))[ok]
            y = (s[ok] == g).astype(float)
            x = x - x.mean(); y = y - y.mean()
            num += np.sum(x * y); den += np.sum(x * x)
        out[int(g)] = num / den
    return out


sl = slopes(d['seqs'])
print('observed slopes (share change, top to bottom of interior):', {d['names'][g]: round(v, 3) for g, v in sorted(sl.items(), key=lambda t: -abs(t[1])) if abs(v) > 0.02})
mag = np.sqrt(np.mean([v * v for v in sl.values()]))
# permutation reference for the slope magnitude (within paragraph shuffles)
ref = []
for _ in range(200):
    ref.append(np.sqrt(np.mean([v * v for v in slopes([rng.permutation(s) for s in d['seqs']]).values()])))
print(f'RMS slope observed {mag:.3f}; under within-paragraph shuffles mean {np.mean(ref):.3f}, 95% {np.quantile(ref, .95):.3f}')
for gamma in (5, 10, 20):
    m = []
    for _ in range(20):
        base = Q.resample_null(d['seqs'], rng, size=1000)
        pl = Q.plant_drift(base, sl, rng, gamma)
        m.append(np.sqrt(np.mean([v * v for v in slopes(pl).values()])))
    print(f'gamma {gamma}: realised RMS slope {np.mean(m):.3f}')
