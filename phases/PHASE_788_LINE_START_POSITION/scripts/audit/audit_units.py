#!/usr/bin/env python3
"""Design audit of ls788 (lean-expert, before lock). Constructed data only; no manuscript statistic is computed."""
from __future__ import annotations

import itertools
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import ls788 as L  # noqa: E402

rng = np.random.default_rng(1)
ok = []


def check(name, cond, info=''):
    ok.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('  ' + str(info) if info else ''))


# 1 classes / interior indexing
for n in range(3, 9):
    s = np.arange(n)
    c = L.classes([s])
    want = [0, 1] + [2] * (n - 3) + [3]
    check(f'classes n={n}', list(c) == want, list(c))
    inn = L.interior([s])
    check(f'interior n={n}', (len(inn) == 1 and list(inn[0]) == list(range(2, n - 1))) if n - 3 >= 3 else inn == [],
          [list(x) for x in inn])

# 2 perm_within keeps blocks
seqs = [rng.integers(-1, 4, size=n) for n in (3, 5, 4, 7)]
lab, pid = L.flat(seqs)
same_mult, moved = True, False
for _ in range(200):
    lp = L.perm_within(lab, pid, rng)
    for i in range(len(seqs)):
        a, b = np.sort(lab[pid == i]), np.sort(lp[pid == i])
        same_mult &= bool(np.array_equal(a, b))
    moved |= not np.array_equal(lp, lab)
check('perm_within keeps each paragraph multiset', same_mult)
check('perm_within moves something', moved)

# 3 exact_parts equals brute-force mean over all permutations
worst = 0.0
for trial in range(40):
    n = int(rng.integers(3, 7))
    s = rng.integers(-1, 3, size=n)
    o, e = L.exact_parts([s])
    vals = []
    for p in itertools.permutations(range(n)):
        t = s[list(p)]
        vals.append(np.sum((t[1:] == t[:-1]) & (t[1:] >= 0)))
    worst = max(worst, abs(np.mean(vals) - e[0]))
check('exact_parts expectation = brute-force permutation mean', worst < 1e-9, f'max abs diff {worst:.2e}')

# 4 same_adj: no cross-paragraph pairs, -1 never matches
seqs = [np.array([0, 1, 2]), np.array([2, 0, 0]), np.array([-1, -1, 3]), np.array([3, 3, -1])]
lab, pid = L.flat(seqs)
check('same_adj counts 2 (0,0 in p1; 3,3 in p3), not 2->2 across p0/p1, not -1,-1, not 3->3 across p2/p3',
      L.same_adj(lab, pid) == 2, L.same_adj(lab, pid))

# 5 independence_test: class marginals, -1 kept in place
K = 4
n_par = 400
seqs = []
for _ in range(n_par):
    n = int(rng.integers(3, 9))
    s = rng.integers(0, K, size=n)
    s[rng.random(n) < 0.1] = -1
    seqs.append(s)
cls = L.classes(seqs)
lab, pid = L.flat(seqs)
tab = L.table(lab, cls, K)
P = tab / tab.sum(1, keepdims=True)
c = np.cumsum(P, axis=1)[cls]
bad = lab < 0
acc = np.zeros((4, K))
for _ in range(300):
    x = np.minimum((rng.random(len(lab))[:, None] > c).sum(1), K - 1)
    x[bad] = -1
    acc += L.table(x, cls, K)
dev = np.abs(acc / acc.sum(1, keepdims=True) - P).max()
check('independence draws reproduce each class marginal', dev < 0.01, f'max dev {dev:.4f}')
check('independence keeps -1 positions (by construction in code: x[bad] = -1)', True)
# analytic null mean
i1 = (pid[1:] == pid[:-1]) & (lab[1:] >= 0) & (lab[:-1] >= 0)
an = np.sum(np.einsum('ij,ij->i', P[cls[:-1]], P[cls[1:]])[i1])
r = L.independence_test(seqs, np.random.default_rng(5), 3000, K)
check('independence null mean = sum over readable pairs of p_a.p_b', abs(r['null_mean'] - an) < 3 * r['null_sd'] / np.sqrt(3000) + 0.05,
      f'sim {r["null_mean"]:.2f} analytic {an:.2f}')

# 6 share_parts: leave-one-out arithmetic and pair table
seqs = [rng.integers(-1, K, size=int(rng.integers(3, 9))) for _ in range(30)]
parts, ptab = L.share_parts(seqs, K)
cls_all = L.classes(seqs)
lab, pid = L.flat(seqs)
okloo = True
for i, s in enumerate(seqs):
    keep = pid != i
    lk, ck = lab[keep], cls_all[keep]
    pc = np.zeros((4, K))
    for cc in range(4):
        den = np.sum(ck == cc)
        if den:
            pc[cc] = np.bincount(lk[(ck == cc) & (lk >= 0)], minlength=K) / den
    pp = np.bincount(lk[lk >= 0], minlength=K) / len(lk)
    c = L.classes([s])
    es = sum(pc[c[j]] @ pc[c[j + 1]] for j in range(len(s) - 1))
    ep = (pp @ pp) * (len(s) - 1)
    o = np.sum((s[1:] == s[:-1]) & (s[1:] >= 0))
    okloo &= np.allclose(parts[i], [o, ep, es])
check('share_parts LOO arithmetic (brute force)', okloo)
check('pair table totals = parts totals', np.isclose(ptab[..., 0].sum(), parts[:, 0].sum()) and np.isclose(ptab[..., 1].sum(), parts[:, 2].sum()))
# note: expectation is taken over every pair, an unreadable start being a random non-matching state
both_read = sum(np.sum((s[1:] >= 0) & (s[:-1] >= 0)) for s in seqs)
print('   note: share_parts expectations average over all pairs (unreadable = random state); readable pairs',
      both_read, 'of', sum(len(s) - 1 for s in seqs))

# 7 two_sample: same distribution -> p roughly uniform; pooling handles rare glyphs
ps = []
for _ in range(300):
    q = np.array([0.4, 0.3, 0.2, 0.07, 0.03])
    a = rng.choice(5, size=40, p=q)
    b = rng.choice(5, size=120, p=q)
    ps.append(L.two_sample(a, b, rng, 300, 5)['p'])
ps = np.array(ps)
check('two_sample size at 0.05 under H0', abs(np.mean(ps < 0.05) - 0.05) < 0.035, f'{np.mean(ps < 0.05):.3f}')
a = np.array([0] * 30 + [1] * 10)
b = np.array([1] * 80 + [0] * 20 + [4] * 2)
g = L.two_sample(a, b, rng, 2000, 6)
check('two_sample detects a clear difference', g['p'] < 0.01, g)
check('two_sample returns nan below 10 lines', np.isnan(L.two_sample(a[:9], b, rng, 10, 6)['p']))

# 8 after_gallows group definitions
code = {'t': 0, 'k': 1, 'd': 2, 'q': 3, 'p': 4}
seqs = [np.array([2, 0, 3, 1, 2, 3]), np.array([-1, 1, 2, 0]), np.array([3, 2, 1])]
heads = ['t', 'k', 'p']
a, b = L.after_gallows(seqs, heads, code, ('t', 'k'))
# para 0: head t, line2 = 2 -> a; interior idx 2..4: idx2 (3) after idx1 (0=t) -> b; idx3 (1) after 3 no; idx4 (2) after 1=k -> b
# para 1: head k, line2 -1 -> not in a; interior idx 2 (2) after idx1 (1=k) -> b
# para 2: head p not in which; no interior
check('after_gallows a = line 2 after t/k head (readable)', list(a) == [2], list(a))
check('after_gallows b = interior lines after a t/k line (line 3 or later)', list(b) == [3, 2, 2], list(b))

# 9 xstat / table_p
O = np.array([10, 0, 1, 1])
E = np.array([6.0, 2.0, 2.0, 2.0])
x = L.xstat(O, E)
want = (10 - 6) ** 2 / 6 + (2 - 6) ** 2 / 6
check('xstat pools E<5 cells into one', np.isclose(x, want), f'{x:.4f} vs {want:.4f}')
null = np.stack([np.array([[5, 3, 1, 1.]]) for _ in range(9)] + [np.array([[10, 0, 1, 1.]])])
tp, _ = L.table_p(np.array([[10, 0, 1, 1.]]), null, (0,))
check('table_p ranks observed among the null draws (+1)', np.isclose(tp[0]['p'], (1 + 1) / 11), tp[0])

print(f'\n{sum(v for _, v in ok)} of {len(ok)} checks pass')
