#!/usr/bin/env python3
"""PHASE_789 library (v2, after the design audit). Two arms on paragraph text, lines after the paragraph's first
line, paragraphs with three or more such lines (as in PHASE_786 to 788).

Arm V  is the word overhead in the line above more or less often like the word below it than the rest of that line?
Arm X  is the line-start avoidance made with ordinary words, or with a glyph put in front of one?

Nothing here reads the manuscript at import.
"""
from __future__ import annotations

import itertools
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'PHASE_786_LINE_START_AVOIDANCE' / 'scripts'))
import ls786 as L6  # noqa: E402

units = L6.eva_units


def set_units(fn):
    """Unit function for the controls (single characters); the manuscript uses EVA units."""
    global units
    units = fn


PLAIN, DRESSED, OTHER = 0, 1, 2
CLS = ('plain', 'dressed', 'other')
MIN_V = 2            # a form is "an ordinary interior word" if the interior has it this many times
STATS = ('G', 'W', 'U')
ENUM_MAX = 8         # paragraphs up to this many lines: the count-matched null by full enumeration
CHAIN_SWEEPS = 20    # longer paragraphs: this many proposed swaps per line, from the given order


# ------------------------------------------------------------------ data
class Line(list):
    """A line's words. cut = number of words before the line's first drawing break (all of them if none)."""

    def __init__(self, words, cut=None):
        super().__init__(words)
        self.cut = len(self) if cut is None else cut


def cut_of(line):
    return getattr(line, 'cut', len(line))


def load_zl():
    """As ls786.load_zl, with each line a Line that knows where its first drawing break (<->) falls."""
    paras, meta, cur = [], {}, None
    for line in open(L6.ZL, encoding='utf-8'):
        m = re.match(r'<(f\w+)>\s+<!(.*)>', line)
        if m:
            g = lambda k: (re.search(r'\$%s=(\w)' % k, m.group(2)) or [None, '?'])[1]
            meta[m.group(1)] = {'lang': g('L'), 'sect': g('I'), 'hand': g('H')}
            cur = None
            continue
        m = re.match(r'<(f\w+)\.(\d+),([@+=*])(\w+)>\s+(.*)', line)
        if not m:
            continue
        pg, _, mark, typ, raw = m.groups()
        if not typ.startswith('P'):
            continue
        words = [w for w in re.split(r'[.,]', L6._clean(raw)) if w]
        if not words:
            continue
        i = raw.find('<->')
        cut = len([w for w in re.split(r'[.,]', L6._clean(raw[:i])) if w]) if i >= 0 else len(words)
        if mark == '@' or cur is None or '<%>' in raw:
            cur = dict(meta.get(pg, {}), page=pg, lines=[])
            paras.append(cur)
        cur['lines'].append(Line(words, min(cut, len(words))))
        if '<$>' in raw:
            cur = None
    return paras


def kept(paras, lang):
    """-> list of paragraphs, each the list of its lines after the first; >= 3 such lines."""
    return [[l if isinstance(l, Line) else Line(l) for l in p['lines'][1:]]
            for p in paras if p['lang'] == lang and len(p['lines']) - 1 >= 3]


def all_lines(paras, lang):
    return [l for p in paras if p['lang'] == lang for l in p['lines']]


def readable(w):
    return bool(w) and '@' not in w


def middle(line):
    """Words of a line that are neither its first nor its last (arm X's interior vocabulary)."""
    return line[1:-1]


def interior_vocab(lines):
    return Counter(w for l in lines for w in middle(l) if readable(w))


class Coder:
    """Integer codes for first unit, word and remainder (the word without its first unit). -1 = never equal."""

    def __init__(self):
        self.g, self.w, self.r, self.cache = {}, {}, {}, {}

    def __call__(self, word):
        c = self.cache.get(word)
        if c is None:
            if not readable(word):
                c = (-1, -1, -1, max(len(units(word)), 1) if word else 1)
            else:
                u = units(word)
                rem = ''.join(u[1:])
                c = (self.g.setdefault(u[0], len(self.g)), self.w.setdefault(word, len(self.w)),
                     self.r.setdefault(rem, len(self.r)) if rem else -1, len(u))
            self.cache[word] = c
        return c


# ------------------------------------------------------------------ arm V
def line_arrays(line, coder):
    c = np.array([coder(w) for w in line], dtype=np.int64).reshape(-1, 4)
    start = np.concatenate([[0], np.cumsum(c[:, 3] + 1)])       # start[k] = offset of word k; start[m] = line length
    return c[:, 0], c[:, 1], c[:, 2], start, cut_of(line)


def pair_matrices(par, coder):
    """par: list of lines. -> S (8, n, n): for upper line a and lower line b,
    [pairs overhead, same first unit, same word, same remainder with another first unit] and the same four for the
    pairs elsewhere (upper words two or more places from the overhead word).
    Usable words of a line: index 1 to cut - 2, where cut is the number of words before the line's first drawing
    break (so neither the first word, nor the last word before a break or the line end, nor anything after a break).
    A lower usable word enters if the upper word whose span (the word and the space after it) holds its start is
    usable."""
    n = len(par)
    S = np.zeros((8, n, n))
    arr = [line_arrays(l, coder) for l in par]
    lw_line, lw_g, lw_w, lw_r, lw_s = [], [], [], [], []
    for b, (g, w, r, st, cut) in enumerate(arr):
        for k in range(1, cut - 1):
            lw_line.append(b); lw_g.append(g[k]); lw_w.append(w[k]); lw_r.append(r[k]); lw_s.append(st[k])
    if not lw_line:
        return S
    lw_line, lw_g, lw_w, lw_r, lw_s = (np.array(x) for x in (lw_line, lw_g, lw_w, lw_r, lw_s))
    for a, (g, w, r, st, cut) in enumerate(arr):
        if cut < 3:
            continue
        ks = np.searchsorted(st, lw_s, side='right') - 1          # index of the upper word overhead
        ok = (ks >= 1) & (ks <= cut - 2) & (lw_line != a)
        if not ok.any():
            continue
        kk, lb, lg, lw, lr = ks[ok], lw_line[ok], lw_g[ok], lw_w[ok], lw_r[ok]
        eg = (g[kk] == lg) & (lg >= 0)
        ew = (w[kk] == lw) & (lw >= 0)
        eu = (r[kk] == lr) & (lr >= 0) & ~eg
        for i, v in enumerate((np.ones(len(kk)), eg, ew, eu)):
            S[i, a] += np.bincount(lb, weights=v.astype(float), minlength=n)
        idx = np.arange(1, cut - 1)
        far = np.abs(idx[None, :] - kk[:, None]) >= 2
        Eg = (g[idx][None, :] == lg[:, None]) & (lg[:, None] >= 0)
        Ew = (w[idx][None, :] == lw[:, None]) & (lw[:, None] >= 0)
        Eu = (r[idx][None, :] == lr[:, None]) & (lr[:, None] >= 0) & ~Eg
        for i, v in enumerate((far, Eg & far, Ew & far, Eu & far)):
            S[4 + i, a] += np.bincount(lb, weights=v.sum(1).astype(float), minlength=n)
    return S


def contrast_matrices(S):
    """-> C (6, n, n): for each relation, the overhead count O and its within-pair expectation
    E = (overhead pairs) x (matches overhead + matches elsewhere) / (pairs overhead + pairs elsewhere)."""
    tot = np.maximum(S[0] + S[4], 1)
    return np.array([x for i in range(3) for x in (S[1 + i], S[0] * (S[1 + i] + S[5 + i]) / tot)])


def perms(n, nperm, rng):
    return np.argsort(rng.random((nperm, n)), axis=1)


def two_sided(obs, null):
    m = null.mean()
    return float((np.sum(np.abs(null - m) >= abs(obs - m) - 1e-12) + 1) / (len(null) + 1))


def v_test(pars, rng, nperm, coder=None, mats=None):
    """Statistic for each of G, W, U: log((sum O + 0.5) / (sum E + 0.5)) over adjacent line pairs, O the matches
    overhead and E their within-pair expectation. Null: line order shuffled inside each paragraph. Two-sided.
    Descriptive: the pooled overhead and elsewhere rates against the shuffle."""
    coder = coder or Coder()
    mats = mats if mats is not None else [pair_matrices(p, coder) for p in pars]
    obs, null = np.zeros(8), np.zeros((8, nperm))
    cobs, cnull = np.zeros(6), np.zeros((6, nperm))
    for S in mats:
        n = S.shape[1]
        C = contrast_matrices(S)
        i = np.arange(n - 1)
        obs += S[:, i, i + 1].sum(1)
        cobs += C[:, i, i + 1].sum(1)
        P = perms(n, nperm, rng)
        null += S[:, P[:, :-1], P[:, 1:]].sum(2)
        cnull += C[:, P[:, :-1], P[:, 1:]].sum(2)
    res = {'pairs_overhead': float(obs[0]), 'pairs_elsewhere': float(obs[4])}
    for i, s in enumerate(STATS):
        lam = np.log((cobs[2 * i] + 0.5) / (cobs[2 * i + 1] + 0.5))
        nl = np.log((cnull[2 * i] + 0.5) / (cnull[2 * i + 1] + 0.5))
        o, e = obs[1 + i] / max(obs[0], 1), obs[5 + i] / max(obs[4], 1)
        no, ne = null[1 + i] / np.maximum(null[0], 1), null[5 + i] / np.maximum(null[4], 1)
        res[s] = {'overhead_count': float(obs[1 + i]), 'expected_within_pair': float(cobs[2 * i + 1]),
                  'log_ratio': float(lam), 'null_log_ratio': [float(nl.mean()), float(nl.std())],
                  'z': float((lam - nl.mean()) / max(nl.std(), 1e-12)), 'p': two_sided(lam, nl),
                  'overhead_null_count': float(null[1 + i].mean()),
                  'overhead_rate': float(o), 'elsewhere_rate': float(e),
                  'overhead_vs_shuffle': float(o / max(no.mean(), 1e-12)), 'elsewhere_vs_shuffle': float(e / max(ne.mean(), 1e-12))}
    return res


def profile(pars, rng, nperm, span=3):
    """Descriptive: for each displacement d (in words) of the upper word from the overhead word, the number of
    adjacent pairs, and of pairs with the same first unit, the same word, the same remainder; with shuffle means."""
    coder = Coder()
    D = 2 * span + 1
    obs = np.zeros((D, 4))
    null = np.zeros((D, 4, nperm))
    for par in pars:
        n = len(par)
        S = np.zeros((D, 4, n, n))
        arr = [line_arrays(l, coder) for l in par]
        for a, (g, w, r, st, cut) in enumerate(arr):
            for b, (g2, w2, r2, st2, cut2) in enumerate(arr):
                if a == b or cut < 3 or cut2 < 3:
                    continue
                k = np.arange(1, cut2 - 1)
                ks = np.searchsorted(st, st2[k], side='right') - 1
                for di, d in enumerate(range(-span, span + 1)):
                    j = ks + d
                    ok = (ks >= 1) & (ks <= cut - 2) & (j >= 1) & (j <= cut - 2)
                    if not ok.any():
                        continue
                    jj, kk = j[ok], k[ok]
                    eg = (g[jj] == g2[kk]) & (g2[kk] >= 0)
                    ew = (w[jj] == w2[kk]) & (w2[kk] >= 0)
                    eu = (r[jj] == r2[kk]) & (r2[kk] >= 0) & ~eg
                    S[di, :, a, b] = [ok.sum(), eg.sum(), ew.sum(), eu.sum()]
        i = np.arange(n - 1)
        obs += S[:, :, i, i + 1].sum(2)
        P = perms(n, nperm, rng)
        null += S[:, :, P[:, :-1], P[:, 1:]].sum(3)
    nm = null.mean(2)
    return {str(d): {'pairs': float(obs[di, 0]), 'G': [float(obs[di, 1]), float(nm[di, 1])], 'W': [float(obs[di, 2]), float(nm[di, 2])],
                     'U': [float(obs[di, 3]), float(nm[di, 3])]} for di, d in enumerate(range(-span, span + 1))}


# ------------------------------------------------------------------ arm X
def first_class(word, V):
    """plain: the word as it stands is an ordinary interior word. dressed: it is not, but it is one without its first
    unit. other: neither."""
    if not readable(word):
        return OTHER
    if V[word] >= MIN_V:
        return PLAIN
    u = units(word)
    return DRESSED if len(u) > 1 and V[''.join(u[1:])] >= MIN_V else OTHER


def x_arrays(par, V, gcode):
    """-> start code, second-unit code, class of the first word of each line (-1 = unreadable)."""
    st, se, cl = [], [], []
    for l in par:
        w = l[0] if l else ''
        if readable(w):
            u = units(w)
            st.append(gcode.setdefault(u[0], len(gcode)))
            se.append(gcode.setdefault(u[1], len(gcode)) if len(u) > 1 else -2)
        else:
            st.append(-1); se.append(-2)
        cl.append(first_class(w, V))
    return np.array(st), np.array(se), np.array(cl)


def x_counts(st, se, cl):
    """st, se, cl of shape (..., n) in line order -> [same all, same by class of the lower line (3), nested dressed,
    nested all, lower lines by class (3)] summed over adjacent pairs."""
    up, lo, lc, ls = st[..., :-1], st[..., 1:], cl[..., 1:], se[..., 1:]
    same = (up == lo) & (lo >= 0)
    nest = (ls == up) & (up >= 0)
    out = [same.sum(-1)] + [(same & (lc == c)).sum(-1) for c in range(3)]
    out += [(nest & (lc == DRESSED)).sum(-1), nest.sum(-1)] + [((lc == c) & (lo >= 0)).sum(-1) for c in range(3)]
    return np.array(out, dtype=float)


def _same(st, P):
    s = st[P]
    return ((s[..., 1:] == s[..., :-1]) & (s[..., 1:] >= 0)).sum(-1)


_ENUM = {}


def matched_perms(st, nperm, rng):
    """Line orders drawn uniformly among the orders that have the given order's number of equal-start adjacent
    pairs. Up to ENUM_MAX lines: from the full list of orders. Longer: nperm independent swap chains from the given
    order, a swap being kept only if it leaves the count as it was."""
    n = len(st)
    if n < 3:
        return np.tile(np.arange(n), (nperm, 1))
    c0 = _same(st, np.arange(n))
    if n <= ENUM_MAX:
        if n not in _ENUM:
            _ENUM[n] = np.array(list(itertools.permutations(range(n))), dtype=np.int64)
        ok = _ENUM[n][_same(st, _ENUM[n]) == c0]
        return ok[rng.integers(0, len(ok), nperm)]
    P = np.tile(np.arange(n), (nperm, 1))
    rows = np.arange(nperm)
    for _ in range(CHAIN_SWEEPS * n):
        i, j = rng.integers(0, n, nperm), rng.integers(0, n, nperm)
        Q = P.copy()
        Q[rows, i], Q[rows, j] = P[rows, j], P[rows, i]
        keep = _same(st, Q) == c0
        P[keep] = Q[keep]
    return P


def x_exact(st, cl, K=None):
    """Exact expectation, under shuffles of line order, of the same-start count with the lower line in each class;
    with K, by class and first unit (3, K)."""
    n = len(st)
    cnt = Counter(st[st >= 0].tolist())
    e = np.zeros(3) if K is None else np.zeros((3, K))
    for s, c in zip(st, cl):
        if s >= 0:
            if K is None:
                e[c] += (cnt[s] - 1) / n
            else:
                e[c, s] += (cnt[s] - 1) / n
    return e


def x_obs_by_unit(st, cl, K):
    o = np.zeros((3, K))
    for a in range(len(st) - 1):
        if st[a + 1] >= 0 and st[a] == st[a + 1]:
            o[cl[a + 1], st[a + 1]] += 1
    return o


def mh_log_ratio(O, E):
    """O, E of shape (3, K): dressed against plain, stratified by the lower line's first unit."""
    T = E[DRESSED] + E[PLAIN]
    ok = T > 0
    num = np.sum(O[DRESSED][ok] * E[PLAIN][ok] / T[ok])
    den = np.sum(O[PLAIN][ok] * E[DRESSED][ok] / T[ok])
    return float(np.log((num + 0.25) / (den + 0.25)))


def x_test(pars, V, rng, nperm, nboot, nmatch=None):
    """X2: same-start adjacent pairs by the class of the lower line, against shuffles of line order.
    X3: nested pairs (the lower first word is dressed and its second unit is the first unit of the line above),
    against orders that keep each paragraph's number of same-start pairs."""
    nmatch = nmatch or nperm
    gcode = {}
    arrs = [x_arrays(p, V, gcode) for p in pars]
    K = len(gcode)
    obs = np.zeros(9)
    null = np.zeros((9, nperm))
    mnull = np.zeros((2, nmatch))
    po, pe, PO, PE = [], [], [], []
    for st, se, cl in arrs:
        o = x_counts(st, se, cl)
        obs += o
        P = perms(len(st), nperm, rng)
        null += x_counts(st[P], se[P], cl[P])
        Q = matched_perms(st, nmatch, rng)
        mnull += x_counts(st[Q], se[Q], cl[Q])[4:6]
        po.append(o[1:4]); pe.append(x_exact(st, cl))
        PO.append(x_obs_by_unit(st, cl, K)); PE.append(x_exact(st, cl, K))
    po, pe, PO, PE = np.array(po), np.array(pe), np.array(PO), np.array(PE)
    res = {'pairs': int(sum(len(a[0]) - 1 for a in arrs)), 'same': float(obs[0]), 'same_null': float(null[0].mean()),
           'ratio': float(obs[0] / null[0].mean()), 'deficit': float(null[0].mean() - obs[0]),
           'first_words_by_class': {CLS[c]: int(sum((a[2] == c).sum() for a in arrs)) for c in range(3)}}
    for c in range(3):
        nl = null[1 + c]
        res[CLS[c]] = {'lower_lines': float(obs[6 + c]), 'same': float(obs[1 + c]), 'null': [float(nl.mean()), float(nl.std())],
                       'exact': float(pe[:, c].sum()), 'ratio': float(obs[1 + c] / max(nl.mean(), 1e-12)),
                       'p_low': float((np.sum(nl <= obs[1 + c]) + 1) / (nperm + 1))}
    idx = rng.integers(0, len(po), (nboot, len(po)))
    bo, be = po[idx].sum(1), pe[idx].sum(1)                           # (nboot, 3)
    for c in range(3):
        r = bo[:, c] / np.maximum(be[:, c], 1e-12)
        res[CLS[c]]['ci'] = [float(np.percentile(r, 2.5)), float(np.percentile(r, 97.5))]
    d = np.array([mh_log_ratio(PO[ix].sum(0), PE[ix].sum(0)) for ix in idx])
    res['dressed_minus_plain'] = {'log_ratio': mh_log_ratio(PO.sum(0), PE.sum(0)),
                                  'ci': [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))],
                                  'unstratified': float(np.log((po[:, DRESSED].sum() + 0.5) / (pe[:, DRESSED].sum() + 0.5))
                                                        - np.log((po[:, PLAIN].sum() + 0.5) / (pe[:, PLAIN].sum() + 0.5)))}
    for k, (name, i) in enumerate((('nested_dressed', 4), ('nested_all', 5))):
        nl, sh = mnull[k], null[i]
        ex = obs[i] - nl.mean()
        res[name] = {'count': float(obs[i]), 'null': [float(nl.mean()), float(nl.std())], 'excess': float(ex),
                     'p_high': float((np.sum(nl >= obs[i]) + 1) / (nmatch + 1)),
                     'share_of_deficit': float(ex / res['deficit']) if res['deficit'] >= 10 else float('nan'),
                     'shuffle_null': [float(sh.mean()), float(sh.std())],
                     'p_high_shuffle': float((np.sum(sh >= obs[i]) + 1) / (nperm + 1))}
    return res


def x_baseline(pars, lines, V):
    """Descriptive: share of first words in each class, and the same for middle words (each word judged against the
    interior without itself), reweighted to the first words' first units."""
    fw = [l[0] for p in pars for l in p if l and readable(l[0])]
    fc = Counter(first_class(w, V) for w in fw)
    fg = Counter(units(w)[0] for w in fw)
    by = {}
    for l in lines:
        for w in middle(l):
            if not readable(w):
                continue
            V[w] -= 1
            c = first_class(w, V)
            V[w] += 1
            by.setdefault(units(w)[0], Counter())[c] += 1
    tot, mid = 0.0, np.zeros(3)
    for g, n in fg.items():
        if g in by and sum(by[g].values()) >= 20:
            m = sum(by[g].values())
            mid += n * np.array([by[g][c] / m for c in range(3)])
            tot += n
    return {'first_words': len(fw), 'first': {CLS[c]: fc[c] / len(fw) for c in range(3)},
            'middle_reweighted': {CLS[c]: float(mid[c] / tot) for c in range(3)}, 'weight_covered': float(tot / len(fw)),
            'dressed_by_first_unit': {g: [sum(1 for w in fw if units(w)[0] == g and first_class(w, V) == DRESSED), n]
                                      for g, n in fg.most_common(12)}}


def length_lag1(pars):
    """Descriptive: correlation of the word counts of adjacent lines, paragraph means removed."""
    x, y = [], []
    for p in pars:
        m = np.array([len(l) for l in p], dtype=float)
        m -= m.mean()
        x.extend(m[:-1]); y.extend(m[1:])
    return float(np.corrcoef(x, y)[0, 1])


# ------------------------------------------------------------------ constructed worlds (calibration and smoke only)
def shuffled(pars, rng):
    return [[Line(p[i], cut_of(p[i])) for i in rng.permutation(len(p))] for p in pars]


def metropolis(n, M, beta, rng, sweeps=30):
    """A line order drawn with weight exp(beta * sum of M[upper, lower] over adjacent lines)."""
    o = rng.permutation(n)
    if n < 2:
        return o

    def loc(i):
        e = 0.0
        if i > 0:
            e += M[o[i - 1], o[i]]
        if i < n - 1:
            e += M[o[i], o[i + 1]]
        return e
    for _ in range(sweeps * n):
        i, j = rng.integers(0, n, 2)
        if i == j:
            continue
        if abs(i - j) == 1:
            lo_, hi_ = min(i, j), max(i, j)
            before = (M[o[lo_ - 1], o[lo_]] if lo_ > 0 else 0) + M[o[lo_], o[hi_]] + (M[o[hi_], o[hi_ + 1]] if hi_ < n - 1 else 0)
            o[i], o[j] = o[j], o[i]
            after = (M[o[lo_ - 1], o[lo_]] if lo_ > 0 else 0) + M[o[lo_], o[hi_]] + (M[o[hi_], o[hi_ + 1]] if hi_ < n - 1 else 0)
        else:
            before = loc(i) + loc(j)
            o[i], o[j] = o[j], o[i]
            after = loc(i) + loc(j)
        if after < before and rng.random() >= np.exp(beta * (after - before)):
            o[i], o[j] = o[j], o[i]
    return o


def world_drift(pars, mats, beta, rng):
    """Adjacent lines made alike without regard to where in the line the like words sit."""
    out = []
    for p, S in zip(pars, mats):
        M = (S[2] + S[6] + S[3] + S[7] + 0.2 * (S[1] + S[5])) / np.maximum(S[0] + S[4], 1)
        out.append([Line(p[i], cut_of(p[i])) for i in metropolis(len(p), M * 10, beta, rng)])
    return out


def _overhead(upper, lower, coder):
    """For each usable word k of `lower`: the index of the usable word of `upper` overhead, or -1."""
    su = line_arrays(upper, coder)[3] if upper else np.array([0])
    sl = line_arrays(lower, coder)[3]
    cu = cut_of(upper)
    res = {}
    for k in range(1, cut_of(lower) - 1):
        j = int(np.searchsorted(su, sl[k], side='right') - 1)
        res[k] = j if 1 <= j <= cu - 2 else -1
    return res


def world_echo(pars, kind, p, rng, coder, glyphs=None):
    """On shuffled line order, top to bottom: a usable word becomes, with probability p,
    copy: the word overhead;  under: the word overhead with another first unit;  first: a word of the paragraph with
    the first unit of the word overhead;  avoid (only where the first units agree): a word of the paragraph with
    another first unit."""
    out = []
    for par in shuffled(pars, rng):
        pool = [w for l in par for w in middle(l) if readable(w)]
        by = {}
        for w in pool:
            by.setdefault(units(w)[0], []).append(w)
        for a in range(len(par) - 1):
            up, lo = par[a], par[a + 1]
            for k, j in _overhead(up, lo, coder).items():
                if j < 0 or not readable(up[j]) or not readable(lo[k]):
                    continue
                gu, gl = units(up[j])[0], units(lo[k])[0]
                if kind == 'avoid':
                    if gu == gl and rng.random() < p:
                        c = [w for w in pool if units(w)[0] != gu]
                        if c:
                            lo[k] = c[rng.integers(len(c))]
                elif rng.random() < p:
                    if kind == 'copy':
                        lo[k] = up[j]
                    elif kind == 'under':
                        u = units(up[j])
                        if len(u) > 1:
                            c = [g for g in glyphs if g != u[0]]
                            lo[k] = c[rng.integers(len(c))] + ''.join(u[1:])
                    elif kind == 'first' and by.get(gu):
                        lo[k] = by[gu][rng.integers(len(by[gu]))]
        out.append(par)
    return out


def world_choice(pars, beta, rng):
    """The avoidance made by the order of whole lines: first words are untouched."""
    out = []
    for p in pars:
        st = np.array([hash(units(l[0])[0]) if l and readable(l[0]) else -i - 1 for i, l in enumerate(p)])
        M = -(st[:, None] == st[None, :]).astype(float)
        out.append([Line(p[i], cut_of(p[i])) for i in metropolis(len(p), M, beta, rng)])
    return out


def world_clash(pars, q, rng, dress):
    """Shuffled order; where a line would start like the line above (as that line now stands), with probability q a
    glyph is put in front of its first word (drawn from `dress`, never the glyph of the line above).
    -> world, number of words dressed."""
    names, w = zip(*dress.items())
    w = np.array(w, dtype=float)
    out, ev = [], 0
    for par in shuffled(pars, rng):
        for a in range(len(par) - 1):
            up, lo = par[a][0], par[a + 1][0]
            if readable(up) and readable(lo) and units(up)[0] == units(lo)[0] and rng.random() < q:
                pr = np.where(np.array(names) == units(up)[0], 0.0, w)
                par[a + 1][0] = names[rng.choice(len(names), p=pr / pr.sum())] + lo
                ev += 1
        out.append(par)
    return out, ev


def world_redress(pars, q, rng, dress, V):
    """Shuffled order; a first word that is dressed has, with probability q, its first unit drawn again from `dress`
    without the glyph of the line above (the result may be an ordinary word). -> world, number of words redrawn."""
    names, w = zip(*dress.items())
    w = np.array(w, dtype=float)
    out, ev = [], 0
    for par in shuffled(pars, rng):
        for a in range(len(par) - 1):
            up, lo = par[a][0], par[a + 1][0]
            if readable(up) and first_class(lo, V) == DRESSED and rng.random() < q:
                pr = np.where(np.array(names) == units(up)[0], 0.0, w)
                par[a + 1][0] = names[rng.choice(len(names), p=pr / pr.sum())] + ''.join(units(lo)[1:])
                ev += 1
        out.append(par)
    return out, ev


def dress_weights(pars, V):
    """First units of the dressed first words, with their counts."""
    c = Counter(units(l[0])[0] for p in pars for l in p if l and first_class(l[0], V) == DRESSED)
    return {g: n for g, n in c.items() if n >= 5}
