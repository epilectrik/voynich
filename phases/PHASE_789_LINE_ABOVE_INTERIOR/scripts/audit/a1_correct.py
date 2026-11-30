#!/usr/bin/env python3
"""Audit 1: brute-force checks of pair_matrices, the shuffle indexing in v_test, profile at d=0, x_counts, x_exact.
Only SHUFFLED manuscript paragraphs are used (never the true line order)."""
import sys
from itertools import permutations
from math import factorial
from pathlib import Path

import psutil
psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import ls789 as L  # noqa: E402

U = L.L6.eva_units


def slow_offsets(line):
    st, o = [], 0
    for w in line:
        st.append(o)
        n = len(U(w)) if w else 1
        n = max(n, 1)
        o += n + 1
    return st, o


def g_of(w):
    return U(w)[0] if L.readable(w) else None


def r_of(w):
    if not L.readable(w):
        return None
    u = U(w)
    return ''.join(u[1:]) if len(u) > 1 else None


def slow_pair(par):
    n = len(par)
    S = np.zeros((8, n, n))
    for a in range(n):
        up = par[a]
        m = len(up)
        if m < 3:
            continue
        sa, tot = slow_offsets(up)
        spans = [(sa[k], (sa[k + 1] if k + 1 < m else tot)) for k in range(m)]
        for b in range(n):
            if a == b:
                continue
            lo = par[b]
            sb, _ = slow_offsets(lo)
            for k in range(1, len(lo) - 1):
                s = sb[k]
                j = None
                for kk, (x0, x1) in enumerate(spans):
                    if x0 <= s < x1:
                        j = kk
                if j is None or not (1 <= j <= m - 2):
                    continue
                wl = lo[k]
                def rel(wu):
                    gu, gl = g_of(wu), g_of(wl)
                    G = gu is not None and gl is not None and gu == gl
                    W = L.readable(wl) and L.readable(wu) and wu == wl
                    ru, rl = r_of(wu), r_of(wl)
                    Uu = rl is not None and ru is not None and ru == rl and not G
                    return G, W, Uu
                G, W, Uu = rel(up[j])
                S[0, a, b] += 1; S[1, a, b] += G; S[2, a, b] += W; S[3, a, b] += Uu
                for i in range(1, m - 1):
                    if abs(i - j) >= 2:
                        G, W, Uu = rel(up[i])
                        S[4, a, b] += 1; S[5, a, b] += G; S[6, a, b] += W; S[7, a, b] += Uu
    return S


def main():
    rng = np.random.default_rng(11)
    out = []
    for track, loader in (('ZL', L.L6.load_zl), ('H', L.L6.load_h)):
        paras = loader()
        for lang in 'AB':
            pars = L.shuffled(L.kept(paras, lang), rng)
            coder = L.Coder()
            maxdiff, nchk = 0.0, 0
            mats = []
            for p in pars:
                S = L.pair_matrices(p, coder)
                S2 = slow_pair(p)
                maxdiff = max(maxdiff, float(np.abs(S - S2).max()))
                nchk += 1
                mats.append(S)
            # null indexing: recompute adjacent sums on explicit permuted paragraphs for 5 permutations
            idx_diff = 0.0
            for t in range(5):
                tot_fast = np.zeros(8); tot_slow = np.zeros(8)
                for p, S in zip(pars, mats):
                    n = len(p)
                    P = rng.permutation(n)
                    tot_fast += S[:, P[:-1], P[1:]].sum(1)
                    pp = [p[i] for i in P]
                    S2 = L.pair_matrices(pp, L.Coder())
                    ii = np.arange(n - 1)
                    tot_slow += S2[:, ii, ii + 1].sum(1)
                idx_diff = max(idx_diff, float(np.abs(tot_fast - tot_slow).max()))
            # profile d=0 equals S overhead on the same order
            pr = L.profile(pars, np.random.default_rng(1), 5, span=1)
            ii_obs = np.zeros(8)
            for S in mats:
                n = S.shape[1]; ii = np.arange(n - 1)
                ii_obs += S[:, ii, ii + 1].sum(1)
            prof0 = pr['0']
            prof_ok = (prof0['pairs'], prof0['G'][0], prof0['W'][0], prof0['U'][0]) == (ii_obs[0], ii_obs[1], ii_obs[2], ii_obs[3])
            out.append(f'{track}_{lang}: pair_matrices max|fast-slow| = {maxdiff} over {nchk} paragraphs; '
                       f'null indexing max diff = {idx_diff}; profile d=0 == S overhead: {prof_ok} '
                       f'({prof0["pairs"]},{prof0["G"][0]},{prof0["W"][0]},{prof0["U"][0]} vs {ii_obs[:4]})')
            print(out[-1], flush=True)
            # ---- arm X
            V = L.interior_vocab(L.all_lines(paras, lang))
            gcode = {}
            xd_max, xe_max, xe_mc = 0.0, 0.0, 0.0
            small_checked = 0
            for p in pars:
                st, se, cl = L.x_arrays(p, V, gcode)
                # slow x_counts
                o = L.x_counts(st, se, cl)
                s = np.zeros(9)
                for a in range(len(p) - 1):
                    w1, w2 = p[a][0], p[a + 1][0]
                    c2 = L.first_class(w2, V)
                    g1 = U(w1)[0] if L.readable(w1) else None
                    g2 = U(w2)[0] if L.readable(w2) else None
                    sec2 = U(w2)[1] if (L.readable(w2) and len(U(w2)) > 1) else None
                    same = g1 is not None and g2 is not None and g1 == g2
                    nest = g1 is not None and sec2 is not None and sec2 == g1
                    s[0] += same
                    s[1 + c2] += same
                    s[4] += nest and c2 == L.DRESSED
                    s[5] += nest
                    if g2 is not None:
                        s[6 + c2] += 1
                xd_max = max(xd_max, float(np.abs(o - s).max()))
                # exact expectation: enumerate all permutations for n <= 7
                n = len(p)
                ex = L.x_exact(st, cl)
                if n <= 7:
                    P = np.array(list(permutations(range(n))))
                    acc = L.x_counts(st[P], se[P], cl[P])[1:4].mean(1)
                    assert len(P) == factorial(n)
                    xe_max = max(xe_max, float(np.abs(acc - ex).max()))
                    small_checked += 1
            # Monte Carlo check of x_exact summed over all paragraphs
            tot_ex = np.zeros(3); tot_mc = np.zeros(3)
            for p in pars:
                st, se, cl = L.x_arrays(p, V, gcode)
                tot_ex += L.x_exact(st, cl)
                P = L.perms(len(st), 4000, rng)
                tot_mc += L.x_counts(st[P], se[P], cl[P])[1:4].mean(1)
            out.append(f'   X: x_counts max|fast-slow| = {xd_max}; x_exact vs full enumeration max diff = {xe_max:.2e} '
                       f'({small_checked} paragraphs n<=7); summed exact {np.round(tot_ex, 2)} vs MC(4000) {np.round(tot_mc, 2)}')
            print(out[-1], flush=True)
    (HERE / 'a1_correct_out.txt').write_text('\n'.join(out) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
