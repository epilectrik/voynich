#!/usr/bin/env python3
"""PHASE_815 fitting (pre-lock): the convention strengths and the null rate, per plaintext, on pilot seeds.

Only the statistics each knob is built to produce are computed: D2 (lambda_J), D6 (lambda_Z), PHASE_811's G2 z in the
FK coding (lambda_L), and, for family B only, D3 (nu). No held-out statistic (D4, D5, lag 2, confinement, start-word
likeness, vocabulary; D3 in family A) is computed on any model output here.

Procedure (PRE_REGISTRATION section 4.4): coordinate descent from lambda = (1, 1, 1) (and nu = 0.10 in family B), two
passes; each coordinate takes the grid value whose pilot median is closest to B's value, the others held at their
current values. Grid: lambda in LAM_GRID, nu in NU_GRID (zero excluded, so family A's D3 is not computed). Pilot: P
members per grid point, seeds [815, 900 + family, plaintext, coordinate, pass, grid index, member].
Writes results/fit815.json and results/fit815_log.txt.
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
PLAINTEXTS = ('P-REC', 'P-PHA', 'P-ITA', 'P-NH')
LAM_GRID = (0.5, 1.0, 1.5, 2.0, 2.5, 3.0)
NU_GRID = (0.025, 0.05, 0.10, 0.15, 0.20, 0.30)
P = 10
WORKERS = 4
_G = {}


def init():
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    cip = L.Cipher()
    sk = L.S.skeleton()
    _G.update(cip=cip, sk=sk, merged=L.S.merged_flags(sk), sl=L.slots(sk), conv=L.Conventions(L.b_tables(sk)),
              pt={p: L.H.plaintext(p, cip.m)[0] for p in PLAINTEXTS})


def stat(name, lines):
    sk = _G['sk']
    if name == 'G2':
        return L.g2_only(L.S.paragraphs(sk, lines, _G['merged']))['G2_FK_z']
    C = L.PS.Corpus(lines, sk['folio'])
    rng = np.random.default_rng(1)
    if name == 'D2':
        return float(L.PS.d2(C, rng))
    if name == 'D6':
        return float(L.PS.d6(C, rng))
    if name == 'D3':
        return float(L.PS.d3(C)[0])
    raise ValueError(name)


def one(task):
    pt, lam, nu, name, seed = task
    enc = L.Encoder(_G['cip'], _G['conv'], lam, nu)
    lines, _, _ = L.encode(enc, _G['sk'], _G['sl'], _G['pt'][pt], np.random.default_rng(seed))
    return stat(name, lines)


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
    target = {'D2': float(L.PS.d2(C, np.random.default_rng(1))), 'D6': float(L.PS.d6(C, np.random.default_rng(1))),
              'G2': L.g2_only(L.S.paragraphs(sk, sk['lines'], _G['merged']))['G2_FK_z'],
              'D3': float(L.PS.d3(C)[0])}
    log(f'B targets (built-in statistics; known): {target}')
    res = {'targets': target, 'grid': {'lambda': LAM_GRID, 'nu': NU_GRID}, 'P': P, 'fits': {}}
    coords = [('lJ', 'D2'), ('lZ', 'D6'), ('lL', 'G2')]
    with mp.Pool(WORKERS, initializer=init) as pool:
        for fam in ('A', 'B'):
            for pi, pt in enumerate(PLAINTEXTS):
                cur = {'lJ': 1.0, 'lZ': 1.0, 'lL': 1.0, 'nu': 0.10 if fam == 'B' else 0.0}
                trace = []
                for ps in range(2):
                    for ci, (key, name) in enumerate(coords + ([('nu', 'D3')] if fam == 'B' else [])):
                        grid = NU_GRID if key == 'nu' else LAM_GRID
                        tasks = []
                        for gi, v in enumerate(grid):
                            c = dict(cur, **{key: v})
                            lam = (c['lJ'], c['lZ'], c['lL'])
                            for m in range(P):
                                tasks.append((pt, lam, c['nu'], name,
                                              [815, 900 + (fam == 'B'), pi, ci, ps, gi, m]))
                        vals = pool.map(one, tasks, chunksize=2)
                        med = [float(np.median(vals[gi * P:(gi + 1) * P])) for gi in range(len(grid))]
                        best = int(np.argmin([abs(x - target[name]) for x in med]))
                        cur[key] = grid[best]
                        trace.append({'pass': ps, 'coord': key, 'stat': name, 'medians': med, 'chosen': grid[best],
                                      'at_grid_edge': best in (0, len(grid) - 1)})
                        log(f'{fam} {pt} pass {ps} {key} on {name}: medians '
                            + ', '.join(f'{v}:{x:+.3f}' for v, x in zip(grid, med))
                            + f' -> {grid[best]}{" (grid edge)" if best in (0, len(grid) - 1) else ""}  ({time.time() - t0:.0f} s)')
                res['fits'][f'{fam}/{pt}'] = {'final': cur, 'trace': trace}
                log(f'== {fam} {pt}: fitted {cur}')
                (OUT / 'fit815.json').write_text(json.dumps(res, indent=1), encoding='utf-8')
    log(f'runtime {time.time() - t0:.0f} s')
    (OUT / 'fit815.json').write_text(json.dumps(res, indent=1), encoding='utf-8')


if __name__ == '__main__':
    main()
