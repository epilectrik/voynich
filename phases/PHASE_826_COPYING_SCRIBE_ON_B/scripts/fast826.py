"""PHASE_826: the same R and R_xv as PHASE_823's g823.stats_block (S4 strata, no coarse scale), computed over occupied
cells only. Random draws are identical (same generator, same order), so results differ from g823 by float rounding only.
Check: check_fast826.py. Same (L2, L1) cells with no pair in a vocabulary half contribute exactly 0 in g823's sums."""
import numpy as np
from numba import njit

LOG2 = 1.0 / np.log(2.0)


@njit(cache=False)
def _h3_rows(ab, F, nab, nf):
    """Sum of c log c over (ab, f) cells for each row of F."""
    K, n = F.shape
    out = np.empty(K)
    cnt = np.zeros(nab * nf, np.int64)
    for k in range(K):
        for j in range(n):
            cnt[ab[j] * nf + F[k, j]] += 1
        s = 0.0
        for j in range(n):                      # visit occupied cells once, clearing as we go
            c = ab[j] * nf + F[k, j]
            v = cnt[c]
            if v:
                s += v * np.log(v)
                cnt[c] = 0
        out[k] = s
    return out


@njit(cache=False)
def _margin_ok(a, F, ref, na, nf):
    cnt = np.zeros(na * nf, np.int64)
    for k in range(F.shape[0]):
        cnt[:] = 0
        for j in range(F.shape[1]):
            cnt[a[j] * nf + F[k, j]] += 1
        for c in range(na * nf):
            if cnt[c] != ref[c]:
                return False
    return True


@njit(cache=False)
def _rxv(a, ab, a_of, F, masks, na, nab, nf):
    K, n = F.shape
    S = masks.shape[0]
    acc = np.zeros(K)
    c3 = np.zeros((2, nab, nf))
    c1f = np.zeros((2, na, nf))
    for s in range(S):
        c12 = np.zeros((2, nab))
        c1 = np.zeros((2, na))
        for j in range(n):
            h = 0 if masks[s, j] else 1
            c12[h, ab[j]] += 1
            c1[h, a[j]] += 1
        for k in range(K):
            c3[:] = 0.0
            c1f[:] = 0.0
            for j in range(n):
                h = 0 if masks[s, j] else 1
                c3[h, ab[j], F[k, j]] += 1
                c1f[h, a[j], F[k, j]] += 1
            num = da = db = 0.0
            for i in range(nab):
                x = a_of[i]
                ra = c12[0, i] / c1[0, x] if c1[0, x] > 0 else 0.0
                rb = c12[1, i] / c1[1, x] if c1[1, x] > 0 else 0.0
                for f in range(nf):
                    A = c3[0, i, f] - ra * c1f[0, x, f]
                    B = c3[1, i, f] - rb * c1f[1, x, f]
                    num += A * B
                    da += A * A
                    db += B * B
            den = np.sqrt(da * db)
            if den > 0:
                acc[k] += num / den
    return acc / S


def _dense(x):
    u, i = np.unique(x, return_inverse=True)
    return i.reshape(-1).astype(np.int64), len(u)


def _h(x, m):
    c = np.bincount(x, minlength=m)
    c = c[c > 0]
    n = len(x)
    return float((np.log(n) - (c * np.log(c)).sum() / n) * LOG2)


def stats(G, T, K, seed, xv):
    rng = np.random.default_rng(seed)
    st = G.strata(T, 'S4')
    base, perm = G.repairings(st, K, rng)
    F = T['F1n']
    Fall, nf = _dense(np.concatenate([F, G.apply_perm(F, base, perm).ravel()]))
    F = Fall.reshape(K + 1, len(F))
    a, na = _dense(T['L1'])
    b, nb = _dense(T['L2'])
    ab, nab = _dense(a * nb + b)
    a_of = np.zeros(nab, np.int64)
    a_of[ab] = a
    n = len(a)
    assert _margin_ok(a, F, np.bincount(a * nf + F[0], minlength=na * nf), na, nf), 'null broke the (L1, F) margin'
    h3 = (np.log(n) - _h3_rows(ab, F, nab, nf) / n) * LOG2
    cmi = _h(ab, nab) + _h(a * nf + F[0], na * nf) - _h(a, na) - h3
    r = {'R': float(cmi[0] - cmi[1:].mean()), 'p': float((1 + (cmi[1:] >= cmi[0] - 1e-12).sum()) / (1 + K)),
         'singleton_share': float((np.bincount(st) == 1).sum() / n)}
    if xv:
        masks = np.vstack(G.vocab_splits(T['pred'], rng))
        v = _rxv(a, ab, a_of, F, masks, na, nab, nf)
        r['Rxv'] = float(v[0] - v[1:].mean())
        r['Rxv_p'] = float((1 + (v[1:] >= v[0] - 1e-12).sum()) / (1 + K))
    return r
