#!/usr/bin/env python3
"""PHASE_792 calibration. Uses Currier A's line skeleton and word stock, Currier B's junction table, and of A's real
order only the two figures known before PHASE_791 (the J excess and the position dependence). It never computes
T1, T2, Tnid, R or H on Currier A's real order.

  python cal792.py            full calibration -> results/cal792.json, cal792_log.txt
  python cal792.py --smoke    4 members per cell, 100 permutations
"""
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import wp792 as P  # noqa: E402
W1 = P.W1

RES = HERE.parent / 'results'
SMOKE = '--smoke' in sys.argv
NPERM = 100 if SMOKE else 1000
WORKERS = 6
SEED = 792
T_J = 0.0845      # A's J excess (PHASE_790/791)
T_P = 0.0172      # A's position dependence above shuffle (PHASE_791 calibration log)

CELLS = {
    'N0_shuffle': 200,       # interior fully permuted
    'P0_slot': 200,          # A's exact position profile, no adjacency rule
    'P1_position': 200,      # position preferences of A's size, no adjacency rule
    'R1_rule_B': 40,         # a rule on glyph units (B's table), tuned to A's J excess: T1, T2, H should fire
    'Rh_rule_B_half': 40,    # the same at half A's J excess
    'RF_rule_top_both': 100,   # B's table acting only where both words are among the 30 most frequent: T2 must stay silent
    'RT_rule_top_any': 100,    # ... where at least one word is: T2 must stay silent
    'WPf_glue_frequent': 100,  # 40 ordered pairs of the 30 most frequent words glued; no glyph rule
    'WL_lexical': 100,       # every ordered word pair has its own random preference; no glyph rule
    'WU_word_habits': 100,   # every word type has its own random preference for the next word's first unit, at the strength of greatest J excess: H and T2 must stay silent
    'WUm_word_habits_prev': 100,  # the mirror: own preference for the previous word's last unit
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
    code = W1.Code()
    c = P.Corpus(W1.usable(W1.load_zl('A')), code)
    GB = W1.groups(W1.usable(W1.load_zl('B')), code)
    K = code.n
    WB = W1.logratio(GB, K, np.random.default_rng(SEED))
    _D.update(c=c, K=K, WB=WB, M=W1.pos_scores(P.units(c, c.G), K))
    return _D


def j_excess(c, G, K, rng, n=20):
    U = P.units(c, G)
    return W1.mi_counts(W1.joint(U, K)) - np.mean([W1.mi_counts(W1.joint(W1.band_perm(U, rng), K)) for _ in range(n)])


def make(cell, par, rng):
    d = setup()
    c, K, WB = d['c'], d['K'], d['WB']
    if cell == 'N0_shuffle':
        return P.full_perm(c.G, rng)
    if cell == 'P0_slot':
        return P.world_slot(c.G, rng)
    if cell.startswith('P1'):
        return P.world_position(c, c.G, d['M'], par, rng)
    if cell.startswith('RF') or cell.startswith('RT'):
        return P.world_swap(c.G, P.rule_score_top(c, WB, cell.startswith('RF')), par, rng)
    if cell.startswith('R'):
        return P.world_swap(c.G, P.rule_score(c, WB), par, rng)
    if cell.startswith('WPf'):
        return P.world_swap(c.G, P.pair_score(P.glue_table(c, rng)), par, rng)
    if cell.startswith('WUm'):
        return P.world_swap(c.G, P.habit_score_prev(c, rng.standard_normal((c.V, K))), par, rng)
    if cell.startswith('WU'):
        return P.world_swap(c.G, P.habit_score(c, rng.standard_normal((c.V, K))), par, rng)
    return P.world_swap(c.G, P.pair_score(P.lexical_table(c, rng)), par, rng)


def member(args):
    cell, i, par = args
    d = setup()
    rng = np.random.default_rng([SEED, sum(map(ord, cell)), i])
    r = P.test(d['c'], make(cell, par, rng), d['K'], rng, NPERM)
    v = P.verdicts(r)
    row = {k: r[k]['excess'] for k in ('J', 'T1', 'T2', 'Tnid', 'R', 'H', 'H2')}
    row.update({'p' + k: r[k]['p'] for k in ('J', 'T1', 'T2', 'Tnid', 'R', 'H', 'H2')})
    row.update({'z' + k: r[k]['z'] for k in ('J', 'T1', 'T2', 'Tnid', 'R', 'H', 'H2')})
    row.update(callT1=v['T1'] == 'PRESENT', callT2=v['T2'] == 'PRESENT', callH=v['H'] != 'NOT DETECTED')
    return cell, i, row


def tune(mk, target, grid, rng, reps=4):
    vals = [float(np.mean([mk(x, rng) for _ in range(reps)])) for x in grid]
    for (x0, v0), (x1, v1) in zip(zip(grid, vals), zip(grid[1:], vals[1:])):
        if v0 <= target <= v1:
            return float(x0 + (x1 - x0) * (target - v0) / max(v1 - v0, 1e-12)), vals
    return float(grid[int(np.argmax(vals))] if target > max(vals) else grid[0]), vals


def main():
    RES.mkdir(exist_ok=True)
    tag = 'cal792_smoke' if SMOKE else 'cal792'
    log = open(RES / f'{tag}_log.txt', 'w', encoding='utf-8')

    def say(*a):
        s = ' '.join(str(x) for x in a)
        print(s, flush=True)
        log.write(s + '\n')
        log.flush()

    d = setup()
    c, K = d['c'], d['K']
    rng = np.random.default_rng(SEED + 1)
    L, R = P.junctions(P.full_perm(c.G, rng))
    say(f'A: {c.n_lines} interiors, {c.n_pairs} pairs, {c.V} word types, {int(c.count.sum())} words; units {K}')
    say(f'  the {P.NTOP} most frequent words hold {c.count[c.top].sum() / c.count.sum():.3f} of the words: '
        + ' '.join(f'{c.words[i]}({int(c.count[i])})' for i in np.argsort(-c.count, kind="stable")[:P.NTOP]))
    say(f'  in a full shuffle: junctions with neither word among them {int((~c.top[L] & ~c.top[R]).sum())}; '
        f'junctions inside one half of a split, mean {np.mean((c.halves[:, L] == c.halves[:, R]).sum(1)):.0f}')

    par = {'N0_shuffle': None, 'P0_slot': None}
    b1, vals = tune(lambda b, r: W1.pos_mi(P.units(c, P.world_position(c, c.G, d['M'], b, r)), K)
                    - np.mean([W1.pos_mi(P.units(c, P.full_perm(c.G, r)), K) for _ in range(5)]), T_P,
                    [0, 1, 2, 4, 8, 16, 32], rng)
    say('position world: grid', np.round(vals, 4), '-> beta', round(b1, 3))
    par['P1_position'] = b1
    for cell, half, grid in (('R1_rule_B', 'Rh_rule_B_half', [0, 0.25, 0.5, 1, 2, 4]),
                             ('RF_rule_top_both', None, [0, 1, 2, 4, 8, 16]),
                             ('RT_rule_top_any', None, [0, 0.5, 1, 2, 4, 8]),
                             ('WPf_glue_frequent', None, [0, 1, 2, 4, 8, 16]),
                             ('WL_lexical', None, [0, 0.5, 1, 2, 4, 8]),
                             ('WU_word_habits', None, [0, 0.25, 0.5, 1, 2, 4, 8]),
                             ('WUm_word_habits_prev', None, [0, 0.25, 0.5, 1, 2, 4, 8])):
        mk = lambda x, r, cell=cell: j_excess(c, make(cell, x, r), K, r)  # noqa: E731
        l1, vals = tune(mk, T_J, grid, rng)
        say(f'{cell}: grid {grid} J excess', np.round(vals, 4), '-> strength', round(l1, 3),
            '' if max(vals) >= T_J else f"  [cannot reach A's J excess; the grid value of greatest J excess used, {max(vals):.4f}]")
        par[cell] = l1
        if half:
            par[half], _ = tune(mk, T_J / 2, grid, rng)

    out = {'nperm': NPERM, 'params': par, 'cells': {}}
    t0 = time.time()
    with Pool(WORKERS, initializer=setup) as pool:
        for cell, n in CELLS.items():
            rows = [None] * n
            for _, i, r in pool.imap_unordered(member, [(cell, i, par[cell]) for i in range(n)]):
                rows[i] = r
            s = {k: int(sum(r[k] for r in rows)) for k in ('callT1', 'callT2', 'callH')}
            s.update(n=n, H2_p01=int(sum(r['pH2'] <= P.ALPHA_H and r['zH2'] >= P.Z_H for r in rows)),
                     H_maxz=float(max(r['zH'] for r in rows)), H_minz=float(min(r['zH'] for r in rows)), R_p01=int(sum(r['pR'] <= 0.01 for r in rows)), Tnid_p002=int(sum(r['pTnid'] <= 0.002 for r in rows)),
                     H_low_p01=int(sum(r['pH'] >= 0.99 for r in rows)),
                     **{f'mean_{k}': float(np.mean([r[k] for r in rows])) for k in ('J', 'T1', 'T2', 'Tnid', 'R', 'H', 'H2')},
                     **{f'meanz_{k}': float(np.mean([r['z' + k] for r in rows])) for k in ('J', 'T1', 'T2', 'Tnid', 'R', 'H', 'H2')})
            out['cells'][cell] = {'summary': s, 'members': rows}
            say(f'{cell:20s} n {n:3d}  T1 {s["callT1"]:3d}  T2 {s["callT2"]:3d}  H {s["callH"]:3d}  H2 {s["H2_p01"]:3d}  (R {s["R_p01"]}, Tnid {s["Tnid_p002"]})  '
                f'mean excess J {s["mean_J"]:+.4f}  T1 {s["mean_T1"]:+.4f}  T2 {s["mean_T2"]:+.4f}  R {s["mean_R"]:+.1f}  '
                f'mean z T1 {s["meanz_T1"]:+.1f}  T2 {s["meanz_T2"]:+.1f}  H {s["meanz_H"]:+.1f} ({s["H_minz"]:+.1f} to {s["H_maxz"]:+.1f})  H2 {s["meanz_H2"]:+.1f}  R {s["meanz_R"]:+.1f}   [{time.time() - t0:.0f}s]')
            json.dump(out, open(RES / f'{tag}.json', 'w'), indent=1, default=float)
    say('done')


if __name__ == '__main__':
    main()
