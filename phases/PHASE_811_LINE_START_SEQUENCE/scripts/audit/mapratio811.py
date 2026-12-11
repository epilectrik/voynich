#!/usr/bin/env python3
"""PHASE_811 design: same-start ratio of mapped letter streams in B's metric (chunks of B's interior lengths,
observed / exact within-chunk shuffle expectation, ls788.exact_parts). No real-order statistic."""
import sys
from collections import Counter
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import lsq811 as Q  # noqa: E402
rng = np.random.default_rng(3)
d = Q.interior_corpus(Q.L6.load_zl(), 'B')
lens = [len(s) for s in d['seqs']]
target = Counter(int(x) for x in np.concatenate(d['seqs']) if x >= 0)
P810 = Q.HERE.parents[1] / 'PHASE_810_GLYPH_UNIT_COMPRESSION' / 'data'


def para_ratio(s, lmap, reps=10):
    arr = np.array([lmap[c] for c in s[:200000]])
    o = e = 0.0
    for _ in range(reps):
        ch = []
        for m in lens:
            k = int(rng.integers(0, len(arr) - m))
            ch.append(arr[k:k + m])
        oo, ee = Q.L8.exact_parts(ch)
        o += oo.sum(); e += ee.sum()
    return o / e


for lg, f in (('LAT', 'LAT-EBEN'), ('GER', 'GER-BR1500'), ('ITA', 'ITA-DANTE'), ('ENG', 'ENG-691')):
    s = Q.letter_stream(P810 / f'{f}.json')
    lf = Counter(s)
    out = {}
    for jit in (0.3, 1.0, 2.0):
        r = np.array([para_ratio(s, Q.greedy_map(lf, target, rng, jitter=jit)) for _ in range(150)])
        out[jit] = (round(float(np.median(r)), 2), round(float(np.quantile(r, .05)), 2), round(float(np.quantile(r, .95)), 2),
                    round(float(np.mean((r >= .465) & (r <= .732))), 3))
    ident = {c: c for c in lf}
    li = {c: i for i, c in enumerate(sorted(lf))}
    print(lg, 'greedy maps, paragraph metric (median, 5%, 95%, share in 0.465-0.732) by jitter:', out, flush=True)
