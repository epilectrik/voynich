#!/usr/bin/env python3
"""PHASE_815 lean audit: does a concentrated null set reach D3 at lower nu than the 66 card-weighted nulls?
Only D3 (built in for null families, nu > 0) and D2/D6 are computed on model output. Strengths fixed at family B /
P-REC's fitted values (1.0, 1.5, 1.5). Null sets: ALL (the 66, as lsq815), TOP1 and TOP3 (the highest-weight null
strings, ties broken alphabetically; chosen without reference to B). Seeds [815, 7800, design, nu index, member].
Writes results/audit/lean815_nullconc_log.txt."""
import copy
import multiprocessing as mp
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import lsq815 as L  # noqa: E402

NUS = (0.10, 0.20, 0.30)
DESIGNS = ('ALL', 'TOP3', 'TOP1')
NM = 10
_G = {}


def init():
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    cip = L.Cipher()
    order = sorted(cip.nulls.items(), key=lambda x: (-x[1], x[0]))
    ciphers = {}
    for d in DESIGNS:
        c = copy.copy(cip)
        k = {'ALL': len(order), 'TOP3': 3, 'TOP1': 1}[d]
        c.nulls = Counter(dict(order[:k]))
        c.null_set = set(c.nulls)
        ciphers[d] = c
    sk = L.S.skeleton()
    _G.update(c=ciphers, sk=sk, sl=L.slots(sk), conv=L.Conventions(L.b_tables(sk)),
              pt=L.H.plaintext('P-REC', cip.m)[0], top=[w for w, _ in order[:3]])


def one(task):
    d, ni, m = task
    enc = L.Encoder(_G['c'][d], _G['conv'], (1.0, 1.5, 1.5), NUS[ni])
    lines, _, _ = L.encode(enc, _G['sk'], _G['sl'], _G['pt'], np.random.default_rng([815, 7800, DESIGNS.index(d), ni, m]))
    C = L.PS.Corpus(lines, _G['sk']['folio'])
    return d, ni, float(L.PS.d3(C)[0]), float(L.PS.d2(C, np.random.default_rng(1))), float(L.PS.d6(C, np.random.default_rng(1)))


def main():
    init()
    tasks = [(d, ni, m) for d in DESIGNS for ni in range(len(NUS)) for m in range(NM)]
    with mp.Pool(4, initializer=init) as pool:
        rows = pool.map(one, tasks, chunksize=2)
    out = [f'top null strings (weight order): {_G["top"]}; B D3 +0.0148, D2 0.228, D6 0.172']
    for d in DESIGNS:
        for ni, nu in enumerate(NUS):
            v = np.array([r[2:] for r in rows if r[0] == d and r[1] == ni])
            out.append(f'{d:5s} nu {nu:.2f}: D3 median {np.median(v[:, 0]):+.3f} [{v[:, 0].min():+.3f}, {v[:, 0].max():+.3f}]; '
                       f'D2 median {np.median(v[:, 1]):.3f}; D6 median {np.median(v[:, 2]):.3f}')
    s = '\n'.join(out) + '\n'
    print(s)
    (HERE.parents[1] / 'results' / 'audit' / 'lean815_nullconc_log.txt').write_text(s, encoding='utf-8')


if __name__ == '__main__':
    main()
