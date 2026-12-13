#!/usr/bin/env python3
"""Audit check 1 (lean design audit v1): stratum structure, informative pairs, null spread and ties from NULL DRAWS
of X, and the identity / next-line retention of control_palette and control_drift (index simulation only).
No statistic relating B's real X(N) to Y(N+1) is computed: every SW below is of a null draw of X."""
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import psutil

psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / 'scripts'))
import lane818 as LN  # noqa: E402

rng = np.random.default_rng(1)
zl = LN.L6.load_zl()
rows = LN.body_pairs(zl, 'B')
A = LN.arrays(rows)
X, Y, st = A['X'], A['Y'], A['stratum']
xd = X >= 0
el = xd & (Y >= 0)
print('pairs', A['n_pairs'], 'X defined', int(xd.sum()), 'eligible', int(el.sum()), 'strata', int(st.max() + 1))

# stratum sizes among X-defined pairs
sz = Counter(st[xd].tolist())
single = sum(1 for i in np.flatnonzero(xd) if sz[int(st[i])] == 1)
print('X-defined pairs alone in their stratum', single, 'of', int(xd.sum()))
# informative eligible pairs: stratum has >= 2 X-defined pairs with both X values present (X-vs-stratum only)
vals = defaultdict(set)
for i in np.flatnonzero(xd):
    vals[int(st[i])].add(int(X[i]))
inf = np.array([el[i] and sz[int(st[i])] >= 2 and len(vals[int(st[i])]) == 2 for i in range(len(X))])
print('eligible pairs in strata where X can change (CPT over X-defined):', int(inf.sum()), 'of', int(el.sum()))
# same, if the permutation were restricted to eligible pairs
sze = Counter(st[el].tolist())
vale = defaultdict(set)
for i in np.flatnonzero(el):
    vale[int(st[i])].add(int(X[i]))
infe = sum(1 for i in np.flatnonzero(el) if sze[int(st[i])] >= 2 and len(vale[int(st[i])]) == 2)
print('eligible pairs in strata where X can change (CPT over eligible pairs only):', infe)
# share of each eligible pair's stratum X pool that comes from non-eligible pairs
fr = [1 - sze[int(st[i])] / sz[int(st[i])] for i in np.flatnonzero(el)]
print('mean share of the stratum X pool contributed by non-eligible pairs (over eligible pairs): %.3f' % np.mean(fr))

# null spread and ties from null draws
sws = []
for _ in range(4000):
    sws.append(LN.sw(LN.perm_X(X, st, rng), Y)[0])
sws = np.array(sws)
c = Counter(sws.tolist())
ptie = sum((v / len(sws)) ** 2 for v in c.values())
print('null SW mean %.2f sd %.3f; P(two draws tie) %.3f; implied mean p under H0 ~ %.3f' %
      (sws.mean(), sws.std(ddof=1), ptie, 0.5 + 0.5 * ptie))
print('null sd in switch points: %.2f; excess for z=2.33: %.2f points' %
      (100 * sws.std(ddof=1) / el.sum(), 233 * sws.std(ddof=1) / el.sum()))

# G1-style check at small R: p of a null draw against the CPT
ps = []
for _ in range(150):
    Xn = LN.perm_X(X, st, rng)
    ps.append(LN.evaluate(A, rng, R=400, X=Xn, descriptive=False)['p_one_sided'])
ps = np.array(ps)
print('G1-style (150 draws, R 400): mean p %.3f; p<=0.01 %.3f; p<=0.05 %.3f' % (ps.mean(), (ps <= .01).mean(), (ps <= .05).mean()))

# control retention: probability that the X of position N comes from line N's own tail or from line N+1's tail
ps_ = [p for p in zl if p['lang'] == 'B' and len(p['lines']) - 1 >= 3]
ns = [len(p['lines']) - 1 for p in ps_]


def drift_perm(n, r):
    t = list(range(n))
    for i in range(n - 1):
        if r.random() < 0.5:
            t[i], t[i + 1] = t[i + 1], t[i]
    return t


for name in ('palette', 'drift'):
    own = nxt = tot = 0
    for _ in range(300):
        for n in ns:
            t = list(rng.permutation(n)) if name == 'palette' else drift_perm(n, rng)
            for k in range(n - 1):            # pairs (k, k+1): X from position k
                tot += 1
                own += t[k] == k
                nxt += t[k] == k + 1
    print('%s control: P(X of line N is line N\'s own tail) %.3f; P(it is line N+1\'s own tail) %.3f' %
          (name, own / tot, nxt / tot))
print('body lines per paragraph: mean %.2f; paragraphs %d; with 3 body lines %d' % (np.mean(ns), len(ns), ns.count(3)))
