# -*- coding: utf-8 -*-
"""PHASE_809 pilot v3 (controls only; no statistic is computed on Currier B).

Do pair covariates for glyph-feature similarity of the two pages (6 profile spaces) absorb page registers, including
registers on features outside the null's signature, while keeping power for content under a code?
Blocks with >= 10 pages only (B-2 19, H-2 20, S-3 23), so that the covariates leave residual degrees of freedom.
  V2b  split by family, signature null, distance bins                        (pilot v2 primary on the large blocks)
  V4p  split by family, plain within-block null, distance bins + covariates
  V4s  split by family, signature null, distance bins + covariates
Output: results/pilot/pilot809c.*
Record note (2026-12-09): never run as a whole. Its covariate variants were tried only in a console smoke test
(two corpora, R = 20); no results were saved. Superseded by pilot809d.py (V5) and core809b.py.
"""
import json
import sys
import time
import zlib
from collections import Counter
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
VARIANTS = {'V2b': dict(split_by='family', by_signature=True),
            'V4p': dict(split_by='family', by_signature=False, covariates=True),
            'V4s': dict(split_by='family', by_signature=True, covariates=True)}
WORKS = ['treasure_pore_men_1526', 'brunschwig_1512_v', 'hildegard_physica', 'brunschwig_1500_herbal',
         'paynell_regimen_1528', 'pseudo_lull_testamentum']
HI = [('G0', {}), ('G2', {'kappa': 0.25}), ('COIN', {}),
      ('REG', {'R': 3, 'kappa': 0.5}), ('REG', {'R': 5, 'kappa': 0.25}),
      ('REGX', {'R': 3, 'kappa': 0.5}), ('REGX', {'R': 5, 'kappa': 0.25}),
      ('AR-T', {'kappa': 0.25, 'rho': 0.9, 'order': 'bound'}), ('AR-T', {'kappa': 1.0, 'rho': 0.7, 'order': 'bound'}),
      ('AR-T', {'kappa': 0.25, 'rho': 0.9, 'order': 'quire'}), ('AR-F', {'kappa': 0.25, 'rho': 0.9, 'order': 'quire'}),
      ('MOOD', {'R': 3, 'kappa': 1.0})]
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
    res = {v: C.evaluate(pages, blocks, _FK, seed=809, R=R_NULL, **kw) for v, kw in VARIANTS.items()}
    return label, meta, res, time.time() - t0


def main():
    idle()
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    import gen809 as G
    sk = G.skeleton()
    B, folios, order = sk['B'], sk['folios'], sk['order']
    blocks = [b for b in sk['blocks'] if len(b) >= 10]
    keys = [k for k, b in zip(sk['block_keys'], sk['blocks']) if len(b) >= 10]
    log = [f"blocks used: " + ', '.join(f"{k[0]}-{k[1]} {len(b)}" for k, b in zip(keys, blocks))]
    print(log[-1], flush=True)
    b_counter = Counter(w for ln in B for w in ln if w is not None)
    prof, gp = G.b_page_profiles(sk)
    sf = G.slot_folios(sk)
    bb = G.Backbone(sk)
    tasks = []
    for kind, kw in HI + [('REG-B', {})]:
        lab = G.label_hi(kind, kw)
        rng = np.random.default_rng(zlib.crc32(lab.encode()))
        args = dict(kw, prof=prof, gp=gp) if kind == 'REG-B' else kw
        lines = bb.make(kind, rng, **args)
        tasks.append(('HI ' + lab, {'family': 'HI', 'kind': kind, **kw}, G.pages_of(lines, folios, order), blocks))
    fp = G.FormPool(b_counter, n_synth=150000)
    works = G.load_works()
    for wid in WORKS:
        toks = works[wid]['tokens']
        for code, ks in (('CB-S', (1, 4, 16)), ('CB-SR', (4, 16)), ('CB-RX', (4, 16)), ('CB-D', (4,))):
            for k in ks:
                rng = np.random.default_rng(zlib.crc32(f'{wid}|{code}|{k}'.encode()))
                stream = G.stretch(toks, sk['n'], rng)
                if code == 'CB-S':
                    enc = G.cb_synth(stream, k, rng, fp)
                elif code == 'CB-SR':
                    enc = G.cb_register(stream, k, rng, fp, sf, prof, gp)
                elif code == 'CB-RX':
                    enc = G.cb_regx(stream, k, rng, fp, sf, bb)
                else:
                    enc = G.cb_deficit(stream, k, rng, b_counter, seed=int(rng.integers(2**31)))
                tasks.append((f'HC {code} k={k} {wid}', {'family': 'HC', 'code': code, 'k': k, 'work': wid},
                              G.pages_of(G.pour(enc, B), folios, order), blocks))
    print(f"{len(tasks)} corpora ({time.time() - t0:.0f}s)", flush=True)
    results = []
    with Pool(WORKERS, initializer=init_worker) as pool:
        for label, meta, res, dt in pool.imap_unordered(task, tasks):
            results.append({'label': label, 'meta': meta, 'res': res})
            msg = f"{label:50s} " + '  '.join(f"{v} {r['obs']:+.3f}/{r['null_mean']:+.3f} z {r['z']:+6.2f}"
                                              for v, r in res.items()) + f"  ({dt:.0f}s)"
            print(msg, flush=True)
            log.append(msg)
            (OUT / 'pilot809c.json').write_text(json.dumps(results, indent=1), encoding='utf-8')
    log.append(f'runtime {time.time() - t0:.0f} s')
    (OUT / 'pilot809c_log.txt').write_text('\n'.join(log) + '\n', encoding='utf-8')
    print(log[-1], flush=True)


if __name__ == '__main__':
    main()
