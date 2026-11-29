#!/usr/bin/env python3
"""Lean-expert audit: overlap of the cal786 D1 plant pools (40 words per start glyph, drawn by body-word frequency
without replacement). Uses body-word frequencies only; no start statistic."""
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import ls786 as L
for lang in 'AB':
    ps = [p for p in L.load_zl() if p.get('lang') == lang and len(p['lines']) - 1 >= 3]
    T, names = L.transition_matrix(L.start_seqs(ps))
    vocab = Counter(w for p in ps for ws in p['lines'][1:] for w in ws[1:])
    words = sorted(vocab); wp = np.array([vocab[w] for w in words], float); wp /= wp.sum()
    rng = np.random.default_rng(1)
    pools = [set(rng.choice(words, size=40, replace=False, p=wp)) for _ in names]
    jac = [len(a & b) / len(a | b) for a, b in combinations(pools, 2)]
    top40 = set(w for w, _ in vocab.most_common(40))
    print(lang, 'glyphs', len(names), 'body word types', len(words), 'mean pairwise Jaccard of pools', round(float(np.mean(jac)), 3),
          'mean share of a pool in the 40 commonest words', round(float(np.mean([len(p & top40) / 40 for p in pools])), 3))
