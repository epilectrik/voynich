# -*- coding: utf-8 -*-
"""Audit diagnostic (controls only, no B statistic): combined no-message productions for PHASE_809's size set.
Each combo multiplies the emission weights of certified size-set components (G2 family weights, REG-B, bound-order
AR-T drift, REGY at B-matched strength). Statistic and null exactly as calib809 (core809b W, winsor, raw, M 20,
Mantel R 1000, split seed 809). Output: JSON + log in the scratchpad."""
import json
import sys
import time
import zlib
from multiprocessing import Pool
from pathlib import Path

import numpy as np

ROOT = Path('C:/git/epilectrik/voynich')
PH = ROOT / 'phases' / 'PHASE_809_DISTANT_ASSOCIATION' / 'scripts'
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(PH))
OUT = Path(__file__).resolve().parent
SEEDS = 8
COMBOS = {
    'COMBO-A G2k1+REGB+ART.9': {'g2': 1.0, 'regb': True, 'art': (0.25, 0.9)},
    'COMBO-B G2k.5+REGB+ART.9+REGY3k32': {'g2': 0.5, 'regb': True, 'art': (0.25, 0.9), 'regy': (3, 32.0)},
    'COMBO-C G2k1+REGB': {'g2': 1.0, 'regb': True},
}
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
    import calib809 as CAL
    sk = G.skeleton()
    _ST['sk'] = sk
    _ST['bb'] = G.Backbone(sk)
    _ST['prof'], _ST['gp'] = G.b_page_profiles(sk)
    _ST['blocks'] = [sk['blocks'][sk['block_keys'].index(k)] for k in (('B', '2'), ('S', '3'))]
    _ST['pos'] = {i: i for i in range(len(sk['order']))}
    _ST['fk'] = W.FormKeys()
    _ST['splits'] = CAL.half_splits(sk['folios'])


def make(cfg, rng):
    import core809 as C
    bb, sk = _ST['bb'], _ST['sk']
    prof, gp = _ST['prof'], _ST['gp']
    floor = min(gp.values())
    nF = len(sk['order'])
    pidx = bb.production_index('bound', rng)
    g2fac, paths, regfac = {}, {}, {}
    reg = {f: int(rng.integers(cfg['regy'][0])) for f in sk['order']} if 'regy' in cfg else None

    def path(t, kap, rho):
        if t not in paths:
            sig2 = np.log1p(1.0 / kap)
            z = np.empty(nF)
            z[0] = rng.normal()
            e = rng.normal(size=nF)
            for i in range(1, nF):
                z[i] = rho * z[i - 1] + np.sqrt(1 - rho * rho) * e[i]
            paths[t] = np.exp(np.sqrt(sig2) * z - sig2 / 2)
        return paths[t]

    def mult(f, types):
        w = np.ones(len(types))
        for i, t in enumerate(types):
            if 'g2' in cfg:
                k2 = (f, bb.fk.family(t))
                if k2 not in g2fac:
                    g2fac[k2] = rng.gamma(cfg['g2'], 1.0 / cfg['g2'])
                w[i] *= g2fac[k2]
            if cfg.get('regb'):
                s = C.signature(t)
                w[i] *= prof[f].get(s, floor) / gp.get(s, floor)
            if 'art' in cfg:
                w[i] *= path(t, *cfg['art'])[pidx[f]]
            if 'regy' in cfg:
                r = reg[f]
                for ft in bb.feat_y(t):
                    k3 = (r,) + ft
                    if k3 not in regfac:
                        regfac[k3] = rng.gamma(cfg['regy'][1], 1.0 / cfg['regy'][1])
                    w[i] *= regfac[k3]
        return w
    return bb.generate(rng, mult)


def task(args):
    lab, cfg, s = args
    import gen809 as G
    import core809b as W
    import calib809 as CAL
    t0 = time.time()
    rng = np.random.default_rng(zlib.crc32(f'combo|{lab}|{s}'.encode()))
    lines = make(cfg, rng)
    sk = _ST['sk']
    pages = G.pages_of(lines, sk['folios'], sk['order'])
    res = W.mantel(pages, _ST['blocks'], _ST['pos'], _ST['fk'], seed=809, R=1000, m_splits=20, resid=('winsor',))
    ps = CAL.half_sample_stats(lines, sk['folios'], _ST['splits'])
    w = res['winsor']
    return lab, s, {'obs': w['obs'], 'null_mean': w['null_mean'], 'null_sd': w['null_sd'], 'z': w['z'],
                    'rep': ps['rep'], 'loc2': ps['loc2']}, time.time() - t0


def main():
    idle()
    tasks = [(lab, cfg, s) for lab, cfg in COMBOS.items() for s in range(SEEDS)]
    res, log = {}, []
    with Pool(4, initializer=init_worker) as pool:
        for lab, s, r, dt in pool.imap_unordered(task, tasks):
            res.setdefault(lab, {})[s] = r
            msg = f"{lab:36s} s{s} z {r['z']:+5.2f} null sd {r['null_sd']:.4f} rep {r['rep']:.4f} loc2 {r['loc2']:.2f} ({dt:.0f}s)"
            print(msg, flush=True)
            log.append(msg)
            (OUT / 'combo_check.json').write_text(json.dumps(res, indent=1), encoding='utf-8')
            (OUT / 'combo_check_log.txt').write_text('\n'.join(log) + '\n', encoding='utf-8')
    for lab, d in res.items():
        z = np.array([v['z'] for v in d.values()])
        msg = (f"SUMMARY {lab:36s} n {len(z)} mean z {z.mean():+.2f} sd {z.std(ddof=1):.2f} max {z.max():+.2f} "
               f"mean+2.054sd {z.mean() + 2.054 * z.std(ddof=1):.2f} rep {np.median([v['rep'] for v in d.values()]):.4f} "
               f"loc2 {np.median([v['loc2'] for v in d.values()]):.2f} null sd {np.median([v['null_sd'] for v in d.values()]):.4f}")
        print(msg, flush=True)
        log.append(msg)
    (OUT / 'combo_check_log.txt').write_text('\n'.join(log) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
