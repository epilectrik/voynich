#!/usr/bin/env python3
"""Lean-expert design audit, PHASE_813: cost of exact813.ParagraphSampler on long, glyph-rich interiors (N, one block).
Synthetic sequences of B's longest interior length (26) with g distinct glyphs and planted runs (same-start excess).
Each case runs in a child process with a time cap; reports DP states, seconds and peak memory of the child.
Output: results/audit/lean813_dp_worstcase_log.txt
"""
import multiprocessing as mp
import os
import sys
import time
from pathlib import Path

for _k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(_k, '1')
import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / 'results' / 'audit' / 'lean813_dp_worstcase_log.txt'
CAP = 90


def case(m, g, runlen, seed):
    rng = np.random.default_rng(seed)
    s = []
    while len(s) < m:
        s += [int(rng.integers(0, g))] * int(rng.integers(1, runlen + 1))
    s = np.array(s[:m])
    # make sure all g glyphs appear
    for x in range(g):
        if x not in s:
            s[int(rng.integers(0, m))] = x
    return s


def child(args, q):
    sys.path.insert(0, str(HERE.parent))
    import psutil
    import exact813 as X
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    s = args
    t0 = time.time()
    P = X.ParagraphSampler(s)
    P.index_draws(500, np.random.default_rng(1))
    q.put((len(P.memo), time.time() - t0, psutil.Process().memory_info().peak_wset / 2 ** 20
           if hasattr(psutil.Process().memory_info(), 'peak_wset') else psutil.Process().memory_info().rss / 2 ** 20))


def main():
    sys.path.insert(0, str(HERE.parent))
    import exact813 as X
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fh = open(OUT, 'w', encoding='utf-8')
    for g in (7, 8, 9, 10, 11, 12):
        for runlen in (3,):
            s = case(26, g, runlen, 813 + g)
            k = X.Q.same_adj(s)
            q = mp.Queue()
            p = mp.Process(target=child, args=(s, q))
            p.start()
            p.join(CAP)
            if p.is_alive():
                p.terminate()
                msg = f'g {g}: m 26, same-start pairs {k}, counts {np.bincount(s).tolist()}: NOT DONE within {CAP} s'
            else:
                st, sec, mb = q.get()
                msg = (f'g {g}: m 26, same-start pairs {k}, counts {np.bincount(s).tolist()}: DP states {st}, {sec:.1f} s,'
                       f' peak memory {mb:.0f} MB')
            print(msg, flush=True)
            fh.write(msg + '\n')
            fh.flush()
    fh.close()


if __name__ == '__main__':
    main()
