#!/usr/bin/env python3
"""Audit check 4 (lean design audit v1). Plants from NULL draws only; marginal counts of line starts.
(a) power of the coded design against beta (the plant's conditional log odds ratio of a switch);
(b) the gap-0 variant (X = family of line N's last word if it is a lane word), folio and section strata,
    X-defined pool;
(c) how many body-line starts are lane words 'dressed' with a leading glyph (e.g. y/t/p/k/d/l/s + ch/sh)."""
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import psutil

psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / 'scripts'))
import lane818 as LN  # noqa: E402

rng = np.random.default_rng(4)
zl = LN.L6.load_zl()
ps = [p for p in zl if p['lang'] == 'B' and len(p['lines']) - 1 >= 3]


def rows_ext():
    out = []
    for pi, p in enumerate(ps):
        body = p['lines'][1:]
        nb = len(body)
        cls = np.full(nb, 2)
        cls[0], cls[1], cls[-1] = 0, 1, 3
        for a in range(nb - 1):
            la, lb = body[a], body[a + 1]
            out.append({'page': p['page'], 'sect': p.get('sect', '?'), 'S': LN.start_unit(la[0]),
                        'X': LN.last_lane(la), 'Xend': LN.fam(la[-1]) if len(la) >= 2 else None,
                        'Y': LN.fam(lb[0]), 'pos1': int(cls[a + 1])})
    return out


def build(rows, xkey, level):
    sc = Counter(r['S'] for r in rows)
    keep = {k for k, c in sc.items() if k is not None and c >= LN.MIN_START}
    lab = [r['S'] if r['S'] in keep else ('NONE' if r['S'] is None else 'OTHER') for r in rows]
    key = [f"{r[level]}|{s}|{r['pos1']}" for r, s in zip(rows, lab)]
    kk = {k: i for i, k in enumerate(dict.fromkeys(key))}
    return {'X': np.array([LN.FAM.get(r[xkey], -1) for r in rows], np.int64),
            'Y': np.array([LN.FAM.get(r['Y'], -1) for r in rows], np.int64),
            'stratum': np.array([kk[k] for k in key], np.int64), 'S1_names': ['x'], 'S1': np.zeros(len(rows), np.int64)}


def power(A, beta, n=40, R=400):
    det, exc = [], []
    for _ in range(n):
        e = LN.evaluate(A, rng, R=R, X=LN.plant_switch(A, beta, rng, sweeps=20), descriptive=False)
        det.append(e['p_one_sided'] <= 0.01)
        exc.append(e['excess_points'])
    return np.mean(det), np.mean(exc)


rows = rows_ext()
A = build(rows, 'X', 'page')
print('(a) coded design (X last lane word, folio x S x pos, X-defined pool): beta -> detection, realised excess')
for b in (0.3, 0.46, 0.6, 0.8, 1.0, 1.3):
    d, e = power(A, b)
    print('    beta %.2f (switch OR %.2f): detection %.2f  excess %+.2f points' % (b, np.exp(b), d, e))
print('(b) gap-0 variant (X = last word if lane), X-defined pool')
for lev in ('page', 'sect'):
    Ab = build(rows, 'Xend', lev)
    el = (Ab['X'] >= 0) & (Ab['Y'] >= 0)
    for b in (0.46, 0.8, 1.3):
        d, e = power(Ab, b)
        print('    strata %-4s x S x pos: eligible %d  beta %.2f: detection %.2f  excess %+.2f points' % (lev, el.sum(), b, d, e))

starts = Counter()
for p in ps:
    for ws in p['lines'][2:]:                         # lines 3..n: the N+1 lines of body pairs
        u = LN.L6.eva_units(ws[0]) if ws and ws[0] else []
        if not u:
            continue
        if LN.fam(ws[0]):
            starts['lane word (coded)'] += 1
        elif len(u) >= 2 and u[1] in ('ch', 'sh'):
            starts['dressed ch/sh: %s+%s' % (u[0], u[1])] += 1
        elif len(u) >= 3 and u[1] == 'q' and u[2] == 'o':
            starts['dressed qo: %s+qo' % u[0]] += 1
        starts['all'] += 1
print('(c) starts of lines 3..n (the next lines of body pairs):')
for k, v in starts.most_common(14):
    print('    %-26s %d' % (k, v))
