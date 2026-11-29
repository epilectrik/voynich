#!/usr/bin/env python3
"""Lean-expert audit, SYNTHETIC only: (1) exact uniformity of ls786.doublet_shuffle on small sequences by brute-force
enumeration; (2) how much freedom the doublet null leaves on paragraphs with the real ZL lengths (lengths only) under a
repulsive first-order chain; (3) body_pairs / lexsort permutation bookkeeping on a toy corpus."""
import itertools
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.stats import chisquare

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import ls786 as L  # noqa: E402

rng = np.random.default_rng(20261128)


def support(s):
    s = tuple(int(x) for x in s)
    tgt = Counter(zip(s[:-1], s[1:]))
    out = set()
    for p in set(itertools.permutations(s[1:])):
        t = (s[0],) + p
        if Counter(zip(t[:-1], t[1:])) == tgt:
            out.add(t)
    return out


for s in ([0, 1, 0, 2, 0, 1, 2, 0], [0, 1, 2, 0, 1, 2, 1, 0, 2], [1, 1, 0, 1, 0, 0, 1, 2, 1], [0, 1, 0, 1, 2, 2, 0, 2, 1, 0]):
    s = np.array(s)
    sup = sorted(support(s))
    n = 30000
    c = Counter(tuple(int(x) for x in L.doublet_shuffle(s, rng)) for _ in range(n))
    assert set(c) <= set(sup), 'draw outside the support'
    obs = [c.get(t, 0) for t in sup]
    print(f'seq {s.tolist()}: support {len(sup)}, drawn {len(c)}, chi2 p = {chisquare(obs).pvalue:.3f}, min/max {min(obs)}/{max(obs)}')

# (2) freedom on real lengths (lengths only) under a repulsive chain over 10 symbols
lens = [len(s) for s in L.start_seqs([p for p in L.load_zl() if p.get('lang') in 'AB'])]
K = 10
pi = np.array([0.22, 0.18, 0.14, 0.12, 0.1, 0.08, 0.06, 0.05, 0.03, 0.02])
T = np.tile(pi, (K, 1))
for i in range(K):
    T[i, i] *= 0.4
T /= T.sum(1, keepdims=True)
names = {i: i for i in range(K)}
seqs = L.simulate_chain(T, names, lens, [int(rng.choice(K, p=pi)) for _ in lens], rng)
enc = [np.array(s) for s in seqs]
free = 0
var2 = []
for s in enc:
    draws = {tuple(L.doublet_shuffle(s, rng)) for _ in range(40)}
    free += len(draws) > 1
print(f'paragraphs {len(enc)}; lengths 3-5: {sum(3 <= n <= 5 for n in lens)}, 6+: {sum(n >= 6 for n in lens)}; '
      f'synthetic paragraphs with >1 arrangement in 40 draws: {free}')
sims2 = []
for _ in range(200):
    sh = [L.doublet_shuffle(s, rng) for s in enc]
    sims2.append(sum(int(np.sum(x[2:] == x[:-2])) for x in sh if len(x) > 2))
print(f'lag-2 same count under the doublet null (synthetic): mean {np.mean(sims2):.1f} sd {np.std(sims2):.2f}')

# (3) bookkeeping: toy corpus, check lags and within-paragraph permutation
labs = [['a', None, 'b', 'a', None, 'a', 'c', 'b'], ['x', 'y', 'x']]
bodies = [(lb, np.eye(len(lb))) for lb in labs]
P = L.body_pairs(bodies)
pos0 = [0, 2, 3, 5, 6, 7]
exp_lags = sorted(b - a for i, a in enumerate(pos0) for b in pos0[i + 1:] if b - a <= L.MAXLAG)
assert sorted(P['lag'][P['para'][P['pi']] == 0].tolist()) == exp_lags, 'lag bookkeeping'
for _ in range(200):
    perm = P['lab'][np.lexsort((rng.random(len(P['lab'])), P['para']))]
    for k in (0, 1):
        assert sorted(perm[P['para'] == k].tolist()) == sorted(P['lab'][P['para'] == k].tolist())
print('body_pairs lags and within-paragraph label permutation: OK')
