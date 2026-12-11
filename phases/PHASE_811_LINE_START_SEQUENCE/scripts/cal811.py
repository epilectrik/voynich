#!/usr/bin/env python3
"""PHASE_811 calibration (before the lock; revised after the lean-expert design audit). Uses B's and A's interior
starts only through draws of the null N (order destroyed), position-marginal slopes, and published ratios (C2101
by glyph; PHASE_788 line-3 and last-line ratios); computes no statistic of the real line order.

Cells (B; A where marked):
 C0   size: data are one draw of N (certifies the sampler and p-values only)                       [B, A]
 C0b  H0' glyph-specific avoidance (lambda = B's published by-glyph ratios, and an exaggerated set)
 C0c  H0' position effects at the interior's ends (PHASE_788 line-3 / last-line ratios, ^1 and ^3)
 C1   letter-stream plants, four languages, greedy maps (jitter 0.3), fractions 1, .75, .5, .25    [B; A 1, .75, .5]
 C1b  as C1 with maps whose mapped stream reproduces B's interior same-start ratio in B's metric (0.465-0.732)
 C2   drift with depth along B's own slopes, inside N's constraint set (avoidance kept), gamma 10, 15
 C3   reversible (time-symmetric) chain over the pooled marginal, eps 0.5, 0.75
 C4   look-alike neighbours avoided with weight w inside N's constraint set                         [B, A]
 C5   descriptive: letter streams (same-neighbour ratio, entropy), raw and mapped streams in B's metric (chunks of
      B's interior lengths, observed / exact within-chunk expectation)
Output: results/cal811.json (after every cell), results/cal811_log.txt. Workers at Idle priority.
"""
import json
import math
import sys
import time
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lsq811 as Q  # noqa: E402

PH = Q.HERE.parent
OUT = PH / 'results'
P810 = PH.parent / 'PHASE_810_GLYPH_UNIT_COMPRESSION' / 'data'
LANGS = {'LAT': 'LAT-EBEN', 'GER': 'GER-BR1500', 'ITA': 'ITA-DANTE', 'ENG': 'ENG-691'}
NNULL = 500
SEED = 811
NWORK = 6
B_RATIO_CI = (0.465, 0.732)          # C2103 S, B interior same-start ratio, about 90% interval
LAM1 = {'q': .30, 'ch': .05, 'o': .50, 'd': .67, 'y': .73, 't': .74, 's': .98}       # C2101 / PHASE_786 by glyph
LAM2 = {'q': .10, 'ch': .02, 'o': .20, 'd': 1.0, 'y': 1.0, 't': .5, 's': 1.6, 'sh': 1.2, 'l': 1.2}
L3 = {'d': 55 / 53.5, 'y': 46 / 56.2, 'q': 53 / 36.8, 's': 36 / 42.3, 'o': 24 / 36.5, 't': 25 / 21.4, 'sh': 17 / 11.6,
      'l': 9 / 8.4, 'ch': 8 / 8.1}       # PHASE_788 ZL B line 3, observed / expected
LL = {'d': 45 / 53.3, 'y': 62 / 56.2, 'q': 23 / 36.7, 's': 51 / 42.2, 'o': 33 / 36.9, 't': 19 / 21.3, 'sh': 13 / 11.7,
      'l': 13 / 8.5, 'ch': 9 / 8.0}      # PHASE_788 ZL B last line, observed / expected
G = {}


def slopes(seqs):
    out = {}
    lab = np.concatenate(seqs)
    for g in np.unique(lab[lab >= 0]):
        num = den = 0.0
        for s in seqs:
            ok = s >= 0
            if ok.sum() < 2:
                continue
            x = (np.arange(len(s)) / (len(s) - 1))[ok]
            y = (s[ok] == g).astype(float)
            x, y = x - x.mean(), y - y.mean()
            num += np.sum(x * y)
            den += np.sum(x * x)
        out[int(g)] = num / den
    return out


def rms(sl):
    return float(np.sqrt(np.mean([v * v for v in sl.values()])))


def init(data):
    try:
        import psutil
        psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    except Exception:  # noqa: BLE001
        pass
    G.update(data)


def planted_ratio(pl, flag):
    o, e = Q.L8.exact_parts([s for s, f in zip(pl, flag) if f])
    return float(o.sum() / e.sum()) if e.sum() else float('nan')


def make_fn(cell, rng):
    lang, kind, arg = cell['lang'], cell['kind'], cell.get('arg')
    d = G['d'][lang]
    seqs = d['seqs']
    code = {v: k for k, v in d['names'].items()}
    if kind == 'C0':
        return lambda: (Q.resample_null(seqs, rng), {})
    if kind == 'C0b':
        lam = np.full(len(d['names']), .65)
        for g, v in (LAM1 if arg == 1 else LAM2).items():
            if g in code:
                lam[code[g]] = v
        return lambda: (Q.plant_glyph_avoid(Q.resample_null(seqs, rng), lam, rng), {})
    if kind == 'C0c':
        w0 = {code[g]: v ** arg for g, v in L3.items() if g in code}
        wl = {code[g]: v ** arg for g, v in LL.items() if g in code}
        return lambda: (Q.plant_interior_ends(Q.resample_null(seqs, rng), w0, wl, rng), {})
    if kind in ('C1', 'C1b'):
        lg, frac = arg
        stream = G['streams'][lg]
        pool = G['maps'][lang][lg] if kind == 'C1b' else None

        def mk():
            lmap = (pool[int(rng.integers(len(pool)))] if kind == 'C1b'
                    else Q.greedy_map(G['lf'][lg], G['target'][lang], rng, jitter=0.3))
            pl, flag = Q.plant_message(Q.resample_null(seqs, rng), stream, lmap, frac, rng)
            return pl, {'planted_same_ratio': planted_ratio(pl, flag)}
        return mk
    if kind == 'C2':
        sl = G['slopes']

        def mk():
            pl = Q.plant_drift(Q.resample_null(seqs, rng), sl, rng, arg)
            return pl, {'rms_slope': rms(slopes(pl)), 'same': float(sum(Q.same_adj(s) for s in pl))}
        return mk
    if kind == 'C3':
        return lambda: (Q.plant_reversible(seqs, arg, rng), {})
    if kind == 'C4':
        return lambda: (Q.plant_lookalike_avoid(Q.resample_null(seqs, rng), d, arg, rng), {})
    raise ValueError(kind)


def run_cell(args):
    cell, ss = args
    rng = np.random.default_rng(ss)
    d = G['d'][cell['lang']]
    mk = make_fn(cell, rng)
    t0 = time.time()
    rows, extra, skips = [], [], 0
    for _ in range(cell['n']):
        try:
            data, info = mk()
            e = Q.evaluate(data, d, rng, nnull=NNULL)
        except Q.SlowSampler:
            skips += 1
            continue
        rows.append([e['G2']['p_high'], e['ASYM']['p_high'], e['ASYM_TRIM']['p_high'], e['LOOK']['p_low'],
                     e['G2']['z'], e['ASYM']['z'], e['LOOK']['ratio']])
        extra.append(info)
    r = np.array(rows)
    out = {'cell': cell, 'n_done': len(rows), 'skips': skips, 'seconds': round(time.time() - t0)}
    for j, k in enumerate(('G2', 'ASYM', 'ASYM_TRIM')):
        out[k] = {'rej01': float(np.mean(r[:, j] <= 0.01)), 'rej05': float(np.mean(r[:, j] <= 0.05))}
    out['LOOK'] = {'rej05': float(np.mean(r[:, 3] <= 0.05)), 'ratio_median': float(np.nanmedian(r[:, 6]))}
    out['G2_z_median'] = float(np.median(r[:, 4]))
    out['ASYM_z_median'] = float(np.median(r[:, 5]))
    for k in (extra[0] if extra else {}):
        v = [x[k] for x in extra if not (isinstance(x[k], float) and math.isnan(x[k]))]
        out[k + '_mean'] = float(np.mean(v)) if v else float('nan')
    return out


def cells():
    out = [{'lang': 'B', 'kind': 'C0', 'n': 400}]
    out += [{'lang': 'B', 'kind': 'C0b', 'arg': a, 'n': 200} for a in (1, 2)]
    out += [{'lang': 'B', 'kind': 'C0c', 'arg': a, 'n': 200} for a in (1, 3)]
    out += [{'lang': 'B', 'kind': 'C1', 'arg': (lg, f), 'n': 100} for lg in LANGS for f in (1.0, 0.75, 0.5, 0.25)]
    out += [{'lang': 'B', 'kind': 'C1b', 'arg': (lg, f), 'n': 100} for lg in LANGS for f in (1.0, 0.75, 0.5)]
    out += [{'lang': 'B', 'kind': 'C2', 'arg': g, 'n': 200} for g in (10.0, 15.0)]
    out += [{'lang': 'B', 'kind': 'C3', 'arg': e, 'n': 200} for e in (0.5, 0.75)]
    out += [{'lang': 'B', 'kind': 'C4', 'arg': w, 'n': 100} for w in (0.5, 0.25, 0.1, 1e-6)]
    out += [{'lang': 'A', 'kind': 'C0', 'n': 200}]
    out += [{'lang': 'A', 'kind': 'C1', 'arg': (lg, f), 'n': 60} for lg in LANGS for f in (1.0, 0.75, 0.5)]
    out += [{'lang': 'A', 'kind': 'C4', 'arg': w, 'n': 60} for w in (0.25, 1e-6)]
    return out


def label(c):
    a = c.get('arg')
    a = '' if a is None else (f'{a[0]} frac {a[1]}' if isinstance(a, tuple) else f'{a:g}')
    return f"{c['lang']} {c['kind']} {a}".strip()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    fh = open(OUT / 'cal811_log.txt', 'w', encoding='utf-8')

    def log(m):
        print(m, flush=True)
        fh.write(m + '\n')
        fh.flush()
    t0 = time.time()
    rng = np.random.default_rng(SEED)
    paras = Q.L6.load_zl()
    d = {lang: Q.interior_corpus(paras, lang) for lang in ('B', 'A')}
    streams = {k: Q.letter_stream(P810 / f'{v}.json') for k, v in LANGS.items()}
    lf = {k: Counter(s) for k, s in streams.items()}
    target = {lang: Counter(int(x) for x in np.concatenate(d[lang]['seqs']) if x >= 0) for lang in d}
    res = {'settings': {'nnull': NNULL, 'seed': SEED, 'B_ratio_ci': B_RATIO_CI}}

    # C5 descriptive and the C1b map pools (B only)
    c5, maps = {}, {'B': {}}
    lens = [len(s) for s in d['B']['seqs']]
    for lg, s in streams.items():
        f = np.array(list(lf[lg].values()), float) / len(s)
        same = sum(1 for a, b in zip(s[:-1], s[1:]) if a == b) / (len(s) - 1)
        ident = {c: i for i, c in enumerate(sorted(lf[lg]))}
        raw_para = Q.mapped_same_ratio_para(s, ident, lens, rng, reps=40)
        greedy = [Q.mapped_same_ratio_para(s, Q.greedy_map(lf[lg], target['B'], rng, jitter=0.3), lens, rng)
                  for _ in range(300)]
        pool, tried = [], 0
        while len(pool) < 300 and tried < 20000:
            m = Q.greedy_map(lf[lg], target['B'], rng, jitter=(0.3, 1.0, 2.0)[tried % 3])
            tried += 1
            if B_RATIO_CI[0] <= Q.mapped_same_ratio_para(s, m, lens, rng) <= B_RATIO_CI[1]:
                pool.append(m)
        maps['B'][lg] = pool
        c5[lg] = {'letters': len(s), 'entropy_bits': float(-np.sum(f * np.log2(f))),
                  'same_neighbour_ratio_raw_global': float(same / np.sum(f * f)),
                  'same_ratio_raw_letters_B_metric': raw_para,
                  'greedy_mapped_ratio_B_metric_median': float(np.median(greedy)),
                  'greedy_mapped_ratio_B_metric_5_95': [float(np.quantile(greedy, .05)), float(np.quantile(greedy, .95))],
                  'C1b_pool': len(pool), 'C1b_tried': tried}
    res['C5'] = c5
    log('C5: ' + json.dumps(c5))
    for lang in d:
        lab = np.concatenate(d[lang]['seqs'])
        f = np.bincount(lab[lab >= 0]) / np.sum(lab >= 0)
        f = f[f > 0]
        res[f'{lang}_start_entropy_bits'] = float(-np.sum(f * np.log2(f)))
    sl = slopes(d['B']['seqs'])
    res['B_observed_rms_slope'] = rms(sl)
    log(f"start entropy B {res['B_start_entropy_bits']:.2f}, A {res['A_start_entropy_bits']:.2f} bits; "
        f"B observed RMS depth slope {rms(sl):.3f}")

    data = {'d': d, 'streams': streams, 'lf': lf, 'target': target, 'maps': maps, 'slopes': sl}
    cl = cells()
    seeds = np.random.SeedSequence(SEED).spawn(len(cl))
    res['cells'] = {}
    with Pool(NWORK, initializer=init, initargs=(data,)) as pool:
        for out in pool.imap_unordered(run_cell, list(zip(cl, seeds))):
            lb = label(out['cell'])
            res['cells'][lb] = out
            extra = '  '.join(f'{k} {v:.3f}' for k, v in out.items() if k.endswith('_mean'))
            log(f"{lb:<24s} n {out['n_done']:>3} (skips {out['skips']})  G2 {out['G2']['rej01']:.3f}/{out['G2']['rej05']:.3f}  "
                f"ASYM {out['ASYM']['rej01']:.3f}/{out['ASYM']['rej05']:.3f}  ASYM_TRIM {out['ASYM_TRIM']['rej01']:.3f}/"
                f"{out['ASYM_TRIM']['rej05']:.3f}  LOOK(.05) {out['LOOK']['rej05']:.3f} ratio {out['LOOK']['ratio_median']:.2f}  "
                f"zG2 {out['G2_z_median']:+.1f} zASYM {out['ASYM_z_median']:+.1f}  {extra}  ({out['seconds']} s)")
            (OUT / 'cal811.json').write_text(json.dumps(res, indent=1, default=str), encoding='utf-8')
    log(f'total {time.time() - t0:.0f} s')
    fh.close()


if __name__ == '__main__':
    main()
