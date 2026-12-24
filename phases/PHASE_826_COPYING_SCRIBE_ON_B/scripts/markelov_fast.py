"""PHASE_826: Markelov's scribe (write) and his 19 metrics plus the four spreads, compiled with numba.

A port of voynich_scribe.py v1.0 (Scribe, HabitMemory, Metrics), not a new model. It draws the same random numbers in the
same order as CPython 3.11's random.Random (Mersenne Twister state copied in, choice / choices / sample / shuffle / gauss
reproduced), so the same seed must give the same text word for word. check_markelov_fast.py tests that against his files.

Glyphs are numbered in string order with '#' included, so number order equals his sorted() order. Sums that are not over
whole numbers run in his dictionary (first-seen) order, so results should agree to the last bit wherever libm does.
"""
from __future__ import annotations

import math
import random

import numpy as np
from numba import njit

W = 32                     # longest word held (glyphs)
MAXC = 256                 # most edit candidates for one change

METRICS = ['h2', 'word length', 'length spread', 'glyph order', 'hapax share', 'repeated pairs ×', 'immediate repeat ×',
           'near repeat ×', 'junction, bits', 'shared glyphs left ×', 'junction across line, bits', 'same word above ×',
           'shared glyphs above ×', 'line edges, bits', 'bifolio island', 'p,f at paragraph start',
           'similar word above / displaced', 'gallows edit share', 'island stability']
SPREADS = ['h2 per bifolio', 'word length per bifolio', 'word diversity per bifolio', 'top word share per page']


# ================================================================================================ CPython's generator
@njit(cache=True)
def _next32(mt, st):
    i = st[0]
    if i >= 624:
        for k in range(624):
            y = (mt[k] & 0x80000000) | (mt[(k + 1) % 624] & 0x7fffffff)
            v = mt[(k + 397) % 624] ^ (y >> 1)
            if y & 1:
                v ^= 0x9908b0df
            mt[k] = v
        i = 0
    y = mt[i]
    st[0] = i + 1
    y ^= y >> 11
    y ^= (y << 7) & 0x9d2c5680
    y ^= (y << 15) & 0xefc60000
    y ^= y >> 18
    return y


@njit(cache=True)
def _rand(mt, st):
    a = _next32(mt, st) >> 5
    b = _next32(mt, st) >> 6
    return (a * 67108864.0 + b) * (1.0 / 9007199254740992.0)


@njit(cache=True)
def _below(mt, st, n):
    k = 0
    while (n >> k) > 0:
        k += 1
    r = _next32(mt, st) >> (32 - k)
    while r >= n:
        r = _next32(mt, st) >> (32 - k)
    return r


@njit(cache=True)
def _choices(mt, st, w, n):
    """random.choices(range(n), w)[0]: cumulative sums, then bisect_right within 0..n-1."""
    cum = np.empty(n)
    s = 0.0
    for i in range(n):
        s = w[i] if i == 0 else s + w[i]
        cum[i] = s
    x = _rand(mt, st) * s
    for i in range(n - 1):
        if x < cum[i]:
            return i
    return n - 1


@njit(cache=True)
def _gauss(mt, st, gs):
    if gs[0] != 0.0:
        gs[0] = 0.0
        return gs[1]
    x2pi = _rand(mt, st) * (2.0 * math.pi)
    g2rad = math.sqrt(-2.0 * math.log(1.0 - _rand(mt, st)))
    gs[0] = 1.0
    gs[1] = math.sin(x2pi) * g2rad
    return math.cos(x2pi) * g2rad


def rng_state(rng):
    """(mt, st, gs) of a random.Random. Entries are int64 so that shifts and masks need no casts."""
    _, internal, gn = rng.getstate()
    return (np.array(internal[:624], np.int64), np.array([internal[624]], np.int64),
            np.array([0.0 if gn is None else 1.0, 0.0 if gn is None else gn]))


# ================================================================================================ the scribe
# tables tuple T: (N, B, isgal, sim, nsim, prefix, isprefix, prefix_w, final, isfinal, final_w, ins, ins_w, isE, eforms,
#                  g_ch, g_sh, g_q, g_o, g_k, g_t, g_y, g_d, g_e, g_m, g_p, g_f, ls, ls_w)
# float params P: see PNAMES
PNAMES = ['weight_similar_glyph', 'weight_word_start', 'weight_word_end', 'weight_e_glyphs_count', 'weight_gallows',
          'weight_swap', 'p_sample', 'p_local', 'p_unchanged', 'p_second_change', 'p_first', 'p_last', 'p_par',
          'habit_strength', 'habit_half_life_lines', 'bifolio_habit_shift', 'judge_power', 'minlen', 'maxlen']


@njit(cache=True)
def _fam(w, n, prev, pw, pre, inc, lp, N, B):
    smoothing = 0.05 * inc
    total = 0.0
    a = prev
    for i in range(n + 1):
        b = w[i] if i < n else B
        total += math.log((pw[a * N + b] + smoothing) / (pre[a] + smoothing * 30))
        a = b
    c = n + 1
    if lp == 1.0:
        return total / c
    return total / c * c / float(c) ** lp


@njit(cache=True)
def _pick(mt, st, C, CL, pri, nc, prev, pw, pre, inc, lp, beta, N, B):
    """choose_edited_word: index of the chosen candidate."""
    sc = np.empty(nc)
    best = -np.inf
    for i in range(nc):
        sc[i] = _fam(C[i], CL[i], prev, pw, pre, inc, lp, N, B)
        if sc[i] > best:
            best = sc[i]
    for i in range(nc):
        sc[i] = pri[i] * math.exp(beta * (sc[i] - best))
    return _choices(mt, st, sc, nc)


@njit(cache=True)
def _random_change(mt, st, w, n, kind, T):
    """make_random_change_of_type in place; returns the new length. kind: 1 start, 2 end, 3 e count."""
    (N, B, isgal, sim, nsim, prefix, isprefix, prefix_w, final, isfinal, final_w, ins, ins_w, isE, eforms,
     g_ch, g_sh, g_q, g_o, g_k, g_t, g_y, g_d, g_e, g_m, g_p, g_f, ls, ls_w) = T
    _rand(mt, st)
    if kind == 1:
        drop = False
        add = -1
        if w[0] == g_q:
            drop = True
        elif w[0] == g_o and n > 1 and (w[1] == g_k or w[1] == g_t) and _rand(mt, st) < 0.5:
            add = g_q
        elif isprefix[w[0]] and n > 2:
            drop = True
        else:
            add = prefix[_choices(mt, st, prefix_w, len(prefix))]
        if drop:
            if n == 1:                         # his "tuple(word) or original"
                return n
            for i in range(n - 1):
                w[i] = w[i + 1]
            return n - 1
        for i in range(n, 0, -1):
            w[i] = w[i - 1]
        w[0] = add
        return n + 1
    if kind == 2:
        last = w[n - 1]
        if n > 2 and last == g_y and w[n - 2] == g_d:
            w[n - 2] = g_y
            return n - 1
        if last == g_y and _rand(mt, st) < 0.5:
            w[n - 1] = g_d
            w[n] = g_y
            return n + 1
        if isfinal[last]:
            opt = np.empty(len(final), np.int64)
            ow = np.empty(len(final))
            k = 0
            for i in range(len(final)):
                if final[i] != last:
                    opt[k] = final[i]
                    ow[k] = final_w[i]
                    k += 1
            w[n - 1] = opt[_choices(mt, st, ow, k)]
            return n
        w[n] = g_y
        return n + 1
    pos = np.empty(n, np.int64)
    k = 0
    for i in range(n):
        if isE[w[i]]:
            pos[k] = i
            k += 1
    if k:
        i = pos[_below(mt, st, k)]
        o0 = -1
        o1 = -1
        for e in eforms:
            if e != w[i]:
                if o0 < 0:
                    o0 = e
                else:
                    o1 = e
        w[i] = o0 if _below(mt, st, 2) == 0 else o1
        return n
    for i in range(n - 1):
        if w[i] == g_ch or w[i] == g_sh or isgal[w[i]]:
            pos[k] = i
            k += 1
    if k:
        at = pos[_below(mt, st, k)] + 1
        for i in range(n, at, -1):
            w[i] = w[i - 1]
        w[at] = g_e
        return n + 1
    return n


@njit(cache=True)
def _change(mt, st, w, n, prev, pw, pre, inc, P, T, C, CL, pri):
    """make_one_change in place on w; returns the new length."""
    (N, B, isgal, sim, nsim, prefix, isprefix, prefix_w, final, isfinal, final_w, ins, ins_w, isE, eforms,
     g_ch, g_sh, g_q, g_o, g_k, g_t, g_y, g_d, g_e, g_m, g_p, g_f, ls, ls_w) = T
    s = 0.0
    for i in range(6):
        s += P[i]
    if s <= 0:
        return n
    kind = _choices(mt, st, P, 6)              # 0 similar, 1 start, 2 end, 3 e count, 4 gallows, 5 swap
    if n == 0:
        return n
    beta, lp = P[13], P[16]
    nc = 0
    if kind == 5:
        for i in range(n - 1):
            if w[i] != w[i + 1]:
                C[nc, :n] = w[:n]
                C[nc, i] = w[i + 1]
                C[nc, i + 1] = w[i]
                CL[nc] = n
                pri[nc] = 1.0
                nc += 1
    elif kind == 4:
        pos = np.empty(n, np.int64)
        k = 0
        for i in range(n):
            if isgal[w[i]]:
                pos[k] = i
                k += 1
        if k and n > 1 and _rand(mt, st) < 0.5:
            for i in range(pos[_below(mt, st, k)], n - 1):
                w[i] = w[i + 1]
            return n - 1
        gal = ins[_choices(mt, st, ins_w, len(ins))]
        for i in range(n):
            if w[i] != gal:
                C[nc, :n] = w[:n]
                C[nc, i] = gal
                CL[nc] = n
                pri[nc] = 1.0
                nc += 1
    elif kind == 3:
        k = 0
        for i in range(n):
            k += isE[w[i]]
        if k and n > 1 and _rand(mt, st) < 0.5:
            for i in range(n):
                if isE[w[i]]:
                    C[nc, :i] = w[:i]
                    C[nc, i:n - 1] = w[i + 1:n]
                    CL[nc] = n - 1
                    pri[nc] = 1.0
                    nc += 1
        elif k == 0:
            for i in range(n - 1):
                if w[i] == g_ch or w[i] == g_sh or isgal[w[i]]:
                    C[nc, :i + 1] = w[:i + 1]
                    C[nc, i + 1] = g_e
                    C[nc, i + 2:n + 1] = w[i + 1:n]
                    CL[nc] = n + 1
                    pri[nc] = 1.0
                    nc += 1
        else:
            return _random_change(mt, st, w, n, 3, T)
    elif kind == 0:
        for i in range(n):
            q = nsim[w[i]]
            for j in range(q):
                C[nc, :n] = w[:n]
                C[nc, i] = sim[w[i], j]
                CL[nc] = n
                pri[nc] = 1.0 / q
                nc += 1
    elif kind == 1:
        first = w[0]
        if isprefix[first] and n > 1 and _rand(mt, st) < 0.5:
            for i in range(n - 1):
                w[i] = w[i + 1]
            return n - 1
        if (first != g_q and not (first == g_o and n > 1 and (w[1] == g_k or w[1] == g_t))
                and not (isprefix[first] and n > 2)):
            for j in range(len(prefix)):
                C[nc, 0] = prefix[j]
                C[nc, 1:n + 1] = w[:n]
                CL[nc] = n + 1
                pri[nc] = prefix_w[j]
                nc += 1
        else:
            return _random_change(mt, st, w, n, 1, T)
    else:
        return _random_change(mt, st, w, n, 2, T)
    if nc == 0:
        return n
    c = _pick(mt, st, C, CL, pri, nc, prev, pw, pre, inc, lp, beta, N, B)
    m = CL[c]
    w[:m] = C[c, :m]
    return m


@njit(cache=True)
def _write(mt, st, gs, EX, EXL, LAY, LPS, BL, P, T, p_share, grow):
    """Scribe(...).write(layout). LAY words per line, LPS paragraph start per line, BL first line of each bifolio + end.
    Returns the decorated words and their lengths."""
    (N, B, isgal, sim, nsim, prefix, isprefix, prefix_w, final, isfinal, final_w, ins, ins_w, isE, eforms,
     g_ch, g_sh, g_q, g_o, g_k, g_t, g_y, g_d, g_e, g_m, g_p, g_f, ls, ls_w) = T
    nex, ntok = len(EXL), LAY.sum()
    WR = np.zeros((nex + ntok, W), np.int64)          # his self.written
    WL = np.zeros(nex + ntok, np.int64)
    OUT = np.zeros((ntok, W), np.int64)
    OL = np.zeros(ntok, np.int64)
    hand = np.empty(30 + ntok, np.int64)              # his bifolio_words, as rows of WR
    pw, pre = np.zeros(N * N), np.zeros(N)
    has = np.zeros(N * N, np.bool_)
    order = np.empty(N * N, np.int64)
    no = 0
    inc = 1.0
    p_sample, p_local, p_unch, p_second = P[6], P[7], P[8], P[9]
    beta, lp, shift = P[13], P[16], P[15]
    C, CL, pri = np.zeros((MAXC, W), np.int64), np.zeros(MAXC, np.int64), np.zeros(MAXC)
    w, src = np.zeros(W, np.int64), np.zeros(W, np.int64)
    c3, s3 = np.zeros(3, np.int64), np.zeros(3)
    prev = B
    for t in range(nex):
        WR[t] = EX[t]
        WL[t] = EXL[t]
        a = prev
        for i in range(EXL[t] + 1):
            b = EX[t, i] if i < EXL[t] else B
            k = a * N + b
            if not has[k]:
                has[k] = True
                order[no] = k
                no += 1
            pw[k] += inc
            pre[a] += inc
            a = b
        prev = EX[t, EXL[t] - 1]
    nw, o = nex, 0
    for bf in range(len(BL) - 1):
        if shift > 0:
            for k in range(N * N):
                if has[k]:
                    pw[k] *= math.exp(shift * (0.0 + _gauss(mt, st, gs) * 1.0))
            pre[:] = 0.0
            for j in range(no):
                pre[order[j] // N] += pw[order[j]]
        nh = 0
        for _ in range(30):
            if beta <= 0:
                hand[nh] = _below(mt, st, nw)
            else:
                for i in range(3):
                    c3[i] = _below(mt, st, nw)
                for i in range(3):
                    s3[i] = _fam(WR[c3[i]], WL[c3[i]], B, pw, pre, inc, lp, N, B)
                best = max(s3[0], s3[1], s3[2])
                for i in range(3):
                    s3[i] = math.exp(beta * (s3[i] - best))
                hand[nh] = c3[_choices(mt, st, s3, 3)]
            nh += 1
        for li in range(BL[bf], BL[bf + 1]):
            nl = LAY[li]
            prev = B
            for q in range(nl):
                if _rand(mt, st) < p_sample:
                    r = _below(mt, st, nex)
                else:
                    local = _rand(mt, st) < p_local
                    m = nh if local else nw
                    if beta <= 0:
                        r = _below(mt, st, m)
                        if local:
                            r = hand[r]
                    else:
                        for i in range(3):
                            r = _below(mt, st, m)
                            c3[i] = hand[r] if local else r
                        for i in range(3):
                            s3[i] = _fam(WR[c3[i]], WL[c3[i]], prev, pw, pre, inc, lp, N, B)
                        best = max(s3[0], s3[1], s3[2])
                        for i in range(3):
                            s3[i] = math.exp(beta * (s3[i] - best))
                        r = c3[_choices(mt, st, s3, 3)]
                ns = WL[r]
                src[:] = WR[r]
                w[:] = src
                n = ns
                if not _rand(mt, st) < p_unch:
                    f0 = _fam(src, ns, prev, pw, pre, inc, lp, N, B)
                    kept = False
                    for _ in range(3):
                        w[:] = src
                        n = _change(mt, st, w, ns, prev, pw, pre, inc, P, T, C, CL, pri)
                        if _rand(mt, st) < p_second:
                            n = _change(mt, st, w, n, prev, pw, pre, inc, P, T, C, CL, pri)
                        if not (P[17] <= n <= P[18]):
                            continue
                        if n == ns:
                            same = True
                            for i in range(n):
                                if w[i] != src[i]:
                                    same = False
                                    break
                            if same:
                                continue
                        gain = _fam(w, n, prev, pw, pre, inc, lp, N, B) - f0
                        if gain >= 0 or _rand(mt, st) < math.exp(beta * gain):
                            kept = True
                            break
                    if not kept:
                        w[:] = src
                        n = ns
                WR[nw + q, :n] = w[:n]
                WL[nw + q] = n
                a = prev
                for i in range(n + 1):
                    b = w[i] if i < n else B
                    k = a * N + b
                    if not has[k]:
                        has[k] = True
                        order[no] = k
                        no += 1
                    pw[k] += inc
                    pre[a] += inc
                    a = b
                prev = w[n - 1]
            # decorate_line
            for q in range(nl):
                OUT[o + q] = WR[nw + q]
                OL[o + q] = WL[nw + q]
            add = -1
            if LPS[li] and _rand(mt, st) < P[12]:
                add = g_p if _rand(mt, st) < p_share else g_f
                if isgal[OUT[o, 0]] and OL[o] > 1:
                    for i in range(OL[o] - 1):
                        OUT[o, i] = OUT[o, i + 1]
                    OL[o] -= 1
            elif _rand(mt, st) < P[10]:
                add = ls[_choices(mt, st, ls_w, len(ls))]
            if add >= 0:
                for i in range(OL[o], 0, -1):
                    OUT[o, i] = OUT[o, i - 1]
                OUT[o, 0] = add
                OL[o] += 1
            e = o + nl - 1
            if nl > 1 and OL[e] > 1 and _rand(mt, st) < P[11]:
                OUT[e, OL[e] - 1] = g_m
            for q in range(nl):
                hand[nh + q] = nw + q
            nh += nl
            nw += nl
            o += nl
            inc *= grow
            if inc > 1e8:
                for j in range(no):
                    pw[order[j]] /= inc
                for a in range(N):
                    pre[a] /= inc
                inc = 1.0
    return OUT, OL


# ================================================================================================ the metrics
@njit(cache=True)
def _entropy(cnt, order, no, total):
    if total == 0:
        return 0.0
    s = 0.0
    for j in range(no):
        p = cnt[order[j]] / total
        s += p * math.log2(p)
    return -s


@njit(cache=True)
def _mi(A, Bv, n, N):
    ca, cb, cab = np.zeros(N, np.int64), np.zeros(N, np.int64), np.zeros(N * N, np.int64)
    oa, ob, oab = np.empty(N, np.int64), np.empty(N, np.int64), np.empty(N * N, np.int64)
    na = nb = nab = 0
    for i in range(n):
        a, b = A[i], Bv[i]
        k = a * N + b
        if ca[a] == 0:
            oa[na] = a
            na += 1
        if cb[b] == 0:
            ob[nb] = b
            nb += 1
        if cab[k] == 0:
            oab[nab] = k
            nab += 1
        ca[a] += 1
        cb[b] += 1
        cab[k] += 1
    return _entropy(ca, oa, na, n) + _entropy(cb, ob, nb, n) - _entropy(cab, oab, nab, n)


@njit(cache=True)
def _h2(V, L, X, t0, t1, N, B):
    """conditional_entropy of tokens t0..t1 (X maps tokens to word types)."""
    cp, cf = np.zeros(N * N, np.int64), np.zeros(N, np.int64)
    op, of = np.empty(N * N, np.int64), np.empty(N, np.int64)
    npair = nf = tot = 0
    for t in range(t0, t1):
        x = X[t]
        a = B
        for i in range(L[x] + 1):
            b = V[x, i] if i < L[x] else B
            k = a * N + b
            if cp[k] == 0:
                op[npair] = k
                npair += 1
            if cf[a] == 0:
                of[nf] = a
                nf += 1
            cp[k] += 1
            cf[a] += 1
            tot += 1
            a = b
    return _entropy(cp, op, npair, tot) - _entropy(cf, of, nf, tot)


@njit(cache=True)
def _intern(OUT, OL):
    n = len(OL)
    size = 1
    while size < 4 * n:
        size *= 2
    tab = np.full(size, -1, np.int64)
    X, first = np.empty(n, np.int64), np.empty(n, np.int64)
    nv = 0
    for t in range(n):
        h = OL[t]
        for i in range(OL[t]):
            h = (h * 1000003 + OUT[t, i] + 1) & 0x3fffffffffff
        s = (h ^ (h >> 17)) & (size - 1)
        while True:
            v = tab[s]
            if v < 0:
                tab[s] = nv
                first[nv] = t
                X[t] = nv
                nv += 1
                break
            f = first[v]
            eq = OL[f] == OL[t]
            if eq:
                for i in range(OL[t]):
                    if OUT[f, i] != OUT[t, i]:
                        eq = False
                        break
            if eq:
                X[t] = v
                break
            s = (s + 1) & (size - 1)
    return X, first[:nv].copy()


@njit(cache=True)
def _onediff(V, L, x, y, isgal):
    """0: not one change apart; 1: one change, no gallows; 2: one change with a gallows. x != y (types)."""
    a, b = x, y
    if L[a] == L[b]:
        d = -1
        for i in range(L[a]):
            if V[a, i] != V[b, i]:
                if d >= 0:
                    return 0
                d = i
        return 2 if isgal[V[a, d]] or isgal[V[b, d]] else 1
    if L[a] > L[b]:
        a, b = b, a
    if L[b] - L[a] > 1:
        return 0
    i = 0
    while i < L[a] and V[a, i] == V[b, i]:
        i += 1
    for j in range(i, L[a]):
        if V[a, j] != V[b, j + 1]:
            return 0
    return 2 if isgal[V[b, i]] else 1


@njit(cache=True)
def _adjacent(X, LS, V, L, M, first, last, isgal, N, tab, val, used):
    """adjacent_word_stats. tab/val/used: scratch hash table for word pairs (cleared on exit)."""
    nv, size = len(L), len(tab)
    pc = same = near = shared = nu = 0
    A, Bv = np.empty(len(X), np.int64), np.empty(len(X), np.int64)
    for li in range(len(LS) - 1):
        for t in range(LS[li], LS[li + 1] - 1):
            x, y = X[t], X[t + 1]
            key = x * nv + y
            s = ((key * 11400714819) >> 9) & (size - 1)
            while tab[s] >= 0 and tab[s] != key:
                s = (s + 1) & (size - 1)
            if tab[s] < 0:
                tab[s] = key
                used[nu] = s
                nu += 1
            val[s] += 1
            if x == y:
                same += 1
            elif _onediff(V, L, x, y, isgal):
                near += 1
            A[pc] = last[x]
            Bv[pc] = first[y]
            pc += 1
            for g in range(M.shape[1]):
                m = M[x, g] & M[y, g]
                while m:
                    m &= m - 1
                    shared += 1
    rec = 0
    for j in range(nu):
        s = used[j]
        if val[s] > 1:
            rec += val[s]
        val[s] = 0
        tab[s] = -1
    return rec / pc, same / pc, near / pc, _mi(A, Bv, pc, N), shared / pc


@njit(cache=True)
def _vertical(X, LS, PL, LO, M, first, last, A, Bv):
    """vertical_stats with the lines of each page taken in the order LO. Fills A, Bv; returns n, same, shared."""
    n = wc = same = shared = 0
    for p in range(len(PL) - 1):
        for i in range(PL[p] + 1, PL[p + 1]):
            u, c = LO[i - 1], LO[i]
            u0, u1, c0, c1 = LS[u], LS[u + 1], LS[c], LS[c + 1]
            A[n] = last[X[u1 - 1]]
            Bv[n] = first[X[c0]]
            n += 1
            for t in range(c0, c1):
                x = X[t]
                wc += 1
                for v in range(u0, u1):
                    if X[v] == x:
                        same += 1
                        break
                q = t - c0
                for g in range(M.shape[1]):
                    m = 0
                    for k in range(max(0, q - 1), min(u1 - u0, q + 2)):
                        m |= M[X[u0 + k], g]
                    m &= M[x, g]
                    while m:
                        m &= m - 1
                        shared += 1
    return n, same / wc, shared / wc


@njit(cache=True)
def _edges(X, LS, first, N):
    A, Bv = np.empty(len(X), np.int64), np.empty(len(X), np.int64)
    n = 0
    for li in range(len(LS) - 1):
        a, b = LS[li], LS[li + 1]
        if b - a >= 5:
            for t in range(a, b):
                A[n] = 0 if t == a else (1 if t == b - 1 else 2)
                Bv[n] = first[X[t]]
                n += 1
    return _mi(A, Bv, n, N)


@njit(cache=True)
def _sample(mt, st, src, a, b, dst):
    """rng.sample(src[a:b], b - a) into dst[a:b]."""
    n = b - a
    pool = src[a:b].copy()
    for i in range(n):
        j = _below(mt, st, n - i)
        dst[a + i] = pool[j]
        pool[j] = pool[n - i - 1]


@njit(cache=True)
def _cos(D, n2, x, y):
    s = 0
    for k in range(D.shape[1]):
        s += D[x, k] * D[y, k]
    return s / math.sqrt(float(n2[x] * n2[y]))


@njit(cache=True)
def _vectors(X, LS, PL, V, L, N, B, parity, least, by_page):
    """Glyph-pair counts of every page (lines of one parity, or all if parity < 0), with an ok flag."""
    npg = len(PL) - 1
    D, ok, n2 = np.zeros((npg, N * N), np.int64), np.zeros(npg, np.bool_), np.zeros(npg, np.int64)
    for p in range(npg):
        nw = 0
        for li in range(PL[p], PL[p + 1]):
            if parity >= 0 and (li - PL[p]) % 2 != parity:
                continue
            for t in range(LS[li], LS[li + 1]):
                x = X[t]
                nw += 1
                a = B
                for i in range(L[x] + 1):
                    b = V[x, i] if i < L[x] else B
                    D[p, a * N + b] += 1
                    a = b
        ok[p] = nw >= least
    keep = np.empty(N * N, np.int64)                    # occupied columns only
    m = 0
    for k in range(N * N):
        for p in range(npg):
            if D[p, k]:
                keep[m] = k
                m += 1
                break
    E = np.empty((npg, m), np.int64)
    for p in range(npg):
        for j in range(m):
            E[p, j] = D[p, keep[j]]
            n2[p] += E[p, j] * E[p, j]
    return E, ok, n2


@njit(cache=True)
def _metrics(mt, st, OUT, OL, LS, LPS, PL, BP, N, B, isgal, g_p, g_f, shuffles):
    """whole_text_metrics (19) and calculate_spreads_between_bifolia (4 means, 4 SDs)."""
    R, SP = np.full(19, np.nan), np.full((4, 2), np.nan)
    X, fi = _intern(OUT, OL)
    V, L = OUT[fi], OL[fi]
    nt, nv, nl = len(X), len(L), len(LS) - 1
    M, first, last, cnt = (np.zeros((nv, N // 62 + 1), np.int64), np.empty(nv, np.int64), np.empty(nv, np.int64),
                           np.zeros(nv, np.int64))
    for x in range(nv):
        first[x] = V[x, 0]
        last[x] = V[x, L[x] - 1]
        for i in range(L[x]):
            M[x, V[x, i] // 62] |= 1 << (V[x, i] % 62)
    s = 0
    for t in range(nt):
        cnt[X[t]] += 1
        s += L[X[t]]
    R[0] = _h2(V, L, X, 0, nt, N, B)
    mean = s / nt
    R[1] = mean
    q = 0.0
    for t in range(nt):
        d = L[X[t]] - mean
        q += d * d
    R[2] = math.sqrt(q / nt)
    # glyph order
    gc, go = np.zeros(N, np.int64), np.empty(N, np.int64)
    ng = 0
    for t in range(nt):
        for i in range(L[X[t]]):
            z = V[X[t], i]
            if gc[z] == 0:
                go[ng] = z
                ng += 1
            gc[z] += 1
    freq, done = np.zeros(N, np.bool_), np.zeros(N, np.bool_)
    covered = 0
    for _ in range(ng):
        bi = -1
        for j in range(ng):
            if not done[go[j]] and (bi < 0 or gc[go[j]] > gc[bi]):
                bi = go[j]
        done[bi] = True
        freq[bi] = True
        covered += gc[bi]
        if covered >= 0.95 * s:
            break
    adj = np.zeros((N, N), np.int64)
    for x in range(nv):
        for i in range(L[x] - 1):
            a, b = V[x, i], V[x, i + 1]
            if freq[a] and freq[b] and a != b:
                adj[a, b] += cnt[x]
    num = den = 0
    for a in range(N):
        for b in range(a + 1, N):
            num += abs(adj[a, b] - adj[b, a])
            den += adj[a, b] + adj[b, a]
    R[3] = num / den if den else 0.0
    R[4] = (cnt == 1).sum() / nt
    # neighbours in the line
    size = 1
    while size < 4 * nt:
        size *= 2
    tab, val, used = np.full(size, -1, np.int64), np.zeros(size, np.int64), np.empty(nt, np.int64)
    real = _adjacent(X, LS, V, L, M, first, last, isgal, N, tab, val, used)
    sh = np.zeros(5)
    Y = np.empty(nt, np.int64)
    for _ in range(shuffles):
        for li in range(nl):
            _sample(mt, st, X, LS[li], LS[li + 1], Y)
        v = _adjacent(Y, LS, V, L, M, first, last, isgal, N, tab, val, used)
        sh[0] += v[0] / shuffles
        sh[1] += v[1] / shuffles
        sh[2] += v[2] / shuffles
        sh[3] += v[3] / shuffles
        sh[4] += v[4] / shuffles
    R[5] = real[0] / sh[0] if sh[0] else np.nan
    R[6] = real[1] / sh[1] if sh[1] else np.nan
    R[7] = real[2] / sh[2] if sh[2] else np.nan
    R[8] = real[3] - sh[3]
    R[9] = real[4] / sh[4] if sh[4] else np.nan
    # the line above
    LO, LO2 = np.arange(nl), np.empty(nl, np.int64)
    A, Bv, A2, B2, bs = (np.empty(nl, np.int64), np.empty(nl, np.int64), np.empty(nl, np.int64), np.empty(nl, np.int64),
                         np.empty(nl, np.int64))
    na, r_same, r_sh = _vertical(X, LS, PL, LO, M, first, last, A, Bv)
    b_same = b_sh = b_mi = 0.0
    for _ in range(shuffles):
        for p in range(len(PL) - 1):
            _sample(mt, st, LO, PL[p], PL[p + 1], LO2)
        _, u, v1 = _vertical(X, LS, PL, LO2, M, first, last, A2, B2)
        b_same += u / shuffles
        b_sh += v1 / shuffles
        bs[:na] = Bv[:na]
        for i in range(na - 1, 0, -1):
            j = _below(mt, st, i + 1)
            z = bs[i]
            bs[i] = bs[j]
            bs[j] = z
        b_mi += _mi(A, bs, na, N) / shuffles
    R[10] = _mi(A, Bv, na, N) - b_mi
    R[11] = r_same / b_same if b_same else np.nan
    R[12] = r_sh / b_sh if b_sh else np.nan
    e = 0.0
    for _ in range(shuffles):
        for li in range(nl):
            _sample(mt, st, X, LS[li], LS[li + 1], Y)
        e += _edges(Y, LS, first, N)
    R[13] = _edges(X, LS, first, N) - e / shuffles
    # bifolio island
    npg, nb = len(PL) - 1, len(BP) - 1
    bof = np.empty(npg, np.int64)
    for b in range(nb):
        bof[BP[b]:BP[b + 1]] = b
    D, ok, n2 = _vectors(X, LS, PL, V, L, N, B, -1, 40, True)
    ss = sd = 0.0
    cs = cd = 0
    for x in range(npg):
        for y in range(x + 1, npg):
            if ok[x] and ok[y]:
                c = _cos(D, n2, x, y)
                if bof[x] == bof[y]:
                    ss += c
                    cs += 1
                else:
                    sd += c
                    cd += 1
    if cs and cd:
        R[14] = ss / cs - sd / cd
    # p, f at paragraph starts
    h1 = n1 = h0 = n0 = 0
    for li in range(nl):
        f = first[X[LS[li]]]
        pf = f == g_p or f == g_f
        if LPS[li]:
            n1 += 1
            h1 += pf
        else:
            n0 += 1
            h0 += pf
    R[15] = (h1 / n1 if n1 else 0.0) - (h0 / n0 if n0 else 0.0)
    # similar word above / displaced; gallows edit share
    one = gal = hit0 = hit3 = tot0 = tot3 = 0
    for p in range(npg):
        for li in range(PL[p], PL[p + 1]):
            for t in range(LS[li], LS[li + 1] - 1):
                if X[t] != X[t + 1]:
                    d1 = _onediff(V, L, X[t], X[t + 1], isgal)
                    one += d1 > 0
                    gal += d1 == 2
        for li in range(PL[p] + 1, PL[p + 1]):
            for t in range(LS[li], LS[li + 1]):
                x = X[t]
                for u1 in range(LS[li - 1], LS[li]):
                    dist = abs((u1 - LS[li - 1]) - (t - LS[li]))
                    if dist == 2:
                        continue
                    y = X[u1]
                    d1 = 3 if x == y else _onediff(V, L, x, y, isgal)
                    if dist <= 1 and d1 != 3:
                        one += d1 > 0
                        gal += d1 == 2
                    if dist == 0:
                        tot0 += 1
                        hit0 += d1 > 0
                    elif dist >= 3:
                        tot3 += 1
                        hit3 += d1 > 0
    if tot0 and hit3:
        R[16] = hit0 / tot0 / (hit3 / tot3)
    if one:
        R[17] = gal / one
    # island stability
    npairs = nb * (nb - 1) // 2
    H = np.empty((2, npairs))
    for par in range(2):
        D, ok, n2 = _vectors(X, LS, PL, V, L, N, B, par, 12, True)
        Z = np.zeros((nb, nb))
        for i in range(nb):
            for j in range(i + 1, nb):
                c = 0.0
                k = 0
                for x in range(BP[i], BP[i + 1]):
                    for y in range(BP[j], BP[j + 1]):
                        if ok[x] and ok[y]:
                            c += _cos(D, n2, x, y)
                            k += 1
                Z[i, j] = Z[j, i] = c / k if k else 0.0
        rm = np.zeros(nb)
        gm = 0.0
        for i in range(nb):
            c = 0.0
            for j in range(nb):
                if j != i:
                    c += Z[i, j]
            rm[i] = c / (nb - 1)
        for i in range(nb):
            gm += rm[i]
        gm /= nb
        k = 0
        for i in range(nb):
            for j in range(i + 1, nb):
                H[par, k] = Z[i, j] - rm[i] - rm[j] + gm
                k += 1
    mx = my = vx = vy = cxy = 0.0
    for k in range(npairs):
        mx += H[0, k]
        my += H[1, k]
    mx /= npairs
    my /= npairs
    for k in range(npairs):
        dx, dy = H[0, k] - mx, H[1, k] - my
        vx += dx * dx
        vy += dy * dy
        cxy += dx * dy
    R[18] = cxy / math.sqrt(vx * vy) if vx and vy else 0.0
    # spreads between bifolia
    vals = np.empty((4, nb))
    k = 0
    seen = np.zeros(nv, np.int64)
    stamp = 0
    for b in range(nb):
        t0, t1 = LS[PL[BP[b]]], LS[PL[BP[b + 1]]]
        n = t1 - t0
        if n < 60:
            continue
        vals[0, k] = _h2(V, L, X, t0, t1, N, B)
        c1 = 0
        for t in range(t0, t1):
            c1 += L[X[t]]
        vals[1, k] = c1 / n
        stamp += 1
        c1 = 0
        for t in range(t0, min(t1, t0 + 200)):
            if seen[X[t]] != stamp:
                seen[X[t]] = stamp
                c1 += 1
        vals[2, k] = c1 / min(n, 200)
        top = 0.0
        for p in range(BP[b], BP[b + 1]):
            a0, a1 = LS[PL[p]], LS[PL[p + 1]]
            if a1 - a0 >= 30:
                best = 0
                for t in range(a0, a1):
                    cnt[X[t]] = 0
                for t in range(a0, a1):
                    cnt[X[t]] += 1
                    best = max(best, cnt[X[t]])
                top = max(top, best / (a1 - a0))
        vals[3, k] = top
        k += 1
    for j in range(4):
        c = 0.0
        for i in range(k):
            c += vals[j, i]
        if k:
            c /= k
            SP[j, 0] = c
        if k > 1:
            q = 0.0
            for i in range(k):
                d = vals[j, i] - c
                q += d * d
            SP[j, 1] = math.sqrt(q / (k - 1))
    return R, SP


# ================================================================================================ Python side
class Fast:
    """One exemplar and one layout, ready to write and score. S is his voynich_scribe module (tables are read from it).
    const: None for his herbal A constants, or {'ls_weights', 'p_share'} as in g826.
    score: words of outside texts that will be measured (only their glyphs are used, to number them)."""

    def __init__(self, S, exemplar, layout, const=None, score=()):
        Q = S.Scribe
        self.S = S
        glyphs = {x for w in exemplar for x in w} | set(S.GALLOWS) | {x for g in Q.SIMILAR_GLYPHS for x in g}
        glyphs |= set(Q.PREFIX_GLYPHS) | set(Q.FINAL_GLYPHS) | set(Q.INSERTABLE_GALLOWS) | set(Q.E_FORMS)
        glyphs |= {x for w in score for x in w} | set(Q.LINE_START_GLYPHS) | {'ch', 'sh', 'q', 'o', 'k', 't', 'y', 'd', 'e', 'm', 'p', 'f', S.WORD_BOUNDARY}
        self.glyphs = sorted(glyphs)
        N = len(self.glyphs)
        c = self.code = {x: i for i, x in enumerate(self.glyphs)}
        flag = lambda xs: np.array([x in xs for x in self.glyphs])  # noqa: E731
        arr = lambda xs: np.array([c[x] for x in xs], np.int64)  # noqa: E731
        ref = Q(exemplar, dict(habit_strength=1.0, habit_half_life_lines=100.0, judge_power=1.0), random.Random(0))
        sim, nsim = np.zeros((N, 16), np.int64), np.zeros(N, np.int64)
        for a, opts in ref.similar_glyphs.items():
            nsim[c[a]] = len(opts)
            sim[c[a], :len(opts)] = arr(opts)
        self.N, self.B = N, c[S.WORD_BOUNDARY]
        self.isgal = flag(S.GALLOWS)
        self.p_share = 0.83 if const is None else const['p_share']
        lsw = Q.LINE_START_WEIGHTS if const is None else const['ls_weights']
        self.T = (N, self.B, self.isgal, sim, nsim, arr(Q.PREFIX_GLYPHS), flag(Q.PREFIX_GLYPHS),
                  np.array(ref.prefix_weights, float), arr(Q.FINAL_GLYPHS), flag(Q.FINAL_GLYPHS),
                  np.array([ref.final_weights[x] for x in Q.FINAL_GLYPHS], float), arr(Q.INSERTABLE_GALLOWS),
                  np.array(ref.insertable_gallows_weights, float), flag(Q.E_FORMS), arr(Q.E_FORMS),
                  *[c[x] for x in ('ch', 'sh', 'q', 'o', 'k', 't', 'y', 'd', 'e', 'm', 'p', 'f')],
                  arr(Q.LINE_START_GLYPHS), np.array(lsw, float))
        assert max(len(w) for w in exemplar) + 6 < W
        self.EX, self.EXL = self._encode(exemplar)
        lines, ps, pl, bp = [], [], [0], [0]
        for bf in layout:
            for pg in bf['pages']:
                for s, ln in pg['lines']:
                    assert len(ln) > 0
                    lines.append(len(ln))
                    ps.append(bool(s))
                pl.append(len(lines))
            bp.append(len(pl) - 1)
        self.LAY, self.LPS = np.array(lines, np.int64), np.array(ps)
        self.PL, self.BP = np.array(pl, np.int64), np.array(bp, np.int64)
        self.BL = self.PL[self.BP]
        self.LS = np.concatenate([[0], np.cumsum(self.LAY)]).astype(np.int64)

    def _encode(self, words):
        A, L = np.zeros((len(words), W), np.int64), np.zeros(len(words), np.int64)
        for i, w in enumerate(words):
            L[i] = len(w)
            A[i, :len(w)] = [self.code[x] for x in w]
        return A, L

    def write(self, params, seed):
        assert params.get('salience', 1.0) == 1.0, 'salience is not ported'
        P = np.array([float(params.get(k, 0.0)) if k.startswith('weight_') else float(params[k]) for k in PNAMES])
        assert P[18] + 6 < W
        return _write(*rng_state(random.Random(seed)), self.EX, self.EXL, self.LAY, self.LPS, self.BL, P, self.T,
                      float(self.p_share), 1.0 / 0.5 ** (1.0 / max(1.0, P[14].item())))   # LLVM rewrites 0.5 ** x

    def words(self, text):
        return [tuple(self.glyphs[x] for x in w[:n]) for w, n in zip(*text)]

    def metrics(self, text, state, shuffles):
        """(19 metrics, 4 x (mean, SD) spreads); state = rng_state(...) and is advanced in place."""
        return _metrics(state[0], state[1], text[0], text[1], self.LS, self.LPS, self.PL, self.BP, self.N, self.B,
                        self.isgal, self.code['p'], self.code['f'], shuffles)

    def candidate(self, params, seeds):
        """What his loss needs for one parameter set: the runs' metrics and spreads, with his seeding of the metrics."""
        state = rng_state(random.Random(seeds[0] * 7 + 1))
        r = [self.metrics(self.write(params, s), state, 4) for s in seeds]
        return np.array([x[0] for x in r]), np.array([x[1] for x in r])

    def loss(self, params, seeds, target, scale, stability):
        """His EvolutionarySearch.loss."""
        R, SP = self.candidate(params, seeds)
        n = len(seeds)
        mean = {}
        for j, k in enumerate(METRICS):
            s = 0
            for i in range(n):
                s += float(R[i, j])
            mean[k] = s / n
        dev = sum(((mean[k] - target[k]) / scale[k]) ** 2 for k in target if not math.isnan(mean[k]))
        avg = {k: (sum(float(x) for x in SP[:, j, 0]) / n, sum(float(x) for x in SP[:, j, 1]) / n)
               for j, k in enumerate(SPREADS)}
        return dev + self.S.Metrics.stability_penalty(avg, stability)
