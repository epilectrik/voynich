"""PHASE_823 engine (PRE_REGISTRATION v0.1, sections 3-4): corpora -> within-line pair tables -> R and R_xv under
stratified re-pairing nulls, on the raw and coarse scales, per window or per full corpus.

A corpus is a dict: lines (list of lists of unit-tuples, or None for a blocker), page (per line), ltype (per line,
1 = paragraph-first / page-first). Pairs are formed only between adjacent non-blocker tokens of one line.
No function here reads B or any text by itself; loaders take explicit arguments and are called by pilot/run scripts.
Determinism: every random draw comes from numpy Generators passed in by the caller.
"""
from __future__ import annotations

import json
import math
import re
import unicodedata
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PH = HERE.parent
ROOT = PH.parents[1]
GLYPH_RE = re.compile(r'c[tkpf]h|[cs]h|i+[nrlm]|.')
FILLER = '\x00FILLER'
LOG2 = 1.0 / math.log(2.0)
LEVELS = ('S1', 'S2', 'S3', 'S4')
N_SPLITS = 20
TOP_F1C = 5
TOP_COARSE = 11
PSEUDO_PAGE = 270


# ================================================================================================ units
def units_glyph(w):
    return tuple(GLYPH_RE.findall(w))


def units_eva(w):
    return tuple(w)


ORTH_MAP = {'v': 'u', 'j': 'i', 'ſ': 's'}


def units_nl(w, orth=False, strip_diacritics=False):
    """Letters after NFC + casefold; non-letters removed. orth: u/v, i/j, long s merged, abbreviation marks (Mn and
    U+A770-U+A7FF) removed. strip_diacritics: NFD, combining marks removed."""
    s = unicodedata.normalize('NFC', w).casefold()
    if strip_diacritics or orth:
        s = unicodedata.normalize('NFD', s)
        s = ''.join(ch for ch in s if unicodedata.category(ch) != 'Mn')
        s = unicodedata.normalize('NFC', s)
    if orth:
        s = ''.join(ORTH_MAP.get(ch, ch) for ch in s if not ('ꝰ' <= ch <= 'ꟿ'))
    return tuple(ch for ch in s if unicodedata.category(ch).startswith('L'))


# ================================================================================================ corpora
def corpus_from_lines(raw_lines, page, ltype, unit_fn):
    """raw_lines: list of lists of str/None. A token whose units are empty becomes a blocker."""
    lines = []
    for ln in raw_lines:
        out = []
        for w in ln:
            if w is None or w == FILLER:
                out.append(None)
                continue
            u = unit_fn(w)
            out.append(u if u else None)
        lines.append(out)
    return {'lines': lines, 'page': list(page), 'ltype': [int(x) for x in ltype], 'n_lines': len(lines)}


def b_primary_raw():
    """Currier B, H, P placement; lines by line_key in line_seq order; uncertain tokens are blockers."""
    import sys
    sys.path.insert(0, str(ROOT))
    from scripts.voynich import Transcript
    tx = Transcript()
    lines, meta, order = {}, {}, {}
    for t in tx.currier_b(exclude_uncertain=False):
        if not (t.placement and t.placement.startswith('P')):
            continue
        w = t.word.strip()
        if not w:
            continue
        k = t.line_key
        if k not in lines:
            lines[k], meta[k], order[k] = [], (t.folio, bool(t.par_initial)), t.line_seq
        lines[k].append(None if (t.is_uncertain or '*' in w) else w)
    keys = sorted(lines, key=lambda k: order[k])
    return {'lines': [lines[k] for k in keys], 'page': [meta[k][0] for k in keys],
            'ltype': [meta[k][1] for k in keys], 'keys': keys}


def currier_a_raw():
    import sys
    sys.path.insert(0, str(ROOT))
    from scripts.voynich import Transcript
    tx = Transcript()
    lines, meta, order = {}, {}, {}
    for t in tx.currier_a(exclude_uncertain=False):
        if not (t.placement and t.placement.startswith('P')):
            continue
        w = t.word.strip()
        if not w:
            continue
        k = t.line_key
        if k not in lines:
            lines[k], meta[k], order[k] = [], (t.folio, bool(t.par_initial)), t.line_seq
        lines[k].append(None if (t.is_uncertain or '*' in w) else w)
    keys = sorted(lines, key=lambda k: order[k])
    return {'lines': [lines[k] for k in keys], 'page': [meta[k][0] for k in keys],
            'ltype': [meta[k][1] for k in keys], 'keys': keys}


def nl_raw(built, retain_fn):
    """Built JSON -> retained lines (PHASE_821 rule via retain_fn, applied to a copy in which filler tokens are replaced
    by the FILLER sentinel so that retention is unchanged), builder pages split into pseudo-pages of >= 270 tokens
    cut at line ends (a remainder < 135 tokens joins the previous block); line type = first retained line of a builder
    page. Returns raw dict and the retain counts."""
    b2 = {k: v for k, v in built.items() if k != 'pages'}
    pages = []
    for pg in built['pages']:
        nl = []
        for ln in pg['lines']:
            toks = list(ln['tokens'])
            for i in ln.get('filler_idx') or []:
                if 0 <= i < len(toks) and toks[i] is not None:
                    toks[i] = FILLER
            nl.append({**ln, 'tokens': toks})
        pages.append({'page': pg['page'], 'lines': nl})
    b2['pages'] = pages
    kept, counts = retain_fn(b2)
    lines, page, ltype = [], [], []
    for pid, lns in kept:
        blocks, cur, ntok = [], [], 0
        for ln in lns:
            cur.append(ln)
            ntok += sum(t is not None and t != FILLER for t in ln)
            if ntok >= PSEUDO_PAGE:
                blocks.append(cur)
                cur, ntok = [], 0
        if cur:
            if blocks and ntok < PSEUDO_PAGE // 2:
                blocks[-1].extend(cur)
            else:
                blocks.append(cur)
        first = True
        for bi, blk in enumerate(blocks):
            for ln in blk:
                lines.append(ln)
                page.append(f'{pid}#{bi}')
                ltype.append(first)
                first = False
    return {'lines': lines, 'page': page, 'ltype': ltype}, counts


# ================================================================================================ pair table
def pair_table(corpus):
    """Within-line adjacent pairs, in corpus order. Unit symbols are coded per corpus; '#' marks a one-unit word's L2."""
    usym = {'#': 0}
    tsym = {}

    def u(x):
        if x not in usym:
            usym[x] = len(usym)
        return usym[x]

    def ty(w):
        if w not in tsym:
            tsym[w] = len(tsym)
        return tsym[w]

    cols = {k: [] for k in ('L1', 'L2', 'F1n', 'F2n', 'F1t', 'zone', 'ltype', 'page', 'pred', 'succ', 'lenT', 'line',
                            'linefirst')}
    pages = {}
    for li, ln in enumerate(corpus['lines']):
        n = len(ln)
        pg = pages.setdefault(corpus['page'][li], len(pages))
        first_in_line = True
        for p in range(n - 1):
            a, b = ln[p], ln[p + 1]
            if a is None or b is None:
                continue
            cols['L1'].append(u(a[-1]))
            cols['L2'].append(u(a[-2]) if len(a) >= 2 else 0)
            cols['F1n'].append(u(b[0]))
            cols['F2n'].append(u(b[:2]))
            cols['F1t'].append(u(a[0]))
            cols['zone'].append(0 if p == 0 else (2 if p + 1 == n - 1 else 1))
            cols['ltype'].append(int(corpus['ltype'][li]))
            cols['page'].append(pg)
            cols['pred'].append(ty(a))
            cols['succ'].append(ty(b))
            cols['lenT'].append(len(a))
            cols['line'].append(li)
            cols['linefirst'].append(first_in_line)
            first_in_line = False
    T = {k: np.asarray(v, dtype=np.int64) for k, v in cols.items()}
    T['linefirst'] = T['linefirst'].astype(bool)
    T['n'] = len(T['L1'])
    T['usym'] = usym
    T['tsym'] = tsym
    return T


def take(T, idx):
    out = {k: (v[idx] if isinstance(v, np.ndarray) else v) for k, v in T.items()}
    out['n'] = len(idx)
    return out


def window_starts(T, N):
    starts = np.nonzero(T['linefirst'])[0]
    return starts[starts + N <= T['n']]


# ================================================================================================ helpers
def dense(x):
    _, inv = np.unique(x, return_inverse=True)
    return inv.astype(np.int64), int(inv.max()) + 1 if len(inv) else 0


def topk_map(x, k, ref=None):
    """Map values of x to 0..k-1 by frequency rank in ref (ties by first occurrence), others to k."""
    ref = x if ref is None else ref
    c = Counter(ref.tolist())
    first = {}
    for i, v in enumerate(ref.tolist()):
        first.setdefault(v, i)
    top = sorted(c, key=lambda v: (-c[v], first[v]))[:k]
    m = {v: i for i, v in enumerate(top)}
    return np.fromiter((m.get(v, k) for v in x.tolist()), dtype=np.int64, count=len(x))


def strata(T, level, f1c=None):
    # pilot amendment A1: t's FULL first unit (top-5 + OTHER leaked start->start dependence on G-EDGE2: devcheck823_f1c)
    f1c = dense(T['F1t'])[0] if f1c is None else f1c
    cols = [T['L1'], f1c]
    if level in ('S2', 'S3', 'S4'):
        cols.append(T['zone'])
    if level in ('S3', 'S4'):
        cols.append(T['ltype'])
    if level == 'S4':
        cols.append(T['page'])
    st = np.zeros(T['n'], dtype=np.int64)
    for c in cols:
        d, m = dense(c)
        st = st * max(m, 1) + d
    return dense(st)[0]


def entropy_rows(codes, ncell, chunk=None):
    """Plug-in entropy (bits) of each row of an int code matrix (rows x n)."""
    codes = np.atleast_2d(codes)
    K, n = codes.shape
    chunk = chunk or max(1, int(2e7 // max(ncell, 1)))
    out = np.empty(K)
    for s in range(0, K, chunk):
        blk = codes[s:s + chunk]
        k = blk.shape[0]
        cnt = np.bincount((blk + (np.arange(k) * ncell)[:, None]).ravel(), minlength=k * ncell).reshape(k, ncell)
        with np.errstate(divide='ignore', invalid='ignore'):
            t = np.where(cnt > 0, cnt * np.log(cnt), 0.0).sum(1)
        out[s:s + k] = (math.log(n) - t / n) * LOG2
    return out


def entropy(x, ncell):
    return float(entropy_rows(x[None, :], ncell)[0])


def repairings(st, K, rng):
    """K stratified re-pairings: returns (base, perm) with successor of pair base[j] := successor of pair perm[k, j].
    perm rows are sorted by stratum, random within stratum; base is the stable stratum order."""
    n = len(st)
    base = np.argsort(st, kind='stable')
    keys = st[None, :].astype(np.float64) + rng.random((K, n))
    perm = np.argsort(keys, axis=1)
    assert np.array_equal(st[perm[0]], st[base]) and (st[perm] == st[base][None, :]).all()
    return base, perm


def apply_perm(x, base, perm):
    out = np.empty(perm.shape, dtype=x.dtype)
    out[:, base] = x[perm]
    return out


# ================================================================================================ statistics
def r_stat(L1, L2, F, Fnull):
    """R from observed F and null successor matrix Fnull (K x n). Returns dict."""
    a, na = dense(L1)
    b, nb = dense(L2)
    fall, nf = dense(np.concatenate([F, Fnull.ravel()]))
    f = fall[:len(F)]
    fn = fall[len(F):].reshape(Fnull.shape)
    h_ab = entropy(a * nb + b, na * nb)
    h_af = entropy(a * nf + f, na * nf)
    h_a = entropy(a, na)
    h_abf = entropy((a * nb + b) * nf + f, na * nb * nf)
    h_abf_null = entropy_rows((a * nb + b)[None, :] * nf + fn, na * nb * nf)
    # margin assertion: (L1, F) multiset preserved in every null row
    ref = np.bincount(a * nf + f, minlength=na * nf)
    K = fn.shape[0]
    chk = np.bincount((a[None, :] * nf + fn + (np.arange(K) * na * nf)[:, None]).ravel(),
                      minlength=K * na * nf).reshape(K, na * nf)
    assert (chk == ref[None, :]).all(), 'null broke the (L1, F) margin'
    cmi = h_ab + h_af - h_a - h_abf
    cmi_null = h_ab + h_af - h_a - h_abf_null
    R = float(cmi_null.mean() * -1 + cmi)
    hfl1 = h_af - h_a
    return {'cmi': float(cmi), 'null_mean': float(cmi_null.mean()), 'null_sd': float(cmi_null.std(ddof=1)),
            'R': R, 'Rn': R / hfl1 if hfl1 > 0 else float('nan'), 'H_F_given_L1': hfl1,
            'p': float((1 + (cmi_null >= cmi - 1e-12).sum()) / (1 + K))}


def vocab_splits(pred, rng, n_splits=N_SPLITS):
    """Frequency-balanced random halves of the predecessor types: list of boolean masks over pairs (True = half A)."""
    c = np.bincount(pred)
    types = np.nonzero(c)[0]
    out = []
    for _ in range(n_splits):
        key = rng.random(len(types))
        order = types[np.lexsort((key, -c[types]))]
        inA = np.zeros(c.shape[0], dtype=bool)
        coins = rng.random(len(order) // 2 + 1) < 0.5
        for i in range(0, len(order), 2):
            pair = order[i:i + 2]
            if len(pair) == 2:
                inA[pair[0] if coins[i // 2] else pair[1]] = True
            else:
                inA[pair[0]] = coins[i // 2]
        out.append(inA[pred])
    return out


def rxv_rows(L1, L2, Fmat, masks, chunk=100):
    """Cross-vocabulary transfer of the ending departure table (PRE_REGISTRATION v0.2, 4.2), for each row of Fmat.
    For a split (mask = predecessor in half A), per half X: D_X(l1,l2,f) = c_X(l1,l2,f) - c_X(l1,l2) c_X(l1,f) / c_X(l1);
    r = sum D_A D_B / sqrt(sum D_A^2 sum D_B^2) over all (l1, l2, f) cells. Returns the mean r over splits per row."""
    a, na = dense(L1)
    b, nb = dense(L2)
    Fmat = np.atleast_2d(Fmat)
    fall, nf = dense(Fmat.ravel())
    Fall = fall.reshape(Fmat.shape)
    out = np.zeros(Fall.shape[0])
    for s0 in range(0, Fall.shape[0], chunk):
        F = Fall[s0:s0 + chunk]
        K = F.shape[0]
        rows = np.arange(K)[:, None]
        acc = np.zeros(K)
        for m in masks:
            D = []
            for X in (m, ~m):
                aX, bX, FX = a[X], b[X], F[:, X]
                c3 = np.bincount(((aX * nb + bX)[None, :] * nf + FX + rows * (na * nb * nf)).ravel(),
                                 minlength=K * na * nb * nf).reshape(K, na, nb, nf).astype(float)
                c1f = np.bincount((aX[None, :] * nf + FX + rows * (na * nf)).ravel(),
                                  minlength=K * na * nf).reshape(K, na, nf).astype(float)
                c12 = np.bincount(aX * nb + bX, minlength=na * nb).reshape(na, nb).astype(float)
                c1 = np.bincount(aX, minlength=na).astype(float)
                q = np.divide(c1f, c1[None, :, None], out=np.zeros_like(c1f), where=c1[None, :, None] > 0)
                D.append(c3 - c12[None, :, :, None] * q[:, :, None, :])
            num = (D[0] * D[1]).sum((1, 2, 3))
            den = np.sqrt((D[0] ** 2).sum((1, 2, 3)) * (D[1] ** 2).sum((1, 2, 3)))
            acc += np.divide(num, den, out=np.zeros_like(num), where=den > 0)
        out[s0:s0 + K] = acc / max(len(masks), 1)
    return out


def coarse_maps(T):
    """Per-corpus coarse maps for L2 and F1n (top-11 + OTHER), built on the corpus's own pairs."""
    return {'L2': topk_map(T['L2'], TOP_COARSE), 'F1n': topk_map(T['F1n'], TOP_COARSE)}


def stats_block(T, level, K, rng, coarse=None, do_xv=True, n_splits=N_SPLITS, target='F1n'):
    """R, Rn, R_xv on raw and (if coarse given: arrays aligned with T) coarse scale, one shared set of re-pairings."""
    st = strata(T, level)
    base, perm = repairings(st, K, rng)
    F = T[target]
    Fnull = apply_perm(F, base, perm)
    out = {'n_pairs': int(T['n']), 'n_strata': int(st.max()) + 1, 'singleton_share': float(
        (np.bincount(st) == 1).sum() / T['n'])}
    r = r_stat(T['L1'], T['L2'], F, Fnull)
    out.update({k: r[k] for k in ('R', 'Rn', 'p', 'cmi', 'null_mean', 'null_sd', 'H_F_given_L1')})
    masks = vocab_splits(T['pred'], rng, n_splits) if do_xv else None
    if do_xv:
        g = rxv_rows(T['L1'], T['L2'], np.vstack([F[None, :], Fnull]), masks)
        out['Rxv_raw'] = float(g[0])
        out['Rxv'] = float(g[0] - g[1:].mean())
        out['Rxv_p'] = float((1 + (g[1:] >= g[0] - 1e-12).sum()) / (1 + K))
        out['Rxv_null_sd'] = float(g[1:].std(ddof=1))
    if coarse is not None:
        L2c, Fc = coarse['L2'], coarse['F1n']
        Fcn = apply_perm(Fc, base, perm)
        rc = r_stat(T['L1'], L2c, Fc, Fcn)
        out.update({'R_coarse': rc['R'], 'Rn_coarse': rc['Rn'], 'p_coarse': rc['p']})
        if do_xv:
            gc = rxv_rows(T['L1'], L2c, np.vstack([Fc[None, :], Fcn]), masks)
            out['Rxv_coarse'] = float(gc[0] - gc[1:].mean())
            out['Rxv_coarse_p'] = float((1 + (gc[1:] >= gc[0] - 1e-12).sum()) / (1 + K))
    return out


def subset(T, coarse, mask):
    idx = np.nonzero(mask)[0]
    Ts = take(T, idx)
    cs = {k: v[idx] for k, v in coarse.items()} if coarse is not None else None
    return Ts, cs


def x30_mask(T, k=30):
    c = Counter(T['pred'].tolist()) + Counter(T['succ'].tolist())
    # frequency of types as tokens in the window: count each token occurrence once per role is close; use pred+succ
    top = {t for t, _ in c.most_common(k)}
    return np.array([(p not in top) and (s not in top) for p, s in zip(T['pred'].tolist(), T['succ'].tolist())])


def window_stats(Tw, cw, level, K, rng, variants=('base',), do_xv=True):
    res = {}
    if 'base' in variants:
        res['base'] = stats_block(Tw, level, K, rng, cw, do_xv)
    if 'len3' in variants:
        Ts, cs = subset(Tw, cw, Tw['lenT'] >= 3)
        res['len3'] = stats_block(Ts, level, K, rng, cs, False)
    if 'x30' in variants:
        Ts, cs = subset(Tw, cw, x30_mask(Tw))
        res['x30'] = stats_block(Ts, level, K, rng, cs, False)
    return res


# ================================================================================================ independent check
def cmi_reference(L1, L2, F):
    """Second implementation: conditional MI by explicit counting over tuples (bits)."""
    n = len(L1)
    c3 = Counter(zip(L1.tolist(), L2.tolist(), F.tolist()))
    c12 = Counter(zip(L1.tolist(), L2.tolist()))
    c1f = Counter(zip(L1.tolist(), F.tolist()))
    c1 = Counter(L1.tolist())
    s = 0.0
    for (a, b, f), k in c3.items():
        s += k / n * math.log(k * c1[a] / (c12[(a, b)] * c1f[(a, f)]))
    return s * LOG2


def null_reference(L1, L2, F, st, K, rng):
    """Second implementation of the null: per-stratum loop with rng.permutation."""
    groups = {}
    for i, s in enumerate(st.tolist()):
        groups.setdefault(s, []).append(i)
    vals = []
    for _ in range(K):
        Fp = F.copy()
        for idx in groups.values():
            if len(idx) > 1:
                ii = np.asarray(idx)
                Fp[ii] = F[ii[rng.permutation(len(ii))]]
        vals.append(cmi_reference(L1, L2, Fp))
    return np.asarray(vals)


def rxv_reference(L1, L2, F, mask):
    """Second implementation of one split's departure-table correlation, by dict counting."""
    out = []
    tabs = []
    for X in (mask, ~mask):
        c3 = Counter(zip(L1[X].tolist(), L2[X].tolist(), F[X].tolist()))
        c12 = Counter(zip(L1[X].tolist(), L2[X].tolist()))
        c1f = Counter(zip(L1[X].tolist(), F[X].tolist()))
        c1 = Counter(L1[X].tolist())
        tabs.append((c3, c12, c1f, c1))
    l1s, l2s, fs = sorted(set(L1.tolist())), sorted(set(L2.tolist())), sorted(set(F.tolist()))
    num = sa = sb = 0.0
    for x in l1s:
        for y in l2s:
            for f in fs:
                d = []
                for c3, c12, c1f, c1 in tabs:
                    e = c12[(x, y)] * c1f[(x, f)] / c1[x] if c1[x] else 0.0
                    d.append(c3[(x, y, f)] - e)
                num += d[0] * d[1]
                sa += d[0] ** 2
                sb += d[1] ** 2
    return num / math.sqrt(sa * sb) if sa * sb > 0 else 0.0
