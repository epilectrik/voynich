# -*- coding: utf-8 -*-
"""PHASE_809 core, v2 (after the lean-expert audit v1): per-half register model, per-distance terms, Mantel null.

Statistic (W): for each of M random splits of the MIDDLE families into halves h = 1, 2, and each analysed block:
  1. N_h = counts, pages x the block's types whose family falls in half h (all such types, frequent ones included).
  2. Register model fitted within the half by iterative proportional fitting on N_h + SMOOTH * independence
     (page totals x type totals), so that the fit is interior: log E = a_p + b_t + sum_f g_{p, f(t)} over the glyph-
     feature partitions f of the chosen model (LEAN or EXPANDED). Converged when the largest page x level margin error
     is below TOL tokens (cap ITER_CAP; non-converged fits are counted).
  3. Residuals r_pt (RESID: Pearson, Freeman-Tukey, or Pearson winsorised at +-4); S_h[p, q] = sum over the half's
     analysed types (block count >= 2, outside the corpus's TOPN commonest) of r_pt r_qt.
  4. Pair values residualised on an intercept, page main effects and one dummy per transcript-order distance.
  5. Per block: correlation of the half-1 and half-2 pair residuals. W = pair-count-weighted mean over blocks, averaged
     over the M splits.
Null (primary candidate): Mantel relabelling. In each draw one random permutation of the pages of each block is
applied to the half-2 residual matrices of every split; W recomputed. Alternative (audit's): parametric bootstrap from
the per-half fits with refitting (bootstrap()).
"""
import re
from collections import Counter

import numpy as np

GL = re.compile(r'c[tkpf]h|[cs]h|i+[nrlm]|.')
TOPN = 50
SMOOTH = 0.05
TOL = 1e-2
ITER_CAP = 3000
COMMON = ('o', 'a', 'd', 'l', 'y')            # q is nested in u1 (q stands only word-initially)
LEAN = ('u1', 'uL', 'e', 'g', 'bench', 'len') + tuple('has_' + c for c in COMMON)
EXPANDED_EXTRA = ('u2', 'uL2', 'minim', 'has_r', 'has_s', 'has_k', 'has_t')


def units(t):
    return GL.findall(t)


def e_class(t):
    runs = [len(m) for m in re.findall(r'e+', t)]
    return min(max(runs) if runs else 0, 2)


def gallows_class(t):
    for ch in t:
        if ch in 'kt':
            return ch
        if ch in 'pf':
            return 'pf'
    return '-'


def feature_levels(t, bigrams=()):
    u = units(t)
    n = len(u)
    f = {'u1': u[0] if n else '-', 'u2': u[1] if n > 1 else '-', 'uL': u[-1] if n else '-',
         'uL2': u[-2] if n > 1 else '-', 'e': e_class(t), 'g': gallows_class(t),
         'bench': ('ch' in u) * 1 + ('sh' in u) * 2, 'len': min(max(n, 2), 7),
         'minim': max([len(x) - 1 for x in u if x.startswith('i') and len(x) > 1] + [0])}
    for c in ('o', 'a', 'd', 'l', 'r', 's', 'y', 'q', 'k', 't'):
        f['has_' + c] = c in u
    if bigrams:
        bg = set(zip(u, u[1:]))
        for b in bigrams:
            f['bg_' + '+'.join(b)] = tuple(b) in bg
    return f


def common_bigrams(types, n=20):
    c = Counter()
    for t in types:
        u = units(t)
        c.update(set(zip(u, u[1:])))
    return [b for b, _ in c.most_common(n)]


class FormKeys:
    def __init__(self):
        from scripts.voynich import Morphology
        self.morph = Morphology()
        self._fam = {}
        self._feat = {}

    def family(self, t):
        f = self._fam.get(t)
        if f is None:
            try:
                m = self.morph.extract(t).middle
            except Exception:
                m = None
            f = re.sub(r'e+', 'e', m if m else t)
            self._fam[t] = f
        return f

    def feats(self, t, bigrams=()):
        key = (t, tuple(bigrams))
        f = self._feat.get(key)
        if f is None:
            f = feature_levels(t, bigrams)
            self._feat[key] = f
        return f


def onehots(types, fk, names, bigrams=(), max_levels=14):
    """Dense one-hot matrices (types x levels) for each partition; levels beyond the 13 commonest -> 'other'."""
    feats = [fk.feats(t, bigrams) for t in types]
    out = []
    for nm in names:
        vals = Counter(f[nm] for f in feats)
        keep = [v for v, _ in vals.most_common(max_levels - 1)]
        code = {v: i for i, v in enumerate(keep)}
        lv = np.array([code.get(f[nm], len(keep)) for f in feats], dtype=int)
        L = lv.max() + 1 if len(lv) else 1
        if L < 2:
            continue
        M = np.zeros((len(lv), L))
        M[np.arange(len(lv)), lv] = 1.0
        out.append((lv, M))
    return out


def ipf_fit(N, parts, E0=None, tol=TOL, cap=ITER_CAP, smooth=SMOOTH):
    """Returns (E, iterations, max margin error). Fits N' = N + smooth * independence."""
    tot = N.sum()
    indep = np.outer(N.sum(1), N.sum(0)) / max(tot, 1.0)
    Np = N + smooth * indep
    obs = [Np @ M for _, M in parts]
    colN = Np.sum(0)
    E = indep.copy() if E0 is None else E0.copy()
    err = np.inf
    for it in range(1, cap + 1):
        for (lv, M), ob in zip(parts, obs):
            fit = E @ M
            E *= np.divide(ob, fit, out=np.ones_like(ob), where=fit > 0)[:, lv]
        cs = E.sum(0)
        E *= np.divide(colN, cs, out=np.ones_like(colN), where=cs > 0)
        if it % 5 == 0 or it == cap:
            err = max(float(np.abs(E @ M - ob).max()) for (_, M), ob in zip(parts, obs))
            if err < tol:
                return E, it, err
    return E, cap, err


def residuals(N, E, kind):
    if kind == 'pearson':
        return (N - E) / np.sqrt(E)
    if kind == 'winsor':
        return np.clip((N - E) / np.sqrt(E), -4.0, 4.0)
    if kind == 'ft':
        return np.sqrt(N) + np.sqrt(N + 1.0) - np.sqrt(4.0 * E + 1.0)
    raise ValueError(kind)


class W:
    def __init__(self, pages, blocks, order_pos, fk, seed, m_splits=20, model='lean', resid=('pearson',), topn=TOPN,
                 bigrams=()):
        self.fk = fk
        self.resid_kinds = (resid,) if isinstance(resid, str) else tuple(resid)
        self.names = LEAN if model == 'lean' else LEAN + EXPANDED_EXTRA
        self.bigrams = tuple(bigrams) if model == 'expanded' else ()
        if self.bigrams:
            self.names = self.names + tuple('bg_' + '+'.join(b) for b in self.bigrams)
        rng = np.random.default_rng(seed)
        tot = Counter(t for p in pages for t in p)
        top = {t for t, _ in tot.most_common(topn)}
        fams = sorted({fk.family(t) for t in tot})
        self.masks = [dict(zip(fams, rng.random(len(fams)) < 0.5)) for _ in range(m_splits)]
        self.blocks = []
        self.fit_log = Counter()
        for blk in blocks:
            n = len(blk)
            pr = np.array([(i, j) for i in range(n) for j in range(i + 1, n)], dtype=int)
            dist = np.array([abs(order_pos[blk[j]] - order_pos[blk[i]]) for i, j in pr])
            dvals = sorted(set(dist))[1:]                                  # the smallest distance is the reference
            D = np.zeros((len(pr), 1 + n + len(dvals)))
            D[:, 0] = 1
            D[np.arange(len(pr)), 1 + pr[:, 0]] += 1
            D[np.arange(len(pr)), 1 + pr[:, 1]] += 1
            for k, d in enumerate(dvals):
                D[dist == d, 1 + n + k] = 1
            Q = np.eye(len(pr)) - D @ np.linalg.pinv(D)
            cnt = Counter(t for p in blk for t in pages[p])
            types = sorted(cnt)
            halves = []
            for mk in self.masks:
                hs = []
                for side in (True, False):
                    ht = [t for t in types if mk[fk.family(t)] == side]
                    ana = np.array([cnt[t] >= 2 and t not in top for t in ht])
                    hs.append({'types': ht, 'idx': {t: i for i, t in enumerate(ht)}, 'ana': ana,
                               'parts': onehots(ht, fk, self.names, self.bigrams)})
                halves.append(hs)
            self.blocks.append({'blk': blk, 'pr': pr, 'Q': Q, 'halves': halves, 'n_pairs': len(pr), 'dist': dist})

    def counts(self, pages, blk, h):
        N = np.zeros((len(blk), len(h['types'])))
        for a, p in enumerate(blk):
            for t in pages[p]:
                j = h['idx'].get(t)
                if j is not None:
                    N[a, j] += 1
        return N

    def pair_resid(self, N, h, b, E0=None):
        E, it, err = ipf_fit(N, h['parts'], E0=E0)
        self.fit_log['fits'] += 1
        self.fit_log['iters'] += it
        if err >= TOL:
            self.fit_log['nonconverged'] += 1
            self.fit_log['max_err'] = max(self.fit_log['max_err'], err)
        if err >= 0.05:
            self.fit_log['err_ge_0.05'] += 1                    # audit v2 required edits 6-7 (reporting only)
        out = {}
        for kind in self.resid_kinds:
            R = residuals(N, E, kind)[:, h['ana']]
            S = R @ R.T
            out[kind] = b['Q'] @ S[b['pr'][:, 0], b['pr'][:, 1]]
        return out, E

    def components(self, pages, keep_fits=False):
        """comps[kind][m][k] = (half-1 pair residuals, half-2 pair-residual matrix) for split m and block k."""
        comps = {kind: [] for kind in self.resid_kinds}
        fits = []
        for m in range(len(self.masks)):
            per = {kind: [] for kind in self.resid_kinds}
            fper = []
            for b in self.blocks:
                h1, h2 = b['halves'][m]
                N1, N2 = self.counts(pages, b['blk'], h1), self.counts(pages, b['blk'], h2)
                r1, E1 = self.pair_resid(N1, h1, b)
                r2, E2 = self.pair_resid(N2, h2, b)
                for kind in self.resid_kinds:
                    per[kind].append((r1[kind], self.to_matrix(r2[kind], b)))
                if keep_fits:
                    fper.append(((N1, E1), (N2, E2)))
            for kind in self.resid_kinds:
                comps[kind].append(per[kind])
            fits.append(fper)
        return comps, fits

    @staticmethod
    def to_matrix(v, b):
        n = len(b['blk'])
        M = np.zeros((n, n))
        M[b['pr'][:, 0], b['pr'][:, 1]] = v
        return M + M.T

    def value_from(self, comps_kind, perms=None):
        """W for one residual kind: comps_kind[m][k] = (r1, M2)."""
        vals = []
        for per in comps_kind:
            num, den = 0.0, 0
            for k, ((r1, M2), b) in enumerate(zip(per, self.blocks)):
                pr = b['pr']
                pm = None if perms is None else perms[k]
                r2 = M2[pr[:, 0], pr[:, 1]] if pm is None else M2[pm[pr[:, 0]], pm[pr[:, 1]]]
                a, c = r1 - r1.mean(), r2 - r2.mean()
                sa, sc = np.sqrt((a * a).sum()), np.sqrt((c * c).sum())
                corr = float((a * c).sum() / (sa * sc)) if sa > 0 and sc > 0 else 0.0
                num += b['n_pairs'] * corr
                den += b['n_pairs']
            vals.append(num / den)
        return float(np.mean(vals)), vals

    def per_block(self, comps_kind):
        out = []
        for k, b in enumerate(self.blocks):
            cs = []
            for per in comps_kind:
                r1, M2 = per[k]
                r2 = M2[b['pr'][:, 0], b['pr'][:, 1]]
                cs.append(float(np.corrcoef(r1, r2)[0, 1]) if r1.std() > 0 and r2.std() > 0 else 0.0)
            out.append(float(np.mean(cs)))
        return out


def summarise(obs, nul, extra=None):
    sd = float(np.std(nul, ddof=1))
    d = {'obs': obs, 'null_mean': float(np.mean(nul)), 'null_sd': sd,
         'z': float((obs - np.mean(nul)) / sd) if sd > 0 else float('nan'),
         'p': float((1 + (np.asarray(nul) >= obs).sum()) / (1 + len(nul)))}
    if extra:
        d.update(extra)
    return d


def mantel(pages, blocks, order_pos, fk, seed, R=1000, **kw):
    """Primary null candidate: the same page relabelling per block applied to every split's half-2 matrices."""
    st = W(pages, blocks, order_pos, fk, seed, **kw)
    comps, _ = st.components(pages)
    rng = np.random.default_rng(seed + 7)
    perms = [[rng.permutation(len(b['blk'])) for b in st.blocks] for _ in range(R)]
    out = {}
    for kind, ck in list(comps.items()) + [(k + '_std', standardise(st, c)) for k, c in comps.items()]:
        obs, per_split = st.value_from(ck)
        nul = np.array([st.value_from(ck, pm)[0] for pm in perms])
        out[kind] = summarise(obs, nul, {'per_block': st.per_block(ck), 'split_sd': float(np.std(per_split))})
    out['fit_log'] = dict(st.fit_log)
    return out


def standardise(st, comps_kind):
    """Page-scaled variant: each half's residual pair matrix divided by the outer product of its pages' RMS pair
    values, so that pages with large residual variance do not align across the halves."""
    out = []
    for per in comps_kind:
        new = []
        for (r1, M2), b in zip(per, st.blocks):
            M1 = st.to_matrix(r1, b)
            n = M1.shape[0]
            s1 = np.sqrt((M1 ** 2).sum(1) / (n - 1))
            s2 = np.sqrt((M2 ** 2).sum(1) / (n - 1))
            s1[s1 == 0] = 1.0
            s2[s2 == 0] = 1.0
            M1s = M1 / np.outer(s1, s1)
            M2s = M2 / np.outer(s2, s2)
            new.append((M1s[b['pr'][:, 0], b['pr'][:, 1]], M2s))
        out.append(new)
    return out


def bootstrap(pages, blocks, order_pos, fk, seed, R=200, **kw):
    """Audit's null: parametric bootstrap from the per-half fits, refitted (warm start) on every draw."""
    st = W(pages, blocks, order_pos, fk, seed, **kw)
    comps, fits = st.components(pages, keep_fits=True)
    rng = np.random.default_rng(seed + 11)
    nul = {kind: [] for kind in st.resid_kinds}
    for _ in range(R):
        cb = {kind: [] for kind in st.resid_kinds}
        for m, fper in enumerate(fits):
            per = {kind: [] for kind in st.resid_kinds}
            for b, ((N1, E1), (N2, E2)) in zip(st.blocks, fper):
                h1, h2 = b['halves'][m]
                rs = []
                for N, E, h in ((N1, E1, h1), (N2, E2, h2)):
                    X = np.stack([rng.multinomial(int(N[a].sum()), E[a] / E[a].sum())
                                  for a in range(N.shape[0])]).astype(float)
                    r, _ = st.pair_resid(X, h, b, E0=E * (X.sum(1, keepdims=True) / E.sum(1, keepdims=True)))
                    rs.append(r)
                for kind in st.resid_kinds:
                    per[kind].append((rs[0][kind], st.to_matrix(rs[1][kind], b)))
            for kind in st.resid_kinds:
                cb[kind].append(per[kind])
        for kind in st.resid_kinds:
            nul[kind].append(st.value_from(cb[kind])[0])
    out = {kind: summarise(st.value_from(comps[kind])[0], np.array(nul[kind])) for kind in st.resid_kinds}
    out['fit_log'] = dict(st.fit_log)
    return out


# ------------------------------------------------------------------------------------------------ register strength
OOM_BIGRAMS = (('o', 'l'), ('o', 'r'), ('a', 'r'), ('a', 'l'), ('e', 'd'), ('d', 'y'), ('o', 'k'), ('o', 't'),
               ('e', 'o'), ('a', 'in'), ('a', 'iin'), ('e', 'y'))
OOM_TRIGRAMS = ('oke', 'edy', 'che', 'dai', 'eey')


def strength_features(t, fk):
    """Feature levels for the register-strength profile: the model's partitions (LEAN + EXPANDED_EXTRA) and a
    declared out-of-model list (unit bigrams, letter trigrams, MIDDLE length)."""
    f = dict(fk.feats(t))
    u = units(t)
    bg = set(zip(u, u[1:]))
    for b in OOM_BIGRAMS:
        f['oom_bg_' + '+'.join(b)] = b in bg
    for g in OOM_TRIGRAMS:
        f['oom_tri_' + g] = g in t
    f['oom_midlen'] = min(len(fk.family(t)), 5)
    return f


def register_profile(pages, blocks, fk, unit='token'):
    """Per block and feature: Pearson chi2/df of the page x level table (levels beyond the 13 commonest pooled).
    unit 'token' counts every token; unit 'type' counts each distinct type once per page (vocabulary composition,
    insensitive to within-page repetition). Returns {block index: {feature: chi2/df}}."""
    out = {}
    for bi, blk in enumerate(blocks):
        if unit == 'type':
            toks = [(a, t) for a, p in enumerate(blk) for t in sorted(set(pages[p]))]
        else:
            toks = [(a, t) for a, p in enumerate(blk) for t in pages[p]]
        feats = {}
        for _, t in toks:
            if t not in feats:
                feats[t] = strength_features(t, fk)
        names = sorted(next(iter(feats.values())))
        res = {}
        for nm in names:
            vals = Counter(feats[t][nm] for _, t in toks)
            keep = {v: i for i, (v, _) in enumerate(vals.most_common(13))}
            T = np.zeros((len(blk), len(keep) + 1))
            for a, t in toks:
                T[a, keep.get(feats[t][nm], len(keep))] += 1
            T = T[:, T.sum(0) > 0]
            if T.shape[1] < 2:
                continue
            Ex = np.outer(T.sum(1), T.sum(0)) / T.sum()
            chi2 = float(((T - Ex) ** 2 / Ex).sum())
            res[nm] = chi2 / ((T.shape[0] - 1) * (T.shape[1] - 1))
        out[bi] = res
    return out


# ------------------------------------------------------------------------------------------------ secondaries
def subset_mantel(pages, blocks, order_pos, fk, seed, mask_fn, R=2000, **kw):
    """W restricted to the pairs selected by mask_fn(block dict) -> bool array (the residualisation still uses every
    pair of the block); Mantel null with the same restriction."""
    st = W(pages, blocks, order_pos, fk, seed, **kw)
    comps, _ = st.components(pages)
    masks = [mask_fn(b) for b in st.blocks]
    rng = np.random.default_rng(seed + 7)
    perms = [[rng.permutation(len(b['blk'])) for b in st.blocks] for _ in range(R)]

    def val(ck, pm=None):
        vals = []
        for per in ck:
            num, den = 0.0, 0
            for kk, ((r1, M2), b, msk) in enumerate(zip(per, st.blocks, masks)):
                pr = b['pr']
                r2 = M2[pr[:, 0], pr[:, 1]] if pm is None else M2[pm[kk][pr[:, 0]], pm[kk][pr[:, 1]]]
                a, c = r1[msk], r2[msk]
                if len(a) < 3:
                    continue
                a, c = a - a.mean(), c - c.mean()
                sa, sc = np.sqrt((a * a).sum()), np.sqrt((c * c).sum())
                num += len(a) * (float((a * c).sum() / (sa * sc)) if sa > 0 and sc > 0 else 0.0)
                den += len(a)
            vals.append(num / den if den else 0.0)
        return float(np.mean(vals))
    out = {}
    for kind, ck in list(comps.items()) + [(k + '_std', standardise(st, c)) for k, c in comps.items()]:
        out[kind] = summarise(val(ck), np.array([val(ck, pm) for pm in perms]))
    out['n_pairs'] = int(sum(m.sum() for m in masks))
    return out


def pair_products(pages, blocks, order_pos, fk, seed, kind, variant, **kw):
    """Per block: mean over splits of the standardised product of the two halves' pair residuals (descriptive)."""
    st = W(pages, blocks, order_pos, fk, seed, resid=(kind,), **kw)
    comps, _ = st.components(pages)
    ck = comps[kind] if variant == 'raw' else standardise(st, comps[kind])
    out = []
    for kk, b in enumerate(st.blocks):
        prods = []
        for per in ck:
            r1, M2 = per[kk]
            r2 = M2[b['pr'][:, 0], b['pr'][:, 1]]
            prods.append((r1 - r1.mean()) / (r1.std() or 1) * (r2 - r2.mean()) / (r2.std() or 1))
        out.append({'pairs': b['pr'].tolist(), 'dist': b['dist'].tolist(), 'prod': np.mean(prods, axis=0).tolist(),
                    'pages': list(b['blk'])})
    return out
