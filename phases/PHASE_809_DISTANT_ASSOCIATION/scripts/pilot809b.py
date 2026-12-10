# -*- coding: utf-8 -*-
"""PHASE_809 pilot v2 (controls only; no statistic is computed on Currier B).

Which ingredients of the SVC statistic block which no-message productions, and what power is left for content under a
code written in B-like forms?
  V0  vocabulary split by type, plain within-block permutation null, no distance terms   (pilot v1 with hand blocks)
  V1  split by family, plain null, distance bins
  V2  split by family, signature-preserving null, distance bins                           (proposed primary)
Corpora: gen809 H_C (CB-S, CB-D at several k, PHASE_800 works) and H_I settings. Output: results/pilot/pilot809b.*
"""
import json
import sys
import time
import zlib
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve()
ROOT = HERE.parents[3]
OUT = HERE.parents[1] / 'results' / 'pilot'
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE.parent))

R_NULL = 100
WORKERS = 6
VARIANTS = {'V0': dict(split_by='type', by_signature=False, dist_bins=()),
            'V1': dict(split_by='family', by_signature=False),
            'V2': dict(split_by='family', by_signature=True)}
WORKS = ['treasure_pore_men_1526', 'brunschwig_1512_v', 'henslow_1899', 'hildegard_physica',
         'brunschwig_1500_herbal', 'turner_herbal_1568', 'paynell_regimen_1528', 'pseudo_lull_testamentum',
         'sevillana_medicina_1545', 'livre_des_simples']
_FK = None


def idle():
    try:
        import psutil
        psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    except Exception:
        pass


def init_worker():
    global _FK
    idle()
    import core809 as C
    _FK = C.FormKeys()


def task(args):
    label, meta, pages, blocks = args
    import core809 as C
    t0 = time.time()
    res = {}
    for v, kw in VARIANTS.items():
        res[v] = C.evaluate(pages, blocks, _FK, seed=809, R=R_NULL, **kw)
    return label, meta, res, time.time() - t0


def main():
    idle()
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    import gen809 as G
    from collections import Counter
    sk = G.skeleton()
    B, folios, order, blocks = sk['B'], sk['folios'], sk['order'], sk['blocks']
    log = [f"skeleton: {len(order)} pages, {sk['n']} tokens; blocks " +
           ', '.join(f"{k[0]}-{k[1]} {len(b)}" for k, b in zip(sk['block_keys'], blocks))]
    print(log[-1], flush=True)
    b_counter = Counter(w for ln in B for w in ln if w is not None)
    tasks = []
    bb = G.Backbone(sk)
    for kind, kw in G.HI_SETTINGS:
        rng = np.random.default_rng(zlib.crc32(G.label_hi(kind, kw).encode()))
        lines = bb.make(kind, rng, **kw)
        tasks.append(('HI ' + G.label_hi(kind, kw), {'family': 'HI', 'kind': kind, **kw},
                      G.pages_of(lines, folios, order), blocks))
    print(f"H_I corpora built ({time.time() - t0:.0f}s)", flush=True)
    fp = G.FormPool(b_counter, n_synth=150000)
    print(f"form pool {len(fp.pool)} ({time.time() - t0:.0f}s)", flush=True)
    works = G.load_works()
    for wid in WORKS:
        toks = works[wid]['tokens']
        for code, ks in (('CB-S', (1, 4, 16)), ('CB-D', (1, 4, 16))):
            for k in ks:
                rng = np.random.default_rng(zlib.crc32(f'{wid}|{code}|{k}'.encode()))
                stream = G.stretch(toks, sk['n'], rng)
                if code == 'CB-S':
                    enc = G.cb_synth(stream, k, rng, fp)
                else:
                    enc = G.cb_deficit(stream, k, rng, b_counter, seed=int(rng.integers(2**31)))
                tasks.append((f'HC {code} k={k} {wid}', {'family': 'HC', 'code': code, 'k': k, 'work': wid,
                                                         'genre': works[wid]['genre']},
                              G.pages_of(G.pour(enc, B), folios, order), blocks))
    print(f"{len(tasks)} corpora ({time.time() - t0:.0f}s)", flush=True)
    results = []
    with Pool(WORKERS, initializer=init_worker) as pool:
        for label, meta, res, dt in pool.imap_unordered(task, tasks):
            results.append({'label': label, 'meta': meta, 'res': res})
            msg = f"{label:52s} " + '  '.join(f"{v} {r['obs']:+.3f} z {r['z']:+6.2f}" for v, r in res.items()) + \
                  f"  types {res['V2']['n_types']}  ({dt:.0f}s)"
            print(msg, flush=True)
            log.append(msg)
            (OUT / 'pilot809b.json').write_text(json.dumps(results, indent=1), encoding='utf-8')
    log.append(f'runtime {time.time() - t0:.0f} s')
    (OUT / 'pilot809b_log.txt').write_text('\n'.join(log) + '\n', encoding='utf-8')
    print(log[-1], flush=True)


if __name__ == '__main__':
    main()
