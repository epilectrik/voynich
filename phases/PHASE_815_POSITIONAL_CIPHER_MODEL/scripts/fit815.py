#!/usr/bin/env python3
"""PHASE_815 fitting, v2 (pre-lock; design audit D2, D3, D5, D10, D11, D16).

Knobs and their fit statistics (only these are computed on model output here):
  lJ on D2, lZ on D6, lL on PHASE_811's G2 z (FK, N, 500 draws), lD on the same-start ratio, and, in the null
  families, nu on D3. Family A's D3 and every other held-out statistic are never computed here.
Every member is written with PHASE_757's H-F-matched transcription noise before measurement, as in the run.
Fits: A x {P-REC, P-PHA, P-ITA, P-NH}; B1 (one null, TOP1) and B3 (three nulls, TOP3) x {P-REC, P-NH}.
Procedure (PRE_REGISTRATION section 4.4):
  stage 1  coordinate descent on coarse grids, 10 members per point, two passes;
  stage 2  for each knob, bisection between the coarse neighbours that bracket B's value, 30 members per evaluation,
           4 halvings; passes repeated (at most 3) until no knob moves by more than 0.05 (nu: 0.01); a knob whose
           median curve does not bracket B's value stays at its grid edge and is flagged;
  stage 3  verification on 50 fresh members at the final point: PASS if B lies inside the members' 10-90% band on
           every fitted target (D2, D6, G2; D3 in the null families). The same-start ratio is checked and reported
           separately ("fitted where reachable").
Seeds [815, 900 + family, plaintext, stage, ...], disjoint from the run's and the smoke's.
Writes results/fit815.json and results/fit815_log.txt (v1's are kept in results/audit/fit815_v1*).

v2.2 (2026-12-12, before the lock; lean-expert confirmation pass X1 / S1), null families only (family A's fits are
deterministic and resumed unchanged):
  joint    after stage 1, a joint coarse grid over (nu, lZ), 10 members per point, scored on D3 and D6 together
           (sum of squared distances to B in units of the members' SD); the best point is taken;
  stage 2  before each knob's bisection its coarse curve is recomputed at the current point (no stale bracket);
  plateau  a knob whose fresh curve does not bracket B's value goes to the grid point whose median is nearest B, or,
           among grid points within one SE (member SD / sqrt(n)) of that median, to the one nearest the current value;
  edge     a knob is flagged as at the edge only if its final value is the grid's first or last point.
Seeds [815, 920 + fit index, ...] for v2.2 (fresh). v2.2 is final whatever it shows; the v2.1 record is kept in
results/audit/fit815_v2_1*.
"""
import json
import multiprocessing as mp
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lsq815 as L  # noqa: E402

PHD = HERE.parent
OUT = PHD / 'results'
FITS = [('A', 'P-REC'), ('A', 'P-PHA'), ('A', 'P-ITA'), ('A', 'P-NH'),
        ('B1', 'P-REC'), ('B1', 'P-NH'), ('B3', 'P-REC'), ('B3', 'P-NH')]
NULL_KIND = {'A': 'TOP1', 'B1': 'TOP1', 'B3': 'TOP3'}
GRID = {'lJ': (0.5, 1.0, 1.5, 2.0, 2.5, 3.0), 'lZ': (0.5, 1.0, 1.5, 2.0, 2.5, 3.0),
        'lL': (0.5, 1.0, 1.5, 2.0, 2.5, 3.0), 'lD': (0.0, 1.0, 2.0, 3.0, 4.0, 6.0),
        'nu': (0.025, 0.05, 0.10, 0.15, 0.20, 0.30)}
# v2.1 (2026-12-12, before the lock): the null families hit the grid edges (lambda_Z 3, lambda_L 3, nu 0.30) without
# reaching D6 (B1) or D3 (B3); their grids are extended so that an unreached target is not an artefact of the grid.
GRID_NULL = {'lJ': (0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0), 'lZ': (0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0),
             'lL': (0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0), 'lD': (0.0, 1.0, 2.0, 3.0, 4.0, 6.0, 8.0),
             'nu': (0.025, 0.05, 0.10, 0.15, 0.20, 0.30, 0.40, 0.50)}


def grid_of(fam):
    return GRID if fam == 'A' else GRID_NULL
STAT = {'lJ': 'D2', 'lZ': 'D6', 'lL': 'G2', 'lD': 'SAME', 'nu': 'D3'}
INCREASING = {'lJ': True, 'lZ': True, 'lL': True, 'lD': False, 'nu': True}
TOL = {'lJ': 0.05, 'lZ': 0.05, 'lL': 0.05, 'lD': 0.05, 'nu': 0.01}
P_COARSE, P_FINE, P_VERIFY, HALVINGS, MAX_PASSES = 10, 30, 50, 4, 3
WORKERS = 4
_G = {}


def init():
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    cip = L.Cipher()
    sk = L.S.skeleton()
    _G.update(cip=cip, sk=sk, merged=L.S.merged_flags(sk), sl=L.slots(sk), conv=L.Conventions(L.b_tables(sk)),
              pt={p: L.H.plaintext(p, cip.m)[0] for p in ('P-REC', 'P-PHA', 'P-ITA', 'P-NH')},
              noise=L.H.noise_model())


def stats_of(lines, names, seed):
    sk = _G['sk']
    out = {}
    if 'G2' in names or 'SAME' in names:
        g = L.g2_only(L.S.paragraphs(sk, lines, _G['merged']), np.random.default_rng(seed + [7]))
        out['G2'], out['SAME'] = g['G2_FK_z'], g['SAME_RATIO']
    if {'D2', 'D6', 'D3'} & set(names):
        C = L.PS.Corpus(lines, sk['folio'])
        rng = np.random.default_rng(seed + [8])
        if 'D2' in names:
            out['D2'] = float(L.PS.d2(C, rng))
        if 'D6' in names:
            out['D6'] = float(L.PS.d6(C, rng))
        if 'D3' in names:
            out['D3'] = float(L.PS.d3(C)[0])
    return out


def one(task):
    fam, pt, knobs, names, seed = task
    enc = L.Encoder(_G['cip'], _G['conv'], (knobs['lJ'], knobs['lZ'], knobs['lL'], knobs['lD']), knobs['nu'],
                    NULL_KIND[fam])
    lines, _, _, _ = L.encode(enc, _G['sk'], _G['sl'], _G['pt'][pt], np.random.default_rng(seed))
    lines = L.H.apply_noise(lines, _G['noise'], np.random.default_rng(seed + [1]))
    return stats_of(lines, names, seed)


def medians(pool, fam, pt, cur, key, values, n, tag, with_sd=False):
    tasks = [(fam, pt, dict(cur, **{key: v}), [STAT[key]], tag + [vi, m]) for vi, v in enumerate(values)
             for m in range(n)]
    vals = pool.map(one, tasks, chunksize=2)
    med = [float(np.median([vals[vi * n + m][STAT[key]] for m in range(n)])) for vi in range(len(values))]
    if not with_sd:
        return med
    sd = [float(np.std([vals[vi * n + m][STAT[key]] for m in range(n)], ddof=1)) for vi in range(len(values))]
    return med, sd


def joint_grid(pool, fam, pt, cur, target, n, tag):
    """v2.2: joint coarse grid over (nu, lZ) scored on D3 and D6 together."""
    g = grid_of(fam)
    pts = [(nu, lz) for nu in g['nu'] for lz in g['lZ']]
    tasks = [(fam, pt, dict(cur, nu=nu, lZ=lz), ['D3', 'D6'], tag + [pi, m]) for pi, (nu, lz) in enumerate(pts)
             for m in range(n)]
    vals = pool.map(one, tasks, chunksize=2)
    rows = []
    for pi, (nu, lz) in enumerate(pts):
        v3 = np.array([vals[pi * n + m]['D3'] for m in range(n)])
        v6 = np.array([vals[pi * n + m]['D6'] for m in range(n)])
        rows.append({'nu': nu, 'lZ': lz, 'D3': float(np.median(v3)), 'D6': float(np.median(v6)),
                     'sd3': float(v3.std(ddof=1)), 'sd6': float(v6.std(ddof=1))})
    s3 = float(np.median([r['sd3'] for r in rows]))
    s6 = float(np.median([r['sd6'] for r in rows]))
    for r in rows:
        r['score'] = ((r['D3'] - target['D3']) / s3) ** 2 + ((r['D6'] - target['D6']) / s6) ** 2
    best = min(rows, key=lambda r: r['score'])
    return best, rows


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    fh = open(OUT / 'fit815_log.txt', 'w', encoding='utf-8')

    def log(s):
        print(s, flush=True)
        fh.write(s + '\n')
        fh.flush()
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    t0 = time.time()
    init()
    sk = _G['sk']
    C = L.PS.Corpus(sk['lines'], sk['folio'])
    gB = L.g2_only(L.S.paragraphs(sk, sk['lines'], _G['merged']), np.random.default_rng([815, 99, 7]))
    target = {'D2': float(L.PS.d2(C, np.random.default_rng([815, 99, 8]))),
              'D6': float(L.PS.d6(C, np.random.default_rng([815, 99, 8]))),
              'G2': gB['G2_FK_z'], 'SAME': gB['SAME_RATIO'], 'D3': float(L.PS.d3(C)[0])}
    log(f'B targets (fit instruments; known): {target}')
    res = {'targets': target, 'grid': GRID, 'grid_null': GRID_NULL,
           'stages': {'coarse': P_COARSE, 'fine': P_FINE, 'verify': P_VERIFY, 'halvings': HALVINGS}, 'fits': {}}
    prev = json.loads((OUT / 'fit815.json').read_text(encoding='utf-8')) if (OUT / 'fit815.json').exists() else {}
    keep = {}
    if prev.get('targets') == target and prev.get('stages') == res['stages']:
        for name, f in prev.get('fits', {}).items():          # deterministic fits on an unchanged grid are kept
            if name.startswith('A/') and prev.get('grid') == json.loads(json.dumps(GRID)):
                keep[name] = dict(f, resumed=True)
    if keep:
        log(f'resumed (deterministic, unchanged grid): {sorted(keep)}')
    with mp.Pool(WORKERS, initializer=init) as pool:
        for fi, (fam, pt) in enumerate(FITS):
            if f'{fam}/{pt}' in keep:
                res['fits'][f'{fam}/{pt}'] = keep[f'{fam}/{pt}']
                continue
            keys = ['lJ', 'lZ', 'lL', 'lD'] + (['nu'] if fam != 'A' else [])
            cur = {'lJ': 1.0, 'lZ': 1.0, 'lL': 1.0, 'lD': 1.0, 'nu': 0.10 if fam != 'A' else 0.0}
            trace, coarse_curves, edge = [], {}, {}
            # stage 1: coarse
            for ps in range(2):
                for ci, key in enumerate(keys):
                    med = medians(pool, fam, pt, cur, key, grid_of(fam)[key], P_COARSE,
                                  [815, (920 if fam != 'A' else 900) + fi, 1, ps, ci])
                    best = int(np.argmin([abs(x - target[STAT[key]]) for x in med]))
                    cur[key] = grid_of(fam)[key][best]
                    coarse_curves[key] = med
                    trace.append({'stage': 'coarse', 'pass': ps, 'knob': key, 'medians': med, 'chosen': cur[key]})
                    log(f'{fam}/{pt} coarse {ps} {key} on {STAT[key]}: ' + ', '.join(
                        f'{v}:{x:+.3f}' for v, x in zip(grid_of(fam)[key], med)) + f' -> {cur[key]}  ({time.time() - t0:.0f} s)')
            v22 = fam != 'A'
            if v22:                                     # v2.2 joint (nu, lZ) coarse grid
                best, rows = joint_grid(pool, fam, pt, cur, target, P_COARSE, [815, 920 + fi, 5])
                cur['nu'], cur['lZ'] = best['nu'], best['lZ']
                trace.append({'stage': 'joint', 'rows': rows, 'chosen': {'nu': best['nu'], 'lZ': best['lZ']}})
                log(f"{fam}/{pt} joint (nu, lZ) on D3, D6: best nu {best['nu']} lZ {best['lZ']} (D3 {best['D3']:+.4f}, "
                    f"D6 {best['D6']:+.4f}, score {best['score']:.2f}); D3 range over grid "
                    f"[{min(r['D3'] for r in rows):+.4f}, {max(r['D3'] for r in rows):+.4f}]  ({time.time() - t0:.0f} s)")
            # stage 2: fine
            for ps in range(MAX_PASSES):
                moved = False
                for ci, key in enumerate(keys):
                    g, tgt, inc = grid_of(fam)[key], target[STAT[key]], INCREASING[key]
                    sds = None
                    if v22:                             # v2.2: fresh coarse curve at the current point
                        med, sds = medians(pool, fam, pt, cur, key, g, P_COARSE, [815, 920 + fi, 6, ps, ci],
                                           with_sd=True)
                        log(f'{fam}/{pt} fresh {ps} {key} on {STAT[key]}: ' + ', '.join(
                            f'{v}:{x:+.3f}' for v, x in zip(g, med)) + f'  ({time.time() - t0:.0f} s)')
                    else:
                        med = coarse_curves[key]
                    sgn = [(x - tgt) * (1 if inc else -1) for x in med]
                    lo = hi = None
                    for j in range(len(g) - 1):
                        if sgn[j] <= 0 <= sgn[j + 1]:
                            lo, hi = g[j], g[j + 1]
                            break
                    if lo is None and v22:               # v2.2 plateau rule
                        dist = [abs(x - tgt) for x in med]
                        j0 = int(np.argmin(dist))
                        se = sds[j0] / np.sqrt(P_COARSE)
                        near = [j for j in range(len(g)) if abs(med[j] - med[j0]) <= se]
                        j1 = min(near, key=lambda j: abs(g[j] - cur[key]))
                        new = g[j1]
                        edge[key] = new in (g[0], g[-1])
                        log(f'{fam}/{pt} fine {ps} {key}: {STAT[key]} not bracketed; plateau rule -> {new} '
                            f'(nearest-B point {g[j0]}, SE {se:.4f}, candidates {[g[j] for j in near]})')
                    elif lo is None:                     # v2 / v2.1 (family A): stay at the nearer edge
                        edge[key] = True
                        new = g[0] if abs(med[0] - tgt) < abs(med[-1] - tgt) else g[-1]
                        log(f'{fam}/{pt} fine {ps} {key}: {STAT[key]} not bracketed by the coarse curve; stays at {new}')
                    else:
                        for h in range(HALVINGS):
                            mid = (lo + hi) / 2
                            m = medians(pool, fam, pt, cur, key, [mid], P_FINE,
                                        [815, (920 if v22 else 900) + fi, 2, ps, ci, h])[0]
                            if ((m - tgt) * (1 if inc else -1)) < 0:
                                lo = mid
                            else:
                                hi = mid
                        new = round((lo + hi) / 2, 4)
                        edge[key] = False
                        log(f'{fam}/{pt} fine {ps} {key}: -> {new}  ({time.time() - t0:.0f} s)')
                    if abs(new - cur[key]) > TOL[key]:
                        moved = True
                    cur[key] = new
                    trace.append({'stage': 'fine', 'pass': ps, 'knob': key, 'chosen': new, 'edge': edge[key]})
                if not moved:
                    break
            # stage 3: verification
            names = ['D2', 'D6', 'G2', 'SAME'] + (['D3'] if fam != 'A' else [])
            tasks = [(fam, pt, cur, names, [815, (920 if v22 else 900) + fi, 3, m]) for m in range(P_VERIFY)]
            vals = pool.map(one, tasks, chunksize=2)
            ver = {}
            for nm in names:
                v = np.array([x[nm] for x in vals])
                q10, q50, q90 = np.quantile(v, (0.1, 0.5, 0.9))
                ver[nm] = {'B': target[nm], 'q10': float(q10), 'median': float(q50), 'q90': float(q90),
                           'sd': float(v.std()), 'inside_10_90': bool(q10 <= target[nm] <= q90)}
            core = [n for n in names if n != 'SAME']
            passed = all(ver[n]['inside_10_90'] for n in core)
            res['fits'][f'{fam}/{pt}'] = {'final': cur, 'null_kind': NULL_KIND[fam] if fam != 'A' else None,
                                          'procedure': 'v2.2' if v22 else 'v2',
                                          'edge': edge, 'verification': ver, 'verification_pass': passed,
                                          'same_ratio_reached': ver['SAME']['inside_10_90'], 'trace': trace}
            log(f'== {fam}/{pt}: fitted {cur}; verification {"PASS" if passed else "FAIL"}; '
                + '; '.join(f'{n} B {ver[n]["B"]:+.3f} in [{ver[n]["q10"]:+.3f}, {ver[n]["q90"]:+.3f}] '
                            f'{"ok" if ver[n]["inside_10_90"] else "MISS"}' for n in names))
            (OUT / 'fit815.json').write_text(json.dumps(res, indent=1), encoding='utf-8')
    log(f'runtime {time.time() - t0:.0f} s')
    (OUT / 'fit815.json').write_text(json.dumps(res, indent=1), encoding='utf-8')


if __name__ == '__main__':
    main()
