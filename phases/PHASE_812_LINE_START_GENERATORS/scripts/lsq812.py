#!/usr/bin/env python3
"""PHASE_812 library: do the project's rival generators reproduce PHASE_811's line-start dependence?

Every corpus (Currier B itself, each generated member, each calibration plant) is laid on ONE skeleton: Currier B,
H track, P placement, uncertain words as blockers, paragraph-first flags (grille778.skeleton(), as PHASE_786's
controls). Line i of a member is B's line i (asserted: same line count, same line lengths, same blocker positions).
Paragraphs start at the paragraph-first flag or a new folio (ctl786.on_skeleton's rule). Paragraphs that contain one
of the 11 skeleton lines that merge two transcript lines (line ids reused across placements) are dropped from every
corpus. Where B's line starts with a blocker, the member's first word is blanked (redundant: every generator keeps
blockers in place; audit D12).

Statistics are PHASE_811's (lsq811) under its null N (readable interior lines permuted inside the paragraph, keeping
its count of same-start pairs), on interior start sequences (lines 4 to n-1, paragraphs with at least 7 lines).
Codings (audit D1):
  FK   primary: each corpus's TOP_K (10) most frequent interior start glyphs, the rest pooled into OTHER (K = 11 for
       every corpus; B's coding is the same as PHASE_811's)
  R15  record: PHASE_811's rule (glyphs with fewer than 15 interior starts pooled), K varies by corpus
Per coding: G2, ASYM, ASYM_TRIM, G2L2, and X_* (independence G2, diagonal included, between the first glyph of one
position of line N and one position of line N+1, same N draws; a glyph never seen at an interior start goes to OTHER).
FK only: G2 and ASYM under N_B4 (blocks of at most 4 lines; separate draws). Also SAME_RATIO (ls788.exact_parts).
Nothing here is run at import.
"""
from __future__ import annotations

import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PH = HERE.parents[1]
ROOT = PH.parent
for _p in (PH / 'PHASE_811_LINE_START_SEQUENCE' / 'scripts', PH / 'PHASE_786_LINE_START_AVOIDANCE' / 'scripts'):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import lsq811 as Q  # noqa: E402
import ctl786 as K  # noqa: E402

L6, L8 = Q.L6, Q.L8

TOP_K = 10
ALPHA = 0.01
BAND = (0.05, 0.95)
MAX_SKIP_SHARE = 0.05
RETRY_PROPOSALS = 20_000_000
NULL_LIKE = ('naibbe', 'minimal_device', 'grille:' + K.GRILLE[0], 'grille:' + K.GRILLE[1], 'grille:' + K.GRILLE[3])
ENSEMBLES = ('timm', 'naibbe', 'minimal_device') + tuple('grille:' + g for g in K.GRILLE)
# 'timm_aligned' (TimmAligned below) was dropped before the lock (confirmation pass E5): its same-start excess
# stalls the exact null sampler, and its exact copies fall on the diagonal, which the design removes.
LABEL = {'timm': 'Timm & Schinner self-citation port (C2077 locked fit, naibbe_harness.Timm)',
         'timm_aligned': 'Timm port, aligned copying from the line above (stress variant, not a published form)',
         'naibbe': 'Naibbe GV1, P-REC plaintext, stream layout, noise-free (C2080)',
         'minimal_device': 'Minimal device R2L (C2097)',
         'grille:' + K.GRILLE[0]: 'Grille EXTENDED, continue (not excluded, C2096)',
         'grille:' + K.GRILLE[1]: 'Grille STEELMAN chain, continue (not excluded, C2096)',
         'grille:' + K.GRILLE[2]: 'Grille PUBLISHED, line reset (excluded, C2096)',
         'grille:' + K.GRILLE[3]: 'Grille EXTENDED, line reset'}
BASE = ('G2', 'ASYM', 'ASYM_TRIM', 'G2L2', 'X_S_S', 'X_S_W2', 'X_W2_S', 'X_L_S', 'X_ROW_S')
STATS = tuple(f'{s}_FK' for s in BASE) + tuple(f'{s}_R15' for s in BASE) + ('G2_B4', 'ASYM_B4')
QUALIFIERS = {'confinement': ('X_S_W2_FK', 'X_W2_S_FK', 'X_L_S_FK', 'X_ROW_S_FK'), 'lag 2': ('G2L2_FK',),
              'N_B4': ('G2_B4', 'ASYM_B4'), 'interior ends': ('ASYM_TRIM_FK',)}


# ------------------------------------------------------------------ skeleton, paragraphs, members
def skeleton():
    return K.skeleton()


def merged_flags(sk):
    """True for skeleton lines whose (folio, line) key holds more than one transcript line (line_key)."""
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from scripts.voynich import Transcript
    m = defaultdict(set)
    for t in Transcript().currier_b(exclude_uncertain=False):
        if t.placement and t.placement.startswith('P') and t.word.strip():
            m[(t.folio, t.line)].add(t.line_key)
    return np.array([len(m[k]) > 1 for k in sk['keys']], dtype=bool)


def paragraphs(sk, lines, merged):
    """Lines in skeleton order -> Currier B paragraphs (dicts with 'page', 'lang', 'lines'); words None -> ''."""
    assert len(lines) == len(sk['lines']), (len(lines), len(sk['lines']))
    out, cur, fol, bad = [], None, None, False
    for i, ws in enumerate(lines):
        if sk['par_initial'][i] or sk['folio'][i] != fol or cur is None:
            if cur is not None and not bad:
                out.append(cur)
            cur, fol, bad = {'page': sk['folio'][i], 'lang': 'B', 'lines': []}, sk['folio'][i], False
        ws = ['' if w is None else w for w in ws]
        if sk['lines'][i] and sk['lines'][i][0] is None and ws:
            ws[0] = ''
        bad = bad or bool(merged[i])
        cur['lines'].append(ws)
    if cur is not None and not bad:
        out.append(cur)
    return out


def check_alignment(sk, lines, name):
    """Raw generator output must have the skeleton's line count, line lengths and blocker positions (audit D9)."""
    assert len(lines) == len(sk['lines']), (name, 'line count', len(lines), len(sk['lines']))
    for i, (a, b) in enumerate(zip(lines, sk['lines'])):
        assert len(a) == len(b), (name, 'line length', i, len(a), len(b))
        assert all((x is None) == (y is None) for x, y in zip(a, b)), (name, 'blockers', i)


class TimmAligned:
    """The naibbe_harness.Timm port with one change: a word copied from the line above is the word at the same
    readable position (clipped to the line's length) instead of a uniformly chosen one. Every other step and parameter
    is the port's (C2077 locked fit). A stress variant for vertical copying; not a published or fitted form."""

    def __init__(self, B, folios):
        import naibbe_harness as H
        self.T = H.Timm(B, folios)

    def generate(self, B, rng):
        T = self.T
        q, w_above, p_exact, p_sub, p_ins, p_second, p_edge, p_far = T.params
        p_del = max(0.0, 1.0 - p_sub - p_ins)
        out = [None] * len(B)
        for f, lis in T.by_folio.items():
            first = B[lis[0]]
            out[lis[0]] = list(first)
            stream = [w for w in first if w is not None]
            above = [w for w in first if w is not None]
            for li in lis[1:]:
                cur, j = [], 0
                for slot in B[li]:
                    if slot is None:
                        cur.append(None)
                        continue
                    r = rng.random()
                    if above and r < w_above:
                        src = above[min(j, len(above) - 1)]
                    elif r < w_above + p_far and stream:
                        src = stream[int(rng.integers(0, len(stream)))]
                    elif stream:
                        d = max(1, int(rng.geometric(1.0 - q)))
                        src = stream[-min(d, len(stream))]
                    else:
                        src = slot
                    w = src
                    if rng.random() >= p_exact:
                        w = T._mutate(w, p_sub, p_ins, p_del, p_edge, rng)
                        if rng.random() < p_second:
                            w = T._mutate(w, p_sub, p_ins, p_del, p_edge, rng)
                    cur.append(w)
                    stream.append(w)
                    j += 1
                out[li] = cur
                above = [w for w in cur if w is not None]
        return out


def raw_member(sk, name, seed, state={}):
    """One generated member as raw lines aligned with the skeleton. The calls are ctl786's (PHASE_786), taken before
    its on_skeleton step so that the alignment can be checked (on_skeleton truncates)."""
    if name == 'timm':
        import naibbe_harness as H
        lines = H.Timm(sk['lines'], sk['folio']).generate(sk['lines'], np.random.default_rng(seed))
    elif name == 'timm_aligned':
        lines = TimmAligned(sk['lines'], sk['folio']).generate(sk['lines'], np.random.default_rng(seed))
    elif name == 'naibbe':
        import naibbe_harness as H
        if 'nb' not in state:
            m = H.load_version('GV1')
            state['nb'] = (m, H.plaintext('P-REC', m))
        m, pt = state['nb']
        toks, _ = H.gen_stream(m, pt, seed, sk['n_certain'], False)
        lines = H.pour(toks, sk['lines'])
    elif name == 'minimal_device':
        K._add(PH / 'PHASE_779_MINIMAL_DEVICE' / 'scripts')
        import mind779 as M
        if 'md' not in state:
            fid = json.load(open(PH / 'PHASE_779_MINIMAL_DEVICE' / 'results' / 'fidelity779.json', encoding='utf-8'))
            msk = M.skeleton()
            state['md'] = (msk, M.spec_tables(msk, kappa=fid.get('kappa_selected', 0.5), kz=M.KZ))
        msk, T = state['md']
        lines = M.generate_mh(msk, T, rung='R2', stock='L', rng=np.random.default_rng(seed), sweeps=10, init='seq')
        lines = lines[0] if isinstance(lines, tuple) else lines
    elif name.startswith('grille:'):
        import grille778 as X
        if 'gv' not in state:
            state['gv'] = {v['name']: v for v in K.grille_variants()}
        v = state['gv'][name.split(':', 1)[1]]
        parser = v['cfg']['parser']
        if ('inv', parser) not in state:
            state[('inv', parser)] = X.inventory(sk, parser)
        lines, _ = X.generate(sk, state[('inv', parser)], {**v['family'], **v['cfg']}, np.random.default_rng(seed))
    else:
        raise KeyError(name)
    lines = [list(ws) for ws in lines]
    check_alignment(sk, lines, name)
    return lines


def lines_hash(lines):
    return hashlib.sha256(json.dumps(lines).encode('utf-8')).hexdigest()[:16]


# ------------------------------------------------------------------ corpus and statistics
def recode(d, k=TOP_K):
    """A copy of an lsq811 corpus dict whose table coding keeps the k most frequent interior start glyphs."""
    lab = np.concatenate(d['seqs'])
    cnt = np.bincount(lab[lab >= 0], minlength=len(d['names']))
    keep = [int(g) for g in np.argsort(-cnt, kind='stable')[:k] if cnt[g] > 0]
    out = dict(d)
    out['tcode'] = {g: i for i, g in enumerate(keep)}
    out['other'] = len(keep)
    out['K'] = len(keep) + 1
    out['table_labels'] = [d['names'][g] for g in keep] + ['OTHER']
    return out


def build(paras):
    """PHASE_811's interior corpus, plus, for the same interior lines, the first glyph of word 2 and of the last word."""
    d = Q.interior_corpus(paras, 'B')
    ps = [p for p in paras if p['lang'] == 'B' and len(p['lines']) - 1 >= 3]
    lines = []
    for p in ps:
        body = p['lines'][1:]
        if len(body) - 3 < 3:
            continue
        lines.append(body[2:-1])
    assert [len(x) for x in lines] == [len(s) for s in d['seqs']]
    code = {v: k for k, v in d['names'].items()}
    extra = {}

    def first_unit(w):
        u = L6.eva_units(w) if w else []
        g = u[0] if u and u[0] != '@' else None
        if g is None:
            return -1
        if g in code:
            return code[g]
        return extra.setdefault(g, len(code) + len(extra))

    for s, ls in zip(d['seqs'], lines):          # the start codes must be lsq811's
        assert all(first_unit(ws[0] if ws else '') == c for c, ws in zip(s, ls))
    w2 = [np.array([first_unit(ws[1]) if len(ws) > 1 else -1 for ws in ls], dtype=np.int64) for ls in lines]
    wl = [np.array([first_unit(ws[-1]) if len(ws) > 1 else -1 for ws in ls], dtype=np.int64) for ls in lines]
    # words 2..n of every interior line: raw first-glyph codes (readable words only), for X_ROW_S (E4)
    rows = [[np.array([c for c in (first_unit(w) for w in ws[1:]) if c >= 0], dtype=np.int64) for ws in ls]
            for ls in lines]
    d['rows'] = rows
    return d, w2, wl


def g2_indep(A, B, d, lag=1):
    """Independence G2 (diagonal included) of the table code at line N in A against line N+lag in B."""
    n, K_ = A[0].shape[0], d['K']
    T = np.zeros(n * K_ * K_, dtype=np.int64)
    for X, Y in zip(A, B):
        if X.shape[1] <= lag:
            continue
        a, b = Q.to_table_codes(X, d)[:, :-lag], Q.to_table_codes(Y, d)[:, lag:]
        ok = (a >= 0) & (b >= 0)
        row = np.repeat(np.arange(n), a.shape[1]).reshape(a.shape)
        T += np.bincount(row[ok] * K_ * K_ + a[ok] * K_ + b[ok], minlength=n * K_ * K_)
    T = T.reshape(n, K_, K_).astype(float)
    r, c = T.sum(2, keepdims=True), T.sum(1, keepdims=True)
    M = r * c / np.maximum(T.sum((1, 2), keepdims=True), 1)
    with np.errstate(divide='ignore', invalid='ignore'):
        return 2 * np.sum(np.where(T > 0, T * np.log(T / np.where(M > 0, M, 1)), 0.0), axis=(1, 2))


def row_link(seqs, idx, d):
    """X_ROW_S (confirmation pass E4): independence G2, diagonal included, between the first glyph of every word
    2..n of line N (each word once) and the start of line N+1, for the observed order and every N draw."""
    K_ = d['K']
    n = idx[0].shape[0]
    T = np.zeros((n, K_, K_))
    for s, rows, ix in zip(seqs, d['rows'], idx):
        M = np.zeros((len(rows), K_))
        for i, r in enumerate(rows):
            if len(r):
                np.add.at(M[i], Q.to_table_codes(r, d), 1)
        st = Q.to_table_codes(s[None, :], d)[0]
        A = M[ix[:, :-1]]                                   # (n, m-1, K): line N's word glyphs
        b = st[ix[:, 1:]]                                   # (n, m-1): start of line N+1
        oh = np.zeros(b.shape + (K_,))
        ok = b >= 0
        oh[ok, b[ok]] = 1.0
        T += np.einsum('ntk,ntj->nkj', A, oh)
    r, c = T.sum(2, keepdims=True), T.sum(1, keepdims=True)
    Mx = r * c / np.maximum(T.sum((1, 2), keepdims=True), 1)
    with np.errstate(divide='ignore', invalid='ignore'):
        return 2 * np.sum(np.where(T > 0, T * np.log(T / np.where(Mx > 0, Mx, 1)), 0.0), axis=(1, 2))


def _stats(D, W2, WL, d, idx=None):
    T = Q.tables(D, d)
    st = {'G2': Q.g2_quasi(T, d['other']), 'ASYM': Q.asym(T)}
    trim = []
    for X in D:
        mk = np.ones((X.shape[0], X.shape[1] - 1), dtype=bool)
        mk[:, 0] = False
        mk[:, -1] = False
        trim.append(mk)
    st['ASYM_TRIM'] = Q.asym(Q.tables(D, d, masks=trim))
    st['G2L2'] = Q.g2_quasi(Q.tables(D, d, 2), d['other'])
    st['X_S_S'] = g2_indep(D, D, d)
    st['X_S_W2'] = g2_indep(D, W2, d)
    st['X_W2_S'] = g2_indep(W2, D, d)
    st['X_L_S'] = g2_indep(WL, D, d)
    st['X_ROW_S'] = row_link(d['seqs'], idx, d)
    return st, int(T[0].sum())


def measure(paras, rng, nnull, b4=True):
    """All statistics of one corpus. N draws first (lsq811.evaluate's RNG order, so the R15 G2/ASYM/ASYM_TRIM equal
    evaluate's), then N_B4 draws (FK only). Each statistic: lsq811._summ dict plus 'excess' (obs - null mean)."""
    d, w2, wl = build(paras)
    seqs = d['seqs']
    idx = Q.null_index(seqs, nnull, rng)
    idx = [np.vstack([np.arange(len(s))[None, :], i]) for s, i in zip(seqs, idx)]
    D = [s[i] for s, i in zip(seqs, idx)]
    W2 = [x[i] for x, i in zip(w2, idx)]
    WL = [x[i] for x, i in zip(wl, idx)]
    out = {}
    dfk = recode(d)
    for tag, dd in (('R15', d), ('FK', dfk)):
        st, pairs = _stats(D, W2, WL, dd, idx)
        for k, v in st.items():
            out[f'{k}_{tag}'] = Q._summ(v[0], v[1:])
    if b4:
        try:
            i4 = Q.null_index(seqs, nnull, rng, size=Q.BLOCK_ROBUST)
            D4 = [s[np.vstack([np.arange(len(s))[None, :], i])] for s, i in zip(seqs, i4)]
            T4 = Q.tables(D4, dfk)
            g4, a4 = Q.g2_quasi(T4, dfk['other']), Q.asym(T4)
            out['G2_B4'] = Q._summ(g4[0], g4[1:])
            out['ASYM_B4'] = Q._summ(a4[0], a4[1:])
        except Q.SlowSampler as err:
            out['B4_skipped'] = str(err)
    for k, v in list(out.items()):
        if isinstance(v, dict):
            v['excess'] = v['obs'] - v['null_mean']
    o, e = L8.exact_parts(seqs)
    out['meta'] = {'interiors': len(seqs), 'lines': int(sum(len(s) for s in seqs)), 'pairs': pairs,
                   'same_start': int(Q.same_counts([X[:1] for X in D])[0]),
                   'SAME_RATIO': float(o.sum() / e.sum()) if e.sum() > 0 else float('nan'),
                   'K_R15': int(d['K']), 'K_FK': int(dfk['K']), 'labels_FK': dfk['table_labels'],
                   'unreadable_starts': int(sum(int(np.sum(s < 0)) for s in seqs))}
    return out


def measure_retry(paras, seed_words, nnull):
    """measure() with PHASE_811's proposal cap; on SlowSampler, once more with RETRY_PROPOSALS and fresh draws
    (audit D7). Returns (result, status) with status 'ok', 'retried' or the error text."""
    try:
        return measure(paras, np.random.default_rng(list(seed_words)), nnull), 'ok'
    except Q.SlowSampler:
        old = Q.MAX_PROPOSALS
        Q.MAX_PROPOSALS = RETRY_PROPOSALS
        try:
            return measure(paras, np.random.default_rng(list(seed_words) + [1]), nnull), 'retried'
        except Q.SlowSampler as err:
            return None, f'skipped: {err}'
        finally:
            Q.MAX_PROPOSALS = old


# ------------------------------------------------------------------ placement and labels (PRE_REGISTRATION section 5)
def place(b, members):
    """B's value b against member values: ranks, two-sided rank p, side, quantiles. Non-finite members are counted
    in n_nonfinite and excluded from the ranks."""
    m = np.asarray(members, dtype=float)
    nonfinite = int(np.sum(~np.isfinite(m)))
    m = m[np.isfinite(m)]
    R = len(m)
    if R == 0:
        return {'R': 0, 'B': float(b), 'n_nonfinite': nonfinite}
    hi, lo = int(np.sum(m >= b)), int(np.sum(m <= b))
    q = np.quantile(m, (BAND[0], 0.5, BAND[1]))
    p2 = float(min(1.0, 2 * (min(hi, lo) + 1) / (R + 1)))
    return {'R': R, 'B': float(b), 'n_ge_B': hi, 'n_le_B': lo, 'p_two_sided': p2,
            'side': 'B above' if hi < lo else 'B below' if lo < hi else 'centre',
            'outside': p2 <= ALPHA, 'in_band': bool(q[0] <= b <= q[2]),
            'q05': float(q[0]), 'median': float(q[1]), 'q95': float(q[2]),
            'min': float(m.min()), 'max': float(m.max()), 'sd': float(m.std()), 'n_nonfinite': nonfinite}


def core_label(pg2, pas):
    """NOT REPRODUCED (B above / overshoot / mixed), REPRODUCED, TAIL (B high / B low / mixed)."""
    ps = (pg2, pas)
    if any(p['R'] == 0 for p in ps):
        return 'UNRESOLVED', 'no members'
    out = [p for p in ps if p['outside']]
    if out:
        sides = {p['side'] for p in out}
        return 'NOT REPRODUCED', ('B above' if sides == {'B above'} else 'overshoot' if sides == {'B below'} else 'mixed')
    if all(p['in_band'] for p in ps):
        return 'REPRODUCED', ''
    hi = [p['B'] > p['q95'] for p in ps]
    lo = [p['B'] < p['q05'] for p in ps]
    return 'TAIL', ('B high' if any(hi) and not any(lo) else 'B low' if any(lo) and not any(hi) else 'mixed')


def ensemble_label(bref, rows, n_total):
    """Full label of one ensemble from B's reference and the member rows (dicts stat -> z; None rows = skipped or
    error). Applies: the FK/R15 scale check (D1), the skip rules (D6, D7), the qualifiers (D5) and their sides."""
    ok = [r for r in rows if r is not None]
    n_bad = n_total - len(ok)
    pl = {k: place(bref[k]['z'], [r.get(k, np.nan) for r in ok]) for k in STATS if k in bref}
    fk = core_label(pl['G2_FK'], pl['ASYM_FK'])
    r15 = core_label(pl['G2_R15'], pl['ASYM_R15'])
    nonfinite = max(pl['G2_FK'].get('n_nonfinite', 0), pl['ASYM_FK'].get('n_nonfinite', 0))
    n_bad_all = n_bad + nonfinite
    final, why = fk[0], fk[1]
    notes = []
    if n_bad_all > MAX_SKIP_SHARE * n_total:
        final, why = 'UNRESOLVED', f'{n_bad_all} of {n_total} members skipped, failed or non-finite'
    else:
        if n_bad_all:
            for fill in (1e9, -1e9):           # every skip counted on one side, then the other (D7); finite, since
                                               # place() drops non-finite values
                g = place(bref['G2_FK']['z'], [r['G2_FK'] for r in ok] + [fill] * n_bad_all)
                a = place(bref['ASYM_FK']['z'], [r['ASYM_FK'] for r in ok] + [fill] * n_bad_all)
                if core_label(g, a)[0] != fk[0]:
                    final, why = 'UNRESOLVED', f'label depends on the {n_bad_all} skipped members'
        if final != 'UNRESOLVED' and r15[0] != fk[0]:
            notes.append(f'SCALE-DEPENDENT: R15 coding gives {r15[0]} {r15[1]}'.strip())
            final, why = 'TAIL', 'scale-dependent (FK ' + ' '.join(fk).strip() + '; R15 ' + ' '.join(r15).strip() + ')'
        # excess guard (added after cal812, before the lock): a z-based "B above" whose FK excess deviance (K = 11
        # for every corpus) lies inside the members' band on every statistic that was outside is read as scale-driven
        # E1: the guard fires if B's excess is inside the members' band in EITHER coding (FK or R15), on every
        # statistic on which B was outside on z (FK); E8: members are those with finite z on that statistic
        if final == 'NOT REPRODUCED' and fk[1] == 'B above' and ok and all(
                f'{k}_{c}_EX' in ok[0] for k in ('G2', 'ASYM') for c in ('FK', 'R15')):
            outs = [k for k in ('G2', 'ASYM') if pl[f'{k}_FK']['outside']]
            fired = []
            for c in ('FK', 'R15'):
                ex = {}
                for k in outs:
                    mem = [r for r in ok if np.isfinite(r.get(f'{k}_FK', np.nan))]
                    ex[k] = place(bref[f'{k}_{c}']['excess'], [r[f'{k}_{c}_EX'] for r in mem])
                    pl[f'{k}_{c}_EX'] = ex[k]
                if all(ex[k]['in_band'] for k in outs):
                    fired.append(c)
            if fired:
                notes.append(f'SCALE-DEPENDENT (excess, {"/".join(fired)}): B outside on z but inside the members\' '
                             f'excess band')
                final, why = 'TAIL', f'scale-dependent (excess, {"/".join(fired)})'
    quals = {}
    for qn, ks in QUALIFIERS.items():
        flags = [f'{k} ({pl[k]["side"]}, p2 {pl[k]["p_two_sided"]:.3f})' for k in ks
                 if k in pl and pl[k].get('R') and pl[k]['outside']]
        quals[qn] = flags
    return {'label': final, 'direction': why, 'FK': list(fk), 'R15': list(r15), 'notes': notes, 'qualifiers': quals,
            'qualifiers_read': final in ('REPRODUCED', 'TAIL'), 'n_total': n_total, 'n_bad': n_bad_all,
            'placement': pl}
