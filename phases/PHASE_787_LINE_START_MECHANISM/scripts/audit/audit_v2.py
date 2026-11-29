#!/usr/bin/env python3
"""PHASE_787 confirmation pass (v2). No Q1, Q2, Q3, K or nesting on real words.

(a) break_parts expectations against brute-force line-order shuffles on a SYNTHETIC corpus (all 10 columns).
(b) Real data, induced terms only (start sequence + within-line table, as the v1 audit): B2, B3 with the
    probability zeroed when the lower line has no labelled word k, against the code as written; lines lacking it.
(c) Break-shifted corpus (cal787 construction): f = 0 cells with the paragraph bootstrap, to compare the bootstrap
    interval with the cell spread and count lower bounds > 0 and > the calibrated f = 0 mean.
(d) Exchange-null nesting, direction check on a tiny constructed block.
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import ls787 as L  # noqa: E402
import cal787 as C  # noqa: E402


def synth(rng, npar=40):
    G = ['q', 'o', 'ch', 'd', 's', 'y']
    out = []
    for _ in range(npar):
        lines = []
        for _ in range(int(rng.integers(4, 8))):
            n = int(rng.integers(1, 6))
            ws = []
            for k in range(n):
                g = G[int(rng.integers(len(G)))] if (k == 0 or rng.random() < 0.7) else '@'
                ws.append(g + 'ke')
            if rng.random() < 0.1:
                ws[0] = '@ke'
            lines.append(ws)
        out.append({'lines': lines})
    return out


def brute(paras, rng, nsh=4000):
    obs = L.break_parts(paras)
    acc = np.zeros(obs.shape[1])
    for _ in range(nsh):
        sh = []
        for p in paras:
            ls = p['lines']
            kept = ls[1:]
            perm = rng.permutation(len(kept))
            sh.append({'lines': [ls[0]] + [kept[i] for i in perm]})
        acc += L.break_parts(sh).sum(0)
    acc /= nsh
    s = obs.sum(0)
    print('(a) exact expectation vs brute-force shuffle mean of the observed column:')
    for q, name in enumerate(('R', 'Q2', 'Q3', 'B2', 'B3')):
        print(f'    {name}: exact {s[2 * q + 1]:.3f}  shuffle mean {acc[2 * q]:.3f}')


def induced_variants(ps):
    P = L.kept_paras(ps)
    parts = L.break_parts(ps)
    # rebuild with zeroing where the lower line lacks a labelled word k
    rows = [[(L.u1(ws[0]), L.u1(ws[1]) if len(ws) > 1 else None, L.u1(ws[2]) if len(ws) > 2 else None) for ws in ls] for ls in P]
    from collections import Counter, defaultdict
    Cc = {2: defaultdict(Counter), 3: defaultdict(Counter)}
    Cp = [{2: defaultdict(Counter), 3: defaultdict(Counter)} for _ in rows]
    lack = {2: 0, 3: 0}
    for k, r in enumerate(rows):
        for s, t2, t3 in r:
            for pos, t in ((2, t2), (3, t3)):
                if t is None:
                    lack[pos] += 1
                if s is not None and t is not None:
                    Cc[pos][s][t] += 1
                    Cp[k][pos][s][t] += 1
    tot = {2: 0.0, 3: 0.0}
    for k, r in enumerate(rows):
        n = len(r)
        for i in range(n):
            for j in range(n):
                if i == j:
                    continue
                sa, (sb, t2, t3) = r[i][0], r[j]
                for pos, t in ((2, t2), (3, t3)):
                    if sa is None or sb is None or t is None:
                        continue
                    den = sum(Cc[pos][sb].values()) - sum(Cp[k][pos][sb].values())
                    pr = (Cc[pos][sb][sa] - Cp[k][pos][sb][sa]) / den if den > 0 else 0.0
                    tot[pos] += pr * ((1.0 if j == i + 1 else 0.0) - 1.0 / n)
    s = parts.sum(0)
    nl = sum(len(r) for r in rows)
    print(f'    lines {nl}; lacking a labelled word 2: {lack[2]}, word 3: {lack[3]}')
    print(f'    induced B2 as coded {s[6] - s[7]:+.2f}, zeroed {tot[2]:+.2f}; B3 as coded {s[8] - s[9]:+.2f}, zeroed {tot[3]:+.2f}; deficit {s[1] - s[0]:.1f}')


def f0_boot(lang, rho, reps=12, nboot=500):
    lo, hi, sh = [], [], []
    for r in range(reps):
        rng = np.random.default_rng([78797, 'AB'.index(lang), r])
        ps = C._shift(lang, rng)
        ps, _, _ = C._make(ps, 0.0, rho, rng)
        s = L.break_summary(L.break_parts(ps), rng, nboot)
        sh.append(s['Q2']['share'])
        lo.append(s['Q2']['ci_low'])
        hi.append(s['Q2']['ci_high'])
    sh, lo, hi = map(np.array, (sh, lo, hi))
    return sh, lo, hi


def main():
    rng = np.random.default_rng(78796)
    brute(synth(rng), rng)
    zl = L.L6.load_zl()
    print('(b) real start sequence and within-line table only:')
    for lang in 'AB':
        print(f'  {lang}:')
        induced_variants([p for p in zl if p['lang'] == lang])
    C._init()
    print('(c) f = 0 cells (break-shifted text, line exchange only), paragraph bootstrap:')
    for lang, rho, f0 in (('A', 1.0, 0.0597), ('B', 0.5, -0.0035)):
        sh, lo, hi = f0_boot(lang, rho)
        print(f'  {lang}: share mean {sh.mean():+.3f} sd {sh.std():.3f}; mean half-width {np.mean((hi - lo) / 2):.3f}; '
              f'lower > 0 in {int(np.sum(lo > 0))}/{len(lo)}; lower > f0 mean in {int(np.sum(lo > f0))}/{len(lo)}')
    # (d) nesting direction: upper 'okee' (start o), lower 'qokee' (second unit o) -> one pair counted
    blk = {'lab': np.array(['o', 'q', 'd'], dtype=object), 'K': np.zeros((3, 3)), 'pos': np.array([0, 1, 2]),
           'M': np.array([[0., 0, 0], [1., 0, 0], [0., 0, 0]])}
    r = L.exchange_test([blk], np.random.default_rng(1), 20)
    print(f'(d) nesting on a constructed block (lower qo.. under o..): obs {r["nesting"]["obs"]:.0f} (expected 1)')


if __name__ == '__main__':
    main()
