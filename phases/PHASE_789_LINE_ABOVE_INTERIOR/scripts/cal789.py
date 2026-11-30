#!/usr/bin/env python3
"""PHASE_789 calibration (v2, after the design audit). Seed 7892. The manuscript's true line order is never evaluated: every cell starts from the
manuscript's lines in a random order inside each paragraph, and builds a world on that.

Cells (arm V)
  null            random order
  drift b         order drawn so that adjacent lines share middle words, wherever in the line they sit
  copy p          a middle word becomes the word overhead
  under p         ... the word overhead with another first glyph
  first p         ... a word of the paragraph with the first glyph of the word overhead
  avoid p         where the first glyphs agree, a word of the paragraph with another first glyph
Cells (arm X)
  null            random order
  choice b        order of whole lines drawn to avoid equal starts (first words untouched)
  clash q         where a line would start like the line above, a glyph is put in front of its first word
  redress q       dressed first words get their first glyph drawn again, never the glyph of the line above

  python cal789.py [workers]      default 1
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
import ls789 as L  # noqa: E402

SEED = 7892
OUT = HERE.parent / 'results'
NPERM, NBOOT, NMATCH = 1000, 500, 300
ALPHA = 0.01
CELLS = ([('null', 0, 200), ('drift', 0.5, 100), ('drift', 1, 100), ('drift', 3, 100)]
         + [('copy', p, 40) for p in (0.01, 0.02, 0.05)] + [('under', p, 40) for p in (0.01, 0.02, 0.05)]
         + [('first', p, 40) for p in (0.02, 0.05, 0.1)] + [('avoid', p, 40) for p in (0.25, 0.5, 1.0)]
         + [('choice', b, 100) for b in (1, 1.5, 2)] + [('clash', q, 40) for q in (0.1, 0.2, 0.35, 0.6)]
         + [('redress', q, 40) for q in (0.25, 0.5, 1.0)])
NAMES = ('null', 'drift', 'copy', 'under', 'first', 'avoid', 'choice', 'clash', 'redress')
VCELLS = ('null', 'drift', 'copy', 'under', 'first', 'avoid')
XCELLS = ('null', 'choice', 'clash', 'redress')
_W = {}


def _init():
    os.environ.setdefault('OMP_NUM_THREADS', '1')
    try:
        import psutil
        psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    except Exception:  # noqa: BLE001
        pass
    paras = L.load_zl()
    for lang in 'AB':
        pars = L.kept(paras, lang)
        V = L.interior_vocab(L.all_lines(paras, lang))
        glyphs = [g for g, _ in __import__('collections').Counter(
            L.units(w)[0] for p in pars for l in p for w in L.middle(l) if L.readable(w)).most_common(8)]
        _W[lang] = {'pars': pars, 'V': V, 'dress': L.dress_weights(pars, V), 'glyphs': glyphs}


def task(a):
    lang, cell, x, rep = a
    rng = np.random.default_rng([SEED, 'AB'.index(lang), NAMES.index(cell), int(round(x * 100)), rep])
    W = _W[lang]
    coder = L.Coder()
    ev = 0
    if cell == 'null':
        world = L.shuffled(W['pars'], rng)
    elif cell == 'drift':
        base = L.shuffled(W['pars'], rng)
        world = L.world_drift(base, [L.pair_matrices(p, coder) for p in base], x, rng)
    elif cell in ('copy', 'under', 'first', 'avoid'):
        world = L.world_echo(W['pars'], cell, x, rng, coder, W['glyphs'])
    elif cell == 'choice':
        world = L.world_choice(W['pars'], x, rng)
    elif cell == 'clash':
        world, ev = L.world_clash(W['pars'], x, rng, W['dress'])
    else:
        world, ev = L.world_redress(W['pars'], x, rng, W['dress'], W['V'])
    v = [np.nan] * 22
    if cell in VCELLS:
        r = L.v_test(world, rng, NPERM, coder)
        v[:9] = [y for s in L.STATS for y in (r[s]['p'], r[s]['z'], r[s]['elsewhere_vs_shuffle'])]
    if cell in XCELLS:
        r = L.x_test(world, W['V'], rng, NPERM, NBOOT, NMATCH)
        d = r['dressed_minus_plain']
        v[9:] = [r['ratio'], r['deficit'], r['plain']['p_low'], r['plain']['ratio'], r['dressed']['p_low'], r['dressed']['ratio'],
                  d['ci'][0], d['ci'][1], r['nested_dressed']['p_high'], r['nested_dressed']['excess'],
                  r['nested_dressed']['share_of_deficit'], r['nested_all']['p_high'], ev]
    return lang, cell, x, rep, v


def main():
    OUT.mkdir(exist_ok=True)
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    t0 = time.time()
    log = open(OUT / 'cal789_log.txt', 'w', encoding='utf-8')
    res = defaultdict(list)
    tasks = [(lang, cell, x, r) for lang in 'AB' for cell, x, n in CELLS for r in range(n)]
    with Pool(workers, initializer=_init) as pool:
        for n, (lang, cell, x, rep, v) in enumerate(pool.imap_unordered(task, tasks, chunksize=4)):
            res[(lang, cell, x)].append(v)
            log.write(f'{lang}\t{cell}\t{x}\t{rep}\t' + '\t'.join(f'{y:.5f}' for y in v) + '\n')
            log.flush()
            if (n + 1) % 200 == 0:
                print(f'{n + 1}/{len(tasks)} {time.time() - t0:.0f}s', flush=True)
    summ = {}
    for (lang, cell, x), rows in sorted(res.items()):
        a = np.array(rows)
        d = {'n': len(a)}
        if cell in VCELLS:
            for i, s in enumerate(L.STATS):
                d[f'V_{s}_fires'] = int(np.sum(a[:, 3 * i] < ALPHA / 3))
                d[f'V_{s}_z'] = [float(a[:, 3 * i + 1].mean()), float(a[:, 3 * i + 1].std())]
                d[f'V_{s}_elsewhere_vs_shuffle'] = float(a[:, 3 * i + 2].mean())
            d['V_any_fires'] = int(np.sum((a[:, [0, 3, 6]] < ALPHA / 3).any(1)))
        if cell in XCELLS:
            b = a[:, 9:]
            d.update({'X_ratio': float(b[:, 0].mean()), 'X_deficit': float(b[:, 1].mean()),
                      'X_plain_fires': int(np.sum(b[:, 2] < ALPHA)), 'X_plain_ratio': float(b[:, 3].mean()),
                      'X_dressed_fires': int(np.sum(b[:, 4] < ALPHA)), 'X_dressed_ratio': float(b[:, 5].mean()),
                      'X_diff_below': int(np.sum(b[:, 7] < 0)), 'X_diff_above': int(np.sum(b[:, 6] > 0)),
                      'X_nested_fires': int(np.sum(b[:, 8] < ALPHA)), 'X_nested_excess': [float(b[:, 9].mean()), float(b[:, 9].std())],
                      'X_nested_share': float(np.nanmean(b[:, 10])) if np.any(b[:, 10] == b[:, 10]) else None,
                      'X_events': float(b[:, 12].mean()),
                      'X_excess_per_event': float(b[:, 9].mean() / b[:, 12].mean()) if b[:, 12].mean() > 0 else None,
                      'X_nested_all_fires': int(np.sum(b[:, 11] < ALPHA))})
        summ[f'{lang}|{cell}|{x}'] = d
        print(f'{lang}|{cell}|{x}', d, flush=True)
    json.dump({'seed': SEED, 'nperm': NPERM, 'cells': summ}, open(OUT / 'cal789.json', 'w'), indent=1)
    print(f'done {time.time() - t0:.0f}s', flush=True)


if __name__ == '__main__':
    main()
