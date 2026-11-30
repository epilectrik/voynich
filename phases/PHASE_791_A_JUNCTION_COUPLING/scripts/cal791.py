#!/usr/bin/env python3
"""PHASE_791 calibration. Uses Currier A's line skeleton and word stock, Currier B's junction table, and of A's real
order only two figures that were already known before this phase (the J excess and the position dependence).
It never computes D or S on Currier A's real order.

  python cal791.py            full calibration -> results/cal791.json, cal791_log.txt
  python cal791.py --smoke    4 members per cell, 100 permutations
"""
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import wj791 as W  # noqa: E402

RES = HERE.parent / 'results'
SMOKE = '--smoke' in sys.argv
NPERM = 100 if SMOKE else 1000
WORKERS = 6
SEED = 791

# cell -> (members, kind). Null cells: no test may be called. Plant cells: stated per test in the pre-registration.
CELLS = {
    'N0_shuffle': 200,        # interior fully permuted
    'P0_slot': 200,           # A's exact position profile, no adjacency rule (words exchanged between lines, same slot)
    'P1_position': 200,       # position preferences of A's size, no adjacency rule
    'P2_position_x2': 200,    # the same at twice the strength
    'C_symmetric': 200,       # B's table applied in both directions (a likeness of neighbours, no written direction), tuned to A's J excess: D must stay silent
    'R1_rule_B': 40,          # B's junction table as a rule, tuned to A's J excess: J, D, S should fire
    'Rh_rule_B_half': 40,     # the same at half A's J excess
    'X1_rule_scrambled': 100,  # a rule of the same strength that is not B's: J, D fire, S must stay silent
    'Xh_rule_scrambled_half': 40,
    'XW_rule_withinword': 100,  # a structured rule that is not B's (A's within-word last-by-first association): S must stay silent
    'M50_rule_halfB': 40,     # half B's table, half relabelled: the bound for S NOT DETECTED
}
if SMOKE:
    CELLS = {k: 4 for k in CELLS}

_D = {}


def setup():
    if _D:
        return _D
    try:
        import psutil
        psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    except Exception:
        pass
    code = W.Code()
    GA = W.groups(W.usable(W.load_zl('A')), code)
    GB = W.groups(W.usable(W.load_zl('B')), code)
    K = code.n
    rng = np.random.default_rng(SEED)
    WB = W.logratio(GB, K, rng)
    _D.update(GA=GA, GB=GB, K=K, WB=WB, M=W.pos_scores(GA, K), WA=W.withinword_table(GA, WB, K))
    return _D


def j_excess(G, K, rng, n=60):
    return W.mi_counts(W.joint(G, K)) - np.mean([W.mi_counts(W.joint(W.band_perm(G, rng), K)) for _ in range(n)])


def tune(make, target, grid, rng, reps=6):
    """Smallest grid value whose mean statistic reaches the target (linear interpolation between grid points)."""
    vals = [np.mean([make(x, rng) for _ in range(reps)]) for x in grid]
    for (x0, v0), (x1, v1) in zip(zip(grid, vals), zip(grid[1:], vals[1:])):
        if v0 <= target <= v1:
            return float(x0 + (x1 - x0) * (target - v0) / max(v1 - v0, 1e-12)), vals
    return float(grid[-1] if target > vals[-1] else grid[0]), vals


def member(args):
    cell, i, par = args
    d = setup()
    GA, K, WB, M = d['GA'], d['K'], d['WB'], d['M']
    rng = np.random.default_rng([SEED, sum(map(ord, cell)), i])
    if cell == 'N0_shuffle':
        G = W.full_perm(GA, rng)
    elif cell == 'P0_slot':
        G = W.world_slot(GA, rng)
    elif cell.startswith('XW'):
        G = W.world_rule(GA, d['WA'], par, rng)
    elif cell.startswith('M50'):
        G = W.world_rule(GA, 0.5 * WB + 0.5 * W.scramble(WB, rng), par, rng)
    elif cell.startswith('P'):
        G = W.world_position(GA, M, par, rng)
    elif cell.startswith('C'):
        G = W.world_rule(GA, WB, par, rng, sym=True)
    elif cell.startswith('R'):
        G = W.world_rule(GA, WB, par, rng)
    else:
        G = W.world_rule(GA, W.scramble(WB, rng), par, rng)
    r = W.test(G, K, rng, NPERM, WB)
    v = W.verdicts(r)
    return cell, i, {'J': r['J']['excess'], 'pJ': r['J']['p'], 'D': r['D']['excess'], 'pD': r['D']['p'],
                     'pDflip': r['D']['p_flip'], 'S': r['S']['excess'], 'pS': r['S']['p'], 'pSscr': r['S']['p_scr'],
                     'callJ': v['J'] == 'PRESENT', 'callD': v['D'] == 'DIRECTIONAL', 'callS': v['S'] != 'NOT DETECTED'}


def main():
    RES.mkdir(exist_ok=True)
    tag = 'cal791_smoke' if SMOKE else 'cal791'
    log = open(RES / f'{tag}_log.txt', 'w', encoding='utf-8')

    def say(*a):
        s = ' '.join(str(x) for x in a)
        print(s, flush=True)
        log.write(s + '\n')
        log.flush()

    d = setup()
    GA, GB, K, WB, M = d['GA'], d['GB'], d['K'], d['WB'], d['M']
    rng = np.random.default_rng(SEED + 1)
    nA = sum(len(F) for F, _ in GA.values())
    nB = sum(len(F) for F, _ in GB.values())
    say(f'A: {nA} interiors, {sum(F.shape[0] * (F.shape[1] - 1) for F, _ in GA.values())} pairs; B: {nB} interiors; units {K}')
    tJ = j_excess(GA, K, rng, 200)
    tP = W.pos_mi(GA, K) - np.mean([W.pos_mi(W.full_perm(GA, rng), K) for _ in range(100)])
    say(f'targets (A, known before the phase): J excess {tJ:.4f} bits; position dependence above shuffle {tP:.4f} bits')

    par = {'N0_shuffle': None, 'P0_slot': None}
    WA = d['WA']
    b1, vals = tune(lambda b, r: W.pos_mi(W.world_position(GA, M, b, r), K) - (W.pos_mi(GA, K) - tP), tP,
                    [0, 1, 2, 4, 8, 16, 32], rng)
    say('position world: beta grid values', np.round(vals, 4), '-> beta', round(b1, 3))
    par['P1_position'], par['P2_position_x2'] = b1, 2 * b1
    for name, mk, grid in (
            ('C', lambda x, r: j_excess(W.world_rule(GA, WB, x, r, sym=True), K, r, 20), [0, 0.25, 0.5, 1, 2, 4]),
            ('R', lambda x, r: j_excess(W.world_rule(GA, WB, x, r), K, r, 20), [0, 0.25, 0.5, 1, 2, 4]),
            ('X', lambda x, r: j_excess(W.world_rule(GA, W.scramble(WB, r), x, r), K, r, 20), [0, 0.25, 0.5, 1, 2, 4]),
            ('XW', lambda x, r: j_excess(W.world_rule(GA, WA, x, r), K, r, 20), [0, 0.25, 0.5, 1, 2, 4]),
            ('M50', lambda x, r: j_excess(W.world_rule(GA, 0.5 * WB + 0.5 * W.scramble(WB, r), x, r), K, r, 20),
             [0, 0.25, 0.5, 1, 2, 4])):
        l1, vals = tune(mk, tJ, grid, rng)
        lh, _ = tune(mk, tJ / 2, grid, rng)
        say(f'{name} world: grid J excess', np.round(vals, 4), '-> strength', round(l1, 3), 'half', round(lh, 3))
        full, half = {'C': ('C_symmetric', None), 'R': ('R1_rule_B', 'Rh_rule_B_half'),
                      'X': ('X1_rule_scrambled', 'Xh_rule_scrambled_half'), 'XW': ('XW_rule_withinword', None),
                      'M50': ('M50_rule_halfB', None)}[name]
        par[full] = l1
        if half:
            par[half] = lh

    out = {'nperm': NPERM, 'targets': {'J_excess': tJ, 'position': tP}, 'params': par, 'cells': {}}
    t0 = time.time()
    with Pool(WORKERS, initializer=setup) as pool:
        for cell, n in CELLS.items():
            rows = [None] * n
            for c, i, r in pool.imap_unordered(member, [(cell, i, par[cell]) for i in range(n)]):
                rows[i] = r
            s = {k: int(sum(r[k] for r in rows)) for k in ('callJ', 'callD', 'callS')}
            s.update(n=n, mean_J=float(np.mean([r['J'] for r in rows])), mean_D=float(np.mean([r['D'] for r in rows])),
                     mean_S=float(np.mean([r['S'] for r in rows])),
                     D_band_only=int(sum(r['pD'] <= 0.01 for r in rows)), D_flip_only=int(sum(r['pDflip'] <= 0.01 for r in rows)),
                     S_band_only=int(sum(r['pS'] <= 0.01 for r in rows)), S_scr_only=int(sum(r['pSscr'] <= 0.01 for r in rows)))
            out['cells'][cell] = {'summary': s, 'members': rows}
            say(f'{cell:24s} n {n:3d}  J {s["callJ"]:3d}  D {s["callD"]:3d} (band {s["D_band_only"]}, flip {s["D_flip_only"]})  '
                f'S {s["callS"]:3d} (band {s["S_band_only"]}, scr {s["S_scr_only"]})   mean J excess {s["mean_J"]:+.4f}  D {s["mean_D"]:+.4f}  S {s["mean_S"]:+.4f}   '
                f'[{time.time() - t0:.0f}s]')
            json.dump(out, open(RES / f'{tag}.json', 'w'), indent=1)
    say('done')


if __name__ == '__main__':
    main()
