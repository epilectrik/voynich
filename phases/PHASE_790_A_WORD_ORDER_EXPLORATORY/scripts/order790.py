"""Exploratory (not locked): is word order inside a line free? ZL, paragraph text, words before the first drawing break.
Null: the words of each line in random order (variants: all words; interior only, first and last kept)."""
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

try:
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
except Exception:
    pass

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'phases/PHASE_789_LINE_ABOVE_INTERIOR/scripts'))
import ls789 as L  # noqa: E402

d = json.load(open(ROOT / 'phases/CAS_currier_a_schema/cas_phase2_results.json'))
print('C234 source verdict:', d['verdict'])
print(' entropies', d['entropy'])
print(' fields', d['fields'])
print(' first-preferring prefixes', d['prefix']['first_preferring'][:6])
print(' last-preferring suffixes', d['suffix']['last_preferring'][:6])

NP = 1000
rng = np.random.default_rng(790)


def mi(a, b):
    n = len(a)
    if n == 0:
        return 0.0
    k = int(b.max()) + 1
    j = np.bincount(a * k + b, minlength=(int(a.max()) + 1) * k).reshape(-1, k).astype(float) / n
    pa, pb = j.sum(1, keepdims=True), j.sum(0, keepdims=True)
    m = j > 0
    return float((j[m] * np.log2(j[m] / (pa @ pb)[m])).sum())


def stats(lines, enc):
    """lines: list of arrays of word ids. enc: word id -> (first unit id, last unit id)."""
    F, T = enc
    out = {}
    kinds = {'first pair': [], 'interior pairs': [], 'last pair': []}
    big = Counter()
    for l in lines:
        n = len(l)
        for i in range(n - 1):
            k = 'first pair' if i == 0 else 'last pair' if i == n - 2 else 'interior pairs'
            kinds[k].append((l[i], l[i + 1]))
            big[(l[i], l[i + 1])] += 1
    for k, v in kinds.items():
        v = np.array(v)
        out[k + ': end->start'] = mi(T[v[:, 0]], F[v[:, 1]])
        out[k + ': start->start'] = mi(F[v[:, 0]], F[v[:, 1]])
        out[k + ': n'] = len(v)
    out['repeated word pairs (tokens in a pair type seen 2+ times)'] = sum(c for c in big.values() if c >= 2)
    out['same word twice running'] = sum(c for (a, b), c in big.items() if a == b)
    return out


for lang in 'AB':
    paras = L.load_zl()
    raw = [l[:L.cut_of(l)] for l in L.all_lines(paras, lang)]
    raw = [[w for w in l] for l in raw if len(l) >= 4 and all(L.readable(w) for w in l)]
    vocab = {w: i for i, w in enumerate(sorted({w for l in raw for w in l}))}
    us = {}
    F = np.array([us.setdefault(L.units(w)[0], len(us)) for w in vocab])
    T = np.array([us.setdefault(L.units(w)[-1], len(us)) for w in vocab])
    lines = [np.array([vocab[w] for w in l]) for l in raw]
    obs = stats(lines, (F, T))
    print(f'\n=== Currier {lang}: {len(lines)} lines of 4+ words, {sum(map(len, lines))} words')
    for name, shuf in (('all words shuffled', lambda l: rng.permutation(l)),
                       ('interior shuffled, first and last word kept', lambda l: np.concatenate([l[:1], rng.permutation(l[1:-1]), l[-1:]]))):
        null = [stats([shuf(l) for l in lines], (F, T)) for _ in range(NP)]
        print(f'--- null: {name}')
        for k, o in obs.items():
            if k.endswith(': n'):
                continue
            x = np.array([q[k] for q in null])
            if x.std() == 0:
                continue
            p = (1 + np.sum(x >= o)) / (NP + 1)
            print(f'  {k:62s} obs {o:9.4f}  null {x.mean():9.4f} ± {x.std():.4f}  excess {o - x.mean():+9.4f}  z {(o - x.mean()) / x.std():+6.1f}  p_high {p:.4f}')
