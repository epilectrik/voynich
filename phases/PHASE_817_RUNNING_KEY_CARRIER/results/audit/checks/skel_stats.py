"""Audit check: B's skeleton only (line lengths, certain-slot mask, paragraph/page layout). B's tokens are discarded
immediately after loading; no pair/gap statistic is computed on B's tokens."""
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import psutil

psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
ROOT = Path(r'C:\git\epilectrik\voynich')
sys.path.insert(0, str(ROOT / 'phases' / 'PHASE_817_RUNNING_KEY_CARRIER' / 'scripts'))
sys.path.insert(0, str(ROOT / 'phases' / 'PHASE_816_POSITION_KEYED_CARRIER' / 'scripts'))
import gen816 as GN  # noqa
import rk817 as RK  # noqa

sk = GN.b_skeleton()
groups = GN.ef_groups(sk)
mask = [[w is not None for w in ln] for ln in sk['lines']]   # positions only
del sk  # drop tokens from scope (the cached copy stays inside GN; never read again here)
L = np.array([len(m) for m in mask])
pg, par, cls = RK.layout(mask, groups)
n = len(L)
print('lines', n, 'positions', L.sum(), 'certain', sum(sum(m) for m in mask))
print('pages', pg.max() + 1, 'paragraphs', par.max() + 1)
print('class counts F/L/I', np.bincount(cls))
print('line length mean %.2f sd %.2f; quantiles' % (L.mean(), L.std()), np.quantile(L, [0, .1, .25, .5, .75, .9, 1]))
# strata page x class
st = defaultdict(list)
for i in range(n):
    st[(pg[i], cls[i])].append(i)
sizes = np.array([len(v) for v in st.values()])
single = sum(len(v) for v in st.values() if len(v) < 2)
print('strata', len(st), 'singleton-strata lines', single, 'of', n)
# for UP: interior lines; how many paragraphs have >=1 interior line; pairs-of-lines >=2 apart within paragraph
plines = defaultdict(list)
for i in range(n):
    plines[par[i]].append(i)
nI = Counter(int(sum(cls[i] == 2 for i in v)) for v in plines.values())
print('paragraphs by number of interior lines', sorted(nI.items())[:12])
plen = np.array([len(v) for v in plines.values()])
ppos = np.array([L[v].sum() for v in plines.values()])
print('paragraph lines median', np.median(plen), 'positions median', np.median(ppos))

# within-stratum variance of interior lengths: how much is between paragraphs?
rs = np.random.default_rng(1)
res = L.astype(float).copy()
for v in st.values():
    res[v] -= L[v].mean()
# lag-1 correlation of residual lengths for consecutive lines in the same page (any class) and same paragraph
def lag1(same):
    a, b = [], []
    for i in range(n - 1):
        if same(i):
            a.append(res[i]); b.append(res[i + 1])
    return np.corrcoef(a, b)[0, 1], len(a)
r_par, k_par = lag1(lambda i: par[i] == par[i + 1])
r_pg, k_pg = lag1(lambda i: pg[i] == pg[i + 1])
print('lag-1 corr of page x class residual length: same paragraph %.3f (n %d), same page %.3f (n %d)'
      % (r_par, k_par, r_pg, k_pg))
# I-I consecutive within paragraph
a, b = [], []
for i in range(n - 1):
    if par[i] == par[i + 1] and cls[i] == 2 and cls[i + 1] == 2:
        a.append(res[i]); b.append(res[i + 1])
print('I-I consecutive within paragraph lag-1 corr %.3f (n %d)' % (np.corrcoef(a, b)[0, 1], len(a)))
# permutation reference for the same statistic under page x class permutation
rr = []
for r in range(200):
    Lp = L.copy()
    for v in st.values():
        if len(v) > 1:
            Lp[v] = L[np.array(v)[rs.permutation(len(v))]]
    rp = Lp.astype(float).copy()
    for v in st.values():
        rp[v] -= Lp[v].mean()
    aa, bb = [], []
    for i in range(n - 1):
        if par[i] == par[i + 1]:
            aa.append(rp[i]); bb.append(rp[i + 1])
    rr.append(np.corrcoef(aa, bb)[0, 1])
print('  null (page x class permutation) lag-1 same-paragraph corr mean %.3f sd %.3f' % (np.mean(rr), np.std(rr)))
# share of interior-length variance (within page x I) explained by paragraph
ssw, ssb = 0.0, 0.0
for (p, c), v in st.items():
    if c != 2 or len(v) < 2:
        continue
    x = L[v].astype(float)
    m = x.mean()
    byp = defaultdict(list)
    for i in v:
        byp[par[i]].append(L[i])
    for q, xs in byp.items():
        xs = np.array(xs, float)
        ssb += len(xs) * (xs.mean() - m) ** 2
        ssw += ((xs - xs.mean()) ** 2).sum()
print('page x I strata: between-paragraph SS share %.3f' % (ssb / (ssb + ssw)))
# parity agreement of consecutive interior lines within paragraph vs page x class permutation
def parity_rate(LL):
    s, k = 0, 0
    for i in range(n - 1):
        if par[i] == par[i + 1]:
            k += 1
            s += (LL[i] % 2) == (LL[i + 1] % 2)
    return s / k
obs = parity_rate(L)
nl = []
for r in range(300):
    Lp = L.copy()
    for v in st.values():
        if len(v) > 1:
            Lp[v] = L[np.array(v)[rs.permutation(len(v))]]
    nl.append(parity_rate(Lp))
print('consecutive same-paragraph lines with equal parity: obs %.4f null %.4f sd %.4f' % (obs, np.mean(nl), np.std(nl)))
eq = np.mean([L[i] == L[i + 1] for i in range(n - 1) if par[i] == par[i + 1]])
nle = []
for r in range(300):
    Lp = L.copy()
    for v in st.values():
        if len(v) > 1:
            Lp[v] = L[np.array(v)[rs.permutation(len(v))]]
    nle.append(np.mean([Lp[i] == Lp[i + 1] for i in range(n - 1) if par[i] == par[i + 1]]))
print('consecutive same-paragraph lines with equal length: obs %.4f null %.4f sd %.4f' % (eq, np.mean(nle), np.std(nle)))
# paragraph-first-line detection sanity: lines whose groups mark H that are not the first line of their page
print('H lines', sum(g.endswith('|H') for g in groups), 'paragraph opens', par.max() + 1)
