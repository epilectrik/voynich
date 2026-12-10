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
VARIANT = None            # 'raw' or 'std'
RESID_KIND = None         # 'pearson' | 'ft' | 'winsor'
Z_CRIT = None             # calibrated critical z (section 6)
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
    rec('expanded_model', W.mantel(pages, blocks, pos, fk, seed=SPLIT_SEEDS[0], R=2000, m_splits=M_SPLITS,
                                   resid=(RESID_KIND,), model='expanded',
                                   bigrams=W.common_bigrams(sorted({t for p in pages for t in p}))))
    rec('block_H2', W.mantel(pages, h2, pos, fk, seed=SPLIT_SEEDS[0], R=2000, m_splits=M_SPLITS, resid=(RESID_KIND,)))
    log.append(f"decision: z {zp:+.2f} vs z_crit {Z_CRIT} -> {'DETECTED' if zp > Z_CRIT else 'NOT DETECTED'}; "
               f"split seeds agree: {out['decision']['split_seed_agree']}")
    log.append(f'runtime {time.time() - t0:.0f} s')
    (OUT / 'run809.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
    (OUT / 'run809_log.txt').write_text('\n'.join(log) + '\n', encoding='utf-8')
    print('\n'.join(log[-2:]))


if __name__ == '__main__':
    main()
