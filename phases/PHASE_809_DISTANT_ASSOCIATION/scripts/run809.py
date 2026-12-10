# -*- coding: utf-8 -*-
"""PHASE_809 locked run on Currier B (pre-registration v2.1, sections 6-8). Refuses to run unless the lock tag
exists, PHASE809_RUN=locked is set, the library matches its pin and the skeleton has 80 pages and 21,610 tokens.

Primary: W (core809b; LEAN register model fitted per vocabulary half; Pearson residuals winsorised at +-4; raw pair
residuals; one dummy per transcript-order distance; blocks B-2 and S-3; M = 20 splits; split seed 809); Mantel
relabelling null, R = 10,000; decision by the calibrated critical value Z_CRIT = 4.41. Call order: UNRESOLVED (any
primary register fit with margin error >= 0.05 tokens; or, on the not-detected branch only, K* < 2 after the transfer
recomputation) > SEED-UNCERTAIN (split seeds 8091, 8092 disagree) > DETECTED / NOT DETECTED (bounded).
Secondaries (descriptive; only the primary configuration is size-calibrated; their z values are not read against
Z_CRIT; R = 2,000): the expanded register model (excess ratio), the H-2 block, distant pairs (|d| >= 5), pair products
(adjacent / distant; same-leaf-or-conjugate pairs under the nested-quire assumption, leaves paired within the block),
B's null sd against the size, boundary and power ranges.
--dry runs every code path on a no-message control (G0), never on B, and also exercises the transfer branch.
Output: results/locked/run809.json, run809_log.txt (dry: results/dry/)
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve()
ROOT = HERE.parents[3]
PH = HERE.parents[1]
OUT = PH / 'results' / 'locked'
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE.parent))

LOCK_TAG = 'phase809-lock'
# ---- locked parameters (pre-registration v2.1 section 6) ----
VARIANT = 'raw'
RESID_KIND = 'winsor'
Z_CRIT = 4.41
SPLIT_SEEDS = (809, 8091, 8092)
M_SPLITS = 20
R_NULL = 10000
R_SEC = 2000
LIB_SHA_PREFIX = '9d807cb42cab5ffa'
K_STAR = 4
B_MATCHED_POWER = '8 of 17 works'
SD_RANGES = {'size set': (0.0222, 0.0292), 'boundary productions': (0.0331, 0.0384),
             'coded k <= 4 (transfer reference)': (0.0275, 0.0376)}
EXP_CODED_RANGE = (0.66, 1.09)          # coded controls at the B-matched k, LEAN z > 2
EXP_CODED_RANGE_DET = (0.70, 0.91)      # the same, LEAN z > 4.41
EXP_MAX_BAD_FITS = 8                     # of 80 expanded fits with margin error >= 0.05 tokens


def guard():
    tags = subprocess.run(['git', 'tag', '--list', LOCK_TAG], cwd=ROOT, capture_output=True, text=True).stdout.split()
    assert LOCK_TAG in tags, 'lock tag missing: the pre-registration is not locked'
    assert os.environ.get('PHASE809_RUN') == 'locked', 'set PHASE809_RUN=locked'


def check_inputs(sk):
    sha = hashlib.sha256((ROOT / 'scripts' / 'voynich.py').read_bytes()).hexdigest()
    assert sha.startswith(LIB_SHA_PREFIX), f'library sha256 {sha[:16]} differs from the pin {LIB_SHA_PREFIX}'
    assert len(sk['order']) == 80 and sk['n'] == 21610, (len(sk['order']), sk['n'])
    return sha


def kstar_at_sd(pw, k, sd_b):
    det = defaultdict(lambda: defaultdict(list))
    for r in pw:
        m = r['meta']
        det[(m['code'], m['k'])][m['work']].append((r['W'][k]['obs'] - r['W'][k]['null_mean']) / sd_b > Z_CRIT)
    ks = {}
    for c in ('CB-S', 'CB-SR'):
        ok = 0
        for kk in (1, 2, 4, 8, 12, 16, 24, 32):
            if (c, kk) not in det:
                continue
            if np.mean([np.mean(v) > 0.5 for v in det[(c, kk)].values()]) >= 0.8:
                ok = kk
            else:
                break
        ks[c] = ok
    return ks


def main():
    global R_NULL, R_SEC, OUT
    dry = '--dry' in sys.argv
    if dry:
        R_NULL, R_SEC = 200, 200
        OUT = PH / 'results' / 'dry'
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
    sha = check_inputs(sk)
    if dry:
        pages = G.pages_of(G.Backbone(sk).make('G0', np.random.default_rng(8099)), sk['folios'], sk['order'])
    else:
        pages = G.pages_of(sk['B'], sk['folios'], sk['order'])
    pos = {i: i for i in range(len(sk['order']))}
    blocks = [sk['blocks'][sk['block_keys'].index(x)] for x in (('B', '2'), ('S', '3'))]
    h2 = [sk['blocks'][sk['block_keys'].index(('H', '2'))]]
    fk = W.FormKeys()
    k = RESID_KIND + ('_std' if VARIANT == 'std' else '')
    out = {'corpus': 'G0 control (dry run)' if dry else 'Currier B',
           'locked': {'variant': VARIANT, 'resid': RESID_KIND, 'z_crit': Z_CRIT, 'M': M_SPLITS, 'R': R_NULL,
                      'R_secondary': R_SEC, 'split_seeds': SPLIT_SEEDS},
           'library_sha256': sha}
    log = [f"corpus: {out['corpus']}; library sha256 {sha[:16]}"]

    def rec(name, res):
        out[name] = res
        r = res[k]
        msg = (f"{name:22s} W {r['obs']:+.4f}  null {r['null_mean']:+.4f} (sd {r['null_sd']:.4f})  z {r['z']:+.2f}  "
               f"per-block {[round(x, 3) for x in r['per_block']]}  fits {res['fit_log']}")
        print(msg, flush=True)
        log.append(msg)
        (OUT / 'run809.json').write_text(json.dumps(out, indent=1), encoding='utf-8')

    # ---------------------------------------------------------------- primary and split seeds
    for i, s in enumerate(SPLIT_SEEDS):
        rec('primary' if i == 0 else f'split_seed_{s}',
            W.mantel(pages, blocks, pos, fk, seed=s, R=R_NULL, m_splits=M_SPLITS, resid=(RESID_KIND,)))
    zp = out['primary'][k]['z']
    sd_b = out['primary'][k]['null_sd']
    detected = zp > Z_CRIT
    d = {'z': zp, 'z_crit': Z_CRIT, 'detected': bool(detected),
         'split_seed_agree': all((out[f'split_seed_{s}'][k]['z'] > Z_CRIT) == detected for s in SPLIT_SEEDS[1:]),
         'primary_bad_fits': out['primary']['fit_log'].get('err_ge_0.05', 0)}
    out['decision'] = d

    # ---------------------------------------------------------------- transfer (not-detected branch only)
    pw = json.load(open(PH / 'results' / 'calib' / 'power809.json', encoding='utf-8'))
    sds = [r['W'][k]['null_sd'] for r in pw if r['meta']['k'] <= 4]
    tr = {'B_null_sd': sd_b, 'power_k_le_4_range': [float(min(sds)), float(max(sds))]}
    kstar = K_STAR
    if not detected and sd_b > max(sds):
        ks = kstar_at_sd(pw, k, sd_b)
        tr['K_star_at_B_sd'] = ks
        kstar = min(ks.values())
    tr['K_star_used'] = kstar
    if dry:                                          # exercise the recomputation branch once (audit v2 edit 4)
        tr['dry_exercise_K_star_at_1.6x_max_sd'] = kstar_at_sd(pw, k, 1.6 * max(sds))
    out['transfer'] = tr
    where = [name for name, (lo, hi) in SD_RANGES.items() if lo <= sd_b <= hi]
    out['null_sd_position'] = {'B_null_sd': sd_b, 'inside': where, 'ranges': SD_RANGES,
                               'above_size_set': bool(sd_b > SD_RANGES['size set'][1])}
    log.append(f"B null sd {sd_b:.4f}: inside {where or 'none'} of {SD_RANGES}")
    log.append(f"transfer: {tr}")

    # ---------------------------------------------------------------- call
    if d['primary_bad_fits'] > 0:
        call = 'UNRESOLVED (a primary register fit has margin error >= 0.05 tokens)'
    elif not detected and kstar < 2:
        call = 'UNRESOLVED (K* < 2 at B\'s null sd)'
    elif not d['split_seed_agree']:
        call = 'SEED-UNCERTAIN'
    elif detected:
        call = 'DETECTED'
        if sd_b > SD_RANGES['size set'][1]:
            call += ' (size calibration extrapolated: B\'s null sd is above the size set\'s range)'
    else:
        call = f'NOT DETECTED (bounded: k <= {kstar}; unpowered at the B-matched k, {B_MATCHED_POWER})'
    d['call'] = call
    log.append(f"CALL: {call}   (z {zp:+.2f} against {Z_CRIT}; split-seed z "
               f"{[round(out[f'split_seed_{s}'][k]['z'], 2) for s in SPLIT_SEEDS[1:]]})")
    print(log[-1], flush=True)
    (OUT / 'run809.json').write_text(json.dumps(out, indent=1), encoding='utf-8')

    # ---------------------------------------------------------------- secondaries (descriptive)
    btypes = sorted({w for ln in sk['B'] for w in ln if w is not None})      # B's type list (as in calibration)
    rec('expanded_model', W.mantel(pages, blocks, pos, fk, seed=SPLIT_SEEDS[0], R=R_SEC, m_splits=M_SPLITS,
                                   resid=(RESID_KIND,), model='expanded', bigrams=W.common_bigrams(btypes)))
    ex, le = out['expanded_model'][k], out['primary'][k]
    bad = out['expanded_model']['fit_log'].get('err_ge_0.05', 0)
    if bad > EXP_MAX_BAD_FITS:
        exp_read = f'not evaluable ({bad} of 80 expanded fits with margin error >= 0.05 tokens)'
        ratio = None
    else:
        ratio = (ex['obs'] - ex['null_mean']) / (le['obs'] - le['null_mean']) if le['obs'] != le['null_mean'] else None
        if ratio is None:
            exp_read = 'not evaluable (no lean excess)'
        else:
            inside = EXP_CODED_RANGE[0] <= ratio <= EXP_CODED_RANGE[1]
            exp_read = (f"ratio {ratio:.2f}: {'inside' if inside else 'outside'} the coded controls' range "
                        f"{EXP_CODED_RANGE} (at LEAN z > 4.41: {EXP_CODED_RANGE_DET}); a ratio in that range does "
                        f"not exclude registers on features outside the expanded model")
    out['expansion'] = {'ratio': ratio, 'bad_fits': bad, 'reading': exp_read, 'applies': bool(detected)}
    log.append(f"expansion: {exp_read}{'' if detected else ' (reading applies only to a DETECTED)'}")
    rec('block_H2', W.mantel(pages, h2, pos, fk, seed=SPLIT_SEEDS[0], R=R_SEC, m_splits=M_SPLITS,
                             resid=(RESID_KIND,)))
    dist = W.subset_mantel(pages, blocks, pos, fk, SPLIT_SEEDS[0], lambda b: b['dist'] >= 5, R=R_SEC,
                           m_splits=M_SPLITS, resid=(RESID_KIND,))
    out['distant_pairs'] = dist
    log.append(f"distant pairs (|d| >= 5, n {dist['n_pairs']}): W {dist[k]['obs']:+.4f} z {dist[k]['z']:+.2f} "
               f"(descriptive)")
    pp = W.pair_products(pages, blocks, pos, fk, SPLIT_SEEDS[0], RESID_KIND, VARIANT, m_splits=M_SPLITS)
    leaf = {i: int(re.match(r'f(\d+)', f).group(1)) for i, f in enumerate(sk['order'])}
    desc = {}
    for name, b in zip(('B-2', 'S-3'), pp):
        pr, dd, prod, pg = np.array(b['pairs']), np.array(b['dist']), np.array(b['prod']), b['pages']
        leaves = sorted({leaf[p] for p in pg})
        conj = {lf: leaves[len(leaves) - 1 - i] for i, lf in enumerate(leaves)}
        same = np.array([conj[leaf[pg[i]]] == leaf[pg[j]] or leaf[pg[i]] == leaf[pg[j]] for i, j in pr])
        desc[name] = {'adjacent_mean': float(prod[dd == 1].mean()), 'distant_mean': float(prod[dd >= 5].mean()),
                      'same_leaf_or_conjugate_mean': float(prod[same].mean()) if same.any() else None,
                      'other_mean': float(prod[~same].mean()), 'n_same_leaf_or_conjugate': int(same.sum())}
    out['pair_products'] = desc
    log.append(f"pair products (descriptive): {json.dumps(desc)}")
    log.append(f'runtime {time.time() - t0:.0f} s')
    (OUT / 'run809.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
    (OUT / 'run809_log.txt').write_text('\n'.join(log) + '\n', encoding='utf-8')
    print(log[-1])


if __name__ == '__main__':
    main()
