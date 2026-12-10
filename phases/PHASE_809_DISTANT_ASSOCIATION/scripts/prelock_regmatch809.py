# -*- coding: utf-8 -*-
"""PHASE_809 pre-lock exploration (controls only): which no-message register settings reach B's per-feature register
strength (results/prelock/b_register_profile.json), and how much do they leak through the revised statistic W
(core809b, lean model, Mantel null)?

Per setting (one seed): register_profile on B-2 and S-3; ratio to B on the features the setting acts on (max over
features and blocks); W under the Mantel null (M = 10 splits, R = 500) with Pearson, Freeman-Tukey and winsorised
residuals. Output: results/prelock/regmatch809.json, regmatch809_log.txt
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
OUT = HERE.parents[1] / 'results' / 'prelock'
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE.parent))
WORKERS = 6
RESID = ('pearson', 'ft', 'winsor')
ACTS = {  # features each register family acts on (register_profile names)
    'REG': ['u1', 'uL', 'e', 'g'],
    'REGX': ['bench', 'len', 'has_a', 'oom_bg_o+l'],
    'REGY': ['oom_tri_oke', 'oom_tri_edy', 'oom_tri_che', 'oom_tri_dai', 'oom_tri_eey', 'oom_midlen'],
}
SETTINGS_V1 = ([('G0', {})] +
               [(k, {'kappa': x}) for k in ('G1', 'G2') for x in (0.25, 0.5, 1.0)] +
               [(k, {'R': r, 'kappa': x}) for k in ('REG', 'REGX', 'REGY') for r in (3, 5)
                for x in (0.25, 0.5, 1.0, 2.0)])
# v2 (after v1 showed every register setting 3.6-55x B's strength on its features): weaker registers
SETTINGS_V2 = [(k, {'R': r, 'kappa': x}) for k in ('REG', 'REGX', 'REGY') for r in (3, 5) for x in (4.0, 8.0, 16.0, 32.0, 64.0)]
SETTINGS = SETTINGS_V2 if '--v2' in sys.argv else SETTINGS_V1
TAG = 'regmatch809_v2' if '--v2' in sys.argv else 'regmatch809'
_ST = {}


def idle():
    try:
        import psutil
        psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    except Exception:
        pass


def init_worker():
    idle()
    import gen809 as G
    import core809b as W
    sk = G.skeleton()
    keys = [('B', '2'), ('S', '3')]
    _ST['blocks'] = [sk['blocks'][sk['block_keys'].index(k)] for k in keys]
    _ST['pos'] = {i: i for i in range(len(sk['order']))}
    _ST['fk'] = W.FormKeys()


def task(args):
    label, kind, kw, pages = args
    import core809b as W
    t0 = time.time()
    prof = W.register_profile(pages, _ST['blocks'], _ST['fk'])
    tprof = W.register_profile(pages, _ST['blocks'], _ST['fk'], unit='type')
    res = W.mantel(pages, _ST['blocks'], _ST['pos'], _ST['fk'], seed=809, R=500, m_splits=10, resid=RESID)
    return label, kind, kw, prof, tprof, res, time.time() - t0


def main():
    idle()
    OUT.mkdir(parents=True, exist_ok=True)
    import gen809 as G
    sk = G.skeleton()
    bprof = json.load(open(OUT / 'b_register_profile.json', encoding='utf-8'))['profile']
    btprof = json.load(open(OUT / 'b_register_profile_type.json', encoding='utf-8'))['profile']
    bb = G.Backbone(sk)
    tasks = []
    for kind, kw in SETTINGS:
        lab = G.label_hi(kind, kw)
        lines = bb.make(kind, np.random.default_rng(zlib.crc32(('rm|' + lab).encode())), **kw)
        tasks.append((lab, kind, kw, G.pages_of(lines, sk['folios'], sk['order'])))
    out, log = [], []
    with Pool(WORKERS, initializer=init_worker) as pool:
        for label, kind, kw, prof, tprof, res, dt in pool.imap_unordered(task, tasks):
            acts = ACTS.get(kind, [])
            ratio = max([prof[i][f] / bprof[b][f] for i, b in enumerate(('B-2', 'S-3')) for f in acts], default=None)
            allr = {b: {f: prof[i][f] / bprof[b][f] for f in prof[i]} for i, b in enumerate(('B-2', 'S-3'))}
            tratio = max([tprof[i][f] / btprof[b][f] for i, b in enumerate(('B-2', 'S-3')) for f in acts], default=None)
            out.append({'label': label, 'kind': kind, 'kw': kw, 'profile': prof, 'type_profile': tprof, 'ratio_acted_max': ratio, 'type_ratio_acted_max': tratio,
                        'ratio_all': allr, 'W': res})
            mx_all = max(v for d in allr.values() for v in d.values())
            msg = (f"{label:26s} acted/B max {ratio if ratio is None else round(ratio, 2)!s:>5s} (types "
                   f"{tratio if tratio is None else round(tratio, 2)!s:>5s})  all/B max "
                   f"{mx_all:5.2f}  " + '  '.join(f"{k} z {res[k]['z']:+5.2f}" for k in RESID) +
                   f"  nonconv {res['fit_log'].get('nonconverged', 0)}/{res['fit_log']['fits']}  ({dt:.0f}s)")
            print(msg, flush=True)
            log.append(msg)
            (OUT / f'{TAG}.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
    (OUT / f'{TAG}_log.txt').write_text('\n'.join(sorted(log)) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
