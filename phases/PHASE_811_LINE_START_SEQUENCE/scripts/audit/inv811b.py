#!/usr/bin/env python3
"""PHASE_811 inventory 2: lines 2..n (all post-head lines) - pair counts and look-alike pairs EXPECTED under
within-paragraph shuffles. No observed off-diagonal count is printed."""
import sys
from collections import Counter
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / 'PHASE_788_LINE_START_POSITION' / 'scripts'))
import ls788 as L8  # noqa: E402
L6 = L8.L6
G = {'t', 'k', 'p', 'f'}
rng = np.random.default_rng(2)
paras = L6.load_zl()
for lang in ('B', 'A'):
    c = L8.corpus(paras, lang)
    names = {v: k for k, v in c['code'].items()}
    seqs = c['seqs']
    lab = np.concatenate(seqs)
    cnt = Counter(names[x] for x in lab if x >= 0)
    pairs = sum(int(np.sum((s[1:] >= 0) & (s[:-1] >= 0))) for s in seqs)
    E = Counter()
    NP = 300
    for _ in range(NP):
        for s in seqs:
            t = rng.permutation(s)
            for a, b in zip(t[:-1], t[1:]):
                if a >= 0 and b >= 0 and a != b:
                    x, y = names[a], names[b]
                    if {x, y} == {'ch', 'sh'}:
                        E['chsh'] += 1
                    elif x in G and y in G:
                        E['gallows'] += 1
                    elif {x, y} == {'cth', 'ckh'}:
                        E['bench'] += 1
    print(f'ZL {lang} lines 2..n: pairs {pairs}; starts', cnt.most_common(12))
    print('   expected look-alike (shuffle):', {k: round(v / NP, 1) for k, v in E.items()})
