#!/usr/bin/env python3
"""PHASE_811 inventory (before the pre-registration): sizes and marginals only.
Prints NO off-diagonal statistic of the real data: only counts of starts, pair counts, entropy, the (already
published) same-start counts, and look-alike pair counts EXPECTED under within-paragraph shuffles."""
import math
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / 'PHASE_788_LINE_START_POSITION' / 'scripts'))
import ls788 as L8  # noqa: E402

L6 = L8.L6
LOOK = [('ch', 'sh'), ('k', 't'), ('p', 'f'), ('ckh', 'cth'), ('cfh', 'cph'), ('k', 'f'), ('t', 'p'), ('k', 'p'), ('t', 'f')]
rng = np.random.default_rng(1)
paras = L6.load_zl()
for lang in ('B', 'A'):
    c = L8.corpus(paras, lang)
    names = {v: k for k, v in c['code'].items()}
    inn = L8.interior(c['seqs'])
    lab = np.concatenate(inn)
    cnt = Counter(names[x] for x in lab if x >= 0)
    n = sum(cnt.values())
    H = -sum(v / n * math.log2(v / n) for v in cnt.values())
    pairs = sum(int(np.sum((s[1:] >= 0) & (s[:-1] >= 0))) for s in inn)
    diag = L6.same_count(inn, 1)
    lens = [len(s) for s in inn]
    print(f'== ZL {lang}: paragraphs (>=3 lines after head) {len(c["seqs"])}, interior seqs (>=3) {len(inn)}, '
          f'interior lines {len(lab)}, readable {n}, readable pairs {pairs}, same-start pairs {diag}')
    print('   interior length: median', int(np.median(lens)), 'max', max(lens), 'dist', sorted(Counter(lens).items()))
    print(f'   start entropy {H:.2f} bits; glyphs {len(cnt)}; counts', cnt.most_common())
    # expected look-alike counts under unconditioned within-paragraph shuffles
    code = c['code']
    E = Counter()
    NP = 400
    for _ in range(NP):
        for s in inn:
            t = rng.permutation(s)
            for a, b in zip(t[:-1], t[1:]):
                if a >= 0 and b >= 0 and a != b:
                    E[(names[a], names[b])] += 1
    for x, y in LOOK:
        e = (E[(x, y)] + E[(y, x)]) / NP
        print(f'   expected (shuffle) {x}<->{y}: {e:.1f}')
    # acceptance of per-paragraph diagonal conditioning under blocks of 4
    acc = []
    for s in inn:
        d = int(np.sum((s[1:] == s[:-1]) & (s[1:] >= 0)))
        ok = 0
        for _ in range(300):
            t = s.copy()
            for b0 in range(0, len(t), 4):
                t[b0:b0 + 4] = rng.permutation(t[b0:b0 + 4])
            ok += int(np.sum((t[1:] == t[:-1]) & (t[1:] >= 0))) == d
        acc.append(ok / 300)
    acc = np.array(acc)
    print(f'   block-4 conditional acceptance: min {acc.min():.3f}, 5% {np.quantile(acc, 0.05):.3f}, median {np.median(acc):.3f}')
