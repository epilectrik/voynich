#!/usr/bin/env python3
"""PHASE_811 smoke test of the library on synthetic and null-resampled data only (no statistic of the real order)."""
import sys, time
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import lsq811 as Q  # noqa: E402

rng = np.random.default_rng(811)
# 1. G2 of an exactly quasi-independent table is ~0
K = 5
r, c = rng.random(K) + .5, rng.random(K) + .5
M = np.outer(r, c); M[np.arange(K), np.arange(K)] = 0; M[K - 1, K - 1] = 0
print('G2 of exact QI table (should be ~0):', Q.g2_quasi(M[None] * 100, K - 1)[0])
# 2. sampler keeps same-start counts and block membership
s = np.array([0, 1, 0, 2, 2, 1, 0, 3, 1, 0, -1, 2])
idx = Q.null_orders(s, 1000, rng)
blk = Q.blocks(len(s))
assert all(Q.same_adj(s[i]) == Q.same_adj(s) for i in idx)
assert all(np.array_equal(blk[i], blk) for i in idx)
print('blocks for m=3..13:', [list(np.bincount(Q.blocks(m))) for m in range(3, 14)])
# 3. size on a null-resampled B, few replicates, and timing
paras = Q.L6.load_zl()
d = Q.interior_corpus(paras, 'B')
print('B table labels', d['table_labels'], 'K', d['K'])
t0 = time.time()
ps = []
for k in range(20):
    base = Q.resample_null(d['seqs'], rng)
    e = Q.evaluate(base, d, rng, nnull=300)
    ps.append((e['G2']['p_high'], e['ASYM']['p_high'], e['LOOK']['p_low']))
print('20 null-resampled replicates: p (G2, ASYM, LOOK) min', np.min(ps, 0), 'median', np.median(ps, 0),
      f'{(time.time() - t0) / 20:.2f} s each')
# 4. one full plant
stream = Q.letter_stream(Q.HERE.parents[1] / 'PHASE_810_GLYPH_UNIT_COMPRESSION' / 'data' / 'LAT-EBEN.json')
from collections import Counter
lf = Counter(stream)
lab = np.concatenate(d['seqs'])
target = Counter(int(x) for x in lab if x >= 0)
lmap = Q.greedy_map(lf, target, rng, jitter=0.3)
print('map', {k: d['names'][v] for k, v in sorted(lmap.items())})
base = Q.resample_null(d['seqs'], rng)
pl = Q.plant_message(base, stream, lmap, 1.0, rng)
e = Q.evaluate(pl, d, rng, nnull=300)
print('full Latin plant: G2 z %.1f p %.4f; ASYM z %.1f p %.4f; same-start %d' % (
    e['G2']['z'], e['G2']['p_high'], e['ASYM']['z'], e['ASYM']['p_high'], e['same_start']))
