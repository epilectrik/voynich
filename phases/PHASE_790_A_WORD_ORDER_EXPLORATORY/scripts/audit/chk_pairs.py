"""Scratch (reads only): recurring ordered word pairs, commas merged, interior-shuffle null; and a null that keeps each
interior word's own first and last unit cells? (no: shuffle only among interior words sharing the same first unit)."""
import sys
from collections import Counter
from pathlib import Path

import numpy as np

try:
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
except Exception:
    pass

sys.path.insert(0, str(Path(__file__).parent))
import io, contextlib  # noqa
with contextlib.redirect_stdout(io.StringIO()):
    import chk_order as K  # noqa
L = K.L
rng = np.random.default_rng(5)


def rep(ls):
    big = Counter()
    for l in ls:
        for a, b in zip(l, l[1:]):
            big[(a, b)] += 1
    return sum(c for c in big.values() if c >= 2)


def shuf_same_first(l):
    """Interior words permuted only among words with the same first unit (so every slot keeps its first unit)."""
    inner = list(l[1:-1])
    fu = [(L.units(w)[0], L.units(w)[-1]) for w in inner]
    out = inner[:]
    for g in set(fu):
        idx = [i for i, x in enumerate(fu) if x == g]
        perm = rng.permutation(idx)
        for i, j in zip(idx, perm):
            out[i] = inner[j]
    return [l[0]] + out + [l[-1]]


for lang in 'AB':
    raw = K.load(lang)
    merged = []
    for w, s in raw:
        mw = [w[0]] if w else []
        for x, sep in zip(w[1:], s):
            if sep == ',':
                mw[-1] = mw[-1] + x
            else:
                mw.append(x)
        if len(mw) >= 4 and all(L.readable(x) for x in mw):
            merged.append(mw)
    o = rep(merged)
    for nm, f in (('interior shuffle', lambda l: [l[0]] + list(rng.permutation(l[1:-1])) + [l[-1]]),
                  ('interior shuffle within same (first, last) unit cell', shuf_same_first)):
        x = np.array([rep([f(l) for l in merged]) for _ in range(300)])
        print(f'{lang} merged: recurring-pair tokens obs {o} null[{nm}] {x.mean():.1f}+-{x.std():.1f} z {(o-x.mean())/x.std():+.1f}')
