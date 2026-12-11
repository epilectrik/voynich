# Post hoc audit checks (lean-expert results check), PHASE_811, part 3. Descriptive only.
import sys
import numpy as np
sys.path.insert(0, r'C:/Users/EPILEC~1/AppData/Local/Temp/claude/157221c08219ed8f/07456414-9a20-4b3e-a016-e12d400193fc/scratchpad')
sys.path.insert(0, r'C:/git/epilectrik/voynich/phases/PHASE_811_LINE_START_SEQUENCE/scripts')
from a1 import build, Q, L6
paras = L6.load_zl()
d, lines, meta = build(paras, 'B')
seqs = d['seqs']; K = d['K']; lab = d['table_labels']
rng = np.random.default_rng(99)

# ---- 4a. start glyph vs line length (words), within paragraphs
lens = [np.array([len([w for w in ws if w]) for ws in ls]) for ls in lines]
# rank length within paragraph: above/below paragraph median -> class 0/1 (ties to 0)
lcls = [(l > np.median(l)).astype(int) for l in lens]
# association start x length class (pooled), with within-paragraph permutation null of length labels
def assoc(sq, lc):
    T = np.zeros((K, 2))
    for s, c in zip(sq, lc):
        a = Q.to_table_codes(s[None, :], d)[0]
        ok = a >= 0
        np.add.at(T, (a[ok], c[ok]), 1)
    r = T.sum(1, keepdims=True); cc = T.sum(0, keepdims=True); M = r * cc / T.sum()
    with np.errstate(divide='ignore', invalid='ignore'):
        return 2 * np.nansum(np.where(T > 0, T * np.log(T / M), 0))
g0 = assoc(seqs, lcls)
gn = np.array([assoc(seqs, [rng.permutation(c) for c in lcls]) for _ in range(1000)])
print('4a. start x length class (above/below paragraph median): G2 %.1f vs %.1f, z %+.2f, p %.4f' % (g0, gn.mean(), (g0 - gn.mean()) / gn.std(), (np.sum(gn >= g0) + 1) / 1001))
# lag-1 length correlation within paragraphs vs within-paragraph shuffle
def lag1(ls):
    x = np.concatenate([l[:-1] - l.mean() for l in ls]); y = np.concatenate([l[1:] - l.mean() for l in ls])
    return float(np.sum(x * y) / np.sqrt(np.sum(x * x) * np.sum(y * y)))
r0 = lag1(lens); rn = np.array([lag1([rng.permutation(l) for l in lens]) for _ in range(1000)])
print('    lag-1 line-length correlation (paragraph-centred) %.3f vs shuffle %.3f, z %+.2f' % (r0, rn.mean(), (r0 - rn.mean()) / rn.std()))

# ---- 4b. null N restricted: lines move only among lines of the same length class (and same-start count kept)
def null_class(s, cls, n, rng):
    m = len(s); target = Q.same_adj(s); out = []
    groups = [np.flatnonzero((cls == c) & (s >= 0)) for c in np.unique(cls)]
    tries = 0
    while len(out) < n:
        idx = np.arange(m)
        for g in groups:
            idx[g] = g[rng.permutation(len(g))]
        tries += 1
        if Q.same_adj(s[idx]) == target:
            out.append(idx)
        if tries > 2_000_000: raise RuntimeError('slow')
    return np.array(out)
NN = 1000
idx = [np.vstack([np.arange(len(s))[None, :], null_class(s, c, NN, rng)]) for s, c in zip(seqs, lcls)]
DD = [s[i] for s, i in zip(seqs, idx)]
T = Q.tables(DD, d); g = Q.g2_quasi(T, d['other']); a = Q.asym(T)
for nm, v in (('G2', g), ('ASYM', a)):
    print('4b. length-class-restricted null: %s %.1f vs %.1f, z %+.2f, p %.4f' % (nm, v[0], v[1:].mean(), (v[0] - v[1:].mean()) / v[1:].std(), (np.sum(v[1:] >= v[0]) + 1) / (NN + 1)))
