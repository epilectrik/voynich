# Post hoc audit checks (lean-expert results check), PHASE_811, part 5. Descriptive only.
import sys
import numpy as np
from collections import Counter
sys.path.insert(0, r'C:/Users/EPILEC~1/AppData/Local/Temp/claude/157221c08219ed8f/07456414-9a20-4b3e-a016-e12d400193fc/scratchpad')
from a1 import build, Q, L6
paras = L6.load_zl()
d, lines, meta = build(paras, 'B')
seqs = d['seqs']; K = d['K']; lab = d['table_labels']; code = {v: k for k, v in d['names'].items()}
rng = np.random.default_rng(31)
NN = 2000
idx = Q.null_index(seqs, NN, rng)
idx = [np.vstack([np.arange(len(s))[None, :], i]) for s, i in zip(seqs, idx)]
def unit_of_word(ls, j):
    out = []
    for ws in ls:
        w = [x for x in ws if x]
        u = L6.eva_units(w[j]) if len(w) > abs(j) or (j >= 0 and len(w) > j) else []
        g = u[0] if u and u[0] != '@' else None
        out.append(-1 if g is None or g not in code else code[g])
    return np.array(out)
w2 = [unit_of_word(ls, 1) for ls in lines]          # first glyph of word 2
wl = [unit_of_word(ls, -1) for ls in lines]         # first glyph of the last word
S = [s[i] for s, i in zip(seqs, idx)]
def g2_indep(A, B, lag=1):
    n = A[0].shape[0]; T = np.zeros((n, K, K))
    for X, Y in zip(A, B):
        a = Q.to_table_codes(X, d)[:, :-lag]; b = Q.to_table_codes(Y, d)[:, lag:]
        ok = (a >= 0) & (b >= 0); row = np.repeat(np.arange(n), a.shape[1]).reshape(a.shape)
        np.add.at(T, (row[ok], a[ok], b[ok]), 1)
    r = T.sum(2, keepdims=True); c = T.sum(1, keepdims=True); M = r * c / T.sum((1, 2), keepdims=True)
    with np.errstate(divide='ignore', invalid='ignore'):
        return 2 * np.sum(np.where(T > 0, T * np.log(T / np.where(M > 0, M, 1)), 0), axis=(1, 2))
for nm, A, B in (('start(N) -> start(N+1) [independence G2, diagonal included]', S, S),
                 ('start(N) -> word-2 first glyph (N+1)', S, [x[i] for x, i in zip(w2, idx)]),
                 ('word-2 first glyph (N) -> start(N+1)', [x[i] for x, i in zip(w2, idx)], S),
                 ('last-word first glyph (N) -> start(N+1)', [x[i] for x, i in zip(wl, idx)], S)):
    g = g2_indep(A, B); print('%-62s G2 %.1f vs %.1f  z %+.2f  p %.4f' % (nm, g[0], g[1:].mean(), (g[0] - g[1:].mean()) / g[1:].std(), (np.sum(g[1:] >= g[0]) + 1) / (NN + 1)))
# depth slopes of q and ch/sh starts in interiors, against within-paragraph shuffles
def slope(sq, gs):
    num = den = 0.0
    for s in sq:
        ok = s >= 0
        if ok.sum() < 2: continue
        x = (np.arange(len(s)) / (len(s) - 1))[ok]; y = np.isin(s[ok], gs).astype(float)
        x = x - x.mean(); y = y - y.mean(); num += np.sum(x * y); den += np.sum(x * x)
    return num / den
for nm, gs in (('q', [code['q']]), ('ch+sh', [code['ch'], code['sh']])):
    o = slope(seqs, gs); nul = np.array([slope([s[np.argsort(rng.random(len(s)))] for s in seqs], gs) for _ in range(1000)])
    print('depth slope of %-6s starts %+.3f (shuffle sd %.3f, z %+.2f)' % (nm, o, nul.std(), (o - nul.mean()) / nul.std()))
# within-line direction of qo/ch-sh adjacency, all B paragraph lines (descriptive)
c = Counter()
for p in paras:
    if p['lang'] != 'B': continue
    for ws in p['lines']:
        f = []
        for w in ws:
            u = L6.eva_units(w) if w else []
            f.append('Q' if u[:2] == ['q', 'o'] else 'C' if u and u[0] in ('ch', 'sh') else '-')
        for a, b in zip(f[:-1], f[1:]):
            c[a + b] += 1
print('within-line adjacent words, B: qo->ch/sh %d, ch/sh->qo %d' % (c['QC'], c['CQ']))
