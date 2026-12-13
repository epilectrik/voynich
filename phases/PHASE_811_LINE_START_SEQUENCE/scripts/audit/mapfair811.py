"""Lean audit: C1 power for letter->glyph maps whose mapped stream reproduces B's interior same-start ratio (~0.60).
Plants on null-resampled B only; no real-order statistic."""
import sys
from collections import Counter
from pathlib import Path
import numpy as np
try:
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
except Exception:
    pass
sys.path.insert(0, r'C:\git\epilectrik\voynich\phases\PHASE_811_LINE_START_SEQUENCE\scripts')
import lsq811 as Q  # noqa: E402

rng = np.random.default_rng(int(sys.argv[2]) if len(sys.argv) > 2 else 7)
nrep = int(sys.argv[1])
P810 = Q.HERE.parents[1] / 'PHASE_810_GLYPH_UNIT_COMPRESSION' / 'data'
LANGS = {'LAT': 'LAT-EBEN', 'GER': 'GER-BR1500', 'ITA': 'ITA-DANTE', 'ENG': 'ENG-691'}
d = Q.interior_corpus(Q.L6.load_zl(), 'B')
seqs = d['seqs']
lab = np.concatenate(seqs)
target = Counter(int(x) for x in lab if x >= 0)


def ratio(stream_idx, lmap_arr):
    m = lmap_arr[stream_idx]
    p = np.bincount(m) / len(m)
    return float(np.mean(m[1:] == m[:-1]) / np.sum(p * p))


for lg, f in LANGS.items():
    s = Q.letter_stream(P810 / f'{f}.json')
    lf = Counter(s)
    letters = sorted(lf)
    li = {c: i for i, c in enumerate(letters)}
    sidx = np.array([li[c] for c in s[:60000]])
    rs_g, keep = [], []
    for k in range(3000):
        jit = (0.3, 1.0, 2.0)[k % 3]
        lm = Q.greedy_map(lf, target, rng, jitter=jit)
        arr = np.array([lm[c] for c in letters])
        r = ratio(sidx, arr)
        if jit == 0.3:
            rs_g.append(r)
        if 0.50 <= r <= 0.70:
            keep.append(lm)
    rs_g = np.array(rs_g)
    print(f'{lg}: greedy(jitter .3) mapped-stream same ratio median {np.median(rs_g):.2f} '
          f'(5-95% {np.quantile(rs_g,.05):.2f}-{np.quantile(rs_g,.95):.2f}); maps with ratio 0.50-0.70: {len(keep)} of 3000',
          flush=True)
    if not keep:
        continue
    P = []
    for _ in range(nrep):
        lm = keep[int(rng.integers(len(keep)))]
        pl = Q.plant_message(Q.resample_null(seqs, rng), s, lm, 1.0, rng)
        e = Q.evaluate(pl, d, rng, nnull=300)
        P.append((e['G2']['p_high'], e['ASYM']['p_high'], e['G2']['z'], e['LOOK']['ratio']))
    P = np.array(P)
    print(f'   avoidance-matched full plants: G2 power(.01) {np.mean(P[:,0]<=.01):.2f}, ASYM power(.01) '
          f'{np.mean(P[:,1]<=.01):.2f}, median zG2 {np.median(P[:,2]):+.1f}, median look ratio {np.median(P[:,3]):.2f} (n {nrep})',
          flush=True)
