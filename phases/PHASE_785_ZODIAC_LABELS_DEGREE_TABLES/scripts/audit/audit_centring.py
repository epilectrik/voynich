"""Audit: the current (raw) omnibus vs a block-centred omnibus (each sign-pair block of S, within and cross, centred
on its own mean before D), on the same synthetic labels. Synthetic labels only; no real form is loaded.

Nulls with sign-level affinity (no degree-level content):
  rulerpal  signs with the same traditional ruler share a palette (6 forms, edits 1), used w.p. 0.4; else pool
  sheetpal  the six signs of the f72 foldout share a palette (8 forms), w.p. 0.3; a per-sign palette w.p. 0.3; else pool
Plants (zl785.simulate): a few cells near the expected bound.
  python audit_centring.py NNULL NPLANT NPERM
Writes audit_centring.json / .txt beside this file.
"""
from __future__ import annotations

import os

for _v in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS'):
    os.environ[_v] = '1'

import ctypes  # noqa: E402
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import zl785 as z  # noqa: E402

RULER = {'Pisces': 'Ju', 'Aries': 'Ma', 'Taurus': 'Ve', 'Gemini': 'Me', 'Cancer': 'Mo', 'Leo': 'Su', 'Virgo': 'Me',
         'Libra': 'Ve', 'Scorpio': 'Ma', 'Sagittarius': 'Ju'}
F72 = {'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo', 'Libra'}
CELLS = [('rulerpal', None, 0, 0), ('sheetpal', None, 0, 0),
         ('name', 'masc_fem', 0.25, 1.0), ('name', 'faces', 0.25, 1.0), ('name', 'monomoiria', 0.25, 1.0),
         ('ending', 'terms', 0.5, 0.0), ('signname', 'light_dark', 0.5, 1.0), ('name', 'light_dark', 0.1, 0.0)]
_G = {}


def _init():
    ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x40)
    slots = z.load_slots(with_forms=False)
    tables = z.load_tables()
    pool = z.d783.zodiac_pool()
    _G.update(slots=slots, tables=tables, pool=pool, design=z.Design(slots, tables),
              name_pool=sorted({w for w in pool if len(z.d783.units(w)) >= 4}))


def sim(model, table, phi, lam, rng):
    slots, pool, names = _G['slots'], _G['pool'], _G['name_pool']
    if model not in ('rulerpal', 'sheetpal'):
        return z.simulate(slots, _G['tables'], pool, names, rng, model, table, phi, lam)
    use = [i for i, s in enumerate(slots) if s['readable']]
    forms = {i: pool[rng.integers(len(pool))] for i in use}
    if model == 'rulerpal':
        pal = {r: [names[k] for k in rng.choice(len(names), 6, replace=False)] for r in set(RULER.values())}
        for i in use:
            if rng.random() < 0.4:
                forms[i] = z.d783.edits(pal[RULER[slots[i]['sign']]][rng.integers(6)], rng, 1.0)
    else:
        shared = [names[k] for k in rng.choice(len(names), 8, replace=False)]
        own = {s: [names[k] for k in rng.choice(len(names), 8, replace=False)] for s in z.SIGNS}
        for i in use:
            u = rng.random()
            if u < 0.3 and slots[i]['sign'] in F72:
                forms[i] = z.d783.edits(shared[rng.integers(8)], rng, 1.0)
            elif u < 0.6:
                forms[i] = z.d783.edits(own[slots[i]['sign']][rng.integers(8)], rng, 1.0)
    return forms


def centre(des, S):
    S = S.copy()
    for s in range(z.NS):
        for t in range(s, z.NS):
            ia, ib = des.idx[s], des.idx[t]
            blk = S[np.ix_(ia, ib)]
            if s == t:
                off = ~np.eye(len(ia), dtype=bool)
                blk = np.where(off, blk - blk[off].mean(), 0.0)
            else:
                blk = blk - blk.mean()
            S[np.ix_(ia, ib)] = blk
            S[np.ix_(ib, ia)] = blk.T
    return S


def work(job):
    ci, chunk, n, nperm = job
    model, table, phi, lam = CELLS[ci]
    rng = np.random.default_rng([78515, ci, chunk])
    des = _G['design']
    out = []
    for _ in range(n):
        forms = sim(model, table, phi, lam, rng)
        S = z.similarity([forms[i] for i in des.use])
        res = []
        for M in (S, centre(des, S)):
            r = z.omnibus(des, des.blocks(M), des.totals(M), rng, nperm)
            res.append((r['p_omnibus'], [t['p'] for t in r['tests']]))
        out.append(res)
    return ci, out


def main():
    nn, npl, nperm = (int(x) for x in sys.argv[1:4])
    jobs = []
    for ci, c in enumerate(CELLS):
        n = nn if c[1] is None else npl
        jobs += [(ci, k, 10, nperm) for k in range(n // 10)]
    acc = {ci: [] for ci in range(len(CELLS))}
    t0 = time.time()
    with Pool(8, initializer=_init) as pool:
        for k, (ci, out) in enumerate(pool.imap_unordered(work, jobs)):
            acc[ci] += out
            if k % 8 == 0 or k == len(jobs) - 1:
                (HERE / 'audit_centring.json').write_text(json.dumps({'nperm': nperm, 'done': k + 1,
                                                                     'cells': CELLS, 'acc': acc}))
                print(f'{k + 1}/{len(jobs)} [{time.time() - t0:.0f}s]', flush=True)
    lines = [f'nperm {nperm}; columns: raw | block-centred; omnibus p<0.01 share, p<0.05 share, mean p']
    for ci, c in enumerate(CELLS):
        R = acc[ci]
        if not R:
            continue
        row = []
        for v in (0, 1):
            P = np.array([r[v][0] for r in R])
            row.append(f'{np.mean(P < 0.01):.3f} {np.mean(P < 0.05):.3f} {P.mean():.3f}')
        lines.append(f'{str(c):42s} n {len(R):3d}   raw {row[0]}   centred {row[1]}')
    (HERE / 'audit_centring.txt').write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
