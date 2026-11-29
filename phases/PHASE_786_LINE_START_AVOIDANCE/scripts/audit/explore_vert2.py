"""Exploratory follow-up: which glyphs, which lags, which sections; page-level null."""
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vert as v  # noqa: E402  (prints its table again; ignore)

paras, lang = v.paras, v.lang
rng = np.random.default_rng(2)
sect = {}
for line in open(v.ZL, encoding='utf-8'):
    m = re.match(r'<(f\w+)>\s+<!(.*)>', line)
    if m:
        i = re.search(r'\$I=(\w)', m.group(2))
        h = re.search(r'\$H=(\w)', m.group(2))
        sect[m.group(1)] = (i.group(1) if i else '?', h.group(1) if h else '?')

print('\n=== per-glyph: adjacent same-start pairs, observed vs within-paragraph shuffle ===')
for L in ('A', 'B'):
    seqs = [[v.feat(w, 'w1u1') for w in p['lines'][1:]] for p in paras if lang.get(p['page']) == L]
    seqs = [s for s in seqs if len(s) > 2]
    obs = Counter(s[i] for s in seqs for i in range(len(s) - 1) if s[i] == s[i + 1])
    tot = Counter(g for s in seqs for g in s)
    null = Counter()
    N = 1000
    for _ in range(N):
        for s in seqs:
            t = rng.permutation(np.array(s, dtype=object))
            for i in range(len(t) - 1):
                if t[i] == t[i + 1]:
                    null[t[i]] += 1
    print(L, 'lines', sum(tot.values()))
    for g, n in tot.most_common(10):
        e = null[g] / N
        print(f'   {g:3s} starts {n:5d}  same-adjacent obs {obs[g]:4d}  expected {e:6.1f}  ratio {obs[g] / e if e else float("nan"):.2f}')

print('\n=== lag profile, page-level null (paragraph-first lines dropped, lines of a page in order) ===')
for L in ('A', 'B'):
    pages = defaultdict(list)
    for p in paras:
        if lang.get(p['page']) == L:
            pages[p['page']] += [v.feat(w, 'w1u1') for w in p['lines'][1:]]
    seqs = [s for s in pages.values() if len(s) > 9]
    for lag in range(1, 9):
        def count(ss):
            return sum(1 for s in ss for i in range(len(s) - lag) if s[i] == s[i + lag])
        o = count(seqs)
        nl = np.array([count([list(rng.permutation(np.array(s, dtype=object))) for s in seqs]) for _ in range(500)])
        print(f'   {L} lag {lag}: obs {o:5d}  null {nl.mean():7.1f} ± {nl.std():5.1f}  ratio {o / nl.mean():.2f}  z {(o - nl.mean()) / nl.std():+.2f}')

print('\n=== by illustration type and hand (lag 1, within-paragraph shuffle) ===')
groups = defaultdict(list)
for p in paras:
    s = [v.feat(w, 'w1u1') for w in p['lines'][1:]]
    if len(s) > 2:
        i, h = sect.get(p['page'], ('?', '?'))
        groups[f'{lang.get(p["page"])} type {i}'].append(s)
        groups[f'hand {h}'].append(s)
for k in sorted(groups):
    seqs = groups[k]
    def count(ss):
        return sum(1 for s in ss for i in range(len(s) - 1) if s[i] == s[i + 1])
    o = count(seqs)
    nl = np.array([count([list(rng.permutation(np.array(s, dtype=object))) for s in seqs]) for _ in range(500)])
    n = sum(len(s) - 1 for s in seqs)
    if n >= 60:
        print(f'   {k:12s} pairs {n:5d}  obs {o:4d}  null {nl.mean():6.1f}  ratio {o / nl.mean():.2f}  z {(o - nl.mean()) / nl.std():+.2f}')
