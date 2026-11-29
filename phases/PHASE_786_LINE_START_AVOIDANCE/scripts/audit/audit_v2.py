#!/usr/bin/env python3
"""Lean-expert confirmation pass on PHASE_786 v2. No real start label is laid over its own body here.
  (1) d1_test algebra: (tot - within)/size equals the brute-force cross-paragraph same-class sum x 2 (synthetic).
  (2) H-layout smoke: random words on load_h()'s layout (with '' placeholders) through every statistic.
  (3) D1 transplant null on the real ZL bodies: donors as in cal786 (>= m, first m labels) vs exact-length donors."""
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import ls786 as L  # noqa: E402

try:
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
except Exception:  # noqa: BLE001
    pass
rng = np.random.default_rng(786786)

# (1) algebra
para = np.repeat(np.arange(6), [3, 4, 2, 5, 3, 4])
n = len(para)
data = {'para': para, 'labels': list(rng.choice(list('abc'), n)), 'U': rng.normal(size=(n, 7)), 'W': rng.normal(size=(n, 5))}
L.MIN_CLASS = 1
cap = {}
orig_stat = L.d1_test


def brute(d, lab):
    out = []
    for f in ('U', 'W'):
        s = 0.0
        for g in set(lab):
            idx = [i for i in range(n) if lab[i] == g]
            tot = sum(d[f][i] @ d[f][j] for i in idx for j in idx if para[i] != para[j])
            s += tot / len(idx)
        out.append(s)
    return out


# reproduce stat() exactly by calling d1_test with nperm=1 and recovering obs from z is not possible; re-implement
lab = np.array([sorted(set(data['labels'])).index(x) for x in data['labels']])
K = lab.max() + 1
size = np.bincount(lab).astype(float)
pi, pj, start = [], [], 0
for k in np.unique(para):
    m = int(np.sum(para == k))
    a, b = np.triu_indices(m)
    pi.append(a + start); pj.append(b + start); start += m
pi, pj = np.concatenate(pi), np.concatenate(pj)
for f in ('U', 'W'):
    gram = np.einsum('ij,ij->i', data[f][pi], data[f][pj]) * np.where(pi == pj, 1.0, 2.0)
    Y = np.zeros((n, K)); Y[np.arange(n), lab] = 1
    M = Y.T @ data[f]
    tot = np.einsum('ij,ij->i', M, M)
    same = lab[pi] == lab[pj]
    within = np.bincount(lab[pi][same], weights=gram[same], minlength=K)
    S = float(np.sum((tot - within) / size))
    print(f'(1) {f}: d1_test form {S:.6f}  brute-force cross-paragraph ordered sum {brute(data, data["labels"])[("U","W").index(f)]:.6f}')
L.MIN_CLASS = 20
r = L.d1_test(data, rng, nperm=20)
print('(1) d1_test runs on toy data:', {k: r[k] for k in ('z_omnibus', 'p', 'lines')})

# (2) H layout, random words
hp = L.load_h()
letters = list('odyqsktlraeich')
syn = []
for p in hp:
    syn.append(dict(p, lines=[[('' if w == '' else ''.join(rng.choice(letters, size=rng.integers(2, 7)))) for w in ws]
                              for ws in p['lines']]))
for lang in 'AB':
    ps = [p for p in syn if p['lang'] == lang]
    a = L.shuffle_test(L.start_seqs(ps), rng, 1, 50)
    b = L.line_end_route(ps)
    c = L.d1(ps, rng, 50)
    d = L.first_order_test(L.start_seqs(ps), rng, 20)
    print(f'(2) H layout {lang}: R ratio {a["ratio"]:.2f}; D3 share {b["share_of_deficit"]:.2f}; D1 lines {c["lines"]} '
          f'p {c["p"]:.2f}; D2 p {d["p_two_sided"]:.2f}  (synthetic, no crash)')

# (3) transplant donors
zl = L.load_zl()
NREP = int(sys.argv[1]) if len(sys.argv) > 1 else 100
for lang in 'AB':
    ps = [p for p in zl if p['lang'] == lang]
    data = L.d1_data(L.d1_rows(ps))
    by = {}
    for i, (k, _) in enumerate(data['key']):
        by.setdefault(k, []).append(i)
    groups = [by[k] for k in sorted(by)]
    seqs = [[data['labels'][i] for i in g] for g in groups]
    lens = np.array([len(s) for s in seqs])
    exact_avail = np.mean([np.sum(lens == m) > 1 for m in lens])
    out = {'ge_first_m': [], 'exact_length': []}
    t0 = time.time()
    for rep in range(NREP):
        r2 = np.random.default_rng([4321, rep, 'AB'.index(lang)])
        for kind in out:
            labels = [None] * len(data['labels'])
            for i, (g, s) in enumerate(zip(groups, seqs)):
                if kind == 'exact_length':
                    cand = [j for j in range(len(seqs)) if j != i and lens[j] == len(s)]
                else:
                    cand = []
                if not cand:
                    cand = [j for j in range(len(seqs)) if j != i and lens[j] >= len(s)] or [j for j in range(len(seqs)) if j != i]
                t = seqs[int(r2.choice(cand))]
                for q, x in zip(g, [t[j % len(t)] for j in range(len(s))]):
                    labels[q] = x
            res = L.d1_test(data, r2, nperm=200, labels=labels)
            out[kind].append((res['p'], res['z_unit_pairs'], res['z_word_types']))
    for kind, v in out.items():
        a = np.array(v)
        print(f'(3) {lang} {kind:13s} n {len(a)} p<0.01 {int((a[:, 0] < 0.01).sum())} p<0.05 {int((a[:, 0] < 0.05).sum())} '
              f'mean z U {a[:, 1].mean():+.3f} W {a[:, 2].mean():+.3f}  (exact-length donor available for {exact_avail:.0%})')
    print(f'    {time.time() - t0:.0f}s', flush=True)
