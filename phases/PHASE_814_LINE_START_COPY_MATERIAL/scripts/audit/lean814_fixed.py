#!/usr/bin/env python3
"""Lean confirmation pass (PHASE_814): composition only. Under the NOCOPY / B_POS base, interior first words move only
among interior lines of the same paragraph and glyph. Count the scored KOFF pairs whose two lines are both immovable
under B_POS (so every NOCOPY member carries B's real kin on them), split by whether X can move them (via lines 2, 3, n).
No kin value is computed."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import psutil
psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
import lsq814 as L
S = L.S
sk = S.skeleton(); merged = S.merged_flags(sk)
pB = S.paragraphs(sk, sk['lines'], merged)
tot = {}
for sp in L.scored_paragraphs(pB):
    body, inter = sp['body'], set(sp['interior'])
    lab = {i: L.u1(ws[0]) for i, ws in enumerate(body) if ws and L.scoreable(ws[0])}
    movable_bpos = {i: any(j != i and j in inter and lab[j] == lab[i] for j in lab) for i in lab if i in inter}
    movable_x = {i: any(j != i and lab[j] == lab[i] for j in lab) for i in lab}
    for i in sp['interior']:
        for lag in (1, 2):
            j = i + lag
            if j not in inter or i not in lab or j not in lab or lab[i] == lab[j]:
                continue
            fixed_bpos = not movable_bpos[i] and not movable_bpos[j]
            varies_x = movable_x[i] or movable_x[j]
            key = (lag, 'both fixed under B_POS' if fixed_bpos else 'at least one movable under B_POS',
                   'X can move' if varies_x else 'X cannot move')
            tot[key] = tot.get(key, 0) + 1
for k in sorted(tot):
    print(k, tot[k])
