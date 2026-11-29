#!/usr/bin/env python3
"""PHASE_787 design audit: (1) does slow drift of first-word spelling down a paragraph make K positive?
(2) how does an interior-vs-last difference in own-start echo move Q1 with no squeeze?

(1) First words are REDRAWN (as cal787) from the language's line-first words with the real start glyph; drift: a
    random walk x_i down the paragraph, word drawn with weight exp(beta * x_i * e(w)), e = standardised e-unit count
    within the glyph's pool. No adjacency mechanism. Real first words are never used for K.
(2) Synthetic glyph labels only, on the real ZL layout (paragraph sizes, words per line); avoidance made by
    reordering lines; no squeeze; interior words echo the line's start with prob rho_i, last words with rho_l.
"""
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import ls787 as L  # noqa: E402


def k_drift(ps, beta, rng, sigma=0.5):
    pool = defaultdict(list)
    for p in ps:
        for ws in L.kept_lines(p):
            if L.u1(ws[0]) is not None and len(L.units(ws[0])) >= 2:
                pool[L.u1(ws[0])].append(ws[0])
    feat = {}
    for g, ws in pool.items():
        e = np.array([L.units(w).count('e') for w in ws], float)
        feat[g] = (e - e.mean()) / (e.std() if e.std() > 0 else 1.0)
    out = []
    for p in ps:
        kl = L.kept_lines(p)
        x = np.cumsum(rng.normal(0, sigma, len(kl))) + rng.normal()
        lines = [p['lines'][0]]
        for i, ws in enumerate(kl):
            g = L.u1(ws[0])
            if g is None or len(L.units(ws[0])) < 2:
                lines.append(ws)
                continue
            w = np.exp(beta * x[i] * feat[g])
            j = rng.choice(len(pool[g]), p=w / w.sum())
            lines.append([pool[g][j]] + ws[1:])
        out.append({'lines': lines})
    return out


GL = ['q', 'o', 'ch', 'd', 's', 'y', 't', 'sh', 'k', 'p', 'a', 'l']
S0 = np.array([.20, .18, .14, .10, .08, .07, .07, .06, .03, .03, .02, .02])
FI = np.array([.16, .22, .14, .10, .05, .03, .05, .06, .03, .01, .08, .07])
FL = np.array([.04, .16, .06, .22, .05, .05, .02, .02, .02, .01, .20, .15])


def q1_synth(layout, rho_i, rho_l, rng):
    out = []
    for p in layout:
        ls = []
        for ws in p['lines']:
            n = len(ws)
            s = rng.choice(len(GL), p=S0)
            row = [s]
            for k in range(1, n):
                f = FL if k == n - 1 else FI
                r = rho_l if k == n - 1 else rho_i
                row.append(s if rng.random() < r else rng.choice(len(GL), p=f))
            ls.append([GL[g] + 'oe' for g in row])
        # avoidance by line order (kept lines), no squeeze
        for i in range(2, len(ls)):
            if ls[i][0] == ls[i - 1][0] and rng.random() < 0.75:
                cand = [j for j in range(i + 1, len(ls)) if ls[j][0] != ls[i - 1][0]]
                if cand:
                    j = int(rng.choice(cand))
                    ls[i], ls[j] = ls[j], ls[i]
        out.append({'lines': ls})
    return out


def main():
    zl = L.L6.load_zl()
    rng = np.random.default_rng(78798)
    for lang in 'AB':
        ps = [p for p in zl if p['lang'] == lang]
        for beta in (0.0, 0.5, 1.0):
            zs, ps_ = [], []
            for rep in range(12):
                r = L.kin_test(L.kin_blocks(k_drift(ps, beta, rng)), rng, 300)
                zs.append(r['z'])
                ps_.append(r['p_two_sided'])
            zs = np.array(zs)
            print(f'K drift {lang} beta {beta}: mean z {zs.mean():+.2f} (sd {zs.std():.2f}); '
                  f'p<0.01 in {int(np.sum(np.array(ps_) < 0.01))}/12, all positive {int(np.sum(zs > 0))}/12', flush=True)
        for rho_i, rho_l in ((0.0, 0.0), (0.02, 0.0), (0.0, 0.02), (0.05, 0.05)):
            ex = []
            for rep in range(10):
                r = L.squeeze_test(q1_synth(ps, rho_i, rho_l, rng), rng, 200)
                ex.append((r['excess'], r['lines'], r['ci_low'], r['ci_high']))
            ex = np.array(ex)
            print(f'Q1 synth {lang} rho_interior {rho_i} rho_last {rho_l}: excess {ex[:, 0].mean():+.1f} '
                  f'(sd {ex[:, 0].std():.1f}; lines {ex[:, 1].mean():.0f}; mean CI {ex[:, 2].mean():+.1f} to {ex[:, 3].mean():+.1f})',
                  flush=True)


if __name__ == '__main__':
    main()
