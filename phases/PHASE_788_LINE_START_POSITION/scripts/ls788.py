#!/usr/bin/env python3
"""PHASE_788 library: line-start glyph against line position in the paragraph.

A paragraph is a sequence of start glyphs for its lines 2..n (the first line is the head and is kept apart).
Index 0 is line 2, index 1 is line 3, the last index is the paragraph's last line; the INTERIOR is indices
2..n-2 (lines 4 to the one before last). Position classes: 0 = line 2, 1 = line 3, 2 = interior, 3 = last line.
Glyphs are integer codes; -1 is a line with no readable start (never equal to anything, never tabulated).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'PHASE_786_LINE_START_AVOIDANCE' / 'scripts'))
import ls786 as L6  # noqa: E402

GALLOWS = ('p', 't', 'k', 'f')
KAPPA = 2.0          # smoothing of fitted rows toward the interior marginal
MIN_ROW = 20         # a head glyph needs this many interior transitions to use its own row
MIN_E = 5.0          # glyphs with a smaller expected count are pooled in the X statistic


# ------------------------------------------------------------------ data
def corpus(paras, lang, code=None):
    """-> dict(seqs=[int arrays], heads=[head glyph or None], code={glyph: int}). Paragraphs with >= 3 lines after
    the head, as in PHASE_786."""
    ps = [p for p in paras if p['lang'] == lang and len(p['lines']) - 1 >= 3]
    raw = L6.start_seqs(ps)
    assert len(raw) == len(ps)
    code = {} if code is None else code
    seqs = [np.array([-1 if x is None else code.setdefault(x, len(code)) for x in s], dtype=np.int64) for s in raw]
    heads = []
    for p in ps:
        ws = p['lines'][0]
        u = L6.eva_units(ws[0]) if ws and ws[0] else []
        heads.append(u[0] if u and u[0] != '@' else None)
    return {'seqs': seqs, 'heads': heads, 'code': code, 'sect': [p.get('sect', '?') for p in ps]}


def flat(seqs):
    lab = np.concatenate(seqs)
    pid = np.repeat(np.arange(len(seqs)), [len(s) for s in seqs])
    return lab, pid


def classes(seqs):
    out = []
    for s in seqs:
        c = np.full(len(s), 2, dtype=np.int64)
        c[0], c[1], c[-1] = 0, 1, 3
        out.append(c)
    return np.concatenate(out)


def classes8(seqs):
    """Finer classes: lines 2, 3, 4, 5, 6, 7 and later (0..5), the line before the last (6), the last line (7).
    The ends take precedence in short paragraphs."""
    out = []
    for s in seqs:
        n = len(s)
        c = np.minimum(np.arange(n), 5)
        if n >= 4:
            c[n - 2] = 6
        c[0], c[1], c[-1] = 0, 1, 7
        out.append(c)
    return np.concatenate(out)


def interior(seqs, minlen=3):
    return [s[2:-1] for s in seqs if len(s) - 3 >= minlen]


# ------------------------------------------------------------------ shuffles
def perm_within(lab, pid, rng):
    return lab[np.lexsort((rng.random(len(lab)), pid))]


def same_adj(lab, pid):
    return int(np.sum((lab[1:] == lab[:-1]) & (pid[1:] == pid[:-1]) & (lab[1:] >= 0)))


def exact_parts(seqs):
    """Per paragraph: observed same-start adjacent pairs and their exact expectation under shuffles of line order."""
    o, e = np.zeros(len(seqs)), np.zeros(len(seqs))
    for i, s in enumerate(seqs):
        o[i] = np.sum((s[1:] == s[:-1]) & (s[1:] >= 0))
        c = np.bincount(s[s >= 0]) if np.any(s >= 0) else np.zeros(1)
        e[i] = np.sum(c * (c - 1)) / len(s) if len(s) > 1 else 0.0
    return o, e


def table(lab, cls, K, ncls=4):
    t = np.zeros((ncls, K))
    m = lab >= 0
    np.add.at(t, (cls[m], lab[m]), 1)
    return t


def xstat(O, E):
    """Pearson distance of a row of counts from its expectation; glyphs with E < MIN_E pooled."""
    keep = E >= MIN_E
    o, e = list(O[keep]), list(E[keep])
    if (~keep).any() and E[~keep].sum() > 0:
        o.append(O[~keep].sum())
        e.append(E[~keep].sum())
    o, e = np.array(o), np.array(e)
    return float(np.sum((o - e) ** 2 / e)) if len(e) > 1 else 0.0


def shuffle_all(seqs, rng, nperm, K, cls=None):
    """One pass of line-order shuffles inside each paragraph: adjacency count and (if cls given) class tables."""
    lab, pid = flat(seqs)
    obs = same_adj(lab, pid)
    null = np.empty(nperm)
    tabs = None if cls is None else np.empty((nperm,) + (int(cls.max()) + 1, K))
    for k in range(nperm):
        lp = perm_within(lab, pid, rng)
        null[k] = same_adj(lp, pid)
        if cls is not None:
            tabs[k] = table(lp, cls, K, int(cls.max()) + 1)
    o, e = exact_parts(seqs)
    res = {'paragraphs': len(seqs), 'pairs': int(sum(len(s) - 1 for s in seqs)), 'obs': obs, 'expected': float(e.sum()),
           'null_sd': float(null.std()), 'ratio': float(obs / e.sum()) if e.sum() else float('nan'),
           'z': float((obs - null.mean()) / null.std()) if null.std() else float('nan'),
           'p_low': float((np.sum(null <= obs) + 1) / (nperm + 1))}
    return res, tabs, (o, e)


def boot_ratio(o, e, rng, nboot):
    idx = rng.integers(0, len(o), size=(nboot, len(o)))
    r = o[idx].sum(1) / np.maximum(e[idx].sum(1), 1e-12)
    return float(np.quantile(r, 0.025)), float(np.quantile(r, 0.975))


def table_p(obs_tab, null_tabs, rows):
    """p for each class row: X of the observed row against the null mean, ranked among the null draws' own X."""
    E = null_tabs.mean(0)
    out = {}
    for r in rows:
        x = xstat(obs_tab[r], E[r])
        xs = np.array([xstat(t[r], E[r]) for t in null_tabs])
        out[r] = {'X': x, 'p': float((np.sum(xs >= x) + 1) / (len(xs) + 1)),
                  'null_mean_X': float(xs.mean())}
    return out, E


# ------------------------------------------------------------------ chain fitted on the interior
def fit(seqs, heads, code):
    """Interior marginal, interior transition rows (smoothed), a pooled row for lines after a gallows start, and for
    each paragraph the row from which its line 2 is drawn under 'the paragraph is its interior continued from the
    head'."""
    K = len(code)
    gal = [code[g] for g in GALLOWS if g in code]
    pi = np.zeros(K)
    C = np.zeros((K, K))
    for s in seqs:
        seg = s[2:-1]
        v = seg[seg >= 0]
        np.add.at(pi, v, 1)
        if len(seg) > 1:
            a, b = seg[:-1], seg[1:]
            m = (a >= 0) & (b >= 0)
            np.add.at(C, (a[m], b[m]), 1)
    if pi.sum() == 0:
        lab, _ = flat(seqs)
        pi = np.bincount(lab[lab >= 0], minlength=K).astype(float)
    pi = (pi + 1e-6) / (pi + 1e-6).sum()
    T = (C + KAPPA * pi) / (C.sum(1, keepdims=True) + KAPPA)
    G = C[gal].sum(0) if gal else np.zeros(K)
    grow = (G + KAPPA * pi) / (G.sum() + KAPPA)
    first = np.empty((len(seqs), K))
    for i, h in enumerate(heads):
        if h in GALLOWS:
            first[i] = grow
        elif h in code and C[code[h]].sum() >= MIN_ROW:
            first[i] = T[code[h]]
        else:
            first[i] = pi
    return {'pi': pi, 'T': T, 'gallows_row': grow, 'first': first, 'n_gallows_transitions': float(G.sum()),
            'n_transitions': float(C.sum())}


def _draw(P, rng):
    c = np.cumsum(P, axis=1)
    c /= c[:, -1:]
    return np.minimum((rng.random(len(P))[:, None] > c).sum(1), P.shape[1] - 1)


def simulate(first, T, lens, rng, tilt=None, mask=None):
    """Chains for every paragraph. tilt: optional dict {1: vector for line 3, 'last': vector for the last line,
    'all': one row per paragraph applied at every line} multiplying the transition probabilities at that position. mask: list of boolean arrays, True = no start."""
    lens = np.asarray(lens)
    X = np.full((len(lens), lens.max()), -1, dtype=np.int64)
    x = _draw(first if tilt is None or 'all' not in tilt else first * tilt['all'], rng)
    X[:, 0] = x
    for i in range(1, lens.max()):
        P = T[x]
        if tilt is not None:
            P = P.copy()
            if 'all' in tilt:
                P *= tilt['all']
            if i == 1 and 1 in tilt:
                P *= tilt[1]
            if 'last' in tilt:
                P[lens - 1 == i] *= tilt['last']
        x = _draw(P, rng)
        X[:, i] = x
    out = [X[i, :n].copy() for i, n in enumerate(lens)]
    if mask is not None:
        for s, m in zip(out, mask):
            s[m] = -1
    return out


def position_test(seqs, rng, nperm, K):
    """Class tables for line 2, line 3 and the last line against shuffles of line order inside the paragraph."""
    cls = classes(seqs)
    obs = table(flat(seqs)[0], cls, K)
    _, tabs, _ = shuffle_all(seqs, rng, nperm, K, cls)
    p, E = table_p(obs, tabs, (0, 1, 3))
    return {'p': p, 'obs': obs, 'E': E}


def after_gallows(seqs, heads, code, which):
    """For each glyph g of `which`: the starts of lines 2 whose head starts with g, and the starts of interior lines
    whose preceding line (line 3 or later) starts with g."""
    out = {}
    for g in which:
        if g not in code:
            continue
        a = [s[0] for s, h in zip(seqs, heads) if h == g and s[0] >= 0]
        b = [s[i] for s in seqs for i in range(2, len(s) - 1) if s[i] >= 0 and s[i - 1] == code[g]]
        out[g] = (np.array(a, dtype=np.int64), np.array(b, dtype=np.int64))
    return out


MIN_GROUP = 5        # a stratum enters the two-sample test only if both of its groups have this many lines


def two_sample(strata, rng, nperm, K):
    """Do line 2 and the interior have one start distribution after the same preceding glyph? Pearson distance summed
    over strata (one per preceding glyph); group labels permuted inside each stratum. In a stratum, glyphs whose
    expected count in the smaller group is below 3 are pooled."""
    use = []
    for g, (a, b) in strata.items():
        if min(len(a), len(b)) < MIN_GROUP:
            continue
        allv = np.concatenate([a, b])
        q = np.bincount(allv, minlength=K) / len(allv)
        keep = q * min(len(a), len(b)) >= 3
        idx = np.where(keep, np.cumsum(keep) - 1, keep.sum())
        m = int(keep.sum()) + (1 if (~keep & (q > 0)).any() else 0)
        v = idx[allv]
        use.append((v, np.bincount(v, minlength=m) / len(v), m, np.arange(len(v)) < len(a)))
    res = {'strata': {g: [len(a), len(b)] for g, (a, b) in strata.items()}, 'strata_used': len(use),
           'n_line2': int(sum(m.sum() for _, _, _, m in use)), 'n_interior': int(sum((~m).sum() for _, _, _, m in use))}
    if not use:
        return dict(res, X=float('nan'), p=float('nan'))

    def x(masks):
        out = 0.0
        for (v, qq, m, _), mask in zip(use, masks):
            for grp in (v[mask], v[~mask]):
                e = qq * len(grp)
                out += np.sum((np.bincount(grp, minlength=m) - e) ** 2 / np.maximum(e, 1e-12))
        return out
    obs = x([u[3] for u in use])
    null = np.array([x([rng.permutation(u[3]) for u in use]) for _ in range(nperm)])
    return dict(res, X=float(obs), p=float((np.sum(null >= obs) + 1) / (nperm + 1)))


def stratified_test(seqs, sect, cls, rng, nperm):
    """T: same-start adjacent pairs against permutations of the start labels among lines of the same section and
    the same position class (across paragraphs). Exact: every cell keeps its own counts of every start, unreadable
    ones included."""
    lab, pid = flat(seqs)
    sid = {s: i for i, s in enumerate(sorted(set(sect)))}
    cell = np.array([sid[s] for s in sect])[pid] * (int(cls.max()) + 1) + cls
    home = np.argsort(cell, kind='stable')
    obs = same_adj(lab, pid)
    null = np.empty(nperm)
    x = np.empty_like(lab)
    for k in range(nperm):
        x[home] = lab[np.lexsort((rng.random(len(lab)), cell))]
        null[k] = same_adj(x, pid)
    return {'obs': obs, 'cells': int(len(set(cell.tolist()))), 'null_mean': float(null.mean()), 'null_sd': float(null.std()),
            'ratio': float(obs / null.mean()), 'z': float((obs - null.mean()) / null.std()) if null.std() else float('nan'),
            'p_low': float((np.sum(null <= obs) + 1) / (nperm + 1))}


# ------------------------------------------------------------------ interior tests
def interior_test(seqs, rng, nperm, nboot, K):
    """S: adjacent interior lines, shuffles of the interior only. F: start glyph by depth inside the interior."""
    inn = interior(seqs)
    if not inn:
        return None
    cls = np.concatenate([np.minimum(np.arange(len(s)), 3) for s in inn])      # lines 4, 5, 6, 7+
    res, tabs, (o, e) = shuffle_all(inn, rng, nperm, K, cls)
    res['ci_low'], res['ci_high'] = boot_ratio(o, e, rng, nboot)
    obs = table(flat(inn)[0], cls, K)
    fp, _ = table_p(obs, tabs, (0, 1, 2, 3))
    res['flatness'] = {'p_min': float(min(v['p'] for v in fp.values())), 'by_depth': {str(k + 4): v for k, v in fp.items()}}
    return res


# ------------------------------------------------------------------ share explained by position
def share_parts(seqs, K):
    """Per paragraph: observed same-start pairs; expectation under independence with one marginal; with a marginal
    for each position class. Marginals leave the paragraph out and keep unreadable starts in the denominator."""
    cls_all = classes(seqs)
    lab_all, pid = flat(seqs)
    tot = np.zeros((4, K))
    m = lab_all >= 0
    np.add.at(tot, (cls_all[m], lab_all[m]), 1)
    n_cls = np.bincount(cls_all, minlength=4).astype(float)
    out = np.zeros((len(seqs), 3))
    pair_tab = np.zeros((4, 4, 2))                      # [class of upper, class of lower] -> observed, expected(position)
    start = 0
    for i, s in enumerate(seqs):
        c = cls_all[start:start + len(s)]
        start += len(s)
        own = np.zeros((4, K))
        mm = s >= 0
        np.add.at(own, (c[mm], s[mm]), 1)
        own_n = np.bincount(c, minlength=4).astype(float)
        pc = (tot - own) / np.maximum(n_cls - own_n, 1)[:, None]
        pp = (tot - own).sum(0) / max((n_cls - own_n).sum(), 1)
        same = (s[1:] == s[:-1]) & (s[1:] >= 0)
        e_pos = np.einsum('ij,ij->i', pc[c[:-1]], pc[c[1:]])
        out[i] = same.sum(), np.sum(pp * pp) * (len(s) - 1), e_pos.sum()
        np.add.at(pair_tab, (c[:-1], c[1:], 0), same)
        np.add.at(pair_tab, (c[:-1], c[1:], 1), e_pos)
    return out, pair_tab


def share_summary(parts, rng, nboot):
    o, ep, es = parts.sum(0)
    idx = rng.integers(0, len(parts), size=(nboot, len(parts)))
    b = parts[idx].sum(1)
    d = b[:, 1] - b[:, 0]
    sh = np.where(d > 0, (b[:, 1] - b[:, 2]) / np.where(d > 0, d, 1), np.nan)
    return {'obs': float(o), 'expected_one_marginal': float(ep), 'expected_by_position': float(es),
            'deficit': float(ep - o), 'position_effect': float(ep - es),
            'share': float((ep - es) / (ep - o)) if ep > o else float('nan'),
            'ci_low': float(np.nanquantile(sh, 0.025)), 'ci_high': float(np.nanquantile(sh, 0.975)),
            'resamples_without_deficit': int(np.sum(d <= 0))}
