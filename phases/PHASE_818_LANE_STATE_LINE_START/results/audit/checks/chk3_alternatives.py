#!/usr/bin/env python3
"""Audit check 3 (lean design audit v1). No statistic of B's real X(N) against Y(N+1) is computed.
(1) yardstick denominator: lane818.within_line_switch divides the null switch count by the OBSERVED number of
    adjacent lane-lane pairs; compare with each draw's own pair count (within-line only).
(2) informative eligible pairs under alternative X definitions and strata (X-vs-stratum and eligibility counts).
(3) power from carry-over plants that start from a NULL draw (lane818.plant_switch), at beta = log(1.58) = 0.46,
    the within-line gap-0 odds ratio (chk2), for the coded design and alternatives.
(4) control contamination demo on WHOLE-LINE-SHUFFLED corpora (body lines permuted inside each paragraph, so no
    real line order is used): the primary on the shuffled corpus, and control_drift / control_palette on top of it."""
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import psutil

psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / 'scripts'))
import lane818 as LN  # noqa: E402

t0 = time.time()
rng = np.random.default_rng(3)
zl = LN.L6.load_zl()

# (1) yardstick denominator
lines = [[LN.fam(w) for w in ws] for p in zl if p['lang'] == 'B' and len(p['lines']) - 1 >= 3 for ws in p['lines'][1:]]


def share(ls):
    s = n = 0
    for f in ls:
        for a, b in zip(f, f[1:]):
            if a and b:
                n += 1
                s += a != b
    return s, n


s, n = share(lines)
ns, ss = [], []
for _ in range(300):
    sh = []
    for f in lines:
        body = f[1:]
        rng.shuffle(body)
        sh.append([f[0]] + body)
    a, b = share(sh)
    ss.append(a)
    ns.append(b)
ss, ns = np.array(ss), np.array(ns)
print('(1) observed adjacent lane-lane pairs %d; under the within-line shuffle %.1f (sd %.1f)' % (n, ns.mean(), ns.std()))
print('    null share as coded (mean switches / observed pairs) %.3f -> excess %+.2f points' % (ss.mean() / n, 100 * (s / n - ss.mean() / n)))
print('    null share per draw (switches / own pairs)           %.3f -> excess %+.2f points' % ((ss / ns).mean(), 100 * (s / n - (ss / ns).mean())))


# (2)-(3) alternative designs
def rows_ext(paras):
    ps = [p for p in paras if p['lang'] == 'B' and len(p['lines']) - 1 >= 3]
    out = []
    for pi, p in enumerate(ps):
        body = p['lines'][1:]
        nb = len(body)
        cls = np.full(nb, 2)
        cls[0], cls[1], cls[-1] = 0, 1, 3
        for a in range(nb - 1):
            la, lb = body[a], body[a + 1]
            xe = LN.fam(la[-1]) if len(la) >= 2 else None
            out.append({'page': p['page'], 'sect': p.get('sect', '?'), 'hand': p.get('hand', '?'), 'para': pi,
                        'S': LN.start_unit(la[0]), 'X': LN.last_lane(la), 'Xend': xe, 'Y': LN.fam(lb[0]),
                        'pos1': int(cls[a + 1]), 'S1': LN.start_unit(lb[0]), 'X1st': LN.first_lane_after1(la),
                        'nlane': LN.n_lane_after1(la), 'L': len(la)})
    return out


def build(rows, xkey, level, elig_only):
    sc = Counter(r['S'] for r in rows)
    keep = {k for k, c in sc.items() if k is not None and c >= LN.MIN_START}
    lab = [r['S'] if r['S'] in keep else ('NONE' if r['S'] is None else 'OTHER') for r in rows]
    key = [f"{r[level]}|{s}|{r['pos1']}" for r, s in zip(rows, lab)]
    kk = {k: i for i, k in enumerate(dict.fromkeys(key))}
    X = np.array([LN.FAM.get(r[xkey], -1) for r in rows], np.int64)
    Y = np.array([LN.FAM.get(r['Y'], -1) for r in rows], np.int64)
    if elig_only:
        X = np.where(Y >= 0, X, -1)
    return {'X': X, 'Y': Y, 'stratum': np.array([kk[k] for k in key], np.int64), 'S1_names': ['x'],
            'S1': np.zeros(len(rows), np.int64)}


def informative(A):
    X, Y, st = A['X'], A['Y'], A['stratum']
    xd = X >= 0
    sz = Counter(st[xd].tolist())
    vals = defaultdict(set)
    for i in np.flatnonzero(xd):
        vals[int(st[i])].add(int(X[i]))
    el = xd & (Y >= 0)
    return int(el.sum()), sum(1 for i in np.flatnonzero(el) if sz[int(st[i])] >= 2 and len(vals[int(st[i])]) == 2)


rows = rows_ext(zl)
configs = [('X last lane, folio, X-defined pool (coded)', 'X', 'page', False),
           ('X last lane, folio, eligible-only pool', 'X', 'page', True),
           ('Xend (last word is lane), folio, X-defined pool', 'Xend', 'page', False),
           ('Xend, folio, eligible-only pool', 'Xend', 'page', True),
           ('Xend, section, eligible-only pool', 'Xend', 'sect', True),
           ('X last lane, section, eligible-only pool', 'X', 'sect', True)]
print('(2)-(3) eligible / informative eligible pairs; power of plants at beta 0.46 (60 plants, R 400, alpha 0.01)')
for name, xk, lev, eo in configs:
    A = build(rows, xk, lev, eo)
    ne, ni = informative(A)
    det, exc = [], []
    for _ in range(60):
        Xp = LN.plant_switch(A, 0.46, rng, sweeps=20)
        e = LN.evaluate(A, rng, R=400, X=Xp, descriptive=False)
        det.append(e['p_one_sided'] <= 0.01)
        exc.append(e['excess_points'])
    print('    %-50s eligible %3d informative %3d  detection %.2f  realised excess %+.2f points' %
          (name, ne, ni, np.mean(det), np.mean(exc)))
print('    elapsed %.0f s' % (time.time() - t0))


# (4) contamination demo on whole-line-shuffled corpora
def line_shuffle(paras, r):
    out = []
    for p in paras:
        q = dict(p)
        if p['lang'] == 'B' and len(p['lines']) - 1 >= 3:
            body = list(p['lines'][1:])
            perm = r.permutation(len(body))
            q['lines'] = [p['lines'][0]] + [body[j] for j in perm]
        out.append(q)
    return out


res = defaultdict(list)
for _ in range(60):
    base = line_shuffle(zl, rng)
    for name, corp in (('line-shuffled corpus (no real order)', base),
                       ('control_drift on top of it', LN.control_drift(base, 'B', rng)),
                       ('control_palette on top of it', LN.control_palette(base, 'B', rng))):
        e = LN.evaluate(LN.arrays(LN.body_pairs(corp, 'B')), rng, R=400, descriptive=False)
        res[name].append((e['z'], e['excess_points'], e['p_one_sided'] <= 0.01))
print('(4) contamination demo (60 draws each, R 400): mean z, mean excess points, rate p<=0.01')
for k, v in res.items():
    v = np.array(v, float)
    print('    %-40s z %+.2f (sd %.2f)  excess %+.2f  rate %.3f' % (k, v[:, 0].mean(), v[:, 0].std(), v[:, 1].mean(), v[:, 2].mean()))
print('elapsed %.0f s' % (time.time() - t0))
