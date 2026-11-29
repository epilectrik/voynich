#!/usr/bin/env python3
"""Smoke test on SYNTHETIC label sequences only (plus the ZL lag-1 count, which was seen before this phase).
No unseen statistic of the manuscript is computed here."""
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import ls786 as L  # noqa: E402

rng = np.random.default_rng(7860)
paras = L.load_zl()
print('ZL paragraphs', len(paras), 'lines', sum(len(p['lines']) for p in paras), Counter(p['lang'] for p in paras))
for lang in 'AB':
    seqs = L.start_seqs([p for p in paras if p['lang'] == lang])
    r = L.shuffle_test(seqs, rng, nperm=1000)
    print(lang, 'ZL lag 1 (seen before):', r['obs'], round(r['null_mean'], 1), round(r['ratio'], 2))
hp = L.load_h()
print('H paragraphs', len(hp), 'lines', sum(len(p['lines']) for p in hp), Counter(p['lang'] for p in hp), '(no statistic computed)')

# doublet shuffle keeps start and adjacent-pair counts
for _ in range(300):
    s = rng.integers(0, 5, size=rng.integers(4, 25))
    t = L.doublet_shuffle(s, rng)
    assert t[0] == s[0] and Counter(zip(s[:-1], s[1:])) == Counter(zip(t[:-1], t[1:])), (s, t)
print('doublet shuffle: start and pair counts kept in 300 random sequences')
# uniformity on a small case: all arrangements of one sequence should be about equally frequent
s = np.array([0, 1, 0, 2, 0, 1, 2, 0])
c = Counter(tuple(L.doublet_shuffle(s, rng)) for _ in range(6000))
print('small case: distinct arrangements', len(c), 'min/max count', min(c.values()), max(c.values()))

# first-order test: a repulsive first-order chain should pass; a period-2 process should fail
T = np.full((5, 5), 0.24)
np.fill_diagonal(T, 0.04)
names = {i: str(i) for i in range(5)}
lens = [len(s) for s in L.start_seqs(paras)]
pv = []
for _ in range(20):
    seqs = L.simulate_chain(T, names, lens, [str(rng.integers(5)) for _ in lens], rng)
    pv.append(L.first_order_test(seqs, rng, nsim=200)['p_two_sided'])
print('first-order chain, 20 runs: p values below 0.05:', sum(p < 0.05 for p in pv), 'min', min(pv))
alt = []
for n in lens:
    a, b = rng.choice(5, 2, replace=False)
    alt.append([str(a if i % 2 == 0 else b) if rng.random() < 0.6 else str(rng.integers(5)) for i in range(n)])
print('period-2 process:', L.first_order_test(alt, rng, nsim=200))
