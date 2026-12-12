#!/usr/bin/env python3
"""Lean design audit (PHASE_814): null distribution of the positive-part sum of off-diagonal FK cell excess,
sum max(0, O - E), under PHASE_813's own start-glyph null (exact813.null_index_hybrid) on Currier B's start-glyph
sequences. Glyph level only (B's cells are committed in run813.json); no word material, no kin statistic."""
import sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import psutil
psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
import lsq814 as L
T, S = L.T, L.S
sk = S.skeleton(); merged = S.merged_flags(sk)
pB = S.paragraphs(sk, sk['lines'], merged)
cells = L.b_cells()
d, w2, wl = S.build(pB)
seqs = d['seqs']
NN = 1000
rng = np.random.default_rng([814, 777])
idx = T.X.null_index_hybrid(seqs, NN, rng, stats={})
idx = [np.vstack([np.arange(len(s))[None, :], i]) for s, i in zip(seqs, idx)]
D = [s[i] for s, i in zip(seqs, idx)]
Tb = T.cell_table(D, d, T.ref_coding(cells['labels']))
O = Tb[0]; N = Tb[1:]
E = N.mean(0)
off = ~np.eye(O.shape[0], dtype=bool)
print('check: obs table equals committed:', np.allclose(O, np.array(cells['obs'])), 'max |E - committed E|',
      float(np.abs(E - np.array(cells['null_mean'])).max()))
def pos(X, E):
    dd = (X - E)[off]
    return dd[dd > 0].sum()
po = pos(O, E)
# leave-one-out E for each null draw (so a draw is not scored against a mean that contains it)
tot = N.sum(0)
pn = np.array([pos(N[i], (tot - N[i]) / (len(N) - 1)) for i in range(len(N))])
print(f'B sum of positive off-diagonal excess: {po:.1f}')
print(f'null ({NN} draws): mean {pn.mean():.1f} sd {pn.std():.1f} q05 {np.quantile(pn,.05):.1f} q95 {np.quantile(pn,.95):.1f}'
      f' max {pn.max():.1f}; share >= B {np.mean(pn >= po):.3f}')
# expected number of plant copies under a no-link world: rate = (O-E)+/O applied to each pair
def ncop(X, E):
    with np.errstate(divide='ignore', invalid='ignore'):
        R = np.where(X > 0, np.maximum(X - E, 0) / X, 0.0)
    R[~off] = 0
    return float((R * X).sum())
print('copies COPY_LT would place if B had no link (null draws, mean):', np.mean([ncop(N[i], (tot - N[i]) / (len(N) - 1)) for i in range(200)]))
