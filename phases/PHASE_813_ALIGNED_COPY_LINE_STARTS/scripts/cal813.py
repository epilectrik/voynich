#!/usr/bin/env python3
"""PHASE_813 rule check for the pair-count effect (design audit D10), run before the lock.

B-derived plants, R members each, measured with lsq813.measure (hybrid sampler, 500 draws) and labelled with
lsq812.ensemble_label against B's reference (the run's instrument: lsq813.measure, default_rng([813, 99, 0])).

  SUB_35    Currier B with each paragraph of 7 or more lines kept with probability 0.35 (shorter paragraphs have no
            interior and are kept): fewer off-diagonal pairs, B's dependence per pair unchanged. A pure pair-count
            effect.
  ALIGN_25  Currier B; in every paragraph, each line after the first takes the (possibly already replaced) first word
  ALIGN_50  of the line above with probability 0.25 / 0.50 (PHASE_812's lean812_align_cost ALIGN_p). Pairs move onto
            the diagonal and the replaced starts carry B's lag-2 relation, which has no dependence (dilution).

EXPECTED (written before the first run of this script):
  SUB_35    members' G2 z and ASYM z fall roughly in proportion to their off-diagonal pairs (G2 median about +2,
            ASYM about +1); label NOT REPRODUCED (B above) on z; B's per-pair excess INSIDE the members' 5-95% band on
            every statistic on which B is outside on z, so the per-pair reading is "per pair not distinguished".
            This is the case the per-pair reading (section 7) exists for.
  ALIGN_25  members' z below B's; label NOT REPRODUCED (B above) or TAIL (B high); B's per-pair excess above the
  ALIGN_50  members' median (dilution lowers the dependence per pair as well); whether it is outside is not
            predicted. Some members need the exact branch (exercises it at pool scale).
Output: results/cal813.json, results/cal813_log.txt. Nothing runs at import.
"""
import json
import os
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lsq813 as T  # noqa: E402

S = T.S
R = 200
NNULL = 500
WORKERS = 4
PLANTS = ('SUB_35', 'ALIGN_25', 'ALIGN_50')
OUT = T.PHD / 'results'
_G = {}


def plant(name, paras, rng):
    if name == 'SUB_35':
        return [p for p in paras if len(p['lines']) < 7 or rng.random() < 0.35]
    p_al = {'ALIGN_25': 0.25, 'ALIGN_50': 0.50}[name]
    out = []
    for p in paras:
        lines = [list(ws) for ws in p['lines']]
        for i in range(1, len(lines)):
            if lines[i] and lines[i][0] and lines[i - 1] and lines[i - 1][0] and rng.random() < p_al:
                lines[i][0] = lines[i - 1][0]
        out.append({**p, 'lines': lines})
    return out


def _init(pB, cells):
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    _G['pB'], _G['cells'] = pB, cells


def one(task):
    k, m = task
    name = PLANTS[k]
    t0 = time.time()
    try:
        ps = plant(name, _G['pB'], np.random.default_rng([8131, k, m]))
        r = T.measure(ps, np.random.default_rng([8132, k, m]), NNULL, cells=_G['cells'])
    except Exception as err:
        return {'k': k, 'm': m, 'status': f'error: {type(err).__name__}: {err}', 'sec': time.time() - t0}
    z = {s: r[s]['z'] for s in S.STATS if s in r}
    z.update({f'{s}_EX': r[s]['excess'] for s in ('G2_FK', 'ASYM_FK', 'G2_R15', 'ASYM_R15')})
    return {'k': k, 'm': m, 'status': 'ok', 'z': z, 'per_pair': {s: r[s]['excess_per_pair'] for s in T.PER_PAIR},
            'offdiag': r['meta']['offdiag_pairs_FK'], 'exact': r['meta']['exact_paragraphs'] +
            r['meta']['exact_paragraphs_B4'], 'max_dp': r['meta']['max_dp_states'], 'sec': time.time() - t0}


def main():
    fh = open(OUT / 'cal813_log.txt', 'w', encoding='utf-8')

    def log(x):
        print(x, flush=True)
        fh.write(x + '\n')
        fh.flush()
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    t0 = time.time()
    sk = S.skeleton()
    pB = S.paragraphs(sk, sk['lines'], S.merged_flags(sk))
    cells = S.recode(S.build(pB)[0])['table_labels']
    bref = T.measure(pB, np.random.default_rng([813, 99, 0]), NNULL, cells=cells)
    log(f'B reference (run instrument): G2 z {bref["G2_FK"]["z"]:+.2f}, ASYM z {bref["ASYM_FK"]["z"]:+.2f}, off-diagonal '
        f'FK pairs {bref["meta"]["offdiag_pairs_FK"]}, per-pair G2 {bref["G2_FK"]["excess_per_pair"]:.3f}, ASYM '
        f'{bref["ASYM_FK"]["excess_per_pair"]:.3f}')
    tasks = [(k, m) for k in range(len(PLANTS)) for m in range(R)]
    with Pool(WORKERS, initializer=_init, initargs=(pB, cells)) as pool:
        rows = list(pool.imap_unordered(one, tasks, chunksize=2))
    res = {'R': R, 'nnull': NNULL, 'B': {k: bref[k] for k in ('G2_FK', 'ASYM_FK')}, 'plants': {}}
    for k, name in enumerate(PLANTS):
        mine = [r for r in rows if r['k'] == k]
        ok = [r for r in mine if r['status'] == 'ok']
        lab = S.ensemble_label(bref, [r.get('z') for r in mine], R)
        pp = {s: S.place(bref[s]['excess_per_pair'], [r['per_pair'][s] for r in ok]) for s in T.PER_PAIR}
        reading = T.per_pair_reading(lab, pp)
        info = {'label': lab['label'], 'direction': lab['direction'], 'notes': lab['notes'], 'per_pair_reading': reading,
                'placement': {s: lab['placement'][s] for s in ('G2_FK', 'ASYM_FK')}, 'per_pair': pp,
                'offdiag_range': [min(r['offdiag'] for r in ok), max(r['offdiag'] for r in ok)],
                'exact_members': sum(r['exact'] > 0 for r in ok), 'max_dp': max(r['max_dp'] for r in ok),
                'sec': [float(np.median([r['sec'] for r in ok])), float(max(r['sec'] for r in ok))],
                'errors': len(mine) - len(ok)}
        res['plants'][name] = info
        log(f'== {name}: LABEL {lab["label"]} {lab["direction"]} {lab["notes"]}; per-pair reading: {reading["text"]}')
        for s in ('G2_FK', 'ASYM_FK'):
            p, q = lab['placement'][s], pp[s]
            log(f'   {s}: z B {p["B"]:+.2f} vs members median {p["median"]:+.2f} [{p["q05"]:+.2f}, {p["q95"]:+.2f}], '
                f'p2 {p["p_two_sided"]:.4f} | per pair B {q["B"]:.3f} vs median {q["median"]:.3f} [{q["q05"]:.3f}, '
                f'{q["q95"]:.3f}], in band {q["in_band"]}, p2 {q["p_two_sided"]:.4f}')
        log(f'   off-diagonal pairs {info["offdiag_range"]}; members using the exact branch {info["exact_members"]} of '
            f'{len(ok)}; largest DP {info["max_dp"]}; seconds median/max {info["sec"]}; errors {info["errors"]}')
    (OUT / 'cal813.json').write_text(json.dumps(res, indent=1), encoding='utf-8')
    log(f'runtime {time.time() - t0:.0f} s')


if __name__ == '__main__':
    main()
