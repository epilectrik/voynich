# -*- coding: utf-8 -*-
"""PHASE_809 calibration (controls only; no statistic of this phase is computed on Currier B).

Statistic: core809b W (per-half register model LEAN, residual kinds Pearson / Freeman-Tukey / winsorised, one dummy
per transcript-order distance, blocks B-2 and S-3), null: Mantel page relabelling (R_NULL), M_SPLITS splits.

--size   no-message productions, SEEDS seeds each (settings in SIZE_SETTINGS; register settings at B-matched
         strength are passed with --reg "KIND:R:kappa,...", chosen from results/prelock/regmatch809_v2).
--power  coded texts (CB-S, CB-SR) of every HERBAL / RECIPE / REGIMEN / TREATISE work of at least one stretch
         (21,610 tokens), non-overlapping stretches (up to 3 per work), k in K_GRID. Each coded control also gets
         PHASE_801/804's page statistics priv, rep, loc2 (median over PHASE_804's 100 half-samples), from which the
         B-matched k per work is read (rep inside B's published band 0.012-0.020).
For every size corpus the same page statistics are computed (audit required edit 5).
Output: results/calib/size809.json, power809.json (+ logs)
"""
import json
import sys
import time
import zlib
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve()
ROOT = HERE.parents[3]
OUT = HERE.parents[1] / 'results' / 'calib'
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE.parent))

WORKERS = 6
M_SPLITS = 20
R_NULL = 1000
RESID = ('pearson', 'ft', 'winsor')
SEEDS = 8
K_GRID = (1, 2, 4, 8, 12, 16, 24, 32)
GENRES = ('HERBAL', 'RECIPE', 'REGIMEN', 'TREATISE')
SIZE_SETTINGS = [
    ('G0', {}), ('G1', {'kappa': 0.25}), ('G1', {'kappa': 0.5}), ('G1', {'kappa': 1.0}), ('G2', {'kappa': 0.25}),
    ('G2', {'kappa': 0.5}), ('G2', {'kappa': 1.0}),
    ('G3', {'lam': 0.15}), ('COIN', {}), ('REG-B', {}),
    ('AR-T', {'kappa': 0.25, 'rho': 0.9, 'order': 'bound'}), ('AR-T', {'kappa': 0.25, 'rho': 0.95, 'order': 'bound'}),
    ('AR-F', {'kappa': 0.25, 'rho': 0.9, 'order': 'bound'}), ('AR-F', {'kappa': 0.25, 'rho': 0.95, 'order': 'bound'}),
]
BOUNDARY_SETTINGS = [
    ('MOOD', {'R': 3, 'kappa': 1.0}), ('AR-T', {'kappa': 0.25, 'rho': 0.9, 'order': 'quire'}),
    ('AR-T', {'kappa': 0.25, 'rho': 0.9, 'order': 'sheet'}),
]
_ST = {}


def idle():
    try:
        import psutil
        psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    except Exception:
        pass


# ------------------------------------------------------------------------------------------------ page statistics
def half_splits(folios):
    fol_list = sorted(set(folios))                       # as PHASE_804 gen804.main (text-sorted folio ids)
    srng = np.random.default_rng(804)
    out = []
    for _ in range(50):
        p = list(srng.permutation(fol_list))
        out.append((set(p[:len(p) // 2]), set(p[len(p) // 2:])))
    return out


def page_stats(ents):
    """priv, rep, loc2 exactly as PHASE_801 f7_generators.stats."""
    ents = [e for e in ents if e]
    N = sum(map(len, ents))
    sizes = np.array([len(e) for e in ents], float)
    tot = Counter(t for e in ents for t in e)
    df = Counter()
    for e in ents:
        df.update(set(e))
    priv = sum(1 for e in ents for t in e if df[t] == 1) / N
    n_priv = n_rep = 0
    for e in ents:
        for k, c in Counter(e).items():
            if df[k] == 1:
                n_priv += 1
                n_rep += c >= 2
    occ = defaultdict(list)
    for i, e in enumerate(ents):
        for t in e:
            if tot[t] == 2:
                occ[t].append(i)
    exp2 = (sizes * (sizes - 1)).sum() / (N * (N - 1))
    loc2 = np.mean([a == b for a, b in occ.values()]) / exp2 if occ else float('nan')
    return {'priv': priv, 'rep': n_rep / n_priv if n_priv else float('nan'), 'loc2': float(loc2)}


def half_sample_stats(lines, folios, splits):
    vals = defaultdict(list)
    for a, b in splits:
        for keep in (a, b):
            d = defaultdict(list)
            for ln, f in zip(lines, folios):
                if f in keep:
                    d[f].extend(w for w in ln if w is not None)
            s = page_stats([d[f] for f in sorted(d)])
            for k, v in s.items():
                vals[k].append(v)
    return {k: float(np.nanmedian(v)) for k, v in vals.items()}


# ------------------------------------------------------------------------------------------------ workers
def init_worker():
    idle()
    import gen809 as G
    import core809b as W
    sk = G.skeleton()
    keys = [('B', '2'), ('S', '3')]
    _ST['blocks'] = [sk['blocks'][sk['block_keys'].index(k)] for k in keys]
    _ST['pos'] = {i: i for i in range(len(sk['order']))}
    _ST['fk'] = W.FormKeys()
    _ST['folios'] = sk['folios']
    _ST['order'] = sk['order']
    _ST['splits'] = half_splits(sk['folios'])


def task(args):
    label, meta, lines = args
    import gen809 as G
    import core809b as W
    t0 = time.time()
    pages = G.pages_of(lines, _ST['folios'], _ST['order'])
    res = W.mantel(pages, _ST['blocks'], _ST['pos'], _ST['fk'], seed=809, R=R_NULL, m_splits=M_SPLITS, resid=RESID)
    ps = half_sample_stats(lines, _ST['folios'], _ST['splits'])
    prof = W.register_profile(pages, _ST['blocks'], _ST['fk'], unit='type')
    return label, meta, res, ps, prof, time.time() - t0


def run(tasks, name, log):
    out = []
    with Pool(WORKERS, initializer=init_worker) as pool:
        for label, meta, res, ps, prof, dt in pool.imap_unordered(task, tasks):
            out.append({'label': label, 'meta': meta, 'W': res, 'page_stats': ps, 'type_profile': prof})
            msg = (f"{label:44s} " + '  '.join(f"{k} z {res[k]['z']:+5.2f}" for k in RESID + tuple(x + '_std' for x in RESID)) +
                   f"  rep {ps['rep']:.4f} loc2 {ps['loc2']:.2f}  ({dt:.0f}s)")
            print(msg, flush=True)
            log.append(msg)
            (OUT / f'{name}.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
            (OUT / f'{name}_log.txt').write_text('\n'.join(log) + '\n', encoding='utf-8')
    return out


def main():
    idle()
    OUT.mkdir(parents=True, exist_ok=True)
    import gen809 as G
    sk = G.skeleton()
    B, folios = sk['B'], sk['folios']
    t0 = time.time()
    if '--size' in sys.argv:
        settings = list(SIZE_SETTINGS)
        if '--reg' in sys.argv:
            for item in sys.argv[sys.argv.index('--reg') + 1].split(','):
                kind, R, kap = item.split(':')
                settings.append((kind, {'R': int(R), 'kappa': float(kap)}))
        settings += [(k, dict(kw, boundary=True)) for k, kw in BOUNDARY_SETTINGS]
        bb = G.Backbone(sk)
        prof, gp = G.b_page_profiles(sk)
        tasks = []
        for kind, kw in settings:
            kw = dict(kw)
            boundary = kw.pop('boundary', False)
            for s in range(SEEDS if not boundary else 3):
                lab = G.label_hi(kind, kw)
                rng = np.random.default_rng(zlib.crc32(f'size|{lab}|{s}'.encode()))
                args = dict(kw, prof=prof, gp=gp) if kind == 'REG-B' else kw
                lines = bb.make(kind, rng, **args)
                tasks.append((f'{lab} s{s}', {'kind': kind, 'kw': kw, 'seed': s, 'boundary': boundary}, lines))
        print(f"size: {len(tasks)} corpora built ({time.time() - t0:.0f}s)", flush=True)
        run(tasks, 'size809', [f'size panel, {len(tasks)} corpora, M {M_SPLITS}, R {R_NULL}'])
    if '--power' in sys.argv:
        b_counter = Counter(w for ln in B for w in ln if w is not None)
        prof, gp = G.b_page_profiles(sk)
        sf = G.slot_folios(sk)
        fp = G.FormPool(b_counter, n_synth=260000)
        works = G.load_works()
        n = sk['n']
        tasks = []
        for wid, w in sorted(works.items()):
            if w['genre'] not in GENRES or len(w['tokens']) < n:
                continue
            n_str = min(3, len(w['tokens']) // n)
            for s in range(n_str):
                stream = w['tokens'][s * n:(s + 1) * n]
                for code in ('CB-S', 'CB-SR'):
                    for k in K_GRID:
                        if code == 'CB-SR' and k == 1:
                            continue                     # identical to CB-S at k = 1
                        rng = np.random.default_rng(zlib.crc32(f'power|{wid}|{s}|{code}|{k}'.encode()))
                        enc = (G.cb_synth(stream, k, rng, fp) if code == 'CB-S' else
                               G.cb_register(stream, k, rng, fp, sf, prof, gp))
                        tasks.append((f'{code} k={k} {wid} s{s}',
                                      {'code': code, 'k': k, 'work': wid, 'stretch': s, 'genre': w['genre'],
                                       'language': w['language']}, G.pour(enc, B)))
        print(f"power: {len(tasks)} corpora built ({time.time() - t0:.0f}s)", flush=True)
        run(tasks, 'power809', [f'power panel, {len(tasks)} corpora, M {M_SPLITS}, R {R_NULL}'])


if __name__ == '__main__':
    main()
