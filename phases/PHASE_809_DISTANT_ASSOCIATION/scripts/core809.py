# -*- coding: utf-8 -*-
"""PHASE_809 core: blocks, form keys, the split-vocabulary consistency statistic and its signature-preserving null.

A corpus is a list of pages (token lists) on B's page skeleton (80 P-text pages of Currier B, transcript order).
Blocks are B's (section, Davis hand) groups with >= 5 pages; the same blocks are used for every corpus.

Form keys (identical rule for B and for every B-form control):
  glyph units   EVA units c[tkpf]h | [cs]h | i+[nrlm] | single glyph
  family        the library MIDDLE with e-runs collapsed (ee, eee -> e); the word itself (e-collapsed) if no MIDDLE.
                All types of one family go to the same vocabulary half.
  signature     (first-unit group, last-unit group, e-class 0/1/2+, gallows class k/t/pf/none). The null permutes
                tokens across the pages of a block within signature cells, so each page keeps its signature profile.
Statistic SVC: per block, binary page x type incidence over the analysed types (block count >= 2, outside the corpus's
  TOPN most frequent types). For each of M splits of the families into halves: sharing between pages counted over the
  types of each half; page pairs of the block; least-squares removal of an intercept, page main effects and distance
  bins (|d| = 1, 2, 3-4, >= 5); SVC = correlation of the two halves' residuals over the pairs of all blocks, averaged
  over the M splits.
"""
import re
from collections import Counter, defaultdict

import numpy as np

GL = re.compile(r'c[tkpf]h|[cs]h|i+[nrlm]|.')
TOPN = 50
M_SPLITS = 20
DIST_BINS = ((1, 1), (2, 2), (3, 4))          # the remaining distances (>= 5) are the reference level
MIN_BLOCK = 5


def units(t):
    return GL.findall(t)


def first_group(u):
    if not u:
        return '-'
    a = u[0]
    if a == 'q':
        return 'q'
    if a in ('ch', 'sh', 'o', 'd', 's', 'y', 'l', 'a', 'r'):
        return a
    if a in ('k', 't', 'p', 'f') or (len(a) == 3 and a[0] == 'c'):
        return 'G'
    return 'x'


def last_group(u):
    if not u:
        return '-'
    z = u[-1]
    if z.startswith('i') and len(z) > 1:
        return 'i' + z[-1]
    if z in ('y', 'n', 'l', 'r', 'm', 's', 'o'):
        return z
    return 'x'


def e_class(t):
    runs = [len(m) for m in re.findall(r'e+', t)]
    mx = max(runs) if runs else 0
    return min(mx, 2)


def gallows_class(t):
    for ch in t:
        if ch in 'kt':
            return ch
        if ch in 'pf':
            return 'pf'
    return '-'


def signature(t):
    u = units(t)
    return (first_group(u), last_group(u), e_class(t), gallows_class(t))


class FormKeys:
    def __init__(self):
        from scripts.voynich import Morphology
        self.morph = Morphology()
        self._fam, self._sig = {}, {}

    def family(self, t):
        f = self._fam.get(t)
        if f is None:
            m = None
            try:
                m = self.morph.extract(t).middle
            except Exception:
                m = None
            f = re.sub(r'e+', 'e', m if m else t)
            self._fam[t] = f
        return f

    def sig(self, t):
        s = self._sig.get(t)
        if s is None:
            s = signature(t)
            self._sig[t] = s
        return s


# ------------------------------------------------------------------------------------------------ blocks
def b_blocks(order, page_meta):
    """order: page ids in transcript order; page_meta: page -> (section, d.hand). Returns lists of page indices."""
    groups = defaultdict(list)
    for i, f in enumerate(order):
        sec, hand = page_meta[f]
        hand = hand.split(',')[-1].strip() if hand else 'NA'
        groups[(sec, hand)].append(i)
    keys = sorted(k for k, v in groups.items() if len(v) >= MIN_BLOCK)
    return [groups[k] for k in keys], keys


# ------------------------------------------------------------------------------------------------ statistic
PROFILE_SPACES = ('uni', 'bi', 'first', 'last', 'sig', 'len')


def page_profiles(tokens, fk):
    """Glyph-feature profiles of one page (all its tokens): unit unigrams, within-token unit bigrams, first unit,
    last unit, signature cell, length in units."""
    pr = {k: Counter() for k in PROFILE_SPACES}
    for t in tokens:
        u = units(t)
        pr['uni'].update(u)
        pr['bi'].update(zip(['^'] + u, u + ['$']))
        pr['first'][u[0] if u else '-'] += 1
        pr['last'][u[-1] if u else '-'] += 1
        pr['sig'][fk.sig(t)] += 1
        pr['len'][min(len(u), 9)] += 1
    return pr


def cosine(a, b):
    num = sum(v * b.get(k, 0) for k, v in a.items())
    da = np.sqrt(sum(v * v for v in a.values()))
    db = np.sqrt(sum(v * v for v in b.values()))
    return num / (da * db) if da and db else 0.0


class SVC:
    def __init__(self, blocks, fk, seed, m_splits=M_SPLITS, min_dist=1, dist_bins=DIST_BINS, topn=TOPN,
                 split_by='family', covariates=False):
        self.blocks = blocks
        self.fk = fk
        self.covariates = covariates
        self.dist_bins = dist_bins
        self.split_key = fk.family if split_by == 'family' else (lambda t: t)
        self.m_splits = m_splits
        self.topn = topn
        self.rng = np.random.default_rng(seed)
        self.pairs, self.resid, self.D0 = [], [], []
        for blk in blocks:
            n = len(blk)
            pr = [(i, j) for i in range(n) for j in range(i + 1, n) if j - i >= min_dist]
            cols = 1 + n + len(dist_bins)
            D = np.zeros((len(pr), cols))
            D[:, 0] = 1
            for r, (i, j) in enumerate(pr):
                D[r, 1 + i] += 1
                D[r, 1 + j] += 1
                d = j - i
                for b, (lo, hi) in enumerate(dist_bins):
                    if lo <= d <= hi:
                        D[r, 1 + n + b] = 1
            Q = np.eye(len(pr)) - D @ np.linalg.pinv(D)
            self.pairs.append(np.array(pr, dtype=int))
            self.resid.append(Q)
            self.D0.append(D)

    def dynamic_Q(self, pages):
        """Residual projections with the pair covariates of this corpus: cosine similarity of the two pages'
        glyph-feature profiles in each PROFILE_SPACE (standardised within block)."""
        Qs = []
        for blk, pr, D0 in zip(self.blocks, self.pairs, self.D0):
            prof = [page_profiles(pages[p], self.fk) for p in blk]
            cols = []
            for sp in PROFILE_SPACES:
                c = np.array([cosine(prof[i][sp], prof[j][sp]) for i, j in pr])
                sd = c.std()
                cols.append((c - c.mean()) / sd if sd > 0 else np.zeros_like(c))
            D = np.hstack([D0, np.array(cols).T])
            Qs.append(np.eye(len(pr)) - D @ np.linalg.pinv(D))
        return Qs

    def setup(self, pages):
        """Analysed types and family splits; fixed for the observed corpus and all its null surrogates."""
        tot = Counter(t for p in pages for t in p)
        top = {t for t, _ in tot.most_common(self.topn)}
        fams = sorted({self.split_key(t) for t in tot})
        self.split_masks = [{f: bool(x) for f, x in zip(fams, self.rng.random(len(fams)) < 0.5)}
                            for _ in range(self.m_splits)]
        self.tinfo = []
        for blk in self.blocks:
            cnt = Counter(t for p in blk for t in pages[p])
            types = sorted(t for t, c in cnt.items() if c >= 2 and t not in top)
            idx = {t: i for i, t in enumerate(types)}
            halves = [np.array([sm[self.split_key(t)] for t in types], dtype=bool) for sm in self.split_masks]
            self.tinfo.append((idx, halves))
        self.n_types = sum(len(i) for i, _ in self.tinfo)

    def raw(self, pages):
        """Per split, per block: (sharing over half 1, sharing over half 2) for the block's pairs."""
        Xs = []
        for blk, (idx, halves) in zip(self.blocks, self.tinfo):
            X = np.zeros((len(blk), len(idx)))
            for a, p in enumerate(blk):
                for t in pages[p]:
                    j = idx.get(t)
                    if j is not None:
                        X[a, j] = 1.0
            Xs.append(X)
        out = []
        for m in range(self.m_splits):
            per = []
            for X, pr, (idx, halves) in zip(Xs, self.pairs, self.tinfo):
                h = halves[m]
                A, Bm = X[:, h], X[:, ~h]
                per.append((np.einsum('ij,ij->i', A[pr[:, 0]], A[pr[:, 1]]),
                            np.einsum('ij,ij->i', Bm[pr[:, 0]], Bm[pr[:, 1]])))
            out.append(per)
        return out

    def fit_expectation(self, null, rng, n):
        """Conditional variant: pair-level expected sharing under the null, averaged over n independent draws."""
        acc = None
        for _ in range(n):
            r = self.raw(null.draw(rng))
            if acc is None:
                acc = [[(a.copy(), b.copy()) for a, b in per] for per in r]
            else:
                for m, per in enumerate(r):
                    for k, (a, b) in enumerate(per):
                        acc[m][k][0][:] += a
                        acc[m][k][1][:] += b
        self.E = [[(a / n, b / n) for a, b in per] for per in acc]

    def components(self, pages):
        """Per split: (residual half 1, residual half 2) concatenated over blocks."""
        out = []
        E = getattr(self, 'E', None)
        Qs = self.dynamic_Q(pages) if self.covariates else self.resid
        for m, per in enumerate(self.raw(pages)):
            r1, r2 = [], []
            for k, ((v1, v2), Q) in enumerate(zip(per, Qs)):
                if E is not None:
                    v1 = v1 - E[m][k][0]
                    v2 = v2 - E[m][k][1]
                r1.append(Q @ v1)
                r2.append(Q @ v2)
            out.append((np.concatenate(r1), np.concatenate(r2)))
        return out

    def value(self, pages):
        cs = []
        for a, b in self.components(pages):
            sa, sb = a.std(), b.std()
            cs.append(0.0 if sa == 0 or sb == 0 else float(np.dot(a - a.mean(), b - b.mean()) / (len(a) * sa * sb)))
        return float(np.mean(cs))


# ------------------------------------------------------------------------------------------------ null
class SigNull:
    """Permute tokens across the pages of each block within signature cells (each page keeps its cell counts)."""

    def __init__(self, pages, blocks, fk, by_signature=True):
        self.slots = []
        for blk in blocks:
            cells = defaultdict(list)
            for p in blk:
                for k, t in enumerate(pages[p]):
                    key = fk.sig(t) if by_signature else 0
                    cells[key].append((p, k, t))
            self.slots.append([(np.array([x[0] for x in v]), np.array([x[1] for x in v]), [x[2] for x in v])
                               for v in cells.values() if len(v) > 1])
        self.pages = pages

    def draw(self, rng):
        out = [list(p) for p in self.pages]
        for cells in self.slots:
            for ps, ks, toks in cells:
                perm = rng.permutation(len(toks))
                for p, k, j in zip(ps, ks, perm):
                    out[p][k] = toks[j]
        return out


def evaluate(pages, blocks, fk, seed, R=200, by_signature=True, min_dist=1, m_splits=M_SPLITS, split_by='family',
             dist_bins=DIST_BINS, conditional=0, covariates=False):
    rng = np.random.default_rng(seed + 1)
    st = SVC(blocks, fk, seed, m_splits=m_splits, min_dist=min_dist, split_by=split_by, dist_bins=dist_bins,
             covariates=covariates)
    st.setup(pages)
    nl = SigNull(pages, blocks, fk, by_signature=by_signature)
    if conditional:
        st.fit_expectation(nl, np.random.default_rng(seed + 2), conditional)
    obs = st.value(pages)
    nul = np.array([st.value(nl.draw(rng)) for _ in range(R)])
    sd = nul.std(ddof=1)
    return {'obs': obs, 'null_mean': float(nul.mean()), 'null_sd': float(sd),
            'z': float((obs - nul.mean()) / sd) if sd > 0 else float('nan'),
            'p_upper': float((1 + (nul >= obs).sum()) / (1 + R)), 'n_types': st.n_types}


# ================================================================================================ V5: IPF residuals
# Register model: log E[N_pt] = a_p + b_t + sum_f g_{p, level_f(t)} over glyph-feature partitions f (a page-specific
# preference for every level of every partition). Fitted by iterative proportional fitting within each block; the
# statistic is the cross-half consistency of the pages' Pearson-residual similarity; the null is a parametric
# bootstrap from the fitted register model (refitted on every draw).
COMMON_UNITS = ('o', 'a', 'd', 'l', 'r', 's', 'y', 'q', 'k', 't', 'ch', 'sh', 'e')


def feature_levels(t, bigrams=()):
    u = units(t)
    n = len(u)
    f = {
        'u1': u[0] if n else '-',
        'u2': u[1] if n > 1 else '-',
        'uL': u[-1] if n else '-',
        'uL2': u[-2] if n > 1 else '-',
        'e': e_class(t),
        'g': gallows_class(t),
        'bench': ('ch' in u) * 1 + ('sh' in u) * 2,
        'len': min(max(n, 2), 7),
        'minim': max([len(x) - 1 for x in u if x.startswith('i') and len(x) > 1] + [0]),
    }
    for c in COMMON_UNITS:
        f['has_' + c] = c in u
    if bigrams:
        bg = set(zip(u, u[1:]))
        for b in bigrams:
            f['bg_' + '+'.join(b)] = tuple(b) in bg
    return f


class Partitions:
    def __init__(self, types, max_levels=14, bigrams=()):
        feats = [feature_levels(t, bigrams) for t in types]
        self.names = sorted(feats[0]) if feats else []
        self.levels = []
        for nm in self.names:
            vals = Counter(f[nm] for f in feats)
            keep = [v for v, _ in vals.most_common(max_levels - 1)]
            code = {v: i for i, v in enumerate(keep)}
            other = len(keep)
            self.levels.append(np.array([code.get(f[nm], other) for f in feats], dtype=int))


def ipf_fit(N, parts, iters=60, tol=1e-7):
    """N: pages x types counts. Returns E with N's page x level margins for every partition and N's type totals."""
    E = np.outer(N.sum(1), N.sum(0)) / max(N.sum(), 1)
    onehots = []
    for lv in parts.levels:
        L = lv.max() + 1
        M = np.zeros((len(lv), L))
        M[np.arange(len(lv)), lv] = 1.0
        onehots.append((lv, M, N @ M))
    colN = N.sum(0)
    for _ in range(iters):
        E_old = E.copy()
        for lv, M, obs in onehots:
            fit = E @ M
            ratio = np.divide(obs, fit, out=np.zeros_like(obs), where=fit > 0)
            E *= ratio[:, lv]
        cs = E.sum(0)
        E *= np.divide(colN, cs, out=np.zeros_like(colN, dtype=float), where=cs > 0)
        if np.max(np.abs(E - E_old)) < tol:
            break
    return E


class IPFSVC:
    def __init__(self, pages, blocks, fk, seed, m_splits=M_SPLITS, dist_bins=DIST_BINS, topn=TOPN, bigrams=()):
        self.blocks, self.fk = blocks, fk
        rng = np.random.default_rng(seed)
        tot = Counter(t for p in pages for t in p)
        top = {t for t, _ in tot.most_common(topn)}
        fams = sorted({fk.family(t) for t in tot})
        masks = [{f: bool(x) for f, x in zip(fams, rng.random(len(fams)) < 0.5)} for _ in range(m_splits)]
        self.m_splits = m_splits
        self.B = []
        for blk in blocks:
            cnt = Counter(t for p in blk for t in pages[p])
            types = sorted(cnt)
            tidx = {t: i for i, t in enumerate(types)}
            ana = np.array([cnt[t] >= 2 and t not in top for t in types])
            halves = [np.array([m[fk.family(t)] for t in types], dtype=bool) & ana for m in masks]
            halves2 = [(~h) & ana for h in halves]
            n = len(blk)
            pr = np.array([(i, j) for i in range(n) for j in range(i + 1, n)], dtype=int)
            D = np.zeros((len(pr), 1 + n + len(dist_bins)))
            D[:, 0] = 1
            for r, (i, j) in enumerate(pr):
                D[r, 1 + i] += 1
                D[r, 1 + j] += 1
                for b, (lo, hi) in enumerate(dist_bins):
                    if lo <= j - i <= hi:
                        D[r, 1 + n + b] = 1
            Q = np.eye(len(pr)) - D @ np.linalg.pinv(D)
            self.B.append({'blk': blk, 'types': types, 'tidx': tidx, 'parts': Partitions(types, bigrams=bigrams),
                           'h1': halves, 'h2': halves2, 'pr': pr, 'Q': Q})

    def counts(self, pages, b):
        N = np.zeros((len(b['blk']), len(b['types'])))
        for a, p in enumerate(b['blk']):
            for t in pages[p]:
                j = b['tidx'].get(t)
                if j is not None:
                    N[a, j] += 1
        return N

    def stat_from_counts(self, Ns, return_E=False):
        comps = [[] for _ in range(self.m_splits)]
        Es = []
        for b, N in zip(self.B, Ns):
            E = ipf_fit(N, b['parts'])
            Es.append(E)
            R = np.divide(N - E, np.sqrt(E), out=np.zeros_like(N), where=E > 0)
            pr, Q = b['pr'], b['Q']
            for m in range(self.m_splits):
                A, Bm = R[:, b['h1'][m]], R[:, b['h2'][m]]
                v1 = np.einsum('ij,ij->i', A[pr[:, 0]], A[pr[:, 1]])
                v2 = np.einsum('ij,ij->i', Bm[pr[:, 0]], Bm[pr[:, 1]])
                comps[m].append((Q @ v1, Q @ v2))
        cs = []
        for per in comps:
            a = np.concatenate([x for x, _ in per])
            c = np.concatenate([y for _, y in per])
            sa, sc = a.std(), c.std()
            cs.append(0.0 if sa == 0 or sc == 0 else float(np.dot(a - a.mean(), c - c.mean()) / (len(a) * sa * sc)))
        return (float(np.mean(cs)), Es) if return_E else float(np.mean(cs))


def ipf_evaluate(pages, blocks, fk, seed, R=200, m_splits=M_SPLITS, bigrams=()):
    st = IPFSVC(pages, blocks, fk, seed, m_splits=m_splits, bigrams=bigrams)
    Ns = [st.counts(pages, b) for b in st.B]
    obs, Es = st.stat_from_counts(Ns, return_E=True)
    rng = np.random.default_rng(seed + 1)
    nul = []
    for _ in range(R):
        Nb = []
        for N, E in zip(Ns, Es):
            X = np.zeros_like(N)
            for a in range(N.shape[0]):
                n = int(N[a].sum())
                p = E[a] / E[a].sum()
                X[a] = rng.multinomial(n, p)
            Nb.append(X)
        nul.append(st.stat_from_counts(Nb))
    nul = np.array(nul)
    sd = nul.std(ddof=1)
    return {'obs': obs, 'null_mean': float(nul.mean()), 'null_sd': float(sd),
            'z': float((obs - nul.mean()) / sd) if sd > 0 else float('nan'),
            'p_upper': float((1 + (nul >= obs).sum()) / (1 + R))}


def common_bigrams(types, n=20):
    """The n commonest within-token glyph-unit bigrams over a type list (each type counted once)."""
    c = Counter()
    for t in types:
        u = units(t)
        c.update(set(zip(u, u[1:])))
    return [b for b, _ in c.most_common(n)]


def register_strength(pages, blocks, bigrams=()):
    """Composition measure: per block and partition, Pearson chi2/df of the page x level token table; mean of log
    over partitions and blocks (how strongly pages differ in glyph-feature shares)."""
    vals = []
    for blk in blocks:
        cnt = Counter(t for p in blk for t in pages[p])
        types = sorted(cnt)
        tidx = {t: i for i, t in enumerate(types)}
        N = np.zeros((len(blk), len(types)))
        for a, p in enumerate(blk):
            for t in pages[p]:
                N[a, tidx[t]] += 1
        parts = Partitions(types, bigrams=bigrams)
        for lv in parts.levels:
            L = lv.max() + 1
            M = np.zeros((len(lv), L))
            M[np.arange(len(lv)), lv] = 1.0
            T = N @ M
            T = T[:, T.sum(0) > 0]
            if T.shape[1] < 2:
                continue
            Ex = np.outer(T.sum(1), T.sum(0)) / T.sum()
            chi2 = float(((T - Ex) ** 2 / Ex).sum())
            df = (T.shape[0] - 1) * (T.shape[1] - 1)
            vals.append(np.log(chi2 / df))
    return float(np.mean(vals))
