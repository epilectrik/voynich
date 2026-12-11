"""PHASE_812 pre-lock check: are SCRAMBLED members null-like under N? (smoke812 printed z G2 +3.27, ASYM +4.25 for one
scrambled EXTENDED-reset member.) Scrambled members only; no real member statistic is computed."""
import sys
from pathlib import Path
import numpy as np
import psutil
psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import lsq812 as S
sk = S.skeleton(); merged = S.merged_flags(sk)
# Ran against the 8-ensemble list (before timm_aligned was dropped, confirmation pass E5), where indices 7, 6, 0 were
# grille EXTENDED-reset, grille PUBLISHED-reset and timm; selected by name below so the script reads the same on the
# final 7-ensemble list.
for name in ('grille:' + S.K.GRILLE[3], 'grille:' + S.K.GRILLE[2], 'timm'):
    Z = []
    for m in range(60):
        lines = S.raw_member(sk, name, 555_000 + m)
        ps = S.K.scramble(S.paragraphs(sk, lines, merged), np.random.default_rng([5, m]))
        r = S.measure(ps, np.random.default_rng([6, m]), 500, b4=False)
        Z.append((r['G2_FK']['z'], r['ASYM_FK']['z'], r['G2_R15']['z']))
    Z = np.array(Z)
    print(f'{name}: scrambled z G2_FK mean {Z[:,0].mean():+.2f} sd {Z[:,0].std():.2f} max {Z[:,0].max():+.2f}; '
          f'ASYM_FK mean {Z[:,1].mean():+.2f} sd {Z[:,1].std():.2f} max {Z[:,1].max():+.2f}; '
          f'share |z|>3 {np.mean(np.abs(Z[:, :2]) > 3):.3f}', flush=True)
