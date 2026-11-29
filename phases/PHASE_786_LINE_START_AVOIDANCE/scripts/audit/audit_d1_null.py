#!/usr/bin/env python3
"""Lean-expert audit of the D1 null cell (SIMULATED start labels over the real line bodies; no real start label is
compared with a body in conditions ii and iii). Language A only, single process, idle priority.

  (i)   chain started at the paragraph's real first start label (as cal786._labels does)
  (ii)  chain started from the chain's stationary distribution
  (iii) as (ii), with each paragraph's similarity matrix double-centred over its labelled lines
Reports mean z and the share of p < 0.05 / 0.01 for each."""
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

NREP = int(sys.argv[1]) if len(sys.argv) > 1 else 60
NPERM = 300
lang = sys.argv[2] if len(sys.argv) > 2 else 'A'
paras = [p for p in L.load_zl() if p.get('lang') == lang and len(p['lines']) - 1 >= 3]
seqs = L.start_seqs(paras)
T, names = L.transition_matrix(seqs)
bodies = L.body_vectors(paras)
assert len(bodies) == len(seqs)
K = len(names)
code = {v: k for k, v in names.items()}
w, v = np.linalg.eig(T.T)
pi = np.real(v[:, np.argmin(np.abs(w - 1))])
pi = pi / pi.sum()


def centred(bodies):
    out = []
    for labs, S in bodies:
        idx = [i for i, x in enumerate(labs) if x is not None]
        S2 = S.copy()
        if len(idx) >= 3:
            M = S[np.ix_(idx, idx)].astype(float)
            np.fill_diagonal(M, np.nan)
            m = np.nanmean(M, axis=1)
            g = np.nanmean(M)
            C = M - m[:, None] - m[None, :] + g
            for a, i in enumerate(idx):
                for b, j in enumerate(idx):
                    if a != b:
                        S2[i, j] = C[a, b]
        out.append((labs, S2))
    return out


bodies_c = centred(bodies)


def labels(rng, real_start):
    out = []
    for s in seqs:
        x = [code.get(s[0], int(rng.integers(K)))] if real_start else [int(rng.choice(K, p=pi))]
        for _ in range(1, len(s)):
            x.append(int(rng.choice(K, p=T[x[-1]])))
        out.append([names[i] for i in x])
    return out


res = {k: [] for k in ('i_real_start', 'ii_stationary', 'iii_stationary_centred')}
t0 = time.time()
for rep in range(NREP):
    rng = np.random.default_rng([9786, rep])
    li = labels(rng, True)
    lii = labels(rng, False)
    for key, labs, bd in (('i_real_start', li, bodies), ('ii_stationary', lii, bodies),
                          ('iii_stationary_centred', lii, bodies_c)):
        r = L.body_test(None, rng, nperm=NPERM, labels_override=labs, bodies=bd)
        res[key].append((r['p_high'], r['z']))
    if rep == 1:
        print(f'{time.time() - t0:.0f}s for 2 reps', flush=True)
for key, v in res.items():
    p = np.array([x[0] for x in v])
    z = np.array([x[1] for x in v])
    print(f'{key:24s} n {len(v)} mean z {z.mean():+.3f} (se {z.std() / np.sqrt(len(z)):.3f}) sd z {z.std():.3f} '
          f'p<0.05 {int((p < 0.05).sum())} p<0.01 {int((p < 0.01).sum())}', flush=True)
print(f'done {time.time() - t0:.0f}s')
