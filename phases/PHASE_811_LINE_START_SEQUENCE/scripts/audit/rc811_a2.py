# Post hoc audit checks (lean-expert results check), PHASE_811. Descriptive only; not part of the locked run.
import sys, time
from collections import Counter
import numpy as np
sys.path.insert(0, r'C:/Users/EPILEC~1/AppData/Local/Temp/claude/157221c08219ed8f/07456414-9a20-4b3e-a016-e12d400193fc/scratchpad')
from a1 import build, Q, L6

NN = 2000
rng = np.random.default_rng(20261210)
paras = L6.load_zl()
d, lines, meta = build(paras, 'B')
seqs = d['seqs']
K = d['K']; lab = d['table_labels']

def zs(o, nul):
    return (o - nul.mean()) / nul.std(), (np.sum(nul >= o - 1e-9) + 1) / (len(nul) + 1)

# ---- 1. cells with |res| >= 2 under N, and concentration of the excess deviance
idx = Q.null_index(seqs, NN, rng)
idx = [np.vstack([np.arange(len(s))[None, :], i]) for s, i in zip(seqs, idx)]
D = [s[i] for s, i in zip(seqs, idx)]
T = Q.tables(D, d)              # (NN+1, K, K)
E = T[1:].mean(0)
mask = ~np.eye(K, dtype=bool)
with np.errstate(divide='ignore', invalid='ignore'):
    R = np.where(E > 0, (T - E) / np.sqrt(E), 0.0)
cnt = np.sum((np.abs(R) >= 2) & mask, axis=(1, 2))
print('1. cells |res|>=2: observed', cnt[0], 'null mean %.2f sd %.2f, 95th %d, P(null>=obs) %.3f' % (cnt[1:].mean(), cnt[1:].std(), np.quantile(cnt[1:], .95), np.mean(cnt[1:] >= cnt[0])))
# G2 contributions per cell under the quasi-independence fit
def g2_cells(Tn, other):
    n, K, _ = Tn.shape
    m = np.ones((K, K)); m[np.arange(K), np.arange(K)] = 0; m[other, other] = 0
    O = Tn * m; r, c = O.sum(2), O.sum(1); M = np.broadcast_to(m, O.shape).copy()
    for _ in range(300):
        rs = M.sum(2); M *= np.where(rs > 0, r / np.where(rs > 0, rs, 1), 0)[:, :, None]
        cs = M.sum(1); M *= np.where(cs > 0, c / np.where(cs > 0, cs, 1), 0)[:, None, :]
    with np.errstate(divide='ignore', invalid='ignore'):
        term = 2 * np.where(O > 0, O * np.log(O / np.where(M > 0, M, 1)), 0.0)
    # signed deviance residual contribution: 2[O log(O/M) - (O - M)] is non-negative per cell
    dev = 2 * np.where(O > 0, O * np.log(O / np.where(M > 0, M, 1)), 0.0) - 2 * (O - M) * m
    return dev
G = g2_cells(T, d['other'])
print('   total G2 check obs %.1f null mean %.1f' % (G[0].sum(), G[1:].sum((1, 2)).mean()))
exc = G[0] - G[1:].mean(0)
names = lab
big = [(a, b) for a in range(K) for b in range(K) if a != b and abs(R[0, a, b]) >= 2]
print('   excess deviance total %.1f; in the 7 cells %.1f' % (exc.sum(), sum(exc[a, b] for a, b in big)))
qi = lab.index('q'); ch = lab.index('ch'); sh = lab.index('sh')
print('   q->ch + q->sh excess %.1f; q row excess %.1f' % (exc[qi, ch] + exc[qi, sh], exc[qi].sum()))
order = sorted(((exc[a, b], names[a], names[b]) for a in range(K) for b in range(K) if a != b), reverse=True)
print('   top 12 cells by excess deviance:', [(round(x, 1), a + '->' + b) for x, a, b in order[:12]])
cum = np.cumsum([x for x, _, _ in order])
print('   cells needed for 50%% of the summed positive excess: %d' % (np.searchsorted(cum, 0.5 * sum(x for x, _, _ in order if x > 0)) + 1))

# ---- 2. line end -> next start (cross-line junction route), and stratified tests
def last_unit(ls):
    out = []
    for ws in ls:
        w = [x for x in ws if x]
        u = L6.eva_units(w[-1]) if w else []
        out.append(u[-1] if u and u[-1] != '@' else None)
    return out
ends_raw = [last_unit(ls) for ls in lines]
ec = Counter(x for e in ends_raw for x in e if x)
print('2. line-final units in interiors:', ec.most_common(10))
keep = [x for x, n in ec.most_common() if n >= 25]
ecode = {x: i for i, x in enumerate(keep)}; EO = len(keep)
ends = [np.array([-1 if x is None else ecode.get(x, EO) for x in e]) for e in ends_raw]
DE = [e[i] for e, i in zip(ends, idx)]
startT = [Q.to_table_codes(x, d) for x in D]
def indep_g2(Tn):
    r = Tn.sum(2, keepdims=True); c = Tn.sum(1, keepdims=True); n = Tn.sum((1, 2), keepdims=True)
    M = r * c / np.where(n > 0, n, 1)
    with np.errstate(divide='ignore', invalid='ignore'):
        return 2 * np.sum(np.where(Tn > 0, Tn * np.log(Tn / np.where(M > 0, M, 1)), 0), axis=(1, 2))
def tab(Arows, Bcols, KA, KB, lagA=True, strat=None, KS=1):
    n = Arows[0].shape[0]
    T = np.zeros((n, KS, KA, KB))
    for A, B, S in zip(Arows, Bcols, strat if strat is not None else [None] * len(Arows)):
        a, b = A[:, :-1], B[:, 1:]
        s = S[:, :-1] if S is not None else np.zeros_like(a)
        ok = (a >= 0) & (b >= 0) & (s >= 0)
        row = np.repeat(np.arange(n), a.shape[1]).reshape(a.shape)
        np.add.at(T, (row[ok], s[ok], a[ok], b[ok]), 1)
    return T
KE = EO + 1
Tes = tab(DE, startT, KE, K)[:, 0]
g = indep_g2(Tes); z, p = zs(g[0], g[1:])
print('   end(N) -> start(N+1) G2 %.1f vs %.1f, z %+.2f, p %.4f' % (g[0], g[1:].mean(), z, p))
# start->start stratified by end(N)
Tss = tab(startT, startT, K, K, strat=DE, KS=KE)
gs = sum(Q.g2_quasi(Tss[:, k], d['other']) for k in range(KE))
z, p = zs(gs[0], gs[1:]); print('   start->start G2 within strata of end(N): z %+.2f, p %.4f' % (z, p))
# end->start stratified by start(N)
Tes2 = tab(DE, startT, KE, K, strat=startT, KS=K)
ge = sum(indep_g2(Tes2[:, k]) for k in range(K))
z, p = zs(ge[0], ge[1:]); print('   end(N)->start(N+1) within strata of start(N): z %+.2f, p %.4f' % (z, p))
# same-line start x end association (descriptive, fixed under N)
Tse = np.zeros((K, KE))
for s, e in zip(seqs, ends):
    a = Q.to_table_codes(s[None, :], d)[0]
    for x, y in zip(a, e):
        if x >= 0 and y >= 0: Tse[x, y] += 1
print('   within-line start x end G2 (independence) %.1f on df %d' % (indep_g2(Tse[None])[0], (K - 1) * (KE - 1)))

# ---- 3. by section and hand, under N
def sub_eval(sel, tag):
    ss = [s for s, k in zip(seqs, sel) if k]
    e = Q.evaluate(ss, d, np.random.default_rng(5), nnull=1000)
    print('   %-12s interiors %3d pairs %3d  G2 z %+.2f (p %.4f)  ASYM z %+.2f (p %.4f)' % (tag, len(ss), e['pairs'], e['G2']['z'], e['G2']['p_high'], e['ASYM']['z'], e['ASYM']['p_high']))
print('3. by ZL illustration type and hand (N, 1000 draws)')
for s in ['B', 'H', 'S', 'T']:
    sub_eval([m[1] == s for m in meta], 'sect ' + s)
sub_eval([m[1] != 'B' for m in meta], 'not sect B')
for h in ['2', '3']:
    sub_eval([m[2] == h for m in meta], 'hand ' + h)
