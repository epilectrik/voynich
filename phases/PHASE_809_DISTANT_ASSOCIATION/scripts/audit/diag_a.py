# Audit diagnostic A (controls only): per-block IPF degrees of freedom, convergence, timing on a G0 corpus.
import sys, time
from collections import Counter
from pathlib import Path
import numpy as np

ROOT = Path(r'C:/git/epilectrik/voynich')
SC = ROOT / 'phases' / 'PHASE_809_DISTANT_ASSOCIATION' / 'scripts'
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(SC))
try:
    import psutil; psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
except Exception:
    pass
import core809 as C
import gen809 as G

sk = G.skeleton()
blocks = [b for b in sk['blocks'] if len(b) >= 10]
keys = [k for k, b in zip(sk['block_keys'], sk['blocks']) if len(b) >= 10]
bb = G.Backbone(sk)
fk = C.FormKeys()
lines = bb.make('G0', np.random.default_rng(11))
pages = G.pages_of(lines, sk['folios'], sk['order'])
st = C.IPFSVC(pages, blocks, fk, seed=809, m_splits=10)
for key, b in zip(keys, st.B):
    N = st.counts(pages, b)
    toks = N.sum(1)
    distinct = (N > 0).sum(1)
    parts = b['parts']
    nlev = [lv.max() + 1 for lv in parts.levels]
    free = []
    for a in range(N.shape[0]):
        k = 1
        for lv in parts.levels:
            L = lv.max() + 1
            M = np.zeros((len(lv), L)); M[np.arange(len(lv)), lv] = 1
            nz = int(((N[a] @ M) > 0).sum())
            k += max(nz - 1, 0)
        free.append(k)
    free = np.array(free)
    ana = b['h1'][0] | b['h2'][0]
    t0 = time.time(); E60 = C.ipf_fit(N, parts, iters=60); t60 = time.time() - t0
    t0 = time.time(); E400 = C.ipf_fit(N, parts, iters=400, tol=1e-10); t400 = time.time() - t0
    # margin errors
    def merr(E):
        worst = 0.0
        for lv in parts.levels:
            L = lv.max() + 1
            M = np.zeros((len(lv), L)); M[np.arange(len(lv)), lv] = 1
            o, f = N @ M, E @ M
            worst = max(worst, float(np.max(np.abs(o - f))))
        return worst
    R60 = np.divide(N - E60, np.sqrt(E60), out=np.zeros_like(N), where=E60 > 0)
    R400 = np.divide(N - E400, np.sqrt(E400), out=np.zeros_like(N), where=E400 > 0)
    nonzeroE = (E60 > 1e-12).sum()
    print(f"{key}: pages {N.shape[0]}, types {N.shape[1]} (analysed {int(ana.sum())}), partitions {len(nlev)}, "
          f"levels/partition {nlev}", flush=True)
    print(f"   tokens/page median {np.median(toks):.0f} (min {toks.min():.0f}), distinct types/page median {np.median(distinct):.0f}, "
          f"page-level free margin params median {np.median(free):.0f} (max {free.max()}); ratio params/distinct median "
          f"{np.median(free/distinct):.2f}", flush=True)
    print(f"   IPF 60 it: {t60:.2f}s, max margin abs err {merr(E60):.2e}; 400 it: {t400:.2f}s err {merr(E400):.2e}; "
          f"max|E60-E400| {np.max(np.abs(E60-E400)):.2e}; sum r^2 60 {float((R60**2).sum()):.0f} 400 {float((R400**2).sum()):.0f}; "
          f"cells N {N.size}, cells E>0 {nonzeroE}", flush=True)
    # residual magnitude on analysed types: share of sum r^2 carried by cells with E<0.05
    Ra = R60[:, ana]; Ea = E60[:, ana]
    small = (Ea < 0.05) & (Ea > 0)
    print(f"   analysed cells: share of sum r^2 from cells with E<0.05: {float((Ra[small]**2).sum()/(Ra**2).sum()):.2f}; "
          f"max |r| {np.max(np.abs(Ra)):.1f}; 99.9th pct |r| {np.percentile(np.abs(Ra[Ea>0]), 99.9):.1f}", flush=True)
