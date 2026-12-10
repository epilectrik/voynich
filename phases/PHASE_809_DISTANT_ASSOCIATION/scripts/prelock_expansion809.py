# -*- coding: utf-8 -*-
"""PHASE_809 pre-lock (controls only): calibration of the model-expansion secondary (pre-registration v2 section 8).

For every power-panel work, CB-SR at the work's B-matched k (stretch 0), and for leaking no-message registers
(REGX R 5 kappa 0.25, REGY R 3 kappa 4, one seed each), W under the LEAN and the EXPANDED register models (winsorised
residuals, raw variant, M = 20, Mantel R = 1000). The ratio expanded/lean of (obs - null mean) is the shrinkage a
content-like association shows when the model grows; register leaks should shrink more where the added features
cover them. Also: the power panel's Mantel null sd range at k <= K* (= 4) for the transfer check.
Output: results/prelock/expansion809.json, expansion809_log.txt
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
OUT = HERE.parents[1] / 'results' / 'prelock'
CAL = HERE.parents[1] / 'results' / 'calib'
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE.parent))
KIND = 'winsor'
_ST = {}


def idle():
    try:
        import psutil
        psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    except Exception:
        pass


def init_worker(bigrams):
    idle()
    import gen809 as G
    import core809b as W
    sk = G.skeleton()
    _ST['blocks'] = [sk['blocks'][sk['block_keys'].index(k)] for k in (('B', '2'), ('S', '3'))]
    _ST['pos'] = {i: i for i in range(len(sk['order']))}
    _ST['fk'] = W.FormKeys()
    _ST['folios'], _ST['order'] = sk['folios'], sk['order']
    _ST['bigrams'] = bigrams


def task(args):
    label, lines = args
    import gen809 as G
    import core809b as W
    t0 = time.time()
    pages = G.pages_of(lines, _ST['folios'], _ST['order'])
    out = {}
    for model in ('lean', 'expanded'):
        r = W.mantel(pages, _ST['blocks'], _ST['pos'], _ST['fk'], seed=809, R=1000, m_splits=20, resid=(KIND,),
                     model=model, bigrams=_ST['bigrams'] if model == 'expanded' else ())
        out[model] = {'obs': r[KIND]['obs'], 'null_mean': r[KIND]['null_mean'], 'z': r[KIND]['z'],
                      'fit_log': r['fit_log']}
    return label, out, time.time() - t0


def main():
    idle()
    import gen809 as G
    import core809b as W
    sk = G.skeleton()
    B = sk['B']
    btypes = sorted({w for ln in B for w in ln if w is not None})
    bigrams = W.common_bigrams(btypes)
    power = json.load(open(CAL / 'power809.json', encoding='utf-8'))
    rep = defaultdict(lambda: defaultdict(list))
    for r in power:
        m = r['meta']
        if m['code'] == 'CB-S':
            rep[m['work']][m['k']].append(r['page_stats']['rep'])
    bmk = {w: next((k for k in sorted(d) if np.median(d[k]) <= 0.020), None) for w, d in rep.items()}
    sds = [r['W'][KIND]['null_sd'] for r in power if r['meta']['k'] <= 4]
    b_counter = Counter(w for ln in B for w in ln if w is not None)
    prof, gp = G.b_page_profiles(sk)
    sf = G.slot_folios(sk)
    fp = G.FormPool(b_counter, n_synth=260000)
    works = G.load_works()
    tasks = []
    for wid, k in sorted(bmk.items()):
        if k is None:
            continue
        stream = works[wid]['tokens'][:sk['n']]
        rng = np.random.default_rng(zlib.crc32(f'power|{wid}|0|CB-SR|{k}'.encode()))      # as calib809
        tasks.append((f'CB-SR k={k} {wid} s0', G.pour(G.cb_register(stream, k, rng, fp, sf, prof, gp), B)))
    bb = G.Backbone(sk)
    for kind, kw in (('REGX', {'R': 5, 'kappa': 0.25}), ('REGY', {'R': 3, 'kappa': 4.0})):
        lab = G.label_hi(kind, kw)
        tasks.append((f'{lab} (leaking register)', bb.make(kind, np.random.default_rng(zlib.crc32(lab.encode())), **kw)))
    res, log = {}, [f"transfer reference: power-panel Mantel null sd at k <= 4 ({KIND}): {min(sds):.4f} - {max(sds):.4f}",
                    f"expanded model bigrams (20 commonest within-token unit bigrams of B's type list): {bigrams}"]
    print('\n'.join(log), flush=True)
    with Pool(6, initializer=init_worker, initargs=(bigrams,)) as pool:
        for label, out, dt in pool.imap_unordered(task, tasks):
            le, ex = out['lean'], out['expanded']
            ratio = (ex['obs'] - ex['null_mean']) / (le['obs'] - le['null_mean']) if le['obs'] != le['null_mean'] else None
            res[label] = dict(out, ratio=ratio)
            msg = (f"{label:46s} lean z {le['z']:+5.2f}  expanded z {ex['z']:+5.2f}  excess ratio "
                   f"{ratio if ratio is None else round(ratio, 2)}  nonconv {ex['fit_log'].get('nonconverged', 0)}  ({dt:.0f}s)")
            print(msg, flush=True)
            log.append(msg)
            (OUT / 'expansion809.json').write_text(json.dumps({'transfer_sd_range': [min(sds), max(sds)],
                                                               'bigrams': bigrams, 'runs': res}, indent=1),
                                                   encoding='utf-8')
    ratios = [v['ratio'] for k, v in res.items() if k.startswith('CB-SR') and v['ratio'] is not None
              and v['lean']['z'] > 2]
    log.append(f"CB-SR at B-matched k with lean z > 2: n {len(ratios)}, excess ratio median "
               f"{np.median(ratios):.2f}, range {min(ratios):.2f}-{max(ratios):.2f}" if ratios else 'no CB-SR with lean z > 2')
    print(log[-1])
    (OUT / 'expansion809_log.txt').write_text('\n'.join(log) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
