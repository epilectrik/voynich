"""Scratch (reads only): zone-preserving within-line null, and bootstrap CI of first-pair minus interior excess (commas merged)."""
import sys
from pathlib import Path

import numpy as np

try:
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
except Exception:
    pass

sys.path.insert(0, str(Path(__file__).parent))
import chk_order as K  # noqa  (re-runs its prints; fine)

L = K.L
rng = np.random.default_rng(7)


def prep(lines):
    vocab = {w: i for i, w in enumerate(sorted({w for l in lines for w in l}))}
    us = {}
    F = np.array([us.setdefault(L.units(w)[0], len(us)) for w in vocab])
    T = np.array([us.setdefault(L.units(w)[-1], len(us)) for w in vocab])
    return [np.array([vocab[w] for w in l]) for l in lines], F, T


def pairs(arr, nm):
    a, b = [], []
    for l in arr:
        if nm == 'first':
            a.append(l[0]); b.append(l[1])
        else:
            a.extend(l[1:-2]); b.extend(l[2:-1])
    return np.array(a), np.array(b)


def mi_of(arr, F, T, nm):
    a, b = pairs(arr, nm)
    return K.mi(T[a], F[b])


def interior_shuf(l):
    return np.concatenate([l[:1], rng.permutation(l[1:-1]), l[-1:]])


def zone_shuf(l, nb=2):
    inner = l[1:-1].copy()
    for idx in np.array_split(np.arange(len(inner)), nb):
        inner[idx] = inner[rng.permutation(idx)]
    return np.concatenate([l[:1], inner, l[-1:]])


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
    arr, F, T = prep(merged)
    print(f'\n=== {lang} commas merged, {len(arr)} lines')
    o = mi_of(arr, F, T, 'interior')
    for nb in (2, 3):
        x = np.array([mi_of([zone_shuf(l, nb) for l in arr], F, T, 'interior') for _ in range(400)])
        print(f'  interior, interior permuted within {nb} position bands: obs {o:.4f} null {x.mean():.4f}+-{x.std():.4f} '
              f'excess {o-x.mean():+.4f} z {(o-x.mean())/x.std():+.1f}')
    # bootstrap over lines: first-pair excess minus interior excess
    d, ef, ei = [], [], []
    for _ in range(200):
        ix = rng.integers(0, len(arr), len(arr))
        bs = [arr[i] for i in ix]
        of, oi = mi_of(bs, F, T, 'first'), mi_of(bs, F, T, 'interior')
        nf, ni = [], []
        for _ in range(20):
            sh = [interior_shuf(l) for l in bs]
            nf.append(mi_of(sh, F, T, 'first')); ni.append(mi_of(sh, F, T, 'interior'))
        ef.append(of - np.mean(nf)); ei.append(oi - np.mean(ni)); d.append(ef[-1] - ei[-1])
    q = lambda v: np.percentile(v, [2.5, 97.5]).round(3)
    print(f'  bootstrap excess first {np.mean(ef):.3f} {q(ef)}  interior {np.mean(ei):.3f} {q(ei)}  first-minus-interior {np.mean(d):+.3f} {q(d)}')
