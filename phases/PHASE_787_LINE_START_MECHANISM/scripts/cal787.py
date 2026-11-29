#!/usr/bin/env python3
"""PHASE_787 calibration (v2). Seed 7872. No real Q1, Q2, Q3, K or nesting is computed.

Exchange cells:  every line keeps its real start glyph; its first word is REDRAWN at random from the language's
                 line-first words with that glyph (null); plants are laid on top.
Break cells:     the real words with every line break of a paragraph moved 1-3 words along (no avoidance left), then
                 an avoidance is MADE: a would-be repeat is avoided with probability rho, a fraction f of the time
                 by breaking one word early and otherwise by exchanging the lower line with a later line. rho is
                 tuned so that the ratio of same-start pairs matches the manuscript's (A 0.39, B 0.65).
                 The estimator is exactly the locked run's: corrected Q2 excess / deficit.
"""
from __future__ import annotations

import json
import os
import sys
import time
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ls787 as L  # noqa: E402

SEED = 7872
OUT = HERE.parent / 'results'
NPERM = 500
TARGET = {'A': 0.39, 'B': 0.65}
FS = (0.0, 0.25, 0.5, 1.0)
RHOS = (0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0)
CELLS = ('null', 'alike', 'unlike', 'nest', 'none', 'made', 'pilot', 'madeword', 'pilotword')
_W = {}


def _init():
    os.environ.setdefault('OMP_NUM_THREADS', '1')
    try:
        import psutil
        psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    except Exception:  # noqa: BLE001
        pass
    paras = L.L6.load_zl()
    for lang in 'AB':
        ps = [p for p in paras if p['lang'] == lang]
        pool = defaultdict(list)
        for p in ps:
            for ws in L.kept_lines(p):
                if L.u1(ws[0]) is not None and len(L.units(ws[0])) >= 2:
                    pool[L.u1(ws[0])].append(ws[0])
        _W[lang] = {'paras': ps, 'pool': pool}


def _redraw(lang, rng):
    W = _W[lang]
    out = []
    for p in W['paras']:
        lines = [p['lines'][0]]
        for ws in L.kept_lines(p):
            g = L.u1(ws[0])
            ok = g is not None and len(L.units(ws[0])) >= 2
            lines.append([str(rng.choice(W['pool'][g])) if ok else ws[0]] + ws[1:])
        out.append({'lines': lines})
    return out


def _plant(lang, paras, kind, phi, rng):
    W = _W[lang]
    for p in paras:
        ls = p['lines']
        orig = [ws[0] for ws in ls]
        for i in range(2, len(ls)):
            a, b = orig[i - 1], ls[i][0]
            ga, gb = L.u1(a), L.u1(b)
            if ga is None or gb is None or len(L.units(b)) < 2 or len(L.units(a)) < 2 or rng.random() >= phi:
                continue
            if kind == 'alike':
                if ga != gb:                               # same glyph + same rest would be a whole-word repeat
                    ls[i][0] = gb + ''.join(L.units(a)[1:])
            elif kind == 'unlike':
                cand = [str(x) for x in rng.choice(W['pool'][gb], size=8)]
                ls[i][0] = min(cand, key=lambda w: L.kin(a, w))
            else:                                          # nest: lower = its own glyph + something beginning like the upper start
                cand = [w for w in W['pool'][gb] if L.u2(w) == ga]
                if cand:
                    ls[i][0] = str(rng.choice(cand))
    return paras


def _shift(lang, rng):
    out = []
    for p in _W[lang]['paras']:
        stream = [w for ws in p['lines'] for w in ws]
        k = int(rng.integers(1, 4))
        stream = stream[k:] + stream[:k]
        lines, i = [], 0
        for ws in p['lines']:
            lines.append(stream[i:i + len(ws)])
            i += len(ws)
        out.append({'lines': lines})
    return out


def _make(paras, f, rho, rng, pool=None):
    """Avoid would-be repeats: by an early break (fraction f); otherwise by exchanging the lower line with a later
    one, or, when a pool is given, by replacing the lower line's first word with a line-first word that has another
    start (the rest of the line is kept, as if it had been written after the avoided word)."""
    nb = nr = 0
    others = {} if pool is None else {g: [w for h, ws in pool.items() if h != g for w in ws] for g in pool}
    for p in paras:
        ls = p['lines']
        for i in range(2, len(ls)):
            a, b = ls[i - 1], ls[i]
            sa = L.u1(a[0]) if a else None
            if sa is None or not b or L.u1(b[0]) != sa or rng.random() >= rho:
                continue
            if rng.random() < f:
                if len(a) > 3 and L.u1(a[-1]) not in (sa, None):
                    b.insert(0, a.pop())
                    nb += 1
            elif pool is not None:
                if sa in others:
                    b[0] = str(rng.choice(others[sa]))
                    nr += 1
            else:
                cand = [j for j in range(i + 1, len(ls)) if ls[j] and L.u1(ls[j][0]) not in (sa, None)]
                if cand:
                    j = int(rng.choice(cand))
                    ls[i], ls[j] = ls[j], ls[i]
                    nr += 1
    return paras, nb, nr


def task(a):
    lang, cell, par, par2, rep = a
    rng = np.random.default_rng([SEED, 'AB'.index(lang), CELLS.index(cell), int(par * 1000), int(par2 * 1000), rep])
    if cell in ('null', 'alike', 'unlike', 'nest'):
        ps = _redraw(lang, rng)
        if cell != 'null':
            ps = _plant(lang, ps, cell, par, rng)
        r = L.exchange_test(L.word_blocks(ps), rng, NPERM)
        return lang, cell, par, par2, rep, [r['K']['p_two_sided'], r['K']['z'], r['nesting']['p_high'], r['nesting']['z']]
    ps = _shift(lang, rng)
    nb = nr = 0
    if cell != 'none':
        ps, nb, nr = _make(ps, par, par2, rng, _W[lang]['pool'] if cell in ('madeword', 'pilotword') else None)
    s = L.break_summary(L.break_parts(ps))
    ratio = s['pairs_same_start'] / s['expected']
    return lang, cell, par, par2, rep, [ratio, s['deficit'], s['Q2']['excess'], s['Q3']['excess'], s['Q2']['share'],
                                        s['Q3']['share'], s['Q2']['raw_excess'], s['Q2']['induced'], nb, nr]


def main():
    OUT.mkdir(exist_ok=True)
    t0 = time.time()
    log = open(OUT / 'cal787_log.txt', 'w', encoding='utf-8')
    res = defaultdict(list)

    def run(pool, tasks):
        for n, (lang, cell, par, par2, rep, v) in enumerate(pool.imap_unordered(task, tasks, chunksize=2)):
            res[(lang, cell, par, par2)].append(v)
            log.write(f'{lang}\t{cell}\t{par}\t{par2}\t{rep}\t' + '\t'.join(f'{x:.5f}' for x in v) + '\n')
            log.flush()
            if (n + 1) % 200 == 0:
                print(f'{n + 1}/{len(tasks)} {time.time() - t0:.0f}s', flush=True)

    with Pool(6, initializer=_init) as pool:
        run(pool, [(lang, 'pilot', f, rho, r) for lang in 'AB' for f in FS for rho in RHOS for r in range(4)])
        run(pool, [(lang, 'pilotword', 0.0, rho, r) for lang in 'AB' for rho in RHOS for r in range(4)])
        rho = {}
        for lang in 'AB':
            for f in FS:
                rho[(lang, f)] = min(RHOS, key=lambda x: abs(np.mean([v[0] for v in res[(lang, 'pilot', f, x)]]) - TARGET[lang]))
            rho[(lang, 'word')] = min(RHOS, key=lambda x: abs(np.mean([v[0] for v in res[(lang, 'pilotword', 0.0, x)]]) - TARGET[lang]))
        print('rho chosen', {f'{k[0]}|{k[1]}': v for k, v in rho.items()}, flush=True)
        tasks = []
        for lang in 'AB':
            tasks += [(lang, 'null', 0.0, 0.0, r) for r in range(200)]
            tasks += [(lang, c, phi, 0.0, r) for c, phis in (('alike', (0.05, 0.1, 0.2)), ('unlike', (0.1, 0.2, 0.4)),
                                                           ('nest', (0.05, 0.1, 0.2))) for phi in phis for r in range(40)]
            tasks += [(lang, 'none', 0.0, 0.0, r) for r in range(30)]
            tasks += [(lang, 'made', f, rho[(lang, f)], r) for f in FS for r in range(30)]
            tasks += [(lang, 'madeword', 0.0, rho[(lang, 'word')], r) for r in range(30)]
        run(pool, tasks)
    summ = {}
    for key in sorted(res):
        lang, cell, par, par2 = key
        if cell in ('pilot', 'pilotword'):
            continue
        a = np.array(res[key])
        name = f'{lang}|{cell}|{par}'
        if cell in ('null', 'alike', 'unlike', 'nest'):
            summ[name] = {'n': len(a), 'K_p01_positive': int(np.sum((a[:, 0] < 0.01) & (a[:, 1] > 0))),
                          'K_p01_negative': int(np.sum((a[:, 0] < 0.01) & (a[:, 1] < 0))), 'K_mean_z': float(a[:, 1].mean()),
                          'nest_p01': int(np.sum(a[:, 2] < 0.01)), 'nest_mean_z': float(a[:, 3].mean())}
        else:
            m, s = a.mean(0), a.std(0)
            summ[name] = {'n': len(a), 'rho': par2, 'ratio': float(m[0]), 'deficit': float(m[1]),
                          'Q2_excess': [float(m[2]), float(s[2])], 'Q3_excess': [float(m[3]), float(s[3])],
                          'Q2_share': [float(np.nanmean(a[:, 4])), float(np.nanstd(a[:, 4]))] if cell != 'none' else None,
                          'Q3_share': [float(np.nanmean(a[:, 5])), float(np.nanstd(a[:, 5]))] if cell != 'none' else None,
                          'Q2_raw_excess': float(m[6]), 'Q2_induced': float(m[7]),
                          'effective_f': float(m[8] / (m[8] + m[9])) if (m[8] + m[9]) else 0.0}
        print(name, summ[name], flush=True)
    json.dump({'seed': SEED, 'nperm': NPERM, 'target_ratio': TARGET, 'cells': summ}, open(OUT / 'cal787.json', 'w'), indent=1)
    print(f'done {time.time() - t0:.0f}s', flush=True)


if __name__ == '__main__':
    main()
