"""PHASE_822 engine (PRE_REGISTRATION v2, sections 3-5 and 7): G_EB, the empirical-Bayes type-level line-edge gain,
the nested rule menu, and the labels.

A text is a list of pages (page_id, lines); a line is a list of tokens (str, or None for an unreadable token).
Retention (section 3) is PHASE_821's rule, copied unchanged (`retain`; it counts readable tokens). No function here reads
B or any corpus file.

Statistic (section 4), per sample and target y in {init, fin}:
  logit P(y_i = 1) = logit(1/n_i) + beta_t(i),  n_i = readable tokens in token i's line [D6],
  beta_t ~ N(0, s^2) for every readable type (with min_count > 1, types of sample count < min_count keep beta = 0; the
  D8 decomposition only).
s_hat maximises the Laplace marginal likelihood
  log ML_t(s) = l_t(b) - b^2 / (2 s^2) - 0.5 log(1 + s^2 H_t),   b = per-type mode, H_t = sum_i p_i (1 - p_i) at b,
over a grid log s = -5 .. +3 (step 0.5), extended upward in steps of 0.5 up to log s = 8 while the maximum is at the
upper end (logged) [D5], then 14 golden-section steps in the cells either side of the grid maximum, Newton warm-started.
At s_hat the log ML is computed by adaptive Gauss-Hermite quadrature, 20 nodes per type, centred at the Laplace mode with
scale 1/sqrt(H_t + 1/s^2), vectorised over types [D7]:
  g = max(log ML_AGH(s_hat) - log ML(0), 0) / n_scored  (bits);  s_hat is recorded as 0 when g truncates [D5].
Types are indexed by first occurrence and every sum runs in that order, so the statistic is bit-identical under any
one-to-one word map.
"""
from __future__ import annotations

import math
from collections import Counter

import numpy as np

L_MIN = 5
BLOCK_LINES = 20
MIN_PAGES = 10
LOG2E = 1.0 / math.log(2.0)
LOGS_LO, LOGS_HI, LOGS_STEP, LOGS_CAP = -5.0, 3.0, 0.5, 8.0
LOGS_GRID = tuple(float(x) for x in np.round(np.arange(LOGS_LO, LOGS_HI + 1e-9, LOGS_STEP), 10))   # 17 points
GOLDEN_ITERS = 14
PHI = (math.sqrt(5.0) - 1.0) / 2.0
AGH_NODES = 20
AGH_NODES_CHECK = 40                      # code check C6
FINE_STEP = 0.02                          # code check C5
NEWTON_MAX, NEWTON_TOL, STEP_CLIP = 60, 1e-9, 5.0
Z975 = 1.959963984540054
TARGETS = ('init', 'fin')
RULES = ('R1', "R2'", "R3'")              # nested, most to least stringent: R1 within R2' within R3' (section 6) [D2]
STATS = ('G', 'Gn')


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
            c['tokens_all'] += len(toks)
        if keep:
            pages.append((pg['page'], keep))
    return pages, dict(c)


def n_read(ln):
    return sum(t is not None for t in ln)


def n_tokens(pages):
    return sum(n_read(ln) for _, lines in pages for ln in lines)


# ------------------------------------------------------------------------------------------------ sampling (section 5)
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
    """Units with replacement, whole lines, until >= N readable tokens. Returns the (unit, line) picks, the number of
    unit draws and the number of distinct units drawn."""
    picks, tot, n_draws, drawn = [], 0, 0, set()
    while tot < N:
        k = int(rng.integers(len(units)))
        n_draws += 1
        drawn.add(k)
        for j, ln in enumerate(units[k]):
            picks.append((k, j)); tot += n_read(ln)
            if tot >= N:
                break
    return picks, n_draws, len(drawn)


# ------------------------------------------------------------------------------------------------ G_EB (section 4)
KEY_N = 1 << 12                                   # line length bound for the row key (asserted)


def encode(lines):
    """Readable tokens -> weighted rows. Each token has a type (index by first occurrence), an offset logit(1/n_read of its
    line) [D6], y_init (slot 0) and y_fin (last slot; both edges are readable by retention). Tokens with the same
    (type, n_read, y_init, y_fin) are merged into one row of weight w; rows are ordered by that key, so the order depends
    only on first-occurrence type indices (map invariance). Returns typ, off, yi, yf, w, n_types, info."""
    tix, keys = {}, []
    l_sum = r_sum = 0
    for ln in lines:
        L = len(ln)
        n = n_read(ln)
        if n < 2 or n >= KEY_N:
            raise ValueError(f'a scored line needs 2 .. {KEY_N - 1} readable tokens, not {n}')
        l_sum += L; r_sum += n
        last = L - 1
        for k, t in enumerate(ln):
            if t is None:
                continue
            j = tix.get(t)
            if j is None:
                j = tix[t] = len(tix)
            keys.append(((j * KEY_N + n) * 2 + (k == 0)) * 2 + (k == last))
    uk, cnt = np.unique(np.asarray(keys, np.int64), return_counts=True)
    typ = uk >> 14
    nr = (uk >> 2) & (KEY_N - 1)
    yi = ((uk >> 1) & 1).astype(float)
    yf = (uk & 1).astype(float)
    off = np.log(1.0 / (nr - 1.0))                   # logit(1/n)
    w = cnt.astype(float)
    nt = len(tix)
    tc = np.bincount(typ, weights=w, minlength=nt)
    info = {'n_lines': len(lines), 'n_tokens': len(keys), 'n_types': nt, 'n_hapax': int(np.sum(tc == 1)),
            'mean_L': l_sum / len(lines), 'mean_nread': r_sum / len(lines), 'n_rows': int(len(uk))}
    return typ, off, yi, yf, w, nt, info


def _lp(z):
    """log(1 + e^z), sigmoid(z) and sigmoid(z)(1 - sigmoid(z)) from one exp."""
    e = np.exp(-np.abs(z))
    d = 1.0 + e
    r = 1.0 / d
    return np.maximum(z, 0.0) + np.log(d), np.where(z >= 0.0, r, e * r), e * r * r


class _Fit:
    """Per-target constants of one sample: rows (typ, off, w, y), per-type sums WY = sum w y, WYO = sum w y off, the
    baseline l_t(0), and the type-count mask for min_count."""

    def __init__(self, typ, off, y, w, nt, min_count=1, free=None):
        self.typ, self.off, self.w, self.nt = typ, off, w, nt
        wy = w * y
        self.WY = np.bincount(typ, weights=wy, minlength=nt)
        self.WYO = np.bincount(typ, weights=wy * off, minlength=nt)
        self.l0 = np.bincount(typ, weights=wy * off - w * np.logaddexp(0.0, off), minlength=nt)
        self.base = float(np.sum(self.l0))
        self.n = float(np.sum(w))
        if free is not None:                      # eligibility from window counts (descriptive D8; confirmation S4)
            self.free = free
        else:
            self.free = (np.bincount(typ, weights=w, minlength=nt) >= min_count) if min_count > 1 else None
        self.wy = wy


def type_modes(fit, s, beta0=None):
    """Per-type MAP beta under N(0, s^2): vectorised Newton with per-type backtracking (each per-type objective is strictly
    concave, so every accepted step ascends), steps clipped to |5|, warm-started from beta0; types with free == False keep
    beta = 0. Returns beta, H = sum w p(1-p) at the mode, F_t = l_t(beta_t) - beta_t^2/(2 s^2), Newton steps, and the
    max |gradient| at exit."""
    typ, off, w, nt = fit.typ, fit.off, fit.w, fit.nt
    inv = 1.0 / (s * s)
    beta = np.zeros(nt) if beta0 is None else beta0.copy()
    lse, p, q = _lp(off + beta[typ])
    F = fit.WYO + fit.WY * beta - np.bincount(typ, weights=w * lse, minlength=nt) - 0.5 * inv * beta * beta
    it = 0
    while True:
        g = fit.WY - np.bincount(typ, weights=w * p, minlength=nt) - inv * beta
        if fit.free is not None:
            g[~fit.free] = 0.0
        gmax = float(np.max(np.abs(g))) if nt else 0.0
        if gmax < NEWTON_TOL or it >= NEWTON_MAX:
            break
        h = np.bincount(typ, weights=w * q, minlength=nt) + inv
        d = np.clip(g / h, -STEP_CLIP, STEP_CLIP)
        for _ in range(50):
            nb = beta + d
            lse_n, p_n, q_n = _lp(off + nb[typ])
            Fn = fit.WYO + fit.WY * nb - np.bincount(typ, weights=w * lse_n, minlength=nt) - 0.5 * inv * nb * nb
            bad = Fn < F - 1e-12 * np.maximum(1.0, np.abs(F))
            if not bad.any():
                break
            d = np.where(bad, 0.5 * d, d)
        beta, p, q, F = nb, p_n, q_n, Fn
        it += 1
    H = np.bincount(typ, weights=w * q, minlength=nt)
    return beta, H, F, it, gmax


def _laplace(F, H, s, free):
    occ = 0.5 * np.log1p(s * s * H)
    if free is not None:
        occ = np.where(free, occ, 0.0)
    return float(np.sum(F - occ))


_GH = {}


def _gh(K):
    if K not in _GH:
        x, wt = np.polynomial.hermite.hermgauss(K)
        _GH[K] = (x, np.log(wt) + x * x)
    return _GH[K]


def agh_log_ml(fit, s, beta, H, nodes=AGH_NODES):
    """Adaptive Gauss-Hermite log marginal likelihood (nats), summed over types in index order. Per type the integrand
    exp(l_t(b) + log N(b; 0, s^2)) is integrated over nodes b = mode + sqrt(2) * sc * x, sc = 1/sqrt(H_t + 1/s^2)."""
    typ, nt = fit.typ, fit.nt
    x, lw = _gh(nodes)
    K = len(x)
    sc = 1.0 / np.sqrt(H + 1.0 / (s * s))
    bk = beta[:, None] + (math.sqrt(2.0) * sc)[:, None] * x[None, :]                  # types x nodes
    z = fit.off[:, None] + bk[typ]                                                   # rows x nodes
    ll = fit.wy[:, None] * z - fit.w[:, None] * np.logaddexp(0.0, z)
    lt = np.bincount((typ[:, None] * K + np.arange(K)[None, :]).ravel(), weights=ll.ravel(),
                     minlength=nt * K).reshape(nt, K)
    a = lw[None, :] + lt - bk * bk / (2.0 * s * s)
    m = a.max(axis=1)
    li = (m + np.log(np.sum(np.exp(a - m[:, None]), axis=1)) + np.log(math.sqrt(2.0) * sc)
          - 0.5 * math.log(2.0 * math.pi * s * s))
    if fit.free is not None:
        li = np.where(fit.free, li, fit.l0)
    return float(np.sum(li))


def eb_gain(fit, nodes=AGH_NODES, alt_nodes=None, fine=False):
    """g (bits per scored token) and the optimiser log for one target. alt_nodes: also the AGH gain with that many nodes
    at the same s_hat (C6). fine: also the gain at the maximum of a fine grid, log s = -5 .. 8 step 0.02 (C5)."""
    st = {'it_max': 0, 'it_tot': 0, 'grad_max': 0.0, 'nonconv': 0, 'n_eval': 0}

    def ev(ls, prev, log=True):
        """Laplace log ML at log s = ls; warm start from prev = (ls, beta, H) moved along the tangent of the mode path,
        d beta / d log s = 2 beta / (1 + s^2 H)."""
        s = math.exp(ls)
        b0 = None
        if prev is not None:
            sp = math.exp(prev[0])
            b0 = prev[1] + (ls - prev[0]) * 2.0 * prev[1] / (1.0 + sp * sp * prev[2])
        beta, H, F, it, gmax = type_modes(fit, s, b0)
        if log:
            st['n_eval'] += 1; st['it_tot'] += it; st['it_max'] = max(st['it_max'], it)
            st['grad_max'] = max(st['grad_max'], gmax)
            st['nonconv'] += int(gmax >= NEWTON_TOL)
        return _laplace(F, H, s, fit.free), ls, beta, H, gmax

    def warm(r):
        return r[1], r[2], r[3]

    fits, prev = [], None
    for ls in LOGS_GRID:
        r = ev(ls, prev)
        fits.append(r); prev = warm(r)
    k = int(np.argmax([f[0] for f in fits]))
    hit3 = False
    while k == len(fits) - 1 and fits[-1][1] < LOGS_CAP - 1e-9:      # upward extension [D5]
        hit3 = True
        fits.append(ev(round(fits[-1][1] + LOGS_STEP, 10), warm(fits[-1])))
        k = int(np.argmax([f[0] for f in fits]))
    cap = bool(k == len(fits) - 1 and fits[-1][1] >= LOGS_CAP - 1e-9)
    hit_lo = k == 0
    best = fits[k]
    a, bb = fits[max(k - 1, 0)][1], fits[min(k + 1, len(fits) - 1)][1]
    fc = ev(bb - PHI * (bb - a), warm(best))
    fd = ev(a + PHI * (bb - a), warm(fc))
    last = warm(fd)
    for _ in range(GOLDEN_ITERS):
        if fc[0] > fd[0]:
            bb, fd = fd[1], fc
            fc = ev(bb - PHI * (bb - a), last); last = warm(fc)
        else:
            a, fc = fc[1], fd
            fd = ev(a + PHI * (bb - a), last); last = warm(fd)
    for cand in (fc, fd):
        if cand[0] > best[0]:
            best = cand
    v_lap, ls_hat, beta_hat, H_hat, gmax_hat = best
    s_hat = math.exp(ls_hat)
    lml = agh_log_ml(fit, s_hat, beta_hat, H_hat, nodes)
    g = max(lml - fit.base, 0.0) * LOG2E / fit.n
    out = {'g': g, 's': s_hat if g > 0 else 0.0, 'hb': -fit.base * LOG2E / fit.n, 'hit3': hit3, 'cap': cap,
           'hit_lo': hit_lo, 'lsmax': fits[-1][1], 'grad_s': gmax_hat, 'lap_gain': (v_lap - fit.base) * LOG2E / fit.n,
           **st}
    if alt_nodes:
        la = agh_log_ml(fit, s_hat, beta_hat, H_hat, alt_nodes)
        out['g_alt'] = max(la - fit.base, 0.0) * LOG2E / fit.n
    if fine:
        pf, bestf = None, None
        for ls in np.round(np.arange(LOGS_LO, LOGS_CAP + 1e-9, FINE_STEP), 10):
            r = ev(float(ls), pf, log=False)
            pf = warm(r)
            if bestf is None or r[0] > bestf[0]:
                bestf = r
        lf = agh_log_ml(fit, math.exp(bestf[1]), bestf[2], bestf[3], nodes)
        out['g_fine'] = max(lf - fit.base, 0.0) * LOG2E / fit.n
        out['ls_fine'] = bestf[1]
        out['ls_opt'] = ls_hat
        out['lap_gain_fine'] = (bestf[0] - fit.base) * LOG2E / fit.n
    return out


def gains(lines, min_count=1, alt_nodes=None, fine=False, eligible=None):
    """eligible: with min_count > 1, the set of types free to vary (counted in the window before resampling, so that
    duplicated hapaxes do not count as count-2 types); types are indexed in first-occurrence order, as in encode."""
    typ, off, yi, yf, w, nt, info = encode(lines)
    free = None
    if min_count > 1 and eligible is not None:
        order = list(dict.fromkeys(t for ln in lines for t in ln if t is not None))
        assert len(order) == nt
        free = np.array([t in eligible for t in order], bool)
    return {t: eb_gain(_Fit(typ, off, y, w, nt, min_count, free), alt_nodes=alt_nodes, fine=fine)
            for t, y in (('init', yi), ('fin', yf))}, info


def replicate(pages, N, rng, plant=None, min_count=1, check=None):
    """One replicate (sections 4-5). plant(units, rng) is applied before the null permutation; the null permutes each
    line's readable tokens among their own slots before resampling, so duplicated lines stay paired.
    check: None, 'c5' (fine-grid comparison) or 'c6' (AGH with 40 nodes at the same s_hat)."""
    window, whole = draw_window(pages, N, rng)
    units = as_units(window)
    if plant is not None:
        units = plant(units, rng)
    null_units = [[permute_line(ln, rng) for ln in u] for u in units]
    picks, n_draws, n_distinct = resample(units, N, rng)
    real = [units[k][j] for k, j in picks]
    null = [null_units[k][j] for k, j in picks]
    wc = Counter(t for u in units for ln in u for t in ln if t is not None)       # window counts, before resampling
    eligible = {t for t, c in wc.items() if c >= min_count} if min_count > 1 else None
    kw = {'min_count': min_count, 'alt_nodes': AGH_NODES_CHECK if check == 'c6' else None, 'fine': check == 'c5',
          'eligible': eligible}
    gr, info = gains(real, **kw)
    gn, _ = gains(null, **kw)
    hb = gr['init']['hb']
    fits = (gr['init'], gr['fin'], gn['init'], gn['fin'])
    rec = {'whole': whole, 'window': [window[0][0], window[-1][0]] if window else None, 'n_units': len(units),
           'units_drawn': n_draws, 'distinct_units': n_distinct, **info, 'hb': hb,
           'win_tokens': int(sum(wc.values())), 'win_types': len(wc), 'win_hapax': int(sum(c == 1 for c in wc.values())),
           'hb_reldiff': max(abs(f['hb'] - hb) for f in fits) / hb}
    for t in TARGETS:
        a, b = gr[t], gn[t]
        rec[f'g_{t}'], rec[f'g0_{t}'] = a['g'], b['g']
        rec[f's_{t}'], rec[f's0_{t}'] = a['s'], b['s']
        rec[f'e_{t}'] = a['g'] - b['g']
        rec[f'en_{t}'] = rec[f'e_{t}'] / hb
        rec[f'hit3_{t}'], rec[f'hit30_{t}'] = a['hit3'], b['hit3']
        rec[f'cap_{t}'], rec[f'cap0_{t}'] = a['cap'], b['cap']
        rec[f'lsmax_{t}'], rec[f'lsmax0_{t}'] = a['lsmax'], b['lsmax']
    rec['G'] = rec['e_init'] + rec['e_fin']
    rec['Gn'] = rec['G'] / hb
    rec['newton_it_max'] = max(f['it_max'] for f in fits)
    rec['newton_it_tot'] = sum(f['it_tot'] for f in fits)
    rec['grad_max'] = max(f['grad_max'] for f in fits)
    rec['grad_at_s'] = max(f['grad_s'] for f in fits)
    rec['nonconv'] = sum(f['nonconv'] for f in fits)
    rec['n_eval'] = sum(f['n_eval'] for f in fits)
    rec['hit_lo'] = sum(int(f['hit_lo']) for f in fits)
    if check == 'c5':
        d = []
        for t in TARGETS:
            for tag, f in (('', gr[t]), ('0', gn[t])):
                rec[f'gfine{tag}_{t}'] = f['g_fine']
                rec[f'lsfine{tag}_{t}'] = f['ls_fine']
                rec[f'lsopt{tag}_{t}'] = f['ls_opt']
                rec[f'lapdiff{tag}_{t}'] = f['lap_gain'] - f['lap_gain_fine']
                d.append(abs(f['g'] - f['g_fine']))
        rec['c5_maxdiff'] = max(d)
    if check == 'c6':
        for t in TARGETS:
            rec[f'galt_{t}'], rec[f'galt0_{t}'] = gr[t]['g_alt'], gn[t]['g_alt']
        rec['G_alt'] = (gr['init']['g_alt'] - gn['init']['g_alt']) + (gr['fin']['g_alt'] - gn['fin']['g_alt'])
    return rec


def run_text(pages, N, text_index, R, arm=0, r0=0, **kw):
    return [replicate(pages, N, np.random.default_rng(np.random.SeedSequence([text_index, r, arm])), **kw)
            for r in range(r0, r0 + R)]


def summarise(recs, key):
    v = np.array([r[key] for r in recs])
    lo, med, hi = np.percentile(v, [2.5, 50, 97.5], method='linear')
    return {'median': float(med), 'lo': float(lo), 'hi': float(hi), 'var': float(np.var(v, ddof=1)), 'n': len(v)}


# ------------------------------------------------------------------------------------------------ REML and bounds (section 6)
def reml(y, lang, cls, s2):
    """y_ij = mu_c + a_i + e_ij; a_i ~ N(0, tau2) (language); e_ij ~ N(0, sigma2 + s2_ij). REML over (tau2, sigma2)."""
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
        return (0.5 * (np.linalg.slogdet(V)[1] + np.linalg.slogdet(XtViX)[1] + r @ Vi @ r), mu, np.linalg.inv(XtViX),
                tau2, sig2)

    v0 = max(np.var(y), 1e-8)
    best = None
    for t0 in (np.log([v0 / 2, v0 / 2]), np.log([v0 / 10, v0]), np.log([v0, v0 / 10]), np.log([1e-6, v0])):
        res = minimize(lambda th: parts(th)[0], t0, method='Nelder-Mead',
                       options={'xatol': 1e-8, 'fatol': 1e-10, 'maxiter': 4000})
        if best is None or res.fun < best.fun:
            best = res
    _, mu, cov, tau2, sig2 = parts(best.x)
    return {c: float(mu[k]) for k, c in enumerate(classes)}, cov, float(tau2), float(sig2), classes


_MODELS = {}


def panel_model(texts, key):
    """One REML model over the texts judged against (class fixed effect, language random effect, linear scale), its
    class-specific new-language prediction bounds at 95% and 99% with t(q, I - K), and v_floor (the median replicate
    variance of these texts). Cached on the exact inputs."""
    ck = (key,) + tuple((t['text_id'], t['cls'], t['lang'], t[key]['median'], t[key]['var']) for t in texts)
    m = _MODELS.get(ck)
    if m is not None:
        return m
    from scipy.stats import t as tdist
    y = [t[key]['median'] for t in texts]
    s2 = [t[key]['var'] for t in texts]
    langs = [t['lang'] for t in texts]
    mu, cov, tau2, sig2, classes = reml(y, langs, [t['cls'] for t in texts], s2)
    I, K = len(set(langs)), len(classes)
    df = I - K
    t99, t95 = float(tdist.ppf(0.99, max(df, 1))), float(tdist.ppf(0.95, max(df, 1)))
    sd = {c: math.sqrt(tau2 + sig2 + cov[k, k]) for k, c in enumerate(classes)}
    m = {'key': key, 'mu': mu, 'tau2': tau2, 'sigma2': sig2, 'pred_sd': sd, 'I': I, 'K': K, 'df': df,
         'df_clamped': df < 1, 't99': t99, 't95': t95,
         'bound99': {c: mu[c] + t99 * sd[c] for c in classes}, 'bound95': {c: mu[c] + t95 * sd[c] for c in classes},
         'vfloor': float(np.median(s2)),
         'texts': {c: [(t['text_id'], t[key]['median'], t[key]['var'], t['lang']) for t in texts if t['cls'] == c]
                   for c in classes}}
    _MODELS[ck] = m
    return m


def model_public(m):
    return {k: v for k, v in m.items() if k != 'texts'}


def rule_parts(b, model):
    """Per class: z_min = min_j (B median - text median) / sqrt(var_B + max(var_j, v_floor)); B's 2.5th percentile
    against the 99% and 95% bounds; INSIDE (B's 97.5th percentile below some class text's median); below (below every
    class text's median)."""
    out = {}
    vf = model['vfloor']
    # B's variance is floored as the texts' are (confirmation S5): if var_B < v_floor, z uses v_floor and the percentiles
    # widen to at least median -/+ 1.96 sqrt(v_floor); otherwise B's own percentiles are used, as pre-registered.
    vb = max(b['var'], vf)
    floored = bool(b['var'] < vf)
    lo = min(b['lo'], b['median'] - Z975 * math.sqrt(vf)) if floored else b['lo']
    hi = max(b['hi'], b['median'] + Z975 * math.sqrt(vf)) if floored else b['hi']
    for c, tc in model['texts'].items():
        z = min((b['median'] - med) / math.sqrt(vb + max(var, vf)) for _, med, var, _ in tc)
        out[c] = {'z_min': float(z), 'above99': bool(lo > model['bound99'][c]),
                  'above95': bool(lo > model['bound95'][c]),
                  'bound99': float(model['bound99'][c]), 'bound95': float(model['bound95'][c]),
                  'inside': bool(any(hi < med for _, med, _, _ in tc)),
                  'below': bool(all(hi < med for _, med, _, _ in tc)),
                  'n_texts': len(tc), 'n_langs': len(set(l for *_, l in tc)),
                  'var_B': float(b['var']), 'v_floor': float(vf), 'B_floored': floored}
    return out


def rule_holds(part, rule):
    """R1: min z > 1.96 and B's 2.5th percentile above the 99% bound; R2': min z > 1.96 and above the 95% bound;
    R3': min z > 0 (B's median above every class text's median) and above the 95% bound [D2]."""
    if rule == 'R1':
        return part['z_min'] > Z975 and part['above99']
    if rule == "R2'":
        return part['z_min'] > Z975 and part['above95']
    if rule == "R3'":
        return part['z_min'] > 0.0 and part['above95']
    raise ValueError(rule)


def holds_both(parts, c, rule):
    return bool(rule_holds(parts['G'][c], rule) and rule_holds(parts['Gn'][c], rule))


# ------------------------------------------------------------------------------------------------ labels (section 7)
def p5_subset(bsum, texts, selection):
    """P5 subset rule [D4]: the selected rule of each class, re-evaluated with the P5 < 8 texts as the panel (classes
    pooled into one REML model, class effect kept; each class judged against its own subset texts and bound). Required
    when the subset holds at least 10 texts in 5 languages; otherwise report-only."""
    sub = [t for t in texts if t.get('p5_lt8')]
    langs = sorted(set(t['lang'] for t in sub))
    info = {'texts': [t['text_id'] for t in sub], 'n_texts': len(sub), 'n_langs': len(langs),
            'required': bool(len(sub) >= 10 and len(langs) >= 5), 'per_class': {},
            'classes_present': sorted(set(t['cls'] for t in sub))}
    if len(sub) < 2:
        return info
    try:
        models = {k: panel_model(sub, k) for k in STATS}
        parts = {k: rule_parts(bsum[k], models[k]) for k in STATS}
    except Exception as exc:                                       # judged as failing when required (labels)
        info['error'] = repr(exc)
        return info
    info['model_G'] = model_public(models['G'])
    for c in sorted(parts['G']):
        rule = (selection.get(c) or {}).get('rule')
        info['per_class'][c] = {'rule': rule, 'holds': None if rule is None else holds_both(parts, c, rule),
                                'z_min_G': parts['G'][c]['z_min'], 'z_min_Gn': parts['Gn'][c]['z_min'],
                                'bound95_G': parts['G'][c]['bound95'], 'bound99_G': parts['G'][c]['bound99'],
                                'n_texts': parts['G'][c]['n_texts'], 'n_langs': parts['G'][c]['n_langs']}
    return info


def labels(bsum, texts, selection):
    """Class labels on one panel. bsum: {'G': summary, 'Gn': summary}; texts: [{'text_id', 'cls', 'lang', 'p5_lt8',
    'G': summary, 'Gn': summary}]; selection: class -> {'rule': rule or None, 'low_power': bool}.
    OUTSIDE_c: callable (selected rule, >= 5 texts in >= 3 languages) and the rule holds on G and Gn, and on the P5
    subset when that is required. BELOW (on G, takes precedence): B's 97.5th percentile below every text's median in
    every class. INSIDE_c: B's 97.5th percentile below some class-c median. UNRESOLVED_c otherwise, including every
    class that is not callable."""
    models = {k: panel_model(texts, k) for k in STATS}
    parts = {k: rule_parts(bsum[k], models[k]) for k in STATS}
    classes = sorted(parts['G'])
    p5 = p5_subset(bsum, texts, selection)
    below = bool(classes) and all(parts['G'][c]['below'] for c in classes)
    lab, detail, callable_ = {}, {}, []
    for c in classes:
        sel = selection.get(c) or {}
        rule = sel.get('rule')
        pg = parts['G'][c]
        can = bool(rule is not None and pg['n_texts'] >= 5 and pg['n_langs'] >= 3)
        if can:
            callable_.append(c)
        holds = bool(can and holds_both(parts, c, rule))
        p5c = p5['per_class'].get(c)
        p5_req = bool(p5['required'] and c in p5['classes_present'])       # an error fails only these classes (S7)
        p5_ok = None
        if p5_req:
            p5_ok = bool(p5c is not None and p5c['holds'])
        outside = bool(holds and p5_ok is not False)
        inside = bool(pg['inside'])
        assert not (outside and inside), f'OUTSIDE coexists with INSIDE for class {c}'
        if below:
            L = 'BELOW'
        elif outside:
            L = 'OUTSIDE'
        elif not can:
            L = 'UNRESOLVED'
        elif inside:
            L = 'INSIDE'
        else:
            L = 'UNRESOLVED'
        low = bool(can and sel.get('low_power'))
        lab[c] = L
        detail[c] = {'rule': rule, 'callable': can, 'low_power': low,
                     'rule_holds_G': bool(can and rule_holds(pg, rule)),
                     'rule_holds_Gn': bool(can and rule_holds(parts['Gn'][c], rule)),
                     'p5_required': p5_req, 'p5_holds': p5_ok, 'inside_raw': inside,
                     'uninformative_low_power': bool(low and L in ('INSIDE', 'UNRESOLVED'))}
    return {'classes': lab, 'detail': detail, 'callable': callable_, 'below': below, 'parts': parts,
            'models': {k: model_public(models[k]) for k in STATS}, 'p5_subset': p5}


def s_agreement(main_label, sens_label):
    """Section 2/7: an S label counts only if the main and the split-boundary sensitivity panel give it alike."""
    return main_label if main_label == sens_label else 'UNRESOLVED'


def overall_label(classes, callable_classes):
    """Section 7 (v2.1, A1): BELOW (precedence); OUTSIDE if every class is callable and OUTSIDE; otherwise
    'OUTSIDE FOR CLASS c[+c']' naming any INSIDE class ('; INSIDE c'''); otherwise INSIDE or UNRESOLVED. An NL text of
    class c can then read OUTSIDE only by reading OUTSIDE_c, so the overall label's false-OUTSIDE rate is bounded by the
    own-class size."""
    if classes and all(v == 'BELOW' for v in classes.values()):
        return 'BELOW'
    outs = sorted(c for c in callable_classes if classes.get(c) == 'OUTSIDE')
    ins = sorted(c for c, v in classes.items() if v == 'INSIDE')
    for c in classes:
        assert not (c in outs and c in ins)
    if classes and len(outs) == len(classes):
        return 'OUTSIDE'
    if outs:
        return 'OUTSIDE FOR CLASS ' + '+'.join(outs) + ('; INSIDE ' + '+'.join(ins) if ins else '')
    if ins:
        return 'INSIDE'
    return 'UNRESOLVED'


def place(bsum, texts, texts_sens, selection):
    """The full section 7 placement: labels on the main panel; S's label from the S agreement with the sensitivity
    panel (texts_sens: the main panel with each S text replaced by its split-boundary variant); BELOW on the main panel
    takes precedence; low-power flags carried."""
    main = labels(bsum, texts, selection)
    res = {'main': main}
    classes = dict(main['classes'])
    if main['below']:
        overall = 'BELOW'
    else:
        if texts_sens is not None and 'S' in classes:
            sens = labels(bsum, texts_sens, selection)
            res['sens'] = {'classes': sens['classes'], 'detail': sens['detail'], 'below': sens['below'],
                           'p5_subset': sens['p5_subset'], 'parts_S': {k: sens['parts'][k].get('S') for k in STATS}}
            classes['S'] = s_agreement(main['classes']['S'], sens['classes']['S'])
        overall = overall_label(classes, main['callable'])
    low = sorted(c for c in main['callable'] if main['detail'][c]['low_power'])
    # registry view (section 9, confirmation B2): INSIDE_S is reported, never registered, so it counts as UNRESOLVED;
    # C132 coverage comes from OUTSIDE in L or S only (class N covers nothing beyond C2091, section 1)
    reg_classes = {c: ('UNRESOLVED' if (c == 'S' and v == 'INSIDE') else v) for c, v in classes.items()}
    reg_overall = 'BELOW' if overall == 'BELOW' else overall_label(reg_classes, main['callable'])
    res['registry'] = {'classes': reg_classes, 'overall': reg_overall,
                       'c132_coverage_classes': sorted(c for c in ('L', 'S') if classes.get(c) == 'OUTSIDE'),
                       'note': 'an OUTSIDE FOR CLASS c is compatible with B being NL of a class not named'}
    res.update({'classes': classes, 'overall': overall, 'callable': main['callable'], 'low_power_classes': low,
                'overall_display': overall + (f' [low-power: {"+".join(low)}]' if low else ''),
                'notes': ['INSIDE_S is reported, never registered (section 2).',
                          'Under the low-power fallback, INSIDE and UNRESOLVED are uninformative (section 7).',
                          'INSIDE is a union over texts, so a false INSIDE is inflated (section 7).']})
    return res


# ------------------------------------------------------------------------------------------------ model-based size (section 6) [D1]
def model_based_size(texts, count_callable, n_draws=10000, seed=950, config=None):
    """A consistency check, not evidence of size (it cannot exceed 0.05 under the fitted normal model; size rests on the
    leave-one-out check). New-language texts drawn from N(mu_c, tau2 + sigma2 + v) on G, each with the panel's median
    replicate variance and normal percentiles, judged on G against the full panel. Per rule: size[c] = share of class-c
    draws labelled OUTSIDE_c; union[c] = share of class-c draws labelled OUTSIDE in any count-callable class (rule applied
    in every class); with config (class -> rule), also config_union[c] under the selected rules."""
    m = panel_model(texts, 'G')
    v = m['vfloor']
    classes = sorted(m['mu'])
    rng = np.random.default_rng(np.random.SeedSequence([0, 0, seed]))
    sd_new = math.sqrt(m['tau2'] + m['sigma2'] + v)   # the observed-median predictive (confirmation S1)
    draws = {c: rng.normal(m['mu'][c], sd_new, n_draws) for c in classes}
    half = Z975 * math.sqrt(v)
    out = {'n_draws': n_draws, 'var_new': v, 'sd_new_language': sd_new,
           'rules': {r: {'size': {}, 'union': {}, 'cross': {}} for r in RULES}}
    if config is not None:
        out['config'] = dict(config)
        out['config_union'] = {}
    for src in classes:
        x = draws[src]
        lo = x - half
        hold = {r: {} for r in RULES}
        for c in classes:
            z = np.min(np.stack([(x - med) / math.sqrt(v + max(var, m['vfloor'])) for _, med, var, _ in m['texts'][c]]),
                       axis=0)
            a99, a95 = lo > m['bound99'][c], lo > m['bound95'][c]
            hold['R1'][c] = (z > Z975) & a99
            hold["R2'"][c] = (z > Z975) & a95
            hold["R3'"][c] = (z > 0.0) & a95
        for r in RULES:
            out['rules'][r]['size'][src] = float(np.mean(hold[r][src]))
            out['rules'][r]['cross'][src] = {c: float(np.mean(hold[r][c])) for c in classes}
            cc = [hold[r][c] for c in count_callable if c in hold[r]]
            out['rules'][r]['union'][src] = float(np.mean(np.any(np.stack(cc), axis=0))) if cc else 0.0
        if config is not None:
            cc = [hold[r][c] for c, r in config.items() if r is not None and c in hold[r]]
            out['config_union'][src] = float(np.mean(np.any(np.stack(cc), axis=0))) if cc else 0.0
    return out
