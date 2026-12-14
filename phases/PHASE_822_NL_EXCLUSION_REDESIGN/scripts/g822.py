"""PHASE_822 engine (PRE_REGISTRATION sections 3-5, 7): G_EB, the empirical-Bayes type-level line-edge gain.

A text is a list of pages (page_id, lines); a line is a list of tokens (str, or None for an unreadable token).
Retention (section 3) is PHASE_821's rule, copied here unchanged (`retain`). No function reads B or any corpus file.

Model per target y (line-initial or line-final): logit P(y_i = 1) = logit(1/L_i) + beta_t(i), beta_t ~ N(0, s^2) for every
readable type t (no identity cut-off). s maximises the Laplace-approximated marginal likelihood; per type,
  log ML_t(s) = l_t(beta_hat) - beta_hat^2 / (2 s^2) - 0.5 log(1 + s^2 H_t),   H_t = sum_i p_i (1 - p_i) at beta_hat,
and log ML_t(0) = l_t(0) (the baseline 1/L). g = sum_t [log ML_t(s_hat) - l_t(0)] / n_scored, in bits.
The statistic depends only on the partition of tokens into types, so it is invariant under any one-to-one word map.
"""
from __future__ import annotations

import math
from collections import Counter

import numpy as np

L_MIN = 5
BLOCK_LINES = 20
MIN_PAGES = 10
LOG2E = 1.0 / math.log(2.0)
LOGS_GRID = np.round(np.arange(-3.0, 1.8001, 0.4), 10)   # coarse grid, then golden-section refinement
GOLDEN_ITERS = 14
NEWTON_MAX, NEWTON_TOL = 40, 1e-9


# ------------------------------------------------------------------------------------------------ retention (PHASE_821)
def retain(built):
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
            c['tokens'] += sum(t is not None for t in toks)
        if keep:
            pages.append((pg['page'], keep))
    return pages, dict(c)


def n_read(ln):
    return sum(t is not None for t in ln)


def n_tokens(pages):
    return sum(n_read(ln) for _, lines in pages for ln in lines)


# ------------------------------------------------------------------------------------------------ sampling
def draw_window(pages, N, rng):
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
    if len(window) >= MIN_PAGES:
        return [lines for _, lines in window]
    flat = [ln for _, lines in window for ln in lines]
    return [flat[i:i + BLOCK_LINES] for i in range(0, len(flat), BLOCK_LINES)]


def permute_line(ln, rng):
    slots = [i for i, t in enumerate(ln) if t is not None]
    out = list(ln)
    for i, j in zip(slots, rng.permutation(len(slots))):
        out[i] = ln[slots[j]]
    return out


def resample(units, N, rng):
    """Units with replacement, whole lines, until >= N readable tokens; returns the list of (unit, line) indices."""
    picks, tot = [], 0
    while tot < N:
        k = int(rng.integers(len(units)))
        for j, ln in enumerate(units[k]):
            picks.append((k, j)); tot += n_read(ln)
            if tot >= N:
                break
    return picks


# ------------------------------------------------------------------------------------------------ G_EB
def encode(lines):
    """Readable tokens -> type index (first-occurrence order), offsets logit(1/L), y_init, y_fin."""
    tix, typ, off, yi, yf = {}, [], [], [], []
    for ln in lines:
        L = len(ln)
        o = math.log(1.0 / (L - 1))
        for k, t in enumerate(ln):
            if t is None:
                continue
            if t not in tix:
                tix[t] = len(tix)
            typ.append(tix[t]); off.append(o)
            yi.append(1.0 if k == 0 else 0.0); yf.append(1.0 if k == L - 1 else 0.0)
    return np.asarray(typ, np.int64), np.asarray(off), np.asarray(yi), np.asarray(yf), len(tix)


def _sig(z):
    return 0.5 * (1.0 + np.tanh(0.5 * z))


def _ll(beta, typ, off, y, nt):
    z = off + beta[typ]
    return np.bincount(typ, weights=y * z - np.logaddexp(0.0, z), minlength=nt)


def type_modes(typ, off, y, nt, s, beta0=None):
    """Per-type MAP beta under N(0, s^2): vectorised Newton (objective strictly concave), steps clipped to |5|,
    warm-started from beta0."""
    beta = np.zeros(nt) if beta0 is None else beta0.copy()
    inv = 1.0 / (s * s)
    for _ in range(NEWTON_MAX):
        p = _sig(off + beta[typ])
        g = np.bincount(typ, weights=y - p, minlength=nt) - inv * beta
        if np.max(np.abs(g)) < NEWTON_TOL:
            break
        h = -np.bincount(typ, weights=p * (1 - p), minlength=nt) - inv
        beta = beta + np.clip(-g / h, -5.0, 5.0)
    p = _sig(off + beta[typ])
    H = np.bincount(typ, weights=p * (1 - p), minlength=nt)
    return beta, H


def log_ml(typ, off, y, nt, s, beta0=None):
    """Laplace log marginal likelihood (nats), summed over types, at prior SD s; also returns the modes."""
    beta, H = type_modes(typ, off, y, nt, s, beta0)
    v = float(np.sum(_ll(beta, typ, off, y, nt) - beta * beta / (2 * s * s) - 0.5 * np.log1p(s * s * H)))
    return v, beta


def eb_gain(typ, off, y, nt):
    """Returns (g in bits per scored token, s_hat, baseline log-loss H_base in bits per token)."""
    n = len(typ)
    base = float(np.sum(y * off - np.logaddexp(0.0, off)))
    vals, b = [], None
    for ls in LOGS_GRID:
        v, b = log_ml(typ, off, y, nt, math.exp(ls), b)
        vals.append(v)
    vals = np.array(vals)
    k = int(np.argmax(vals))
    lo, hi = LOGS_GRID[max(k - 1, 0)], LOGS_GRID[min(k + 1, len(LOGS_GRID) - 1)]
    f = lambda ls: log_ml(typ, off, y, nt, math.exp(ls))[0]
    phi = (math.sqrt(5) - 1) / 2
    a, b = lo, hi
    c, d = b - phi * (b - a), a + phi * (b - a)
    fc, fd = f(c), f(d)
    for _ in range(GOLDEN_ITERS):
        if fc > fd:
            b, d, fd = d, c, fc
            c = b - phi * (b - a); fc = f(c)
        else:
            a, c, fc = c, d, fd
            d = a + phi * (b - a); fd = f(d)
    ls_best, v_best = (c, fc) if fc > fd else (d, fd)
    if vals[k] > v_best:
        ls_best, v_best = LOGS_GRID[k], vals[k]
    g = max(v_best - base, 0.0) * LOG2E / n
    hbase = -base * LOG2E / n
    return g, math.exp(ls_best), hbase


def gains(lines):
    typ, off, yi, yf, nt = encode(lines)
    out = {}
    for name, y in (('init', yi), ('fin', yf)):
        out[name] = eb_gain(typ, off, y, nt)
    return out, nt, len(typ)


def replicate(pages, N, rng, plant=None):
    window, whole = draw_window(pages, N, rng)
    units = as_units(window)
    if plant is not None:
        units = plant(units, rng)
    null_units = [[permute_line(ln, rng) for ln in u] for u in units]   # before resampling: duplicates stay paired
    picks = resample(units, N, rng)
    real = [units[k][j] for k, j in picks]
    null = [null_units[k][j] for k, j in picks]
    gr, nt, n = gains(real)
    gn, _, _ = gains(null)
    rec = {'whole': whole, 'window': [window[0][0], window[-1][0]] if window else None, 'n_units': len(units),
           'n_tokens': n, 'n_types': nt}
    for t in ('init', 'fin'):
        g, s, hb = gr[t]; g0, s0, hb0 = gn[t]
        rec.update({f'g_{t}': g, f'g0_{t}': g0, f's_{t}': s, f's0_{t}': s0, f'e_{t}': g - g0,
                    f'en_{t}': g / hb - g0 / hb0})
    rec['G'] = rec['e_init'] + rec['e_fin']
    rec['Gn'] = rec['en_init'] + rec['en_fin']
    return rec


def run_text(pages, N, text_index, R, arm=0, **kw):
    return [replicate(pages, N, np.random.default_rng(np.random.SeedSequence([text_index, r, arm])), **kw)
            for r in range(R)]


def summarise(recs, key):
    v = np.array([r[key] for r in recs])
    lo, med, hi = np.percentile(v, [2.5, 50, 97.5], method='linear')
    return {'median': float(med), 'lo': float(lo), 'hi': float(hi), 'var': float(np.var(v, ddof=1)), 'n': len(v)}


# ------------------------------------------------------------------------------------------------ decision rules (section 7)
def reml(y, lang, cls, s2):
    from scipy.optimize import minimize
    y = np.asarray(y, float); s2 = np.asarray(s2, float)
    langs = sorted(set(lang)); classes = sorted(set(cls))
    Z = np.array([[1.0 if l == L_ else 0.0 for L_ in langs] for l in lang])
    X = np.array([[1.0 if c == C else 0.0 for C in classes] for c in cls])

    def parts(th):
        tau2, sig2 = np.exp(th)
        V = tau2 * Z @ Z.T + np.diag(sig2 + s2)
        Vi = np.linalg.inv(V)
        XtViX = X.T @ Vi @ X
        mu = np.linalg.solve(XtViX, X.T @ Vi @ y)
        r = y - X @ mu
        return 0.5 * (np.linalg.slogdet(V)[1] + np.linalg.slogdet(XtViX)[1] + r @ Vi @ r), mu, np.linalg.inv(XtViX), tau2, sig2

    v0 = max(np.var(y), 1e-8)
    best = None
    for t0 in (np.log([v0 / 2, v0 / 2]), np.log([v0 / 10, v0]), np.log([v0, v0 / 10]), np.log([1e-6, v0])):
        res = minimize(lambda th: parts(th)[0], t0, method='Nelder-Mead',
                       options={'xatol': 1e-8, 'fatol': 1e-10, 'maxiter': 4000})
        if best is None or res.fun < best.fun:
            best = res
    _, mu, cov, tau2, sig2 = parts(best.x)
    return {c: float(mu[k]) for k, c in enumerate(classes)}, cov, float(tau2), float(sig2), classes


def bounds(texts, key, q):
    """Class-specific new-language prediction bounds at level q from the texts' medians and replicate variances."""
    from scipy.stats import t as tdist
    y = [t[key]['median'] for t in texts]
    s2 = [t[key]['var'] for t in texts]
    mu, cov, tau2, sig2, classes = reml(y, [t['lang'] for t in texts], [t['cls'] for t in texts], s2)
    I = len(set(t['lang'] for t in texts))
    tq = tdist.ppf(q, max(I - len(classes), 1))
    return {c: mu[c] + tq * math.sqrt(tau2 + sig2 + cov[k, k]) for k, c in enumerate(classes)}


def rule_parts(b, texts, key):
    """Per class: z_min of the difference test (variance floor = panel median variance), and the 99%/95% bounds."""
    vfloor = float(np.median([t[key]['var'] for t in texts]))
    b99, b95 = bounds(texts, key, 0.99), bounds(texts, key, 0.95)
    out = {}
    for c in sorted(set(t['cls'] for t in texts)):
        tc = [t for t in texts if t['cls'] == c]
        z = min((b['median'] - t[key]['median']) / math.sqrt(b['var'] + max(t[key]['var'], vfloor)) for t in tc)
        out[c] = {'z_min': float(z), 'diff': bool(z > 1.959963984540054),
                  'above99': bool(b['lo'] > b99[c]), 'above95': bool(b['lo'] > b95[c]),
                  'bound99': float(b99[c]), 'bound95': float(b95[c]),
                  'inside': bool(any(b['hi'] < t[key]['median'] for t in tc)),
                  'below_all': bool(all(b['hi'] < t[key]['lo'] for t in tc)),
                  'n_texts': len(tc), 'n_langs': len(set(t['lang'] for t in tc))}
    return out


RULES = ('R1', 'R2', 'R3')                      # most to least stringent


def rule_holds(part, rule):
    return {'R1': part['diff'] and part['above99'], 'R2': part['diff'], 'R3': part['above95']}[rule]


def labels(bsum, texts, selected):
    """bsum: {'G': summary, 'Gn': summary}; texts: [{'cls','lang','G':summary,'Gn':summary}]; selected: class -> rule or
    None (not callable). Returns class labels and the overall label (section 7)."""
    parts = {k: rule_parts(bsum[k], texts, k) for k in ('G', 'Gn')}
    lab = {}
    for c in parts['G']:
        pg, pn = parts['G'][c], parts['Gn'][c]
        rule = selected.get(c)
        callable_ = rule is not None and pg['n_texts'] >= 5 and pg['n_langs'] >= 3
        if callable_ and rule_holds(pg, rule) and rule_holds(pn, rule):
            lab[c] = 'OUTSIDE'
        elif pg['inside']:
            lab[c] = 'INSIDE'
        else:
            lab[c] = 'UNRESOLVED'
    callable_classes = [c for c in lab if selected.get(c) is not None and parts['G'][c]['n_texts'] >= 5
                        and parts['G'][c]['n_langs'] >= 3]
    outs = [c for c in callable_classes if lab[c] == 'OUTSIDE']
    if outs and len(outs) == len(callable_classes) and len(callable_classes) >= 2:
        overall = 'OUTSIDE'
    elif outs:
        overall = 'OUTSIDE FOR CLASS ' + '+'.join(outs)
    elif any(v == 'INSIDE' for v in lab.values()):
        overall = 'INSIDE'
    else:
        overall = 'UNRESOLVED'
    below = all(parts['G'][c]['below_all'] for c in parts['G'])
    return {'classes': lab, 'overall': overall, 'below': below, 'parts': parts, 'callable': callable_classes}
