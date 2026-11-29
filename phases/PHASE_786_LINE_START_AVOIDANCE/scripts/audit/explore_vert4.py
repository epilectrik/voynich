"""Exploratory: same first glyph between neighbouring words ALONG a line (within-line shuffle), for comparison."""
import contextlib
import io
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
with contextlib.redirect_stdout(io.StringIO()):
    import vert as v  # noqa: E402

rng = np.random.default_rng(4)
for L in ('A', 'B'):
    lines = [[v.units(w)[0] for w in ws[1:]] for p in v.paras if v.lang.get(p['page']) == L for ws in p['lines']]
    lines = [s for s in lines if len(s) > 2]
    obs = Counter(s[i] for s in lines for i in range(len(s) - 1) if s[i] == s[i + 1])
    null = Counter()
    N = 300
    for _ in range(N):
        for s in lines:
            t = rng.permutation(np.array(s, dtype=object))
            for i in range(len(t) - 1):
                if t[i] == t[i + 1]:
                    null[t[i]] += 1
    to, tn = sum(obs.values()), sum(null.values()) / N
    print(f'{L} along the line (first word of each line left out): same-start neighbours obs {to}, shuffle {tn:.0f}, ratio {to / tn:.2f}')
    for g in ('o', 'q', 'ch', 'sh', 'd', 'y', 's', 't'):
        e = null[g] / N
        print(f'   {g:3s} obs {obs[g]:5d}  expected {e:7.1f}  ratio {obs[g] / e:.2f}')
