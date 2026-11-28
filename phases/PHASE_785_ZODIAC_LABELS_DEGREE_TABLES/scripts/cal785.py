#!/usr/bin/env python3
"""PHASE_785 calibration: false-call rates under label-side nulls and detection rates for planted category codes.

Synthetic labels only. From the real pages it takes slot positions and which slots are readable; the tables are
the real ones. No real label form is loaded.

  python cal785.py            full calibration (8 workers at Idle priority)
  python cal785.py --quick    5 replicates per cell, for a code check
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
sys.path.insert(0, str(HERE))
import zl785 as z  # noqa: E402

SEED = 7851
N_NULL, N_PLANT, CHUNK = 400, 60, 10
OUT = HERE.parent / 'results'


def scenarios():
    sc = [(m, None, 0.0, 0.0) for m in ('null', 'palette', 'drift', 'page_palette', 'ruler_palette', 'position',
                                        'position_palette')]
    for table in z.PRIMARY:
        for phi in (0.1, 0.25, 0.5, 1.0):
            for lam in (0.0, 1.0):
                sc.append(('name', table, phi, lam))
                if table not in ('faces', 'monomoiria'):
                    sc.append(('signname', table, phi, lam))
        for phi in (0.25, 0.5, 1.0):
            sc.append(('ending', table, phi, 0.0))
    return sc


_G = {}


def _init():
    ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x40)   # Idle
    slots = z.load_slots(with_forms=False)
    tables = z.load_tables()
    pool = z.a_pool()
    _G.update(slots=slots, tables=tables, pool=pool, design=z.Design(slots, tables),
              name_pool=sorted({w for w in pool if len(z.d783.units(w)) >= 4}),
              text=z.d783.b_paragraph_text())


def work(job):
    si, (model, table, phi, lam), chunk, n = job
    rng = np.random.default_rng([SEED, si, chunk])
    out = []
    for _ in range(n):
        forms = z.simulate(_G['slots'], _G['tables'], _G['pool'], _G['name_pool'], rng, model, table, phi, lam,
                           _G['text'])
        r = z.full_test(_G['design'], forms, rng)
        out.append((r['p_omnibus'], r['verdict'], r['best_test'], z.recurrence(_G['slots'], forms)))
    return si, out


def main():
    quick = '--quick' in sys.argv
    OUT.mkdir(exist_ok=True)
    sc = scenarios()
    jobs = []
    for si, s in enumerate(sc):
        n = 5 if quick else (N_NULL if s[1] is None else N_PLANT)
        jobs += [(si, s, c, min(CHUNK, n - c * CHUNK)) for c in range((n + CHUNK - 1) // CHUNK)]
    acc = {si: [] for si in range(len(sc))}
    t0 = time.time()
    tag = 'cal785_quick' if quick else 'cal785'
    with Pool(8, initializer=_init) as pool:
        for k, (si, out) in enumerate(pool.imap_unordered(work, jobs)):
            acc[si] += out
            if k % 20 == 0 or k == len(jobs) - 1:
                res = {}
                for i, (model, table, phi, lam) in enumerate(sc):
                    rows = acc[i]
                    if not rows:
                        continue
                    res[f'{model}|{table}|phi{phi}|lam{lam}'] = {
                        'n': len(rows), 'omnibus_below_alpha': sum(r[0] < z.ALPHA for r in rows),
                        'CORRESPONDENCE': sum(r[1] == z.CORR for r in rows),
                        'NOT_RESOLVED': sum(r[1] == z.NOTRES for r in rows),
                        'right_table': sum(r[1] == z.CORR and r[2][0] == table for r in rows),
                        'mean_R': round(float(np.mean([r[3] for r in rows])), 3),
                        'p_omnibus': [round(r[0], 5) for r in rows]}
                (OUT / f'{tag}.json').write_text(json.dumps({'seed': SEED, 'nperm': z.NPERM, 'done_jobs': k + 1,
                                                             'jobs': len(jobs), 'scenarios': res}, indent=1))
                print(f'{k + 1}/{len(jobs)} jobs  [{time.time() - t0:.0f}s]', flush=True)
    lines = []
    for key, r in res.items():
        lines.append(f'{key:40s} n {r["n"]:4d}  omnibus<alpha {r["omnibus_below_alpha"]:4d}  '
                     f'CORRESPONDENCE {r["CORRESPONDENCE"]:4d}  right table {r["right_table"]:4d}  '
                     f'NOT RESOLVED {r["NOT_RESOLVED"]:3d}  mean R {r["mean_R"]:.2f}')
    (OUT / f'{tag}_log.txt').write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
