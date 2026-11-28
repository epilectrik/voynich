"""Audit: false-call rates of the PHASE_785 omnibus under structured label-side nulls (synthetic labels only; slot
positions and readability from the real pages; the real primary tables). Labels never depend on any table.

Nulls (each replicate draws fresh structure):
  possh      labels depend on degree position the same way in every sign: a base word per degree position under a
             convention g0 drawn from the 16 (one per replicate); label = edits(base, 1) w.p. 0.6, else a pool word
  possh_pal  as possh w.p. 0.4, a per-sign palette word (8 forms per sign, edits 1) w.p. 0.4, else pool
  ringpal_z  ring-index palettes shared by all signs (5 forms per ring index), w.p. 0.7, else pool
  ringpal_s  a palette per (sign, ring) (4 forms), w.p. 0.8, else pool
  pagepal    a palette per page (6 forms), w.p. 0.8, else pool (the two-page signs get two palettes)
  chain      along ZL written order within each ring: edits(previous label, 1.5) w.p. 0.7, else a fresh pool word
  ringlen    ring 0/1 labels from pool words of >= 6 units, ring >= 2 labels from words of <= 3 units
  ringpos    labels depend on index within ring (ZL written order), the same in every sign: base word per index

  python audit_nulls.py N NPERM   (default 200 replicates per null, 5000 permutations)
Writes audit_nulls.json and audit_nulls.txt beside this file.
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

NULLS = ['possh', 'possh_pal', 'ringpal_z', 'ringpal_s', 'pagepal', 'chain', 'ringlen', 'ringpos']
_G = {}


def _init():
    ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x40)
    slots = z.load_slots(with_forms=False)
    tables = z.load_tables()
    pool = z.d783.zodiac_pool()
    _G.update(slots=slots, tables=tables, pool=pool, design=z.Design(slots, tables),
              name_pool=sorted({w for w in pool if len(z.d783.units(w)) >= 4}),
              pos=z.positions(slots),
              long=[w for w in pool if len(z.d783.units(w)) >= 6], short=[w for w in pool if len(z.d783.units(w)) <= 3])


def sim(model, rng):
    slots, pool, names = _G['slots'], _G['pool'], _G['name_pool']
    use = [i for i, s in enumerate(slots) if s['readable']]
    forms = {i: pool[rng.integers(len(pool))] for i in use}
    ed = z.d783.edits
    if model in ('possh', 'possh_pal'):
        g0 = rng.integers(len(z.CONVENTIONS))
        base = [names[k] for k in rng.choice(len(names), 30, replace=False)]
        pal = {s: [names[k] for k in rng.choice(len(names), 8, replace=False)] for s in z.SIGNS}
        for i in use:
            u = rng.random()
            if model == 'possh':
                if u < 0.6:
                    forms[i] = ed(base[_G['pos'][g0, i]], rng, 1.0)
            else:
                if u < 0.4:
                    forms[i] = ed(base[_G['pos'][g0, i]], rng, 1.0)
                elif u < 0.8:
                    forms[i] = ed(pal[slots[i]['sign']][rng.integers(8)], rng, 1.0)
    elif model == 'ringpal_z':
        pal = {r: [names[k] for k in rng.choice(len(names), 5, replace=False)] for r in range(4)}
        for i in use:
            if rng.random() < 0.7:
                forms[i] = ed(pal[slots[i]['ring']][rng.integers(5)], rng, 1.0)
    elif model in ('ringpal_s', 'pagepal'):
        keyf = (lambda s: (s['sign'], s['ring'])) if model == 'ringpal_s' else (lambda s: s['page'])
        npal = 4 if model == 'ringpal_s' else 6
        pal = {}
        for i in use:
            k = keyf(slots[i])
            if k not in pal:
                pal[k] = [names[j] for j in rng.choice(len(names), npal, replace=False)]
            if rng.random() < 0.8:
                forms[i] = ed(pal[k][rng.integers(npal)], rng, 1.0)
    elif model == 'chain':
        prev = {}
        for i, s in enumerate(slots):          # ZL order
            k = (s['page'], s['ring'])
            if not s['readable']:
                continue
            if k in prev and rng.random() < 0.7:
                forms[i] = ed(prev[k], rng, 1.5)
            prev[k] = forms[i]
    elif model == 'ringlen':
        for i in use:
            src = _G['long'] if slots[i]['ring'] <= 1 else _G['short']
            forms[i] = src[rng.integers(len(src))]
    elif model == 'ringpos':
        base = [names[k] for k in rng.choice(len(names), 30, replace=False)]
        cnt = {}
        for i, s in enumerate(slots):
            k = (s['page'], s['ring'])
            j = cnt.get(k, 0)
            cnt[k] = j + 1
            if s['readable'] and rng.random() < 0.6:
                forms[i] = ed(base[j], rng, 1.0)
    else:
        raise ValueError(model)
    return forms


def work(job):
    model, chunk, n, nperm = job
    rng = np.random.default_rng([78599, NULLS.index(model), chunk])
    out = []
    for _ in range(n):
        forms = sim(model, rng)
        r = z.full_test(_G['design'], forms, rng, nperm=nperm, guard=False)
        out.append((r['p_omnibus'], [t['p'] for t in r['tests']]))
    return model, out


def main():
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    nperm = int(sys.argv[2]) if len(sys.argv) > 2 else 5000
    jobs = [(m, c, 10, nperm) for m in NULLS for c in range(N // 10)]
    acc = {m: [] for m in NULLS}
    t0 = time.time()
    with Pool(8, initializer=_init) as pool:
        for k, (m, out) in enumerate(pool.imap_unordered(work, jobs)):
            acc[m] += out
            if k % 8 == 0 or k == len(jobs) - 1:
                (HERE / 'audit_nulls.json').write_text(json.dumps({'nperm': nperm, 'done': k + 1, 'jobs': len(jobs),
                                                                  'acc': acc}))
                print(f'{k + 1}/{len(jobs)} [{time.time() - t0:.0f}s]', flush=True)
    lines = [f'nperm {nperm}; tests {z.TESTS}']
    for m in NULLS:
        P = np.array([r[0] for r in acc[m]])
        T = np.array([r[1] for r in acc[m]])
        n = len(P)
        lines.append(f'{m:10s} n {n}  omnibus p<0.01 {np.mean(P < 0.01):.3f}  <0.05 {np.mean(P < 0.05):.3f}  '
                     f'<0.10 {np.mean(P < 0.10):.3f}  mean p {P.mean():.3f}  | per-test p<0.05 ' +
                     ' '.join(f'{x:.2f}' for x in (T < 0.05).mean(0)))
    (HERE / 'audit_nulls.txt').write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
