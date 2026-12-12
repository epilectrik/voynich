#!/usr/bin/env python3
"""Lean design audit (PHASE_814): composition only. Lag-1 interior off pairs (different first glyph) that fall in the
same FK cell (both OTHER), so never receive a copy; and the share of off pairs per FK cell class."""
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
lab = L.link_rates(L.b_cells())['labels']
n_off = n_fkdiag = 0
for sp in L.scored_paragraphs(pB):
    body, inter = sp['body'], sp['interior']
    for i in inter[1:]:
        up, lo = body[i - 1], body[i]
        if up and lo and L.scoreable(up[0]) and L.scoreable(lo[0]) and L.u1(up[0]) != L.u1(lo[0]):
            n_off += 1
            n_fkdiag += L.fk_index(L.u1(up[0]), lab) == L.fk_index(L.u1(lo[0]), lab)
print('lag-1 interior off pairs', n_off, '; of these in the same FK cell (OTHER-OTHER, never copied):', n_fkdiag)
