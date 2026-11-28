#!/usr/bin/env python3
"""PHASE_784 (exploratory, not blind): do the single-glyph sequences share an order?

Reference: the f57v second-ring sequence (ZL locus f57v.3), 17 glyphs written four times.
Tested sequences: the f66r column (loci 16-49), the f49v margin column, the f76r margin column,
and the f57v fourth ring (locus f57v.5; same page, descriptive).

Statistics, fixed before any was computed (the sequences themselves had been read):
  A_fwd  consecutive pairs (x, y) with y at the cycle position right after a position of x
  A_rev  the same, backwards
  B_fwd3 consecutive pairs whose smallest forward cycle distance is 1..3
Null: 100,000 random orders of the tested sequence (its glyph counts kept).
"""
import json
import re
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
ZL = ROOT / 'data/transcriptions/reference/ZL_official.txt'
OUT = Path(__file__).resolve().parents[1] / 'results'
OUT.mkdir(exist_ok=True)
N = 100_000


def loci():
    d = {}
    for line in ZL.read_text(encoding='utf-8', errors='replace').splitlines():
        m = re.match(r'<(f\d+[rv]\d?)\.(\d+),[@+*=]?(\w+)>\s+(.*)', line)
        if m:
            d[(m.group(1), int(m.group(2)))] = (m.group(3), m.group(4))
    return d


def glyphs(text):
    text = re.sub(r'<[^>]*>', '', text)
    text = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', text)      # first reading of an alternative
    return [g for g in re.split(r'[.,]', text) if g]


def norm(g):
    return '@169;' if g == '@169;v' else g


L = loci()
ring = [norm(g) for g in glyphs(L[('f57v', 3)][1])]
assert len(ring) == 68, len(ring)
reps = [ring[i * 17:(i + 1) * 17] for i in range(4)]
cycle = []
for i in range(17):
    col = [r[i] for r in reps]
    cycle.append(sorted(set(col), key=lambda g: -col.count(g)))   # every reading at this position
pos = {}
for i, gs in enumerate(cycle):
    for g in gs:
        pos.setdefault(g, set()).add(i)

seqs = {
    'f66r column': [norm(g) for k in range(16, 50) for g in glyphs(L[('f66r', k)][1])],
    'f49v column': [norm(g) for (f, k), (pl, t) in sorted(L.items()) if f == 'f49v' and pl == 'L0' for g in glyphs(t)],
    'f76r column': [norm(g) for (f, k), (pl, t) in sorted(L.items()) if f == 'f76r' and pl == 'L0' for g in glyphs(t)],
    'f57v ring 4': [norm(g) for g in glyphs(L[('f57v', 5)][1])],
}


def fdist(x, y):
    if x not in pos or y not in pos:
        return None
    return min(((b - a - 1) % 17) + 1 for a in pos[x] for b in pos[y])


def stats(s):
    a = r = b = 0
    for x, y in zip(s, s[1:]):
        d, e = fdist(x, y), fdist(y, x)
        a += d == 1
        r += e == 1
        b += d is not None and d <= 3
    return np.array([a, r, b])


rng = np.random.default_rng(784)
res = {'cycle': cycle, 'repeats': reps, 'sequences': {}}
print('cycle:', ' '.join('/'.join(g) for g in cycle))
for name, s in seqs.items():
    obs = stats(s)
    arr = np.array(s, dtype=object)
    null = np.array([stats(list(rng.permutation(arr))) for _ in range(N)])
    p = (1 + (null >= obs).sum(0)) / (N + 1)
    incyc = sum(g in pos for g in s)
    hits = [(x, y) for x, y in zip(s, s[1:]) if fdist(x, y) == 1]
    res['sequences'][name] = {'glyphs': s, 'n': len(s), 'n_in_cycle': incyc,
                              'obs': dict(zip(('A_fwd', 'A_rev', 'B_fwd3'), map(int, obs))),
                              'null_mean': dict(zip(('A_fwd', 'A_rev', 'B_fwd3'), map(float, null.mean(0)))),
                              'p': dict(zip(('A_fwd', 'A_rev', 'B_fwd3'), map(float, p))),
                              'forward_adjacent_pairs': hits}
    print(f'{name}: n {len(s)} ({incyc} in cycle)  {" ".join(s)}')
    for k, nm in enumerate(('A_fwd', 'A_rev', 'B_fwd3')):
        print(f'   {nm}: obs {obs[k]}  null mean {null[:, k].mean():.2f}  p {p[k]:.4f}')
    print('   forward-adjacent pairs:', hits)
(OUT / 'sg784.json').write_text(json.dumps(res, indent=1))
