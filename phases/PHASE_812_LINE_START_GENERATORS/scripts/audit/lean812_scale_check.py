"""Design-audit check (blind-safe): B on the skeleton, and SCRAMBLED members only (ctl786.scramble), to see how the
null scale of G2 and ASYM (null mean, null sd) and the table size K differ across ensembles. Nothing is computed on an
unscrambled generated member."""
import sys
import time
import numpy as np
import psutil
psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
sys.path.insert(0, r'C:/git/epilectrik/voynich/phases/PHASE_812_LINE_START_GENERATORS/scripts')
import lsq812 as S

NN = 300
sk = S.skeleton()
merged = S.merged_flags(sk)
pB = S.paragraphs(sk, sk['lines'], merged)
r = S.measure(pB, np.random.default_rng([812, 99, 0]), NN)
m = r['meta']
print(f"B: K {m['K']} labels {m['labels']} pairs {m['pairs']} same {m['same_start']} SR {m['SAME_RATIO']:.3f}")
for k in ('G2', 'ASYM', 'ASYM_TRIM', 'G2L2', 'X_S_S', 'X_S_W2', 'X_W2_S', 'X_L_S'):
    print(f"   {k:<9s} obs {r[k]['obs']:8.1f} null mean {r[k]['null_mean']:8.1f} sd {r[k]['null_sd']:6.2f} z {r[k]['z']:+.2f}"
          f"  excess/pair {(r[k]['obs'] - r[k]['null_mean']) / m['pairs']:.4f}")
sys.stdout.flush()
rng = np.random.default_rng(424242)
for name in S.ENSEMBLES:
    for j in range(3):
        lines = S.member_lines(sk, name, 77_000 + 100 * j + len(name))
        ps = S.paragraphs(sk, lines, merged)
        sc = S.K.scramble(ps, rng)
        rr = S.measure(sc, rng, NN)
        mm = rr['meta']
        print(f"{name[:40]:<40s} m{j} SCRAMBLED K {mm['K']:2d} pairs {mm['pairs']} | G2 null mean {rr['G2']['null_mean']:7.1f} "
              f"sd {rr['G2']['null_sd']:5.2f} | ASYM null mean {rr['ASYM']['null_mean']:6.1f} sd {rr['ASYM']['null_sd']:5.2f} "
              f"| X_S_W2 null sd {rr['X_S_W2']['null_sd']:5.2f} | labels {mm['labels']}", flush=True)
