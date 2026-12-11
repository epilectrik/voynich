#!/usr/bin/env python3
"""PHASE_812 smoke (mechanics and timing only; first version ran against lsq812 v1, updated to v2 names). Every generated member is SCRAMBLED (line order shuffled inside each
paragraph, ctl786.scramble) before any statistic is computed, so no real statistic of a member is seen. Currier B is
only built (counts), not measured. Also checks that lsq812.measure reproduces lsq811.evaluate's G2 and ASYM exactly
(on ZL B, already exposed by PHASE_811)."""
import sys
import time
from pathlib import Path

import numpy as np
import psutil

psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import lsq812 as S  # noqa: E402

rng = np.random.default_rng(81200)
t0 = time.time()
sk = S.skeleton()
merged = S.merged_flags(sk)
print(f'skeleton lines {len(sk["lines"])}, merged {int(merged.sum())}, paragraph-first flags {int(sum(sk["par_initial"]))}'
      f' ({time.time() - t0:.0f} s)', flush=True)
pB = S.paragraphs(sk, sk['lines'], merged)
dB, w2, wl = S.build(pB)
print(f'B on the skeleton: paragraphs {len(pB)}, interiors {len(dB["seqs"])}, interior lines '
      f'{sum(len(s) for s in dB["seqs"])}, unreadable starts {sum(int(np.sum(s < 0)) for s in dB["seqs"])}', flush=True)

# identity with lsq811.evaluate (ZL B; exposed)
pz = S.L6.load_zl()
dz = S.Q.interior_corpus(pz, 'B')
e = S.Q.evaluate(dz['seqs'], dz, np.random.default_rng(7), nnull=200)
m = S.measure(pz, np.random.default_rng(7), 200)
for k in ('G2', 'ASYM', 'ASYM_TRIM'):
    assert abs(e[k]['obs'] - m[k + '_R15']['obs']) < 1e-9 and abs(e[k]['null_mean'] - m[k + '_R15']['null_mean']) < 1e-9, k
print('measure() R15 == lsq811.evaluate() on G2, ASYM, ASYM_TRIM: OK', flush=True)

for name in S.ENSEMBLES:
    t1 = time.time()
    lines = S.raw_member(sk, name, 999_000 + len(name))
    tg = time.time() - t1
    ps = S.paragraphs(sk, lines, merged)
    sc = S.K.scramble(ps, rng)
    t2 = time.time()
    r = S.measure(sc, rng, 500)
    tm = time.time() - t2
    mt = r['meta']
    print(f'{name:<62s} gen {tg:6.1f} s, measure {tm:5.1f} s | SCRAMBLED: paragraphs {len(sc)}, interiors '
          f'{mt["interiors"]}, pairs {mt["pairs"]}, unreadable {mt["unreadable_starts"]}, K {mt["K_R15"]}; '
          f'z G2 {r["G2_FK"]["z"]:+.2f}, z ASYM {r["ASYM_FK"]["z"]:+.2f}', flush=True)
print(f'total {time.time() - t0:.0f} s')
