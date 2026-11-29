#!/usr/bin/env python3
"""Design audit of PHASE_788 (lean-expert): behaviour of T and G on constructed data. No manuscript statistic.
Sim 1 uses only the manuscript LAYOUT (paragraph lengths, unreadable positions) with synthetic iid starts, as --smoke does.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import ls788 as L  # noqa: E402

K = 10
BASE = np.array([.2, .16, .14, .12, .1, .08, .07, .06, .04, .03])
BASE = BASE / BASE.sum()


def t_test(seqs, rng, nsim, K, cls=None):
    """independence_test with an arbitrary class vector (cls=None -> the phase's four classes)."""
    cls = L.classes(seqs) if cls is None else cls
    lab, pid = L.flat(seqs)
    ncls = int(cls.max()) + 1
    tab = L.table(lab, cls, K, ncls)
    c = np.cumsum(tab / np.maximum(tab.sum(1, keepdims=True), 1), axis=1)[cls]
    bad = lab < 0
    obs = L.same_adj(lab, pid)
    null = np.empty(nsim)
    for k in range(nsim):
        x = np.minimum((rng.random(len(lab))[:, None] > c).sum(1), K - 1)
        x[bad] = -1
        null[k] = L.same_adj(x, pid)
    return obs / null.mean(), (np.sum(null <= obs) + 1) / (nsim + 1)


def fine_classes(seqs):
    """line 2, 3, 4, 5, 6, 7+, penultimate, last (penultimate and last override)."""
    out = []
    for s in seqs:
        n = len(s)
        c = np.minimum(np.arange(n), 5)
        if n >= 4:
            c[-2] = 6
        c[-1] = 7
        out.append(c)
    return np.concatenate(out)


def layout(rng, npar=300):
    return [int(x) for x in rng.integers(3, 12, size=npar)]


def gen(lens, rng, pos=None, mix=None, avoid=0.0, depth=None):
    """pos: dict class->marginal (classes as ls788); mix: Dirichlet concentration of a paragraph tilt shared by all
    positions; avoid: probability of redrawing a start equal to the one above; depth: (index, vector) override."""
    out = []
    for n in lens:
        c = np.full(n, 2)
        c[0], c[1], c[-1] = 0, 1, 3
        tilt = rng.dirichlet(mix * BASE) / BASE if mix else np.ones(K)
        s = np.empty(n, dtype=np.int64)
        for i in range(n):
            p = (pos[c[i]] if pos else BASE) * tilt
            if depth is not None and i == depth[0] and n - 1 > i:
                p = depth[1] * tilt
            p = p / p.sum()
            x = rng.choice(K, p=p)
            if i and x == s[i - 1] and rng.random() < avoid:
                q = p.copy()
                q[s[i - 1]] = 0
                x = rng.choice(K, p=q / q.sum())
            s[i] = x
        out.append(s)
    return out


def rate(ps):
    ps = np.array(ps)
    return f'{np.mean(ps < 0.01):.3f}'


def main():
    rng = np.random.default_rng(788)
    NS, REP = 400, 150

    # --- Sim 1: smoke-style iid starts on the manuscript layout, B: size of T
    paras = L.L6.load_zl()
    c = L.corpus(paras, 'B')
    lab, _ = L.flat(c['seqs'])
    p = np.bincount(lab[lab >= 0], minlength=len(c['code'])) / np.sum(lab >= 0)
    Kb = len(c['code'])
    ps, gap = [], []
    for r in range(300):
        g = np.random.default_rng([99, r])
        seqs = [np.where(s >= 0, g.choice(Kb, size=len(s), p=p), -1) for s in c['seqs']]
        ratio, pv = t_test(seqs, g, NS, Kb)
        ps.append(pv)
    print('Sim1 T size, iid starts on the B layout (300 reps, p<0.01):', rate(ps))

    # --- Sim 2: paragraph-shared mix, no avoidance -> T conservative? and power loss with avoidance
    pos = {0: np.roll(BASE, 2), 1: np.roll(BASE, 1), 2: BASE, 3: np.roll(BASE, -1)}
    for name, mix, avoid in (('position only', None, 0.0), ('position + paragraph mix (conc 15)', 15.0, 0.0),
                             ('position + avoidance 0.4', None, 0.4), ('position + avoidance 0.4 + paragraph mix 15', 15.0, 0.4)):
        ps, rs = [], []
        for r in range(REP):
            g = np.random.default_rng([2, r, int(avoid * 10), int(mix or 0)])
            seqs = gen(layout(g), g, pos=pos, mix=mix, avoid=avoid)
            ratio, pv = t_test(seqs, g, NS, K)
            ps.append(pv)
            rs.append(ratio)
        print(f'Sim2 {name}: T ratio {np.mean(rs):.3f}, T p<0.01 {rate(ps)}')

    # --- Sim 3: a depth preference the four classes do not hold (line 4 or the penultimate line), no avoidance
    conc = np.full(K, 0.4 / (K - 1))
    conc[9] = 0.6                                         # line 4 starts with a glyph that is rare elsewhere (3%)
    for name, dep in (('line 4 prefers a rare glyph (60%)', (2, conc)),):
        ps4, psf = [], []
        for r in range(REP):
            g = np.random.default_rng([3, r])
            seqs = gen(layout(g), g, pos=pos, depth=dep)
            ps4.append(t_test(seqs, g, NS, K)[1])
            psf.append(t_test(seqs, g, NS, K, cls=fine_classes(seqs))[1])
        print(f'Sim3 {name}: T (4 classes) p<0.01 {rate(ps4)}; T with 8 classes p<0.01 {rate(psf)}')

    # --- Sim 4: G with t and k pooled, groups with different t/k mixes, both following the same row (true null)
    rows = {'t': np.array([.5, .1, .1, .1, .05, .05, .04, .03, .02, .01]),
            'k': np.array([.05, .5, .1, .1, .05, .05, .05, .04, .03, .03])}
    for k_ in rows:
        rows[k_] = rows[k_] / rows[k_].sum()
    pool_p, strat_p = [], []
    for r in range(300):
        g = np.random.default_rng([4, r])
        na, nb = 85, 50
        pa = g.random(na) < 0.7                            # line 2: 70% after t
        pb = g.random(nb) < 0.3                            # interior: 30% after t
        a = np.array([g.choice(K, p=rows['t' if x else 'k']) for x in pa])
        b = np.array([g.choice(K, p=rows['t' if x else 'k']) for x in pb])
        pool_p.append(L.two_sample(a, b, g, 300, K)['p'])
        # stratified: X summed over predecessor strata, labels permuted within stratum
        def xs(a_, b_):
            v = np.concatenate([a_, b_])
            q = np.bincount(v, minlength=K) / len(v)
            out = 0.0
            for grp in (a_, b_):
                e = q * len(grp)
                m = e > 0
                out += np.sum((np.bincount(grp, minlength=K)[m] - e[m]) ** 2 / e[m])
            return out
        strata = [(a[pa], b[pb]), (a[~pa], b[~pb])]
        obs = sum(xs(*s) for s in strata)
        null = []
        for _ in range(300):
            tot = 0.0
            for sa, sb in strata:
                v = g.permutation(np.concatenate([sa, sb]))
                tot += xs(v[:len(sa)], v[len(sa):])
            null.append(tot)
        strat_p.append((np.sum(np.array(null) >= obs) + 1) / 301)
    print(f'Sim4 G under a true null with different t/k mixes: pooled p<0.01 {rate(pool_p)}; stratified by predecessor {rate(strat_p)}')

    # --- Sim 5: plug-in parametric null vs exact class-stratified permutation (same marginals), iid data
    diffs = []
    for r in range(40):
        g = np.random.default_rng([5, r])
        seqs = gen(layout(g), g, pos=pos)
        cls = L.classes(seqs)
        lab, pid = L.flat(seqs)
        ratio, _ = t_test(seqs, g, 400, K)
        null_param = L.same_adj(lab, pid) / ratio
        perm = []
        for _ in range(400):
            x = lab.copy()
            for cc in range(4):
                idx = np.where((cls == cc) & (lab >= 0))[0]
                x[idx] = g.permutation(lab[idx])
            perm.append(L.same_adj(x, pid))
        diffs.append(null_param - np.mean(perm))
    print(f'Sim5 parametric null mean minus exact class-permutation mean: {np.mean(diffs):+.2f} pairs (sd over reps {np.std(diffs):.2f})')


if __name__ == '__main__':
    main()
