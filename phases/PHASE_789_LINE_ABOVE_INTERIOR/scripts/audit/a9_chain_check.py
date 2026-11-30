#!/usr/bin/env python3
"""Audit 9: does the swap chain of a6 sample uniformly among orders with the observed equal-start count? Compare its
mean nested-dressed count with exact enumeration, paragraph by paragraph, for paragraphs of <= 8 lines.
Shuffled manuscript paragraphs only."""
import sys
from itertools import permutations
from pathlib import Path

import psutil
psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import ls789 as L  # noqa: E402
import a6_x3_matched as A6  # noqa: E402

rng = np.random.default_rng(99)
paras = L.L6.load_zl()
for lang in 'AB':
    pars = L.world_choice(L.kept(paras, lang), 1.5, rng)    # an avoiding order, so the constraint binds
    V = L.interior_vocab(L.all_lines(paras, lang))
    gcode = {}
    ex_tot = ch_tot = 0.0
    worst = 0.0
    k = 0
    for p in pars:
        n = len(p)
        if n > 8:
            continue
        st, se, cl = L.x_arrays(p, V, gcode)
        o = L.x_counts(st, se, cl)
        P = np.array(list(permutations(range(n))))
        c = L.x_counts(st[P], se[P], cl[P])
        keep = c[0] == o[0]
        ex = c[4][keep].mean()
        Q = A6.matched_perms(st, 2000, rng)
        ch = L.x_counts(st[Q], se[Q], cl[Q])[4].mean()
        ex_tot += ex; ch_tot += ch; worst = max(worst, abs(ex - ch)); k += 1
    print(f'{lang}: {k} paragraphs (n<=8); exact constrained mean {ex_tot:.2f}, chain mean {ch_tot:.2f}, worst paragraph |diff| {worst:.3f}')
