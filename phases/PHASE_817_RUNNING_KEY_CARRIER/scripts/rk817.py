#!/usr/bin/env python3
"""PHASE_817 core: does a token's identity depend on its running word count across line breaks?

A running-key carrier (Trithemius's Polygraphia: the table changes with every word, in a fixed cycle of P tables)
chooses each token from table c = (running word count) mod P. Two occurrences of one type then share a table more often
than chance, so same-type pairs fall at gaps that are multiples of P more often than chance.

Statistic (per arm). Same-type pairs of certain tokens in the same unit (UP: paragraph; UF: page), in lines at least two
apart (pairs in one line or in adjacent lines have no intervening line, so their gap is identical under the null and
they cancel exactly; they are left out). For a pair (line a, slot s) -> (line b, slot s'):
    gap = (L_a - s) + sum_{a < k < b} L_k + s'
where L counts every word of the line, uncertain ones included (they hold a count position).
    H(g)  = number of pairs at gap g
    A(P)  = sum_{m >= 1} H(m P)                        (pairs whose tokens share a table under period P)
    D(P)  = A(P) - (A(P - 1) + A(P + 1)) / 2           (neighbour contrast: smooth gap structure cancels)

Null (intervening-length resampling, IL). Every token, line, slot, line distance and own line length stays where it is;
only the lengths of the lines between the two tokens are redrawn: line lengths are permuted within strata (page x line
class, or paragraph x line class; F first line of a paragraph, L last line of a paragraph of two or more lines, I
interior), and each pair's gap is recomputed with the permuted lengths in place of the intervening lines' own. The null
assumes that, given each token's own line and slot, its identity is independent of how the intervening lengths are
arranged. Under a running key the exact intervening count decides whether two tokens share a table. B's skeleton couples
a line's length to its neighbours' (design audit D3); the paragraph strata keep more of that coupling than the page
strata.

    z(P) = (D_obs(P) - mean_r D_r(P)) / sd_r D_r(P),   T = max over the arm's P range of z(P)
    p    = (1 + #{r : T_r >= T_obs}) / (R + 1)          (T_r: each replicate's own maximum, same mean and sd)

One-sided (a key makes excess, never deficit). Nothing is run at import.
"""
from __future__ import annotations

import numpy as np
from numba import njit

P_RANGE = {'UP': (5, 40), 'UF': (5, 120)}
ARMS = ('UP', 'UF')


def layout(lines, groups):
    """Page id, paragraph id and line class per line. groups[i] = '<page>|H' for a line that opens a paragraph, else
    '<page>|<anything>'. A paragraph opens at an H line or at a page change."""
    n = len(lines)
    assert len(groups) == n
    page = [g.rsplit('|', 1)[0] for g in groups]
    head = [g.rsplit('|', 1)[1] == 'H' for g in groups]
    par = np.zeros(n, np.int64)
    pg = np.zeros(n, np.int64)
    pid, gid, prev = -1, -1, None
    for i in range(n):
        if i == 0 or page[i] != prev:
            gid += 1
            pid += 1
        elif head[i]:
            pid += 1
        par[i], pg[i] = pid, gid
        prev = page[i]
    cls = np.full(n, 2, np.int64)               # 0 F, 1 L, 2 I
    for i in range(n):
        first = i == 0 or par[i - 1] != par[i]
        last = i == n - 1 or par[i + 1] != par[i]
        if first:
            cls[i] = 0
        elif last:
            cls[i] = 1
    return pg, par, cls


def build(lines, groups):
    """Everything the statistic needs, as arrays. Types are compared by exact string."""
    pg, par, cls = layout(lines, groups)
    L = np.array([len(ln) for ln in lines], np.int64)
    # occurrences per (page, type)
    occ = {}
    for i, ln in enumerate(lines):
        for s, w in enumerate(ln):
            if w is None:
                continue
            occ.setdefault((int(pg[i]), w), []).append((i, s))
    ka, kb, base, same_par, sa_, sb_, tid, mcount = [], [], [], [], [], [], [], []
    types = {}
    for (_, w), lst in occ.items():
        m = len(lst)
        if m < 2:
            continue
        t = types.setdefault(w, len(types))
        for x in range(m):
            a, sa = lst[x]
            for y in range(x + 1, m):
                b, sb = lst[y]
                if b - a < 2:
                    continue
                ka.append(a)
                kb.append(b)
                base.append(L[a] - sa + sb)
                same_par.append(par[a] == par[b])
                sa_.append(sa)
                sb_.append(sb)
                tid.append(t)
                mcount.append(m)
    ka = np.array(ka, np.int64)
    kb = np.array(kb, np.int64)
    out = {'L': L, 'ka': ka, 'kb': kb, 'base': np.array(base, np.int64), 'same_par': np.array(same_par, np.bool_),
           'sa': np.array(sa_, np.int64), 'sb': np.array(sb_, np.int64), 'tid': np.array(tid, np.int64),
           'm': np.array(mcount, np.int64), 'type_names': list(types),
           'n_lines': len(lines), 'pg': pg, 'par': par, 'cls': cls}
    # permutation strata: page x class (v1) and paragraph x class (design audit D3)
    for name, unit in (('page', pg), ('paragraph', par)):
        strata = {}
        for i in range(len(lines)):
            strata.setdefault((int(unit[i]), int(cls[i])), []).append(i)
        st_idx = np.concatenate([np.array(v, np.int64) for v in strata.values()]) if strata else np.zeros(0, np.int64)
        st_ptr = np.zeros(len(strata) + 1, np.int64)
        st_ptr[1:] = np.cumsum([len(v) for v in strata.values()])
        out[f'st_idx_{name}'], out[f'st_ptr_{name}'] = st_idx, st_ptr
    pages_tok = np.bincount(pg, weights=L).astype(np.int64)
    out['gmax'] = int(pages_tok.max()) + 2
    return out


@njit(cache=False)
def _gaps(Lam, ka, kb, base, out):
    pref = np.zeros(Lam.shape[0] + 1, np.int64)
    for i in range(Lam.shape[0]):
        pref[i + 1] = pref[i] + Lam[i]
    for j in range(ka.shape[0]):
        out[j] = base[j] + pref[kb[j]] - pref[ka[j] + 1]


@njit(cache=False)
def _hist(gaps, mask, gmax):
    H = np.zeros(gmax + 1, np.int64)
    for j in range(gaps.shape[0]):
        if mask[j]:
            g = gaps[j]
            if g <= gmax:
                H[g] += 1
    return H


@njit(cache=False)
def _contrast(H, plo, phi):
    """D(P) for P in plo..phi (needs A at plo - 1 .. phi + 1)."""
    gmax = H.shape[0] - 1
    A = np.zeros(phi + 3, np.float64)
    for P in range(max(plo - 1, 1), phi + 2):
        s = 0
        m = P
        while m <= gmax:
            s += H[m]
            m += P
        A[P] = s
    D = np.zeros(phi - plo + 1, np.float64)
    for P in range(plo, phi + 1):
        D[P - plo] = A[P] - 0.5 * (A[P - 1] + A[P + 1])
    return D, A


@njit(cache=False)
def _permute_lengths(L, st_idx, st_ptr, Lam, seed_arr, r):
    np.random.seed(seed_arr[r])
    for i in range(L.shape[0]):
        Lam[i] = L[i]
    for g in range(st_ptr.shape[0] - 1):
        lo, hi = st_ptr[g], st_ptr[g + 1]
        k = hi - lo
        if k < 2:
            continue
        perm = np.random.permutation(k)
        for t in range(k):
            Lam[st_idx[lo + t]] = L[st_idx[lo + perm[t]]]


def score(B, R=4000, seed=817, arms=ARMS, keep_null=False, strata='page'):
    """Observed and null D(P) per arm; z, T, p, argmax, and A / null-mean A at the argmax."""
    L, ka, kb, base = B['L'], B['ka'], B['kb'], B['base']
    st_idx, st_ptr = B[f'st_idx_{strata}'], B[f'st_ptr_{strata}']
    masks = {'UP': B['same_par'], 'UF': np.ones(ka.shape[0], np.bool_)}
    gmax = B['gmax']
    gaps = np.zeros(ka.shape[0], np.int64)
    _gaps(L, ka, kb, base, gaps)
    obs = {}
    for a in arms:
        lo, hi = P_RANGE[a]
        D, A = _contrast(_hist(gaps, masks[a], gmax), lo, hi)
        obs[a] = (D, A)
    nulls = {a: np.zeros((R, P_RANGE[a][1] - P_RANGE[a][0] + 1)) for a in arms}
    nullA = {a: np.zeros(P_RANGE[a][1] + 3) for a in arms}
    Lam = np.zeros_like(L)
    seeds = np.random.default_rng(seed).integers(0, 2**31 - 1, size=R).astype(np.int64)
    for r in range(R):
        _permute_lengths(L, st_idx, st_ptr, Lam, seeds, r)
        _gaps(Lam, ka, kb, base, gaps)
        for a in arms:
            lo, hi = P_RANGE[a]
            D, A = _contrast(_hist(gaps, masks[a], gmax), lo, hi)
            nulls[a][r] = D
            nullA[a] += A
    out = {}
    for a in arms:
        lo, hi = P_RANGE[a]
        Dn = nulls[a]
        mu, sd = Dn.mean(0), Dn.std(0, ddof=1)
        ok = sd > 0
        z = np.where(ok, (obs[a][0] - mu) / np.where(ok, sd, 1.0), 0.0)
        zr = np.where(ok, (Dn - mu) / np.where(ok, sd, 1.0), 0.0)
        T, Tr = float(z.max()), zr.max(1)
        pbest = int(np.argmax(z)) + lo
        Aobs = obs[a][1]
        An = nullA[a] / R
        out[a] = {'T': T, 'p': float((1 + int((Tr >= T).sum())) / (R + 1)), 'P_hat': pbest,
                  'z': [float(x) for x in z], 'pairs': int(masks[a].sum()),
                  'A_obs_at_P_hat': float(Aobs[pbest]), 'A_null_at_P_hat': float(An[pbest]),
                  'oe_at_P_hat': float(Aobs[pbest] / An[pbest]) if An[pbest] > 0 else float('nan'),
                  'n_P_zero_sd': int((~ok).sum()), 'R': R, 'strata': strata}
        if keep_null:
            out[a]['T_null'] = [float(x) for x in Tr]
    return out


@njit(cache=False)
def _count_at(gaps, w, P, gmax):
    """Weighted pair count at gaps that are multiples of P, P - 1 and P + 1 -> D(P)."""
    a0 = 0.0
    am = 0.0
    ap = 0.0
    for j in range(gaps.shape[0]):
        g = gaps[j]
        if w[j] == 0.0 or g > gmax or g <= 0:
            continue
        if g % P == 0:
            a0 += w[j]
        if g % (P - 1) == 0:
            am += w[j]
        if g % (P + 1) == 0:
            ap += w[j]
    return a0 - 0.5 * (am + ap)


def decompose(B, P, arm, R=2000, seed=818, strata='page'):
    """Locked descriptives at one period (design audit D10): z of D(P) for subsets and weightings of the arm's pairs.
    Subsets: pair kind (same slot from the line start; last slot to last slot; other), line distance (2, 3, >= 4),
    without the 5 most paired types; weighting: 1 / (m - 1) per pair (m = the type's tokens on the page)."""
    L, ka, kb, base = B['L'], B['ka'], B['kb'], B['base']
    st_idx, st_ptr = B[f'st_idx_{strata}'], B[f'st_ptr_{strata}']
    arm_m = B['same_par'] if arm == 'UP' else np.ones(ka.shape[0], np.bool_)
    last_a = B['sa'] == L[ka] - 1
    last_b = B['sb'] == L[kb] - 1
    same_slot = B['sa'] == B['sb']
    ll = last_a & last_b
    d = kb - ka
    tid = B['tid']
    cnt = np.bincount(tid[arm_m], minlength=len(B['type_names'])) if arm_m.any() else np.zeros(1, np.int64)
    top5 = set(np.argsort(-cnt)[:5].tolist())
    in_top = np.array([t in top5 for t in tid], np.bool_)
    W = {'all': arm_m, 'same_slot': arm_m & same_slot & ~ll, 'last_last': arm_m & ll, 'other': arm_m & ~same_slot & ~ll,
         'd2': arm_m & (d == 2), 'd3': arm_m & (d == 3), 'd4plus': arm_m & (d >= 4), 'no_top5': arm_m & ~in_top}
    W = {k: v.astype(np.float64) for k, v in W.items()}
    W['inv_m1'] = arm_m * (1.0 / np.maximum(B['m'] - 1, 1))
    gmax = B['gmax']
    gaps = np.zeros(ka.shape[0], np.int64)
    _gaps(L, ka, kb, base, gaps)
    obs = {k: _count_at(gaps, w, P, gmax) for k, w in W.items()}
    nul = {k: np.zeros(R) for k in W}
    Lam = np.zeros_like(L)
    seeds = np.random.default_rng(seed).integers(0, 2**31 - 1, size=R).astype(np.int64)
    for r in range(R):
        _permute_lengths(L, st_idx, st_ptr, Lam, seeds, r)
        _gaps(Lam, ka, kb, base, gaps)
        for k, w in W.items():
            nul[k][r] = _count_at(gaps, w, P, gmax)
    out = {}
    for k in W:
        sd = nul[k].std(ddof=1)
        out[k] = {'D_obs': float(obs[k]), 'D_null_mean': float(nul[k].mean()), 'z': float((obs[k] - nul[k].mean()) / sd)
                  if sd > 0 else 0.0, 'pairs': float(W[k].sum())}
    out['top5_types'] = [B['type_names'][t] for t in sorted(top5)]
    out['share_of_excess_top5'] = (float((obs['all'] - nul['all'].mean() - (obs['no_top5'] - nul['no_top5'].mean()))
                                         / (obs['all'] - nul['all'].mean()))
                                   if obs['all'] != nul['all'].mean() else None)
    return out
