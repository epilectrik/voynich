#!/usr/bin/env python3
"""PHASE_787 design audit: is Q2 (and Q3) biased by the avoidance itself, with no break placement?

Real data enter only as (i) the start sequence (R, known) and (ii) the WITHIN-line table
T[h][g] = P(first unit of word 2 = g | first unit of word 1 = h), pooled over the language. No cross-line count of
word 2 against the line above is taken on real words.

Part 1 (analytic): expected Q2 under 'no break placement' given the real start sequence and T, minus the exact
line-order-shuffle expectation. Same for word 3.
Part 2 (break-shifted corpus, as cal787): avoidance created by (a) reordering lines (no break moved) and (b) the early
break rule at a rate that matches the real deficit; Q2 excess under the line-order shuffle and under a start-fixed
exchange null (whole lines exchanged among same-start lines of the paragraph).
"""
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import ls787 as L  # noqa: E402


def table(ps, pos):
    T = defaultdict(Counter)
    for p in ps:
        for ws in L.kept_lines(p):
            h = L.u1(ws[0])
            g = L.u1(ws[pos]) if len(ws) > pos else None
            if h is not None:
                T[h][g] += 1
    return {h: {g: c / sum(cnt.values()) for g, c in cnt.items()} for h, cnt in T.items()}


def analytic(ps, pos):
    T = table(ps, pos)
    e_obs = e_null = 0.0
    for p in ps:
        ls = L.kept_lines(p)
        n = len(ls)
        if n < 3:
            continue
        st = [L.u1(ws[0]) for ws in ls]
        has = [len(ws) > pos for ws in ls]
        f = lambda x, y: T[st[y]].get(st[x], 0.0) if (st[x] is not None and st[y] is not None and has[y]) else 0.0
        e_obs += sum(f(i, i + 1) for i in range(n - 1))
        e_null += sum(f(x, y) for x in range(n) for y in range(n) if x != y) / n
    return e_obs, e_null


def exch_cross(paras, rng, pos, nperm=300):
    """Q2-type count against a null that keeps every start in place and exchanges whole lines among same-start lines."""
    pre = []
    for p in paras:
        ls = L.kept_lines(p)
        if len(ls) < 3:
            continue
        a = np.array([hash(L.u1(ws[0])) if L.u1(ws[0]) is not None else -1 for ws in ls])
        b = np.array([hash(L.u1(ws[pos])) if (len(ws) > pos and L.u1(ws[pos]) is not None) else -2 for ws in ls])
        groups = [np.where(a == g)[0] for g in set(a.tolist()) if g != -1]
        groups = [g for g in groups if len(g) > 1]
        pre.append((a, b, groups))

    def cnt(qs):
        return sum(int(np.sum(a[:-1] == b[q][1:])) for (a, b, _), q in zip(pre, qs))
    obs = cnt([np.arange(len(a)) for a, _, _ in pre])
    null = []
    for _ in range(nperm):
        qs = []
        for a, _, groups in pre:
            q = np.arange(len(a))
            for g in groups:
                q[g] = g[rng.permutation(len(g))]
            qs.append(q)
        null.append(cnt(qs))
    null = np.array(null)
    return obs - null.mean(), (obs - null.mean()) / null.std()


def shift(ps, rng):
    out = []
    for p in ps:
        stream = [w for ws in p['lines'] for w in ws]
        k = int(rng.integers(1, 4))
        stream = stream[k:] + stream[:k]
        lines, i = [], 0
        for ws in p['lines']:
            lines.append(stream[i:i + len(ws)])
            i += len(ws)
        out.append({'lines': lines})
    return out


def reorder(paras, rng, pi):
    """Avoidance by line order: where kept line i repeats the start above, with prob pi swap it with a later line."""
    for p in paras:
        ls = p['lines']
        for i in range(2, len(ls)):
            sa = L.u1(ls[i - 1][0])
            if sa is None or L.u1(ls[i][0]) != sa or rng.random() >= pi:
                continue
            cand = [j for j in range(i + 1, len(ls)) if L.u1(ls[j][0]) != sa]
            if cand:
                j = int(rng.choice(cand))
                ls[i], ls[j] = ls[j], ls[i]
    return paras


def early(paras, rng, pi):
    for p in paras:
        ls = p['lines']
        for i in range(2, len(ls)):
            a, b = ls[i - 1], ls[i]
            sa = L.u1(a[0]) if a else None
            if sa is None or not b or L.u1(b[0]) != sa or rng.random() >= pi:
                continue
            if len(a) > 3 and L.u1(a[-1]) != sa:
                b.insert(0, a.pop())
    return paras


def main():
    zl = L.L6.load_zl()
    for lang in 'AB':
        ps = [p for p in zl if p['lang'] == lang]
        for pos in (1, 2):
            o, n = analytic(ps, pos)
            print(f'{lang} word {pos + 1}: expected count given real starts and within-line table {o:.1f}, '
                  f'shuffle expectation {n:.1f}, induced excess {o - n:+.1f}', flush=True)
    rng = np.random.default_rng(78799)
    for lang, pi_r, pi_e in (('A', 0.75, 0.75), ('B', 0.45, 0.45)):
        ps0 = [p for p in zl if p['lang'] == lang]
        for name, fn, pi in (('reorder', reorder, pi_r), ('early', early, pi_e)):
            rows = []
            for rep in range(6):
                ps = shift(ps0, rng)
                ps = fn(ps, rng, pi)
                r = L.cross_test(ps, rng, 0, 300)
                q2 = L.cross_test(ps, rng, 1, 300)
                q3 = L.cross_test(ps, rng, 2, 300)
                e2, z2 = exch_cross(ps, rng, 1)
                e3, z3 = exch_cross(ps, rng, 2)
                rows.append((r['ratio'], -r['excess'], q2['excess'], q2['z'], e2, z2, q3['excess'], e3))
            m = np.array(rows)
            print(f'{lang} {name}: ratio {m[:, 0].mean():.2f} deficit {m[:, 1].mean():.1f} | Q2 shuffle excess '
                  f'{m[:, 2].mean():+.1f} (z {m[:, 3].mean():+.2f}, share {np.mean(m[:, 2] / m[:, 1]):+.2f}) | '
                  f'Q2 exchange excess {m[:, 4].mean():+.1f} (z {m[:, 5].mean():+.2f}, share {np.mean(m[:, 4] / m[:, 1]):+.2f}) | '
                  f'Q3 shuffle {m[:, 6].mean():+.1f} exchange {m[:, 7].mean():+.1f}', flush=True)


if __name__ == '__main__':
    main()
