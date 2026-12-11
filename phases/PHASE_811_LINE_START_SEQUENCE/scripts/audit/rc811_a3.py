# Post hoc audit checks (lean-expert results check), PHASE_811, part 2. Descriptive only.
import sys
from collections import Counter
import numpy as np
sys.path.insert(0, r'C:/Users/EPILEC~1/AppData/Local/Temp/claude/157221c08219ed8f/07456414-9a20-4b3e-a016-e12d400193fc/scratchpad')
from a1 import build, Q, L6
from a2 import seqs, d, lines, meta, idx, D, T, E, ends, DE, startT, tab, KE, K, lab, zs, R
import json
r = json.load(open(r'C:/git/epilectrik/voynich/phases/PHASE_811_LINE_START_SEQUENCE/results/run811.json'))
O = np.array(r['ZL_B']['tables']['obs']); Ex = np.array(r['ZL_B']['tables']['exp_null_mean'])
qi = lab.index('q')
print('q row obs', dict(zip(lab, O[qi])), '\nq row exp', dict(zip(lab, np.round(Ex[qi], 1))))
print('q col obs', dict(zip(lab, O[:, qi])), '\nq col exp', dict(zip(lab, np.round(Ex[:, qi], 1))))
# fake stratifier with the end marginal: sparsity reference for the stratified start->start test
rng = np.random.default_rng(7)
zf = []
allend = np.concatenate(ends)
for rep in range(20):
    perm = rng.permutation(allend)
    fake, k0 = [], 0
    for e in ends:
        fake.append(perm[k0:k0 + len(e)]); k0 += len(e)
    DF = [f[i] for f, i in zip(fake, idx)]
    Tss = tab(startT, startT, K, K, strat=DF, KS=KE)
    gs = sum(Q.g2_quasi(Tss[:, k], d['other']) for k in range(KE))
    zf.append(zs(gs[0], gs[1:])[0])
print('stratified start->start z with a random stratifier of the same marginal: median %+.2f [%+.2f, %+.2f]' % (np.median(zf), min(zf), max(zf)))
# leading cells by section
for s in ['B', 'H', 'S', 'T']:
    sel = [m[1] == s for m in meta]
    o = np.zeros((K, K)); e = np.zeros((K, K))
    for k, (x, i) in enumerate(zip(seqs, idx)):
        if not sel[k]: continue
        Xc = Q.to_table_codes(x[i], d)
        a, b = Xc[:, :-1], Xc[:, 1:]
        ok = (a >= 0) & (b >= 0)
        for rr in range(Xc.shape[0]):
            tgt = o if rr == 0 else e
            w = 1.0 if rr == 0 else 1.0 / (Xc.shape[0] - 1)
            np.add.at(tgt, (a[rr][ok[rr]], b[rr][ok[rr]]), w)
    cells = [('q', 'ch'), ('q', 'sh'), ('ch', 'q'), ('sh', 'q'), ('y', 'd'), ('d', 'y'), ('d', 'q'), ('q', 'd'), ('t', 'p'), ('s', 'sh')]
    print('sect', s, ' '.join('%s>%s %d/%.1f' % (a, b, o[lab.index(a), lab.index(b)], e[lab.index(a), lab.index(b)]) for a, b in cells))
