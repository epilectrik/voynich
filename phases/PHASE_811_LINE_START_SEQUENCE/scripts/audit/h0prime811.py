"""Lean-expert design audit of PHASE_811: size of G2/ASYM under H0-like processes that are NOT draws of N.
All bases are null-resampled (one draw of N), so the real line order never enters. No real-order statistic."""
import sys
import time
from pathlib import Path
import numpy as np
try:
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
except Exception:
    pass
sys.path.insert(0, r'C:\git\epilectrik\voynich\phases\PHASE_811_LINE_START_SEQUENCE\scripts')
import lsq811 as Q  # noqa: E402

mode = sys.argv[1]
nrep = int(sys.argv[2])
rng = np.random.default_rng(int(sys.argv[3]) if len(sys.argv) > 3 else 5)
d = Q.interior_corpus(Q.L6.load_zl(), 'B')
seqs = d['seqs']
names = d['names']
code = {v: k for k, v in names.items()}
NN = 300


def ipf_check():
    base = Q.resample_null(seqs, rng)
    nd = Q.null_draws(base, 200, rng)
    T = Q.tables(nd, d)
    K = d['K']; other = d['other']
    mask = np.ones((K, K)); mask[np.arange(K), np.arange(K)] = 0; mask[other, other] = 0
    O = T * mask
    r, c = O.sum(2), O.sum(1)
    for iters in (50, 200, 2000):
        M = np.broadcast_to(mask, O.shape).copy()
        for _ in range(iters):
            rs = M.sum(2); M *= np.where(rs > 0, r / np.where(rs > 0, rs, 1), 0)[:, :, None]
            cs = M.sum(1); M *= np.where(cs > 0, c / np.where(cs > 0, cs, 1), 0)[:, None, :]
        with np.errstate(divide='ignore', invalid='ignore'):
            g = 2 * np.where(O > 0, O * np.log(O / np.where(M > 0, M, 1)), 0).sum((1, 2))
        print(f'iters {iters}: max row resid {np.abs(M.sum(2)-r).max():.2e}, max |G2 - G2(lib)| '
              f'{np.abs(g - Q.g2_quasi(T, other)).max():.2e}, mean G2 {g.mean():.2f}')


def tilt_avoid(s, lam, sweeps=40):
    """arrangements of s with prob proportional to prod_g lam[g]^(same-start pairs of g); no off-diagonal rule."""
    t = rng.permutation(s)
    m = len(t)
    loglam = np.log(np.maximum(lam, 1e-12))

    def lw(u):
        e = (u[1:] == u[:-1]) & (u[1:] >= 0)
        return float(np.sum(loglam[u[1:][e]]))
    cur = lw(t)
    for _ in range(sweeps * m):
        i, j = rng.integers(m), rng.integers(m)
        if i == j or t[i] == t[j]:
            continue
        u = t.copy(); u[i], u[j] = u[j], u[i]
        new = lw(u)
        if np.log(rng.random()) < new - cur:
            t, cur = u, new
    return t


def tilt_edges(s, w0, wl):
    """position-only process: first interior line drawn by w0, last by wl, rest uniform (no adjacency rule)."""
    idx = list(range(len(s)))
    def pick(w, pool):
        p = np.array([w.get(int(s[k]), 1.0) if s[k] >= 0 else 1.0 for k in pool], float)
        return pool[rng.choice(len(pool), p=p / p.sum())]
    a = pick(w0, idx); idx.remove(a)
    b = pick(wl, idx); idx.remove(b)
    mid = list(rng.permutation(idx))
    return s[[a] + mid + [b]]


def run(make, label):
    t0 = time.time()
    P = []
    same = []
    for _ in range(nrep):
        data = make()
        e = Q.evaluate(data, d, rng, nnull=NN)
        P.append((e['G2']['p_high'], e['ASYM']['p_high'], e['G2']['z']))
        same.append(e['same_start'])
    P = np.array(P)
    print(f'{label}: G2 {np.mean(P[:,0]<=.01):.3f}/{np.mean(P[:,0]<=.05):.3f}  ASYM {np.mean(P[:,1]<=.01):.3f}/'
          f'{np.mean(P[:,1]<=.05):.3f}  median zG2 {np.median(P[:,2]):+.2f}  mean same {np.mean(same):.1f}  '
          f'({time.time()-t0:.0f} s, n {nrep})', flush=True)


if mode == 'ipf':
    ipf_check()
elif mode.startswith('avoid'):
    # B by-glyph same-start ratios (PHASE_786 INDEX, lines 2..n): q .30 ch .00 o .50 d .67 y .73 t .74 s .98
    base_lam = {'q': .30, 'ch': .05, 'o': .50, 'd': .67, 'y': .73, 't': .74, 's': .98}
    if mode == 'avoid2':   # exaggerated contrast
        base_lam = {'q': .10, 'ch': .02, 'o': .20, 'd': 1.0, 'y': 1.0, 't': .5, 's': 1.6, 'sh': 1.2, 'l': 1.2}
    lam = np.full(len(names), .65)
    for g, v in base_lam.items():
        if g in code:
            lam[code[g]] = v
    run(lambda: [tilt_avoid(s, lam) for s in Q.resample_null(seqs, rng)], f'H0 glyph-specific avoidance ({mode})')
elif mode.startswith('edge'):
    # published position marginals (PHASE_788, ZL B): line 3 and last-line obs/expected ratios
    l3 = {'d': 55/53.5, 'y': 46/56.2, 'q': 53/36.8, 's': 36/42.3, 'o': 24/36.5, 't': 25/21.4, 'sh': 17/11.6, 'l': 9/8.4, 'ch': 8/8.1}
    la = {'d': 45/53.3, 'y': 62/56.2, 'q': 23/36.7, 's': 51/42.2, 'o': 33/36.9, 't': 19/21.3, 'sh': 13/11.7, 'l': 13/8.5, 'ch': 9/8.0}
    pw = 3.0 if mode == 'edge3' else 1.0
    w0 = {code[g]: v ** pw for g, v in l3.items() if g in code}
    wl = {code[g]: v ** pw for g, v in la.items() if g in code}
    run(lambda: [tilt_edges(s, w0, wl) for s in Q.resample_null(seqs, rng)], f'H0 interior-edge position effect ({mode})')
elif mode == 'c0':
    run(lambda: Q.resample_null(seqs, rng), 'C0 (draw of N)')
