#!/usr/bin/env python3
"""PHASE_787 core (v2): what trace does the PHASE_786 avoidance leave at the line start?

  break placement   the avoided start sits one word away: second in the lower line (Q2, confirmatory) or third (Q3);
                    last in the upper line (Q1, descriptive only: no clean baseline exists for line-final words);
  K                 neighbouring first words are more, or less, alike underneath their first glyph than chance;
  nesting           a glyph stands before something that begins like the neighbouring line's start.
Nothing is run at import. Loaders and glyph units come from PHASE_786.
"""
from __future__ import annotations

import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'PHASE_786_LINE_START_AVOIDANCE' / 'scripts'))
import ls786 as L6  # noqa: E402

units = L6.eva_units


def u1(w):
    """First unit of a word; None for an empty word or a rare/unreadable first glyph."""
    if not w:
        return None
    x = units(w)[0]
    return None if x == '@' else x


def u2(w):
    if not w:
        return None
    u = units(w)
    return u[1] if len(u) > 1 and u[1] != '@' else None


def kept_lines(p):
    """Lines of a paragraph without its first line (as in PHASE_786)."""
    return p['lines'][1:]


def kept_paras(paras):
    return [kept_lines(p) for p in paras if len(kept_lines(p)) >= 3]


# ---------------------------------------------------------------- break placement: R, Q2, Q3 (additive by paragraph)
def break_parts(paras):
    """Per paragraph (three kept lines or more), exact under shuffles of line order inside the paragraph:
      R   pairs of adjacent lines with the same start:           observed, expected
      Qk  word k of the lower line begins with the upper start:  observed, expected  (k = 2, 3)
      Bk  what the avoidance alone induces in Qk: the same sums with the indicator replaced by
          P(word k's glyph = upper start | lower line's own start), estimated without the paragraph.
    Expected = (1/n) * sum over ordered pairs of different lines."""
    P = kept_paras(paras)
    rows = [[(u1(ws[0]), u1(ws[1]) if len(ws) > 1 else None, u1(ws[2]) if len(ws) > 2 else None) for ws in ls] for ls in P]
    C = {2: defaultdict(Counter), 3: defaultdict(Counter)}
    Cp = [{2: defaultdict(Counter), 3: defaultdict(Counter)} for _ in rows]
    for k, r in enumerate(rows):
        for s, t2, t3 in r:
            for pos, t in ((2, t2), (3, t3)):
                if s is not None and t is not None:
                    C[pos][s][t] += 1
                    Cp[k][pos][s][t] += 1
    out = []
    for k, r in enumerate(rows):
        n = len(r)

        def prob(pos, g, h):
            """P(word pos begins with g | the line starts with h), this paragraph left out."""
            if g is None or h is None:
                return 0.0
            den = sum(C[pos][h].values()) - sum(Cp[k][pos][h].values())
            return (C[pos][h][g] - Cp[k][pos][h][g]) / den if den > 0 else 0.0
        v = np.zeros(10)
        for i in range(n):
            for j in range(n):
                if i == j:
                    continue
                sa, (sb, t2, t3) = r[i][0], r[j]
                adj = 1.0 if j == i + 1 else 0.0
                w = 1.0 / n
                x = (float(sa is not None and sa == sb), float(sa is not None and sa == t2),
                     float(sa is not None and sa == t3), prob(2, sa, sb) if t2 is not None else 0.0,
                     prob(3, sa, sb) if t3 is not None else 0.0)
                for q, val in enumerate(x):
                    v[2 * q] += adj * val
                    v[2 * q + 1] += w * val
        out.append(v)
    return np.array(out)       # columns: R obs, exp; Q2 obs, exp; Q3 obs, exp; B2 obs, exp; B3 obs, exp


def break_summary(parts, rng=None, nboot=2000):
    """Deficit = R expected - R observed. Corrected excess of Qk = (Qk obs - exp) - (Bk obs - exp).
    Share k = corrected excess / deficit, with a 95% interval from resampling paragraphs."""
    def calc(S):
        deficit = S[1] - S[0]
        out = {'pairs_same_start': S[0], 'expected': S[1], 'deficit': deficit}
        for name, a, b in (('Q2', 2, 6), ('Q3', 4, 8)):
            raw, ind = S[a] - S[a + 1], S[b] - S[b + 1]
            out[name] = {'obs': S[a], 'expected': S[a + 1], 'raw_excess': raw, 'induced': ind, 'excess': raw - ind,
                         'share': (raw - ind) / deficit if deficit > 0 else float('nan')}
        return out
    res = calc(parts.sum(0))
    if rng is not None:
        n = len(parts)
        boot = {'Q2': [], 'Q3': []}
        for _ in range(nboot):
            c = calc(parts[rng.integers(n, size=n)].sum(0))
            for q in boot:
                boot[q].append(c[q]['share'])
        for q in boot:
            a = np.array(boot[q])
            a = a[np.isfinite(a)]
            res[q]['resamples_without_deficit'] = int(nboot - len(a))
            res[q]['ci_low'], res[q]['ci_high'] = ((float(np.quantile(a, 0.025)), float(np.quantile(a, 0.975)))
                                                   if len(a) else (float('nan'), float('nan')))
    return res


# ---------------------------------------------------------------- Q1 (descriptive): a word squeezed onto the line above
MIN_WORDS = 5


def squeeze_summary(paras, rng, nboot=2000):
    """Lines of at least MIN_WORDS words in paragraphs of three kept lines or more.
    d = (last word like own start - last word like a neighbouring line's start)
        - (interior words 3..n-1 like own start - like a neighbouring line's start).
    Reported for lines with a line below them (which could have taken a squeezed word) and for the paragraph's last
    lines (which could not). Descriptive: a difference between how line-final and interior words echo their own
    line's start moves d with no squeezing at all."""
    rows = []
    for k, ls in enumerate(kept_paras(paras)):
        st = [u1(ws[0]) for ws in ls]
        for i, ws in enumerate(ls):
            if len(ws) < MIN_WORDS or st[i] is None:
                continue
            nb = [st[j] for j in (i - 1, i + 1) if 0 <= j < len(ls) and st[j] is not None]
            last = u1(ws[-1])
            inner = [x for x in (u1(w) for w in ws[2:-1]) if x is not None]
            if not nb or last is None or not inner:
                continue
            d = (float(last == st[i]) - float(np.mean([last == s for s in nb]))) - \
                (float(np.mean([x == st[i] for x in inner])) - float(np.mean([x == s for x in inner for s in nb])))
            rows.append((k, i == len(ls) - 1, d, float(last == st[i]), float(np.mean([x == st[i] for x in inner]))))
    R = np.array(rows)
    out = {}
    for name, m in (('with_line_below', R[:, 1] == 0), ('paragraph_last', R[:, 1] == 1)):
        d, par = R[m, 2], R[m, 0].astype(int)
        ids = np.unique(par)
        sums = np.array([d[par == k].sum() for k in ids])
        boot = np.array([sums[rng.integers(len(ids), size=len(ids))].sum() for _ in range(nboot)])
        out[name] = {'lines': int(m.sum()), 'excess_lines': float(d.sum()), 'ci_low': float(np.quantile(boot, 0.025)),
                     'ci_high': float(np.quantile(boot, 0.975)), 'last_like_own_start': float(R[m, 3].mean()),
                     'interior_like_own_start': float(R[m, 4].mean())}
    return out


# ---------------------------------------------------------------- K and nesting under the same-start exchange null
def _lev(a, b):
    if a == b:
        return 0
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1]


def _sim(a, b):
    m = max(len(a), len(b))
    return 1.0 - _lev(a, b) / m if m else 0.0


def kin(wa, wb, cache={}):
    """Likeness of two words allowing one leading unit to be ignored on either or both:
    the largest of sim(rest, rest), sim(whole, rest), sim(rest, whole)."""
    key = (wa, wb) if wa <= wb else (wb, wa)
    if key not in cache:
        a, b = tuple(units(wa)), tuple(units(wb))
        cache[key] = max(_sim(a[1:], b[1:]), _sim(a, b[1:]), _sim(a[1:], b))
    return cache[key]


def word_blocks(paras, pos=0):
    """Per paragraph: word `pos` (0 = first word) of every kept line where it exists, has a labelled first unit and
    at least two units; its line index, its first unit, the kin matrix and the nesting matrix
    M[x, j] = 1 if the second unit of word x equals the first unit of the word at line j."""
    out = []
    for ls in kept_paras(paras):
        sel = [(i, ws[pos]) for i, ws in enumerate(ls) if len(ws) > pos and u1(ws[pos]) is not None and len(units(ws[pos])) >= 2]
        if len(sel) < 3:
            continue
        ws = [w for _, w in sel]
        n = len(ws)
        K = np.zeros((n, n))
        for i in range(n):
            for j in range(i + 1, n):
                K[i, j] = K[j, i] = kin(ws[i], ws[j])
        lab = [u1(w) for w in ws]
        M = np.array([[float(u2(ws[x]) is not None and u2(ws[x]) == lab[j]) for j in range(n)] for x in range(n)])
        out.append({'lab': np.array(lab, dtype=object), 'K': K, 'M': M, 'pos': np.array([i for i, _ in sel])})
    return out


def exchange_test(blocks, rng, nperm=5000):
    """Null: every line keeps its first glyph; the words are exchanged among the lines of the paragraph that share
    that glyph. Two statistics on the same exchanges:
      K        mean kin of words one line apart minus mean kin two lines apart (two-sided);
      nesting  adjacent pairs in which the second unit of one word equals the first unit of the other, counted in
               both directions (one-sided, high)."""
    pre = []
    for b in blocks:
        pos = b['pos']
        d = np.abs(pos[:, None] - pos[None, :])
        i1, j1 = np.where(np.triu(d == 1))
        i2, j2 = np.where(np.triu(d == 2))
        groups = [np.where(b['lab'] == g)[0] for g in set(b['lab'])]
        pre.append((b['K'], b['M'], i1, j1, i2, j2, [g for g in groups if len(g) > 1], len(pos)))
    n1 = sum(len(x[2]) for x in pre)
    n2 = sum(len(x[4]) for x in pre)

    def stat(perms):
        s1 = s2 = nest = 0.0
        for (K, M, i1, j1, i2, j2, _, _), q in zip(pre, perms):
            s1 += K[q[i1], q[j1]].sum()
            s2 += K[q[i2], q[j2]].sum()
            nest += M[q[i1], j1].sum() + M[q[j1], i1].sum()
        return s1 / n1 - s2 / n2, nest, s1 / n1, s2 / n2

    def draw():
        out = []
        for x in pre:
            q = np.arange(x[7])
            for g in x[6]:
                q[g] = g[rng.permutation(len(g))]
            out.append(q)
        return out
    obs = stat([np.arange(x[7]) for x in pre])
    null = np.array([stat(draw())[:2] for _ in range(nperm)])
    mu, sd = null.mean(0), null.std(0)
    pl = (np.sum(null[:, 0] <= obs[0]) + 1) / (nperm + 1)
    ph = (np.sum(null[:, 0] >= obs[0]) + 1) / (nperm + 1)
    return {'K': {'stat': float(obs[0]), 'mean_kin_lag1': float(obs[2]), 'mean_kin_lag2': float(obs[3]),
                  'null_mean': float(mu[0]), 'null_sd': float(sd[0]), 'z': float((obs[0] - mu[0]) / sd[0]) if sd[0] else 0.0,
                  'p_two_sided': float(min(1.0, 2 * min(pl, ph)))},
            'nesting': {'obs': float(obs[1]), 'null_mean': float(mu[1]), 'null_sd': float(sd[1]),
                        'z': float((obs[1] - mu[1]) / sd[1]) if sd[1] else 0.0,
                        'p_high': float((np.sum(null[:, 1] >= obs[1]) + 1) / (nperm + 1))},
            'pairs_lag1': int(n1), 'pairs_lag2': int(n2), 'lines': int(sum(x[7] for x in pre)),
            'lines_in_exchange_groups': int(sum(len(g) for x in pre for g in x[6]))}
