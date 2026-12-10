# -*- coding: utf-8 -*-
"""PHASE_809 locked run on Currier B (pre-registration v2, section 7). Refuses to run unless the lock tag exists and
PHASE809_RUN=locked is set.

Primary: W under the locked variant (core809b; LEAN register model fitted per vocabulary half; residual RESID_KIND;
one dummy per transcript-order distance; blocks B-2 and S-3; M = 20 splits; split seed SPLIT_SEEDS[0]); Mantel
relabelling null with R = 10,000; decision by the calibrated critical value Z_CRIT (section 6).
Secondaries (no verdict): the same at split seeds SPLIT_SEEDS[1:]; per-block values; the expanded register model;
the H-2 block alone; distant pairs only (|d| >= 5); same-bifolium pairs vs others (nested-quire assumption); the
transfer check (B's null sd against the power panel's).
Output: results/locked/run809.json, run809_log.txt
"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve()
ROOT = HERE.parents[3]
OUT = HERE.parents[1] / 'results' / 'locked'
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE.parent))

LOCK_TAG = 'phase809-lock'
# ---- locked parameters (filled from PRE_REGISTRATION v2 before the lock commit) ----
VARIANT = 'raw'           # pre-registration v2 section 6
RESID_KIND = 'winsor'     # Pearson residuals winsorised at +-4
Z_CRIT = 4.41             # calibrated critical z (results/calib/zrule809.txt)
SPLIT_SEEDS = (809, 8091, 8092)
M_SPLITS = 20
R_NULL = 10000


def guard():
    tags = subprocess.run(['git', 'tag', '--list', LOCK_TAG], cwd=ROOT, capture_output=True, text=True).stdout.split()
    assert LOCK_TAG in tags, 'lock tag missing: the pre-registration is not locked'
    assert os.environ.get('PHASE809_RUN') == 'locked', 'set PHASE809_RUN=locked'
    assert None not in (VARIANT, RESID_KIND, Z_CRIT), 'locked parameters not filled'


def key(kind, variant):
    return kind + ('_std' if variant == 'std' else '')


def main():
    global VARIANT, RESID_KIND, Z_CRIT, R_NULL, OUT
    dry = '--dry' in sys.argv
    if dry:                                   # code-path check on a no-message control (G0), never on B
        VARIANT = VARIANT or 'raw'
        RESID_KIND = RESID_KIND or 'winsor'
        Z_CRIT = Z_CRIT or 4.0
        R_NULL = 200
        OUT = HERE.parents[1] / 'results' / 'dry'
    else:
        guard()
    try:
        import psutil
        psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    except Exception:
        pass
    import gen809 as G
    import core809b as W
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    sk = G.skeleton()
    if dry:
        lines = G.Backbone(sk).make('G0', np.random.default_rng(8099))
        pages = G.pages_of(lines, sk['folios'], sk['order'])
    else:
        pages = G.pages_of(sk['B'], sk['folios'], sk['order'])
    pos = {i: i for i in range(len(sk['order']))}
    blocks = [sk['blocks'][sk['block_keys'].index(k)] for k in (('B', '2'), ('S', '3'))]
    h2 = [sk['blocks'][sk['block_keys'].index(('H', '2'))]]
    fk = W.FormKeys()
    k = key(RESID_KIND, VARIANT)
    out = {'locked': {'variant': VARIANT, 'resid': RESID_KIND, 'z_crit': Z_CRIT, 'M': M_SPLITS, 'R': R_NULL},
           'library_commit': subprocess.run(['git', 'log', '-1', '--format=%H', '--', 'scripts/voynich.py'], cwd=ROOT,
                                            capture_output=True, text=True).stdout.strip()}
    log = []

    def rec(name, res):
        out[name] = res
        r = res[k]
        msg = (f"{name:28s} W {r['obs']:+.4f}  null {r['null_mean']:+.4f} (sd {r['null_sd']:.4f})  z {r['z']:+.2f}  "
               f"per-block {[round(x, 3) for x in r['per_block']]}  fits {res['fit_log']}")
        print(msg, flush=True)
        log.append(msg)
        (OUT / 'run809.json').write_text(json.dumps(out, indent=1), encoding='utf-8')

    # primary and split-seed sensitivity
    for i, s in enumerate(SPLIT_SEEDS):
        rec('primary' if i == 0 else f'split_seed_{s}',
            W.mantel(pages, blocks, pos, fk, seed=s, R=R_NULL, m_splits=M_SPLITS, resid=(RESID_KIND,)))
    zp = out['primary'][k]['z']
    out['decision'] = {'z': zp, 'z_crit': Z_CRIT, 'detected': bool(zp > Z_CRIT),
                       'split_seed_agree': all((out[f'split_seed_{s}'][k]['z'] > Z_CRIT) == (zp > Z_CRIT)
                                               for s in SPLIT_SEEDS[1:])}
    # secondaries
    rec('expanded_model', W.mantel(pages, blocks, pos, fk, seed=SPLIT_SEEDS[0], R=min(2000, R_NULL), m_splits=M_SPLITS,
                                   resid=(RESID_KIND,), model='expanded',
                                   bigrams=W.common_bigrams(sorted({t for p in pages for t in p}))))
    rec('block_H2', W.mantel(pages, h2, pos, fk, seed=SPLIT_SEEDS[0], R=min(2000, R_NULL), m_splits=M_SPLITS, resid=(RESID_KIND,)))
    dist = W.subset_mantel(pages, blocks, pos, fk, SPLIT_SEEDS[0], lambda b: b['dist'] >= 5, R=min(2000, R_NULL),
                           m_splits=M_SPLITS, resid=(RESID_KIND,))
    out['distant_pairs'] = dist
    log.append(f"distant pairs (|d| >= 5, n {dist['n_pairs']}): W {dist[k]['obs']:+.4f} z {dist[k]['z']:+.2f}")
    # descriptive pair products: local excess and same-bifolium pairs (nested-quire assumption)
    pp = W.pair_products(pages, blocks, pos, fk, SPLIT_SEEDS[0], RESID_KIND, VARIANT, m_splits=M_SPLITS)
    import re as _re
    leaf = {i: int(_re.match(r'f(\d+)', f).group(1)) for i, f in enumerate(sk['order'])}
    desc = {}
    for name, b in zip(('B-2', 'S-3'), pp):
        pr, d, prod, pg = np.array(b['pairs']), np.array(b['dist']), np.array(b['prod']), b['pages']
        leaves = sorted({leaf[p] for p in pg})
        conj = {lf: leaves[len(leaves) - 1 - i] for i, lf in enumerate(leaves)}
        same_bif = np.array([conj[leaf[pg[i]]] == leaf[pg[j]] or leaf[pg[i]] == leaf[pg[j]] for i, j in pr])
        desc[name] = {'adjacent_mean': float(prod[d == 1].mean()), 'distant_mean': float(prod[d >= 5].mean()),
                      'same_bifolium_mean': float(prod[same_bif].mean()) if same_bif.any() else None,
                      'other_mean': float(prod[~same_bif].mean()), 'n_same_bifolium': int(same_bif.sum())}
    out['pair_products'] = desc
    log.append(f"pair products (standardised half-1 x half-2 residuals): {json.dumps(desc)}")
    # transfer check against the power panel's null sds
    pw = json.load(open(HERE.parents[1] / 'results' / 'calib' / 'power809.json', encoding='utf-8'))
    sds = [r['W'][k]['null_sd'] for r in pw if r['meta']['k'] <= 4]          # the K* = 4 power runs
    out['transfer'] = {'B_null_sd': out['primary'][k]['null_sd'], 'panel_null_sd_min': float(min(sds)),
                       'panel_null_sd_max': float(max(sds))}
    log.append(f"transfer: B null sd {out['primary'][k]['null_sd']:.4f}; power panel null sd "
               f"{min(sds):.4f}-{max(sds):.4f}")
    # section 6: if B's null sd exceeds the panel's, recompute power at B's sd and re-read K*
    sd_b = out['primary'][k]['null_sd']
    verdict_extra = 'transfer passed'
    if sd_b > max(sds):
        from collections import defaultdict as _dd
        det = _dd(lambda: _dd(list))
        for r in pw:
            m = r['meta']
            det[(m['code'], m['k'])][m['work']].append((r['W'][k]['obs'] - r['W'][k]['null_mean']) / sd_b > Z_CRIT)
        kstar = {}
        for c in ('CB-S', 'CB-SR'):
            ok = 0
            for kk in (1, 2, 4, 8, 12, 16, 24, 32):
                if (c, kk) not in det:
                    continue
                if np.mean([np.mean(v) > 0.5 for v in det[(c, kk)].values()]) >= 0.8:
                    ok = kk
                else:
                    break
            kstar[c] = ok
        out['transfer']['K_star_at_B_sd'] = kstar
        verdict_extra = f'transfer: K* at B sd {kstar}'
        if min(kstar.values()) < 2:
            out['decision']['unresolved'] = True
    log.append(verdict_extra)
    d = out['decision']
    d['call'] = ('UNRESOLVED' if d.get('unresolved') else
                 'SEED-UNCERTAIN' if not d['split_seed_agree'] else
                 'DETECTED' if d['detected'] else 'NOT DETECTED')
    log.append(f"CALL: {d['call']}")
    log.append(f"decision: z {zp:+.2f} vs z_crit {Z_CRIT} -> {'DETECTED' if zp > Z_CRIT else 'NOT DETECTED'}; "
               f"split seeds agree: {out['decision']['split_seed_agree']}")
    log.append(f'runtime {time.time() - t0:.0f} s')
    (OUT / 'run809.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
    (OUT / 'run809_log.txt').write_text('\n'.join(log) + '\n', encoding='utf-8')
    print('\n'.join(log[-2:]))


if __name__ == '__main__':
    main()
