#!/usr/bin/env python3
"""PHASE_818 library: does line N's lane state predict line N+1's start beyond line N's start?

Lanes (C549, C2056): adjacent words inside a line switch between the qo family and the ch/sh family more often than
chance. The line-start link (PHASE_811): line N+1's first glyph depends on line N's first glyph, directionally
(q -> ch/sh). If the link were the lanes working at line level, the lane state at the end of line N would carry
across the break.

Data (PHASE_786/788/811 loaders): Currier B paragraphs with >= 3 lines after the head; the head is dropped; body pairs
are consecutive lines (N, N+1) inside lines 2..n.
Per line:
  S     start unit: the first EVA glyph unit of word 1 (ls786 units; None if empty or unreadable)
  X     lane state: the family ('q' = word starts with qo; 'c' = first unit ch or sh) of the LAST lane word among
        words 2..L (word 1 excluded, since S is conditioned on); None if the line has no lane word after word 1
  Y     lane family of word 1 (None if word 1 is not a lane word)
  pos   position class of the line in lines 2..n (0 line 2, 1 line 3, 2 interior, 3 last line; ls788.classes)
Eligible pairs (SW): X(N) and Y(N+1) both defined.

Statistic SW: eligible pairs whose X(N) differs from Y(N+1) (a family switch across the break). Lanes continuing
across the break predict an excess (one-sided).
Null (CPT): X is permuted among pairs with X(N) defined, inside strata folio x S(N) x pos(N+1). Every line keeps its
start, so the start sequence and PHASE_811's start-to-start link are untouched; only which lane state sits with
which start moves, between lines that share folio, start unit and the next line's position class. Paragraph
palettes and drift make X(N) and Y(N+1) agree more often (same family), so they push SW below the null: the test is
conservative against them.
Nothing here is run at import.
"""
from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'PHASE_788_LINE_START_POSITION' / 'scripts'))
import ls788 as L8  # noqa: E402

L6 = L8.L6
MIN_START = 15                     # start units with fewer body-line starts are pooled into OTHER for the strata
FAM = {'q': 0, 'c': 1}


def fam(w):
    if not w:
        return None
    u = L6.eva_units(w)
    if not u or u[0] == '@':
        return None
    if w.startswith('qo'):
        return 'q'
    return 'c' if u[0] in ('ch', 'sh') else None


def start_unit(w):
    if not w:
        return None
    u = L6.eva_units(w)
    return u[0] if u and u[0] != '@' else None


def last_lane(ws):
    for w in reversed(ws[1:]):
        f = fam(w)
        if f:
            return f
    return None


def first_lane_after1(ws):
    for w in ws[1:]:
        f = fam(w)
        if f:
            return f
    return None


def n_lane_after1(ws):
    return sum(fam(w) is not None for w in ws[1:])


def body_pairs(paras, lang='B', interior_only=False):
    """-> dict of arrays over pairs (N, N+1). interior_only: PHASE_811's pairs (lines 4 .. the one before last, in
    paragraphs with at least 3 interior lines)."""
    ps = [p for p in paras if p['lang'] == lang and len(p['lines']) - 1 >= 3]
    rows = []
    for pi, p in enumerate(ps):
        body = p['lines'][1:]
        n = len(body)
        cls = np.full(n, 2)
        cls[0], cls[1], cls[-1] = 0, 1, 3
        idx = range(n)
        if interior_only:
            if n - 3 < 3:
                continue
            idx = range(2, n - 1)
        idx = list(idx)
        for a, b in zip(idx, idx[1:]):
            la, lb = body[a], body[b]
            rows.append({'page': p['page'], 'para': pi, 'S': start_unit(la[0] if la else ''),
                         'S1': start_unit(lb[0] if lb else ''), 'X': last_lane(la), 'X1st': first_lane_after1(la),
                         'nlane': n_lane_after1(la), 'Y': fam(lb[0] if lb else ''), 'pos1': int(cls[b]),
                         'L': len(la)})
    return rows


def arrays(rows):
    sc = Counter(r['S'] for r in rows)
    keep = {s for s, c in sc.items() if s is not None and c >= MIN_START}
    s_lab = [r['S'] if r['S'] in keep else ('NONE' if r['S'] is None else 'OTHER') for r in rows]
    s1c = Counter(r['S1'] for r in rows)
    keep1 = sorted((s for s, c in s1c.items() if s is not None and c >= MIN_START), key=lambda s: -s1c[s])
    s1_lab = [r['S1'] if r['S1'] in keep1 else ('NONE' if r['S1'] is None else 'OTHER') for r in rows]
    s1_code = {s: i for i, s in enumerate(keep1 + ['OTHER', 'NONE'])}
    strata_key = [f"{r['page']}|{s}|{r['pos1']}" for r, s in zip(rows, s_lab)]
    sk = {k: i for i, k in enumerate(dict.fromkeys(strata_key))}
    X = np.array([FAM.get(r['X'], -1) for r in rows], np.int64)
    X1 = np.array([FAM.get(r['X1st'], -1) for r in rows], np.int64)
    Y = np.array([FAM.get(r['Y'], -1) for r in rows], np.int64)
    return {'X': X, 'X1st': X1, 'Y': Y, 'stratum': np.array([sk[k] for k in strata_key], np.int64),
            'S_lab': s_lab, 'S1_lab': s1_lab, 'S1': np.array([s1_code[s] for s in s1_lab], np.int64),
            'S1_names': keep1 + ['OTHER', 'NONE'], 'nlane': np.array([r['nlane'] for r in rows], np.int64),
            'L': np.array([r['L'] for r in rows], np.int64), 'pos1': np.array([r['pos1'] for r in rows], np.int64),
            'para': np.array([r['para'] for r in rows], np.int64), 'n_pairs': len(rows)}


# ------------------------------------------------------------------ null
def perm_X(X, stratum, rng):
    """X permuted among pairs with X >= 0, inside strata (pairs with X = -1 keep -1)."""
    out = X.copy()
    m = np.flatnonzero(X >= 0)
    if m.size == 0:
        return out
    order = m[np.lexsort((rng.random(m.size), stratum[m]))]
    srt = m[np.argsort(stratum[m], kind='stable')]
    out[srt] = X[order]
    return out


def sw(X, Y):
    e = (X >= 0) & (Y >= 0)
    return int(((X != Y) & e).sum()), int(e.sum())


def sw_dir(X, Y):
    """Switches split by direction: q -> c (X q, Y c) and c -> q."""
    return int(((X == 0) & (Y == 1)).sum()), int(((X == 1) & (Y == 0)).sum())


def g2_table(X, S1, kS1):
    e = X >= 0
    T = np.zeros((2, kS1))
    np.add.at(T, (X[e], S1[e]), 1)
    rs, cs, n = T.sum(1, keepdims=True), T.sum(0, keepdims=True), T.sum()
    E = rs * cs / n
    with np.errstate(divide='ignore', invalid='ignore'):
        g = np.where(T > 0, T * np.log(T / E), 0.0)
    return float(2 * g.sum())


def evaluate(A, rng, R=10_000, X=None, descriptive=True):
    """SW against the CPT; descriptive statistics on the same draws."""
    X = A['X'] if X is None else X
    Y, st = A['Y'], A['stratum']
    obs, n_el = sw(X, Y)
    od = sw_dir(X, Y)
    kS1 = len(A['S1_names'])
    og = g2_table(X, A['S1'], kS1) if descriptive else None
    nul = np.zeros(R)
    nd = np.zeros((R, 2))
    ng = np.zeros(R) if descriptive else None
    for r in range(R):
        Xp = perm_X(X, st, rng)
        nul[r] = sw(Xp, Y)[0]
        if descriptive:
            nd[r] = sw_dir(Xp, Y)
            ng[r] = g2_table(Xp, A['S1'], kS1)
    sd = nul.std(ddof=1)
    out = {'SW': obs, 'n_eligible': n_el, 'null_mean': float(nul.mean()), 'null_sd': float(sd),
           'z': float((obs - nul.mean()) / sd) if sd > 0 else 0.0,
           'p_one_sided': float((1 + (nul >= obs).sum()) / (R + 1)),
           'share': obs / n_el if n_el else float('nan'), 'null_share': float(nul.mean() / n_el) if n_el else float('nan'),
           'excess_points': float(100 * (obs - nul.mean()) / n_el) if n_el else float('nan'), 'R': R}
    if descriptive:
        out['dir'] = {'q_to_c': od[0], 'c_to_q': od[1], 'null_mean_q_to_c': float(nd[:, 0].mean()),
                      'null_mean_c_to_q': float(nd[:, 1].mean()),
                      'z_q_to_c': float((od[0] - nd[:, 0].mean()) / nd[:, 0].std(ddof=1)) if nd[:, 0].std() > 0 else 0.0,
                      'z_c_to_q': float((od[1] - nd[:, 1].mean()) / nd[:, 1].std(ddof=1)) if nd[:, 1].std() > 0 else 0.0}
        out['omni'] = {'G2': og, 'null_mean': float(ng.mean()), 'z': float((og - ng.mean()) / ng.std(ddof=1)),
                       'p_two_sided_upper': float((1 + (ng >= og).sum()) / (R + 1))}
    return out


# ------------------------------------------------------------------ within-line yardstick (C549-type, descriptive)
def within_line_switch(paras, lang, rng, R=500):
    """Share of strictly adjacent within-line lane pairs (both words lane words) that switch family, against a
    within-line word shuffle (words 2..L; word 1 kept). -> (share, null share, excess points)."""
    lines = []
    for p in paras:
        if p['lang'] != lang or len(p['lines']) - 1 < 3:
            continue
        for ws in p['lines'][1:]:
            lines.append([fam(w) for w in ws])

    def share(ls):
        s = n = 0
        for f in ls:
            for a, b in zip(f, f[1:]):
                if a and b:
                    n += 1
                    s += a != b
        return s, n
    s, n = share(lines)
    nul = []
    for _ in range(R):
        sh = []
        for f in lines:
            g = list(f)
            body = g[1:]
            rng.shuffle(body)
            sh.append([g[0]] + body)
        nul.append(share(sh)[0])
    nul = np.array(nul)
    return {'switch': s, 'pairs': n, 'share': s / n, 'null_share': float(nul.mean() / n),
            'excess_points': float(100 * (s - nul.mean()) / n), 'z': float((s - nul.mean()) / nul.std(ddof=1))}


# ------------------------------------------------------------------ plants and controls (calibration only)
def plant_switch(A, beta, rng, sweeps=30):
    """A carry-over plant: start from a null draw of X (B's own association is not used), then Metropolis swaps of
    X between two pairs in the same stratum with weight exp(beta * SW). Keeps every margin the null keeps."""
    X = perm_X(A['X'], A['stratum'], rng)
    Y, st = A['Y'], A['stratum']
    m = np.flatnonzero(X >= 0)
    by = {}
    for i in m:
        by.setdefault(int(st[i]), []).append(int(i))
    groups = [np.array(v) for v in by.values() if len(v) >= 2]
    if not groups:
        return X
    sizes = np.array([len(g) for g in groups], float)
    pg = sizes / sizes.sum()
    n_prop = int(sweeps * m.size)
    gi = rng.choice(len(groups), size=n_prop, p=pg)
    u = rng.random(n_prop)
    for t in range(n_prop):
        g = groups[gi[t]]
        a, b = g[rng.integers(len(g))], g[rng.integers(len(g))]
        if X[a] == X[b]:
            continue

        def contrib(i, xi):
            return int(Y[i] >= 0 and xi != Y[i])
        d = contrib(a, X[b]) + contrib(b, X[a]) - contrib(a, X[a]) - contrib(b, X[b])
        if d >= 0 or u[t] < np.exp(beta * d):
            X[a], X[b] = X[b], X[a]
    return X


def control_palette(paras, lang, rng):
    """Size control: inside each paragraph, the bodies (words 2..L) of lines 2..n are shuffled among the lines; word 1
    stays. Keeps paragraph palettes and the start sequence; destroys any carry-over from a line's end to the next
    start."""
    out = []
    for p in paras:
        q = dict(p)
        if p['lang'] == lang and len(p['lines']) - 1 >= 3:
            body = p['lines'][1:]
            tails = [ws[1:] for ws in body]
            perm = rng.permutation(len(tails))
            q['lines'] = [p['lines'][0]] + [[ws[0]] + tails[j] if ws else [] for ws, j in zip(body, perm)]
        out.append(q)
    return out


def control_drift(paras, lang, rng):
    """Size control: as control_palette, but bodies move only between neighbouring lines (each body swaps with the
    next line's body with probability 1/2, left to right), which keeps slow drift through the paragraph."""
    out = []
    for p in paras:
        q = dict(p)
        if p['lang'] == lang and len(p['lines']) - 1 >= 3:
            body = [list(ws) for ws in p['lines'][1:]]
            tails = [ws[1:] for ws in body]
            for i in range(len(tails) - 1):
                if rng.random() < 0.5:
                    tails[i], tails[i + 1] = tails[i + 1], tails[i]
            q['lines'] = [p['lines'][0]] + [[ws[0]] + t if ws else [] for ws, t in zip(body, tails)]
        out.append(q)
    return out
