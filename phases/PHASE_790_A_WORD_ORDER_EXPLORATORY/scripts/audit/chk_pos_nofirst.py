"""Scratch (reads only): C234's statistic on real ZL Currier A lines -- JS divergence of 2-char prefix distributions
(as cas_phase2 uses token[:2]) between first word, interior, last word; null = words of each line shuffled."""
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.spatial.distance import jensenshannon

try:
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
except Exception:
    pass

ROOT = Path(r'C:\git\epilectrik\voynich')
sys.path.insert(0, str(ROOT / 'phases/PHASE_789_LINE_ABOVE_INTERIOR/scripts'))
import ls789 as L  # noqa

rng = np.random.default_rng(3)
lines = [list(l[:L.cut_of(l)]) for p in L.load_zl() if p['lang'] == 'A' for l in p['lines'][1:]]
lines = [l for l in lines if len(l) >= 3 and all(L.readable(w) for w in l)]
pre = sorted({w[:2] for l in lines for w in l})
ix = {p: i for i, p in enumerate(pre)}


def js(ls):
    f, m, la = np.zeros(len(pre)), np.zeros(len(pre)), np.zeros(len(pre))
    for l in ls:
        f[ix[l[0][:2]]] += 1; la[ix[l[-1][:2]]] += 1
        for w in l[1:-1]:
            m[ix[w[:2]]] += 1
    return jensenshannon(f, m) ** 2, jensenshannon(la, m) ** 2, jensenshannon(f, la) ** 2


o = js(lines)
nul = np.array([js([list(rng.permutation(l)) for l in lines]) for _ in range(300)])
for k, nm in enumerate(('first vs interior', 'last vs interior', 'first vs last')):
    print(f'A real lines ({len(lines)}): JS {nm:18s} obs {o[k]:.4f} shuffle {nul[:,k].mean():.4f}+-{nul[:,k].std():.4f} '
          f'z {(o[k]-nul[:,k].mean())/nul[:,k].std():+.1f}')
three = [l for l in lines if len(l) == 3]
print('3-word lines:', len(three), '; median words per line:', int(np.median([len(l) for l in lines])))
