#!/usr/bin/env python3
"""PHASE_788 calibration (v2). Seed 7882. No test statistic is computed on the manuscript's own start sequences: the
manuscript gives the layout (paragraph lengths, sections, unreadable starts, head glyphs), the class marginals and
the fitted interior chain, from which synthetic start sequences are drawn.

Cells
  iid       every start drawn independently from one marginal (nothing present)
  pos       every start drawn independently from the marginal of its position class (position only)
  depth     as iid, but line 4 is drawn from the marginal with one glyph's weight multiplied by 4 (a preference
            that the four classes merge into the interior; no avoidance)
  chain w   line 2 drawn from the row of the head, then the interior chain blended with the marginal:
            T_w = (1 - w) T + w pi.  w = 0 is the fitted avoidance, w = 1 none  (avoidance only)
  mix       chain w = 0, every paragraph with its own mix of starts: all its probabilities are multiplied by
            exp(0.7 z_g), z_g standard normal for each glyph, drawn once for the paragraph
  both      line 2 from its class marginal, line 3 and the last line tilted to theirs, chain w = 0 (both)
In the chain cells line 2 after a t or k head is drawn from that glyph's own interior row, so the cell is a true null
for the comparison of lines that follow a gallows start.

  python cal788.py [workers]      default 6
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
import ls788 as L  # noqa: E402

SEED = 7882
OUT = HERE.parent / 'results'
NPERM, NBOOT = 300, 300
TK = ('t', 'k')
CELLS = [('iid', 0.0, 200), ('pos', 0.0, 200), ('depth', 0.0, 200), ('chain', 0.0, 200), ('chain', 0.5, 40),
         ('chain', 0.75, 40), ('mix', 0.0, 40), ('both', 0.0, 40)]
NAMES = ('iid', 'pos', 'chain', 'both', 'depth', 'mix')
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
        c = L.corpus(paras, lang)
        K = len(c['code'])
        lab, _ = L.flat(c['seqs'])
        cls = L.classes(c['seqs'])
        tab = L.table(lab, cls, K) + 0.5
        _W[lang] = {'c': c, 'K': K, 'cls': cls, 'cls8': L.classes8(c['seqs']), 'lens': [len(s) for s in c['seqs']],
                    'mask': [s < 0 for s in c['seqs']], 'pc': tab / tab.sum(1, keepdims=True), 'pall': tab.sum(0) / tab.sum(),
                    'fit': L.fit(c['seqs'], c['heads'], c['code'])}


def generate(lang, cell, w, rng):
    W = _W[lang]
    K, lens, f = W['K'], W['lens'], W['fit']
    if cell in ('iid', 'pos', 'depth'):
        tilted = W['pall'].copy()
        tilted[np.argsort(-W['pall'])[4]] *= 4            # the fifth commonest start, four times as likely at line 4
        tilted /= tilted.sum()
        seqs = []
        for n in lens:
            c = np.full(n, 2)
            c[0], c[1], c[-1] = 0, 1, 3
            P = W['pc'][c] if cell == 'pos' else np.tile(W['pall'], (n, 1))
            if cell == 'depth' and n >= 4:
                P[2] = tilted
            seqs.append(L._draw(P, rng))
        for s, m in zip(seqs, W['mask']):
            s[m] = -1
        return seqs
    T = (1 - w) * f['T'] + w * f['pi']
    if cell in ('chain', 'mix'):
        first = f['first'].copy()                      # line 2 continues from the head: t and k use their own rows
        for i, h in enumerate(W['c']['heads']):
            if h in TK and h in W['c']['code']:
                first[i] = f['T'][W['c']['code'][h]]
        tilt = {'all': np.exp(0.7 * rng.standard_normal((len(lens), K)))} if cell == 'mix' else None
        return L.simulate((1 - w) * first + w * f['pi'], T, lens, rng, tilt=tilt, mask=W['mask'])
    tilt = {1: W['pc'][1] / W['pall'], 'last': W['pc'][3] / W['pall']}
    return L.simulate(np.tile(W['pc'][0], (len(lens), 1)), T, lens, rng, tilt=tilt, mask=W['mask'])


def task(a):
    lang, cell, w, rep = a
    rng = np.random.default_rng([SEED, 'AB'.index(lang), NAMES.index(cell), int(w * 100), rep])
    W = _W[lang]
    c = W['c']
    seqs = generate(lang, cell, w, rng)
    full, _, _ = L.shuffle_all(seqs, rng, NPERM, W['K'])
    pt = L.position_test(seqs, rng, NPERM, W['K'])
    t4 = L.stratified_test(seqs, c['sect'], W['cls'], rng, NPERM)
    t8 = L.stratified_test(seqs, c['sect'], W['cls8'], rng, NPERM)
    g2 = [L.two_sample(L.after_gallows(seqs, c['heads'], c['code'], wh), rng, NPERM, W['K'])['p'] for wh in (TK, L.GALLOWS)]
    s = L.interior_test(seqs, rng, NPERM, NBOOT, W['K'])
    parts, _ = L.share_parts(seqs, W['K'])
    sh = L.share_summary(parts, rng, NBOOT)
    v = [full['ratio'], full['p_low'], s['ratio'], s['p_low'], s['ci_low'], s['ci_high'], s['flatness']['p_min'],
         sh['deficit'], sh['position_effect'], sh['share'], sh['ci_low'], sh['ci_high'], sh['resamples_without_deficit'] / NBOOT]
    v += [pt['p'][r]['p'] for r in (0, 1, 3)] + [t4['p_low'], t4['ratio'], t8['p_low'], t8['ratio']] + g2
    return lang, cell, w, rep, v


def main():
    OUT.mkdir(exist_ok=True)
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    t0 = time.time()
    log = open(OUT / 'cal788_log.txt', 'w', encoding='utf-8')
    res = defaultdict(list)
    tasks = [(lang, cell, w, r) for lang in 'AB' for cell, w, n in CELLS for r in range(n)]
    with Pool(workers, initializer=_init) as pool:
        for n, (lang, cell, w, rep, v) in enumerate(pool.imap_unordered(task, tasks, chunksize=2)):
            res[(lang, cell, w)].append(v)
            log.write(f'{lang}\t{cell}\t{w}\t{rep}\t' + '\t'.join(f'{x:.5f}' for x in v) + '\n')
            log.flush()
            if (n + 1) % 100 == 0:
                print(f'{n + 1}/{len(tasks)} {time.time() - t0:.0f}s', flush=True)
    summ = {}
    for (lang, cell, w), rows in sorted(res.items()):
        a = np.array(rows)
        read = a[:, 12] < 0.025
        d = {'n': len(a), 'full_ratio': float(a[:, 0].mean()), 'full_p01': int(np.sum(a[:, 1] < 0.01)),
             'S_ratio': [float(a[:, 2].mean()), float(a[:, 2].std())], 'S_p01': int(np.sum(a[:, 3] < 0.01)),
             'S_ci_covers_mean': float(np.mean((a[:, 4] <= a[:, 2].mean()) & (a[:, 5] >= a[:, 2].mean()))),
             'deficit': [float(a[:, 7].mean()), float(a[:, 7].std())],
             'position_effect': [float(a[:, 8].mean()), float(a[:, 8].std())],
             'share_read': int(read.sum()),
             'share_when_read': [float(np.mean(a[read, 9])), float(np.std(a[read, 9]))] if read.any() else None,
             'share_little': int(np.sum(read & (a[:, 11] < 0.25))), 'share_most': int(np.sum(read & (a[:, 10] > 0.5)))}
        for i, r in enumerate(('line2', 'line3', 'last')):
            d[f'P_{r}_p01'] = int(np.sum(a[:, 13 + i] < 0.01))
        d['T_p01'] = int(np.sum(a[:, 16] < 0.01))
        d['T_ratio'] = [float(a[:, 17].mean()), float(a[:, 17].std())]
        d['T8_p01'] = int(np.sum(a[:, 18] < 0.01))
        d['T8_ratio'] = [float(a[:, 19].mean()), float(a[:, 19].std())]
        d['T_and_T8_p01'] = int(np.sum((a[:, 16] < 0.01) & (a[:, 18] < 0.01)))
        d['G_tk_p01'] = int(np.nansum(a[:, 20] < 0.01))
        d['G_all_p01'] = int(np.nansum(a[:, 21] < 0.01))
        summ[f'{lang}|{cell}|{w}'] = d
        print(f'{lang}|{cell}|{w}', d, flush=True)
    json.dump({'seed': SEED, 'nperm': NPERM, 'cells': summ}, open(OUT / 'cal788.json', 'w'), indent=1)
    print(f'done {time.time() - t0:.0f}s', flush=True)


if __name__ == '__main__':
    main()
