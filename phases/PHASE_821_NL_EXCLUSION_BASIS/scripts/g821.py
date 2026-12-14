"""PHASE_821 engine (PRE_REGISTRATION v2, sections 3-5): line retention, G_edge replicates, REML prediction bound and labels.

A text is a list of pages; a page is (page_id, lines); a line is a list of tokens (str, or None for an unreadable
token). Retention (section 3) is applied by `retain` on the built JSON schema; B is converted by units821.py.
No function here reads B or any corpus file. Determinism: features are ordered by (frequency desc, first occurrence),
never by string or hash order; every draw comes from numpy Generators seeded by SeedSequence([text_index, rep, arm]).
"""
from __future__ import annotations

import math
from collections import Counter

import numpy as np

X_COVER = 0.60          # identity-vocabulary coverage (section 4.2)
PRIOR_SD = 1.0          # beta ~ N(0, PRIOR_SD^2) on the logit scale
BLOCK_LINES = 20        # pseudo-page size when a window holds < 10 pages
MIN_PAGES = 10
L_MIN = 5
NEWTON_TOL = 1e-10
NEWTON_MAX = 50
LOG2E = 1.0 / math.log(2.0)


# ------------------------------------------------------------------------------------------------ retention
def retain(built):
    """Built-JSON text -> pages of retained lines (section 3). Returns (pages, counts)."""
    pages, c = [], Counter()
    for pg in built['pages']:
        keep = []
        for ln in pg['lines']:
            f = ln.get('flags', {})
            toks = ln['tokens']
            c['lines'] += 1
            if f.get('excluded'):
                c['drop_excluded'] += 1; continue
            if len(toks) < L_MIN:
                c['drop_short'] += 1; continue
            if f.get('unit_first') or f.get('unit_last'):
                c['drop_unit_edge'] += 1; continue
            if f.get('interrupted'):
                c['drop_interrupted'] += 1; continue
            if f.get('interior_gap'):
                c['drop_gap'] += 1; continue
            if f.get('unreadable_edge') or toks[0] is None or toks[-1] is None:
                c['drop_unreadable_edge'] += 1; continue
            keep.append(list(toks))
            c['retained'] += 1
            c['tokens'] += len(toks)
        if keep:
            pages.append((pg['page'], keep))
    return pages, dict(c)


def n_read(ln):
    """Analysable tokens of a line: its readable (non-null) tokens (section 4.4; audit B2)."""
    return sum(t is not None for t in ln)


def n_tokens(pages):
    return sum(n_read(ln) for _, lines in pages for ln in lines)


# ------------------------------------------------------------------------------------------------ sampling
def draw_window(pages, N, rng):
    """Contiguous page run from a start uniform over feasible starts (no wrap), ending at the first page bringing the
    analysable tokens to >= N. If only start 0 is feasible, or the text holds < N tokens, the text is used whole."""
    sizes = np.array([sum(n_read(ln) for ln in lines) for _, lines in pages])
    suffix = np.cumsum(sizes[::-1])[::-1]
    feasible = np.nonzero(suffix >= N)[0]
    if len(feasible) <= 1:
        return list(pages), True
    s = int(feasible[rng.integers(len(feasible))])
    tot, e = 0, s
    while e < len(pages):
        tot += sizes[e]; e += 1
        if tot >= N:
            break
    return list(pages[s:e]), False


def as_units(window):
    """Pages, or consecutive BLOCK_LINES-line blocks when the window holds fewer than MIN_PAGES pages (per window)."""
    if len(window) >= MIN_PAGES:
        return [lines for _, lines in window]
    flat = [ln for _, lines in window for ln in lines]
    return [flat[i:i + BLOCK_LINES] for i in range(0, len(flat), BLOCK_LINES)]


def permute_line(ln, rng):
    """Within-line permutation of the readable tokens; unreadable slots stay in place (audit N1)."""
    slots = [i for i, t in enumerate(ln) if t is not None]
    out = list(ln)
    for i, j in zip(slots, rng.permutation(len(slots))):
        out[i] = ln[slots[j]]
    return out


def permute_lines(units, rng):
    return [[permute_line(ln, rng) for ln in u] for u in units]


def resample_half(unit_idx, units_real, units_null, half_target, rng):
    """Page-block bootstrap within one half: draw units with replacement and take whole lines until the half holds
    >= half_target tokens (the last line may overshoot). The same draws serve the real and the null copy."""
    real, null, tot = [], [], 0
    if not unit_idx:
        return real, null
    while tot < half_target:
        k = unit_idx[rng.integers(len(unit_idx))]
        for lr, ln_ in zip(units_real[k], units_null[k]):
            real.append(lr); null.append(ln_)
            tot += n_read(lr)
            if tot >= half_target:
                break
    return real, null


# ------------------------------------------------------------------------------------------------ features
def feature_map(lines, x_cover=X_COVER):
    """Type -> feature index. Identity for every type with frequency >= f* (ties included), where f* is the frequency at
    which cumulative coverage first reaches x_cover; other types -> bands 1, 2-4, 5+; one 'unreadable' feature.
    Ordered by (frequency desc, first occurrence). Invariant under any one-to-one map of types."""
    freq, first = Counter(), {}
    pos = 0
    for ln in lines:
        for t in ln:
            if t is None:
                continue
            freq[t] += 1
            if t not in first:
                first[t] = pos
            pos += 1
    total = sum(freq.values())
    order = sorted(freq, key=lambda t: (-freq[t], first[t]))
    cum, fstar = 0, None
    for t in order:
        cum += freq[t]
        if cum >= x_cover * total:
            fstar = freq[t]
            break
    fmap = {}
    for t in order:
        if freq[t] >= fstar:
            fmap[t] = len(fmap)
    base = len(fmap)
    band = {1: base, 2: base + 1, 5: base + 2}
    for t in order:
        if t not in fmap:
            c = freq[t]
            fmap[t] = band[1] if c == 1 else (band[2] if c <= 4 else band[5])
    unread = base + 3
    return fmap, base + 4, unread


def encode(lines, fmap, unread):
    """Flatten lines -> arrays: feature, offset logit(1/L), y_init, y_fin, scored mask."""
    feat, off, yi, yf, sc = [], [], [], [], []
    for ln in lines:
        L = len(ln)
        o = math.log(1.0 / (L - 1)) if L > 1 else 0.0    # logit(1/L) = log(1/(L-1))
        for k, t in enumerate(ln):
            feat.append(unread if t is None else fmap[t])
            off.append(o)
            yi.append(1 if k == 0 else 0)
            yf.append(1 if k == L - 1 else 0)
            sc.append(t is not None)
    return (np.asarray(feat, np.int64), np.asarray(off), np.asarray(yi, np.int8), np.asarray(yf, np.int8),
            np.asarray(sc, bool))


# ------------------------------------------------------------------------------------------------ fit and score
def _sig(z):
    return 0.5 * (1.0 + np.tanh(0.5 * z))


def _obj(beta, feat, off, y, nf, prior_sd):
    z = off + beta[feat]
    ll = y * z - np.logaddexp(0.0, z)
    return np.bincount(feat, weights=ll, minlength=nf) - beta ** 2 / (2 * prior_sd ** 2)


def fit(feat, off, y, nf, prior_sd=PRIOR_SD):
    """MAP beta per feature (each token has exactly one feature, so the problem splits into nf 1-D problems).
    Newton with per-feature backtracking. Returns beta, iterations, number of features not converged."""
    beta = np.zeros(nf)
    yy = y.astype(float)
    cur = _obj(beta, feat, off, yy, nf, prior_sd)
    it = 0
    for it in range(1, NEWTON_MAX + 1):
        p = _sig(off + beta[feat])
        g = np.bincount(feat, weights=yy - p, minlength=nf) - beta / prior_sd ** 2
        h = -np.bincount(feat, weights=p * (1 - p), minlength=nf) - 1.0 / prior_sd ** 2
        if np.max(np.abs(g)) < NEWTON_TOL:
            break
        step = -g / h
        t = np.ones(nf)
        for _ in range(30):
            nb = beta + t * step
            new = _obj(nb, feat, off, yy, nf, prior_sd)
            bad = new < cur - 1e-12
            if not bad.any():
                break
            t = np.where(bad, t * 0.5, t)
        beta = beta + t * step
        cur = _obj(beta, feat, off, yy, nf, prior_sd)
    p = _sig(off + beta[feat])
    g = np.bincount(feat, weights=yy - p, minlength=nf) - beta / prior_sd ** 2
    return beta, it, int(np.sum(np.abs(g) >= 1e-6))


def score(beta, feat, off, y, sc):
    """Sum over scored tokens of [log2 P_model(y) - log2 P_base(y)], and of -log2 P_base(y); count."""
    zm = off + beta[feat]
    lm = (y * zm - np.logaddexp(0.0, zm)) * LOG2E
    lb = (y * off - np.logaddexp(0.0, off)) * LOG2E
    return float(np.sum((lm - lb)[sc])), float(np.sum(-lb[sc])), int(np.sum(sc))


def gains(half_a, half_b, prior_sd=PRIOR_SD, x_cover=X_COVER):
    """Held-out gain per target: fit on A score B, fit on B score A, token-weighted. Features from both halves."""
    fmap, nf, unread = feature_map(half_a + half_b, x_cover)
    A = encode(half_a, fmap, unread)
    B = encode(half_b, fmap, unread)
    out, iters, nonconv = {}, [], 0
    for name, yi in (('init', 2), ('fin', 3)):
        num = den = n = 0.0
        for tr, te in ((A, B), (B, A)):
            beta, it, nc = fit(tr[0], tr[1], tr[yi], nf, prior_sd)
            iters.append(it); nonconv += nc
            s, hb, k = score(beta, te[0], te[1], te[yi], te[4])
            num += s; den += hb; n += k
        out[name] = (num / n, den / n)          # g (bits/token), H_base (bits/token)
    return out, iters, nonconv, nf


def replicate(pages, N, rng, prior_sd=PRIOR_SD, x_cover=X_COVER, plant=None):
    """One replicate (section 4.4). plant: optional function(lines, rng) -> lines applied to the real copy's window
    before the null permutation (calibration C3); the null copy is the permuted planted window."""
    window, whole = draw_window(pages, N, rng)
    units = as_units(window)
    w_first, w_last = (window[0][0], window[-1][0]) if window else (None, None)
    if plant is not None:
        units = plant(units, rng)
    null_units = permute_lines(units, rng)
    idx_a = list(range(0, len(units), 2))
    idx_b = list(range(1, len(units), 2))
    ra, na = resample_half(idx_a, units, null_units, N / 2, rng)
    rb, nb = resample_half(idx_b, units, null_units, N / 2, rng)
    g_real, it_r, nc_r, nf = gains(ra, rb, prior_sd, x_cover)
    g_null, it_n, nc_n, _ = gains(na, nb, prior_sd, x_cover)
    rec = {'whole': whole, 'window': [w_first, w_last], 'n_units': len(units), 'units_a': len(idx_a),
           'units_b': len(idx_b), 'tok_a': sum(map(n_read, ra)), 'tok_b': sum(map(n_read, rb)),
           'n_features': nf, 'iter_max': max(it_r + it_n), 'nonconv': nc_r + nc_n}
    for t in ('init', 'fin'):
        g, hb = g_real[t]; g0, hb0 = g_null[t]
        rec[f'g_{t}'], rec[f'g0_{t}'] = g, g0
        rec[f'e_{t}'] = g - g0
        rec[f'en_{t}'] = g / hb - g0 / hb0
    rec['G'] = rec['e_init'] + rec['e_fin']
    rec['Gn'] = rec['en_init'] + rec['en_fin']
    return rec


def run_text(pages, N, text_index, R, arm=0, **kw):
    recs = []
    for r in range(R):
        rng = np.random.default_rng(np.random.SeedSequence([text_index, r, arm]))
        recs.append(replicate(pages, N, rng, **kw))
    return recs


def summarise(recs, key):
    v = np.array([r[key] for r in recs])
    lo, med, hi = np.percentile(v, [2.5, 50, 97.5], method='linear')
    return {'median': float(med), 'lo': float(lo), 'hi': float(hi), 'var': float(np.var(v, ddof=1)), 'n': len(v)}


# ------------------------------------------------------------------------------------------------ REML and labels
def reml(y, lang, cls, s2):
    """y_ij = mu_c + a_i + e_ij; a_i ~ N(0, tau2); e_ij ~ N(0, sigma2 + s2_ij). REML over (tau2, sigma2) >= 0.
    Returns mu (dict class -> estimate), cov of mu, tau2, sigma2."""
    from scipy.optimize import minimize
    y = np.asarray(y, float); s2 = np.asarray(s2, float)
    langs = sorted(set(lang)); classes = sorted(set(cls))
    Z = np.array([[1.0 if l == L_ else 0.0 for L_ in langs] for l in lang])
    X = np.array([[1.0 if c == C else 0.0 for C in classes] for c in cls])

    def parts(theta):
        tau2, sig2 = np.exp(theta)
        V = tau2 * Z @ Z.T + np.diag(sig2 + s2)
        Vi = np.linalg.inv(V)
        XtViX = X.T @ Vi @ X
        mu = np.linalg.solve(XtViX, X.T @ Vi @ y)
        r = y - X @ mu
        nll = 0.5 * (np.linalg.slogdet(V)[1] + np.linalg.slogdet(XtViX)[1] + r @ Vi @ r)
        return nll, mu, np.linalg.inv(XtViX), tau2, sig2

    v0 = max(np.var(y), 1e-8)
    best = None
    for t0 in (np.log([v0 / 2, v0 / 2]), np.log([v0 / 10, v0]), np.log([v0, v0 / 10]), np.log([1e-6, v0])):
        res = minimize(lambda th: parts(th)[0], t0, method='Nelder-Mead',
                       options={'xatol': 1e-8, 'fatol': 1e-10, 'maxiter': 4000})
        if best is None or res.fun < best.fun:
            best = res
    _, mu, cov, tau2, sig2 = parts(best.x)
    return {c: float(mu[k]) for k, c in enumerate(classes)}, cov, float(tau2), float(sig2), classes


def prediction_bounds(y, lang, cls, s2, q=0.99):
    from scipy.stats import t as tdist
    mu, cov, tau2, sig2, classes = reml(y, lang, cls, s2)
    I = len(set(lang))
    tq = tdist.ppf(q, I - 2)
    return {c: mu[c] + tq * math.sqrt(tau2 + sig2 + cov[k, k]) for k, c in enumerate(classes)}, \
        {'mu': mu, 'tau2': tau2, 'sigma2': sig2, 't': float(tq), 'I': I}


def class_labels(b, texts, key, bounds):
    """b: B summary dict for statistic `key`; texts: list of dicts with 'cls', 'lang', and summaries under key.
    Returns per-class (a) result, (b) result, and INSIDE flag, on this statistic (section 5)."""
    half_widths = [t[key]['hi'] - t[key]['median'] for t in texts]
    med_hw = float(np.median(half_widths))
    vfloor = float(np.median([t[key]['var'] for t in texts]))
    out = {}
    for c in sorted(set(t['cls'] for t in texts)):
        tc = [t for t in texts if t['cls'] == c]
        U = [max(t[key]['hi'], t[key]['median'] + med_hw) for t in tc]
        # (a), v2.1: one-sided 2.5% difference test against every class-c text, text variance floored at the panel
        # median replicate variance (audit D16); an intersection-union test, so no multiplicity correction
        zmin = min((b['median'] - t[key]['median']) / math.sqrt(b['var'] + max(t[key]['var'], vfloor)) for t in tc)
        out[c] = {
            'n_texts': len(tc), 'n_langs': len(set(t['lang'] for t in tc)),
            'a': bool(zmin > 1.959963984540054), 'z_min': float(zmin),
            'a_nonoverlap': bool(b['lo'] > max(U)), 'max_U': float(max(U)),
            'b': bool(b['lo'] > bounds[c]), 'bound': float(bounds[c]),
            'inside': bool(any(b['hi'] < t[key]['median'] for t in tc)),
            'below_all': bool(all(b['hi'] < t[key]['lo'] for t in tc)),
        }
    return out


def overall(per_stat):
    """per_stat: {'G': class_labels(...), 'Gn': class_labels(...)} -> class labels and the overall label."""
    labels = {}
    for c in per_stat['G']:
        g, n = per_stat['G'][c], per_stat['Gn'][c]
        callable_ = g['n_texts'] >= 5 and g['n_langs'] >= 3
        if callable_ and g['a'] and g['b'] and n['a'] and n['b']:
            labels[c] = 'OUTSIDE'
        elif g['inside']:
            labels[c] = 'INSIDE'
        else:
            labels[c] = 'UNRESOLVED'
    outs = [c for c, v in labels.items() if v == 'OUTSIDE']
    if len(outs) == len(labels):
        lab = 'OUTSIDE'
    elif len(outs) == 1:
        lab = f'OUTSIDE FOR CLASS {outs[0]}'
    elif any(v == 'INSIDE' for v in labels.values()):
        lab = 'INSIDE'
    else:
        lab = 'UNRESOLVED'
    below = all(per_stat['G'][c]['below_all'] for c in per_stat['G'])
    return {'classes': labels, 'overall': lab, 'below': below}
