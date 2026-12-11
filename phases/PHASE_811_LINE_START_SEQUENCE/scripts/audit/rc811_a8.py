# Post hoc audit check: G2 and ASYM without pairs whose upper line starts with q (and without q on either side).
import sys
import numpy as np
sys.path.insert(0, r'C:/Users/EPILEC~1/AppData/Local/Temp/claude/157221c08219ed8f/07456414-9a20-4b3e-a016-e12d400193fc/scratchpad')
from a1 import build, Q, L6
paras = L6.load_zl()
d, lines, meta = build(paras, 'B')
seqs = d['seqs']; q = {v: k for k, v in d['names'].items()}['q']
rng = np.random.default_rng(41)
idx = Q.null_index(seqs, 2000, rng)
idx = [np.vstack([np.arange(len(s))[None, :], i]) for s, i in zip(seqs, idx)]
D = [s[i] for s, i in zip(seqs, idx)]
for nm, mk in (('upper start not q', lambda X: X[:, :-1] != q), ('neither start q', lambda X: (X[:, :-1] != q) & (X[:, 1:] != q))):
    T = Q.tables(D, d, masks=[mk(X) for X in D])
    for st, v in (('G2', Q.g2_quasi(T, d['other'])), ('ASYM', Q.asym(T))):
        print('%-18s pairs %d  %s %.1f vs %.1f  z %+.2f  p %.4f' % (nm, T[0].sum(), st, v[0], v[1:].mean(), (v[0] - v[1:].mean()) / v[1:].std(), (np.sum(v[1:] >= v[0]) + 1) / 2001))
