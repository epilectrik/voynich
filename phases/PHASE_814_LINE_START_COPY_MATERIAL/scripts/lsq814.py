#!/usr/bin/env python3
"""PHASE_814 library: do the start pairs that carry Currier B's line-start link (PHASE_811) share word material with
the first word of the line above, as copies of it would?

Population. PHASE_811's interior lines on the H skeleton (lsq812.skeleton / lsq812.paragraphs; lines 4..n-1 of
paragraphs of 7 or more lines, as lsq812.build). Pairs: interior lines one apart (lag 1) and two apart (lag 2) whose
first words are both scoreable (labelled first unit, at least two glyph units).

Likeness. PHASE_787's kin (ls787.kin): 1 - edit distance / longer length on glyph units, with one leading unit
ignorable on either word or both (okeedy ~ qokeedy, dchedy ~ ychedy: kin 1).

Null X (PHASE_787's exchange null). Every line keeps its first glyph; the scoreable first words of lines 2..n of the
paragraph are exchanged among the lines that share that first glyph. The start-glyph sequence, and with it PHASE_811's
G2 and ASYM, is held fixed: X asks only whether, given its first glyph, a line's first word is related to its
neighbours' first words.

Statistics (the observed order is index 0 of a stacked set and is scored exactly like the draws):
  KOFF    mean kin over lag-1 interior pairs whose first glyphs differ minus the same over lag-2 pairs (primary)
  K1OFF   mean kin over lag-1 interior pairs whose first glyphs differ
  KALL    mean kin over all lag-1 interior pairs minus all lag-2 interior pairs (C2102's K form on this population)
  K1DIAG  mean kin over lag-1 interior pairs with the same first glyph (descriptive)
  excess  observed minus the null mean (a difference of means: per pair by construction)

Plants (built from Currier B; B's start-glyph sequence is kept, so their G2 and ASYM equal B's exactly):
  GLYPH    the scoreable first word of every line 2..n of every scored paragraph is replaced by a random B line-start
           word (token) with the same first glyph: B's link at the glyph level, with no word material copied
  COPY_L   GLYPH, then, top-down, on each interior lag-1 pair whose first glyphs fall in different FK cells, with the
           cell's link-excess rate (B's observed minus null-mean count over its observed count, PHASE_813's B
           reference), the lower first word becomes the B word type with the lower glyph that is most like the upper
           first word (largest kin): B's link made of minimal copies of the start above, at the link's own rate
  COPY_LT  as COPY_L, but the copy is the B word type with the lower glyph whose kin to the upper word is closest to
           a target kin drawn from the authors' own copies (Timm & Schinner's released generator, aligned copies with
           a changed first glyph): B's link made of copies modified as the authors' rules modify them
  COPY_LT_HALF  COPY_LT at half the link-excess rate (rule check only; power curve)
Nothing is run at import.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PH = HERE.parents[1]
ROOT = PH.parent
PHD = HERE.parent
for _p in (PH / 'PHASE_813_ALIGNED_COPY_LINE_STARTS' / 'scripts', PH / 'PHASE_812_LINE_START_GENERATORS' / 'scripts',
           PH / 'PHASE_787_LINE_START_MECHANISM' / 'scripts', HERE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import lsq813 as T  # noqa: E402
import ls787 as KN  # noqa: E402

S = T.S
Q = S.Q
units = KN.units
kin = KN.kin
u1 = KN.u1

GEN813 = ROOT / 'external' / 'phase813_gen'              # PHASE_813's generated members (gitignored; hashes in run813.json)
RUN813 = PH / 'PHASE_813_ALIGNED_COPY_LINE_STARTS' / 'results' / 'run813.json'
ENSEMBLES = T.ENSEMBLES                                 # ts_page, ts_position, ts_align25, ts_align50, ts_align100
PLANTS = ('NOCOPY', 'COPY_C', 'GLYPH', 'COPY_CELLRATE', 'COPY_C_START')   # run references (v2)
STATS = ('KOFF', 'K1OFF', 'KALL', 'K1DIAG')
NPERM = 1000
NREF = 5000
TARGET_MEMBERS = range(5000, 5040)                      # PHASE_813 timing members (outside its run's 0..999)


# ------------------------------------------------------------------ population
def scoreable(w):
    return bool(w) and u1(w) is not None and len(units(w)) >= 2


def scored_paragraphs(paras):
    """lsq812.build's selection: paragraphs (lang B) with 7 or more lines. Per paragraph: the body (lines 2..n) as
    lists of words, and the body indices of the interior lines (body[2:-1] = lines 4..n-1)."""
    out = []
    for pi, p in enumerate(paras):
        if p['lang'] != 'B' or len(p['lines']) - 1 < 3:
            continue
        body = p['lines'][1:]
        if len(body) - 3 < 3:
            continue
        out.append({'para': pi, 'body': body, 'interior': list(range(2, len(body) - 1))})
    return out


def word_at(ws, pos):
    """Word `pos` of a line: pos >= 0 counts from the start; pos -1 is the last word of a line of two or more words
    (so it is never the first word)."""
    if pos >= 0:
        return ws[pos] if len(ws) > pos else None
    return ws[-1] if len(ws) >= 2 else None


def blocks(paras, pos=0):
    """Per scored paragraph: the scoreable body lines (their body index, word `pos`, its first glyph), the kin matrix
    of those words, the exchange classes, and the interior lag-1 / lag-2 pairs (indices into the scoreable list)
    split by same / different first glyph. pos 0: first words (the test); pos -1: last words (the v2 guard,
    exchanged among lines whose last words share their first glyph); pos 2: third words (v1's guard, retired: its
    value on B was exposed by the v1 smoke, design audit D2)."""
    out = []
    for sp in scored_paragraphs(paras):
        body = sp['body']
        sel = [(i, word_at(ws, pos)) for i, ws in enumerate(body) if scoreable(word_at(ws, pos))]
        if not sel:
            continue
        where = {i: k for k, (i, _) in enumerate(sel)}
        words = [w for _, w in sel]
        lab = [u1(w) for w in words]
        n = len(words)
        K = np.zeros((n, n))
        for a in range(n):
            for b in range(a + 1, n):
                K[a, b] = K[b, a] = kin(words[a], words[b])
        inter = set(sp['interior'])
        pairs = {(lag, kind): ([], []) for lag in (1, 2) for kind in ('off', 'diag')}
        for i in sp['interior']:
            for lag in (1, 2):
                j = i + lag
                if j in inter and i in where and j in where:
                    a, b = where[i], where[j]
                    kind = 'diag' if lab[a] == lab[b] else 'off'
                    pairs[(lag, kind)][0].append(a)
                    pairs[(lag, kind)][1].append(b)
        classes = {}
        for k, g in enumerate(lab):
            classes.setdefault(g, []).append(k)
        out.append({'para': sp['para'], 'words': words, 'lab': lab, 'K': K,
                    'classes': [np.array(v) for v in classes.values() if len(v) > 1],
                    'pairs': {k: (np.array(v[0], dtype=np.int64), np.array(v[1], dtype=np.int64))
                              for k, v in pairs.items()}})
    return out


def exchange_draws(n, classes, nperm, rng):
    """(nperm + 1, n) word assignments: row 0 the observed order; rows 1.. permute the words within each class."""
    P = np.tile(np.arange(n), (nperm + 1, 1))
    for c in classes:
        r = np.argsort(rng.random((nperm, len(c))), axis=1)
        P[1:, c] = c[r]
    return P


def kin_stats(bl, nperm, rng):
    """Observed (index 0) and null values of KOFF, K1OFF, KALL, K1DIAG under X, plus pair counts."""
    tot = {k: np.zeros(nperm + 1) for k in ((1, 'off'), (2, 'off'), (1, 'diag'), (2, 'diag'))}
    cnt = {k: 0 for k in tot}
    for b in bl:
        P = exchange_draws(len(b['words']), b['classes'], nperm, rng)
        for k in tot:
            ia, ib = b['pairs'][k]
            if len(ia):
                tot[k] += b['K'][P[:, ia], P[:, ib]].sum(axis=1)
                cnt[k] += len(ia)

    def mean(k):
        return tot[k] / cnt[k] if cnt[k] else np.full(nperm + 1, np.nan)

    def pooled(lag):
        c = cnt[(lag, 'off')] + cnt[(lag, 'diag')]
        return (tot[(lag, 'off')] + tot[(lag, 'diag')]) / c if c else np.full(nperm + 1, np.nan)
    st = {'KOFF': mean((1, 'off')) - mean((2, 'off')), 'K1OFF': mean((1, 'off')),
          'KALL': pooled(1) - pooled(2), 'K1DIAG': mean((1, 'diag'))}
    meta = {'pairs_lag1_off': cnt[(1, 'off')], 'pairs_lag2_off': cnt[(2, 'off')],
            'pairs_lag1_diag': cnt[(1, 'diag')], 'pairs_lag2_diag': cnt[(2, 'diag')],
            'paragraphs': len(bl), 'scoreable_lines': int(sum(len(b['words']) for b in bl)),
            'exchangeable_lines': int(sum(sum(len(c) for c in b['classes']) for b in bl))}
    return st, meta


def summ(v):
    """Q._summ plus excess and the two-sided p; NaN-safe (a statistic with no pairs is NaN)."""
    if not np.isfinite(v[0]) or not np.all(np.isfinite(v[1:])):
        return {'obs': float(v[0]), 'null_mean': float('nan'), 'null_sd': float('nan'), 'z': float('nan'),
                'excess': float('nan'), 'p_high': float('nan'), 'p_low': float('nan'), 'p_two_sided': float('nan')}
    s = Q._summ(v[0], v[1:])
    s['excess'] = s['obs'] - s['null_mean']
    s['p_two_sided'] = min(1.0, 2 * min(s['p_high'], s['p_low']))
    s.pop('ratio', None)
    return s


def measure(paras, rng, nperm=NPERM, guard=False):
    """The four statistics under X; with guard=True also KOFF on last words (KOFF_WL, its own exchange; v2 guard)."""
    bl = blocks(paras)
    st, meta = kin_stats(bl, nperm, rng)
    out = {k: summ(st[k]) for k in STATS}
    out['meta'] = meta
    if guard:
        g, gm = kin_stats(blocks(paras, pos=-1), nperm, rng)
        out['KOFF_WL'] = summ(g['KOFF'])
        out['meta_WL'] = gm
    return out


def exchange_once(paras, rng, positions=(0,), interior_only=False):
    """One X-type draw: at each word position, the scoreable words of lines 2..n (or of the interior lines only) are
    exchanged among the lines whose word at that position shares its first glyph. positions (0,): B_POS-type
    scrambles of first words; (0, -1): the smoke's scramble of every scored position."""
    paras = [{**p, 'lines': [list(ws) for ws in p['lines']]} for p in paras]
    for sp in scored_paragraphs(paras):
        body = sp['body']
        allowed = set(sp['interior']) if interior_only else set(range(len(body)))
        for pos in positions:
            cls = {}
            for i, ws in enumerate(body):
                w = word_at(ws, pos)
                if i in allowed and scoreable(w):
                    cls.setdefault(u1(w), []).append(i)
            for idx in cls.values():
                ws_ = [word_at(body[i], pos) for i in idx]
                for i, j in zip(idx, rng.permutation(len(idx))):
                    k = pos if pos >= 0 else len(body[i]) - 1
                    body[i][k] = ws_[j]
    return paras


def glyph_sequence(paras):
    """Per scored paragraph, per body line: the first glyph of a scoreable first word, else the unscoreable first
    word itself (kept unchanged by every plant). Plants must return B's sequence exactly."""
    return [[u1(ws[0]) if ws and scoreable(ws[0]) else ('=' + (ws[0] if ws else '')) for ws in sp['body']]
            for sp in scored_paragraphs(paras)]


# ------------------------------------------------------------------ plants
def lexicon(paras_b):
    """B's line-start tokens (scoreable first words of lines 2..n of every B paragraph) by first glyph, for GLYPH;
    B's scoreable word types (every position) by first glyph, for the copies."""
    starts, types = {}, {}
    for p in paras_b:
        for ws in p['lines'][1:]:
            if ws and scoreable(ws[0]):
                starts.setdefault(u1(ws[0]), []).append(ws[0])
        for ws in p['lines']:
            for w in ws:
                if scoreable(w):
                    types.setdefault(u1(w), set()).add(w)
    return {'starts': starts, 'types': {g: sorted(v) for g, v in types.items()},
            'start_types': {g: sorted(set(v)) for g, v in starts.items()}}


def link_rates(cells):
    """FK labels and the per-cell link-excess rate max(0, obs - null_mean) / obs off the diagonal (0 elsewhere)."""
    lab = list(cells['labels'])
    O, E = np.array(cells['obs'], dtype=float), np.array(cells['null_mean'], dtype=float)
    with np.errstate(divide='ignore', invalid='ignore'):
        R = np.where(O > 0, np.maximum(O - E, 0) / O, 0.0)
    np.fill_diagonal(R, 0.0)
    return {'labels': lab, 'rate': R, 'expected_copies': float(np.sum(np.maximum(O - E, 0) * (1 - np.eye(len(lab)))))}


def fk_index(g, labels):
    return labels.index(g) if g in labels[:-1] else len(labels) - 1


def b_cells():
    """PHASE_813's B reference cells (FK labels, observed and null-mean interior start-pair counts; committed)."""
    r = json.loads(RUN813.read_text(encoding='utf-8'))
    return r['B']['placement_reference_nnull']['cells']


def author_kin_targets(sk, merged, ensemble='ts_align100', members=TARGET_MEMBERS):
    """Kin of the authors' aligned copies to their source: interior lines whose first word was sourced from the first
    word of the line above (src 'A') and whose first glyph differs from it, both scoreable; PHASE_813 timing members
    (outside its run's range), so the run's reference members are not used."""
    path = GEN813 / f'timing_run813_{ensemble}.jsonl'
    want = {T.gen_seed(ENSEMBLES.index(ensemble), m) for m in members}
    inter = set(T.interior_line_indices(sk, merged))
    out = []
    with open(path, encoding='utf-8') as f:
        for raw in f:
            x = json.loads(raw)
            if x['seed'] not in want or 'error' in x:
                continue
            lines = T.place_member(sk, x['lines'])
            for i in sorted(inter):                  # interior lines are never paragraph-initial: i - 1 is the line above
                if x['src'][i] != 'A':
                    continue
                a = lines[i - 1][0] if lines[i - 1] else None
                b = lines[i][0] if lines[i] else None
                if a and b and scoreable(a) and scoreable(b) and u1(a) != u1(b):
                    out.append(kin(a, b))
    return np.array(out)


def _choose_copy(upper, g, lex, rng, target=None):
    cand = [w for w in lex['types'].get(g, []) if w != upper]
    if not cand:
        return None
    k = np.array([kin(upper, w) for w in cand])
    score = -k if target is None else np.abs(k - target)
    best = np.flatnonzero(score == score.min())
    return cand[int(best[rng.integers(len(best))])]


# Plant specifications (design audit D1, D3, D4, D8). Every plant keeps B's start-glyph sequence exactly.
#   base   BPOS  : B's own words; the scoreable first words of the interior lines exchanged once among the interior
#                  lines of the paragraph that share their first glyph (lines 2, 3 and n keep their words): B's
#                  link and vocabulary, with no adjacency structure among interior first words (primary base)
#          GLYPH : every scoreable first word of lines 2..n replaced by a random B line-start token with the same
#                  glyph (v1's base; secondary)
#   copies flat     : each scored interior lag-1 pair with different first glyphs becomes a copy with probability
#                     `rate` (COPY_RATE = the authors' copier's count / B's pairs)
#          cellrate : per FK cell at B's raw positive cell excess rate (v1's COPY_LT; about 60 of its 80 copies are
#                     what sampling noise alone produces, design audit D1; secondary)
#   target auth : kin closest to a draw from the authors' copy-kin targets; near : largest kin; a float : that kin
#   lexicon types : B's scoreable word types from every position (primary); starts : B's line-start types
PLANT_SPECS = {
    'NOCOPY': {'base': 'BPOS'},
    'COPY_C': {'base': 'BPOS', 'copies': 'flat', 'rate': 'COPY_RATE', 'target': 'auth', 'lexicon': 'types'},
    'GLYPH': {'base': 'GLYPH'},
    'COPY_CELLRATE': {'base': 'BPOS', 'copies': 'cellrate', 'target': 'auth', 'lexicon': 'types'},
    'COPY_C_START': {'base': 'BPOS', 'copies': 'flat', 'rate': 'COPY_RATE', 'target': 'auth', 'lexicon': 'starts'},
}


def _choose_copy(upper, g, cand, rng, target):
    cand = [w for w in cand.get(g, []) if w != upper]
    if not cand:
        return None
    k = np.array([kin(upper, w) for w in cand])
    score = -k if target == 'near' else np.abs(k - target)
    best = np.flatnonzero(score == score.min())
    return cand[int(best[rng.integers(len(best))])]


def make_plant(paras_b, spec, rng, lex, rates, targets, copy_rate):
    """A plant from B's paragraphs (copied). Returns (paras, n_copies)."""
    paras = [{**p, 'lines': [list(ws) for ws in p['lines']]} for p in paras_b]
    if spec['base'] == 'BPOS':
        paras = exchange_once(paras, rng, positions=(0,), interior_only=True)
    else:
        for sp in scored_paragraphs(paras):
            for ws in sp['body']:
                if ws and scoreable(ws[0]):
                    pool = lex['starts'][u1(ws[0])]
                    ws[0] = pool[int(rng.integers(len(pool)))]
    if not spec.get('copies'):
        return paras, 0
    cand = lex['types'] if spec['lexicon'] == 'types' else lex['start_types']
    lab = rates['labels']
    rate = copy_rate if spec.get('rate') == 'COPY_RATE' else spec.get('rate')
    n_copies = 0
    for sp in scored_paragraphs(paras):              # copies on interior lag-1 pairs, top-down (chains kept)
        body, inter = sp['body'], sp['interior']
        for i in inter[1:]:
            up, lo = body[i - 1], body[i]
            if not (up and lo and scoreable(up[0]) and scoreable(lo[0])):
                continue
            ga, gb = u1(up[0]), u1(lo[0])
            if ga == gb:
                continue
            if spec['copies'] == 'flat':
                p = rate
            else:
                ca, cb = fk_index(ga, lab), fk_index(gb, lab)
                p = 0.0 if ca == cb else rates['rate'][ca, cb]
            if rng.random() >= p:
                continue
            t = spec['target']
            if t == 'auth':
                t = float(targets[int(rng.integers(len(targets)))])
            w = _choose_copy(up[0], gb, cand, rng, t)
            if w is not None:
                lo[0] = w
                n_copies += 1
    return paras, n_copies


def copier_copy_count(sk, merged, ensemble='ts_align100', members=TARGET_MEMBERS):
    """The authors' copier's changed-glyph aligned copies per member on scored interior lag-1 pairs (both lines
    interior, both first words scoreable, first glyphs different, the lower line sourced from the start above, src A);
    PHASE_813 timing members, composition only. Design audit D1: the primary copy count."""
    path = GEN813 / f'timing_run813_{ensemble}.jsonl'
    want = {T.gen_seed(ENSEMBLES.index(ensemble), m) for m in members}
    inter = set(T.interior_line_indices(sk, merged))
    counts, offs = [], []
    with open(path, encoding='utf-8') as f:
        for raw in f:
            x = json.loads(raw)
            if x['seed'] not in want or 'error' in x:
                continue
            lines = T.place_member(sk, x['lines'])
            c = o = 0
            for i in sorted(inter):
                if i - 1 not in inter:
                    continue
                a = lines[i - 1][0] if lines[i - 1] else None
                b = lines[i][0] if lines[i] else None
                if a and b and scoreable(a) and scoreable(b) and u1(a) != u1(b):
                    o += 1
                    c += x['src'][i] == 'A'
            counts.append(c)
            offs.append(o)
    return float(np.mean(counts)), float(np.mean(offs)), len(counts)


# ------------------------------------------------------------------ generator members (PHASE_813, on disk)
def index_members(path):
    """Seed, byte offset and line hash of every member of a PHASE_813 generated file (no member held in memory)."""
    out = []
    with open(path, 'rb') as f:
        while True:
            off = f.tell()
            raw = f.readline()
            if not raw:
                break
            if not raw.strip():
                continue
            x = json.loads(raw.decode('utf-8'))
            out.append({'seed': x['seed'], 'offset': off, 'error': 'error' in x,
                        'sha': hashlib.sha256(raw.rstrip(b'\r\n')).hexdigest()})
    return out


def read_member_at(path, offset):
    with open(path, 'rb') as f:
        f.seek(offset)
        return json.loads(f.readline().decode('utf-8'))


def member_paragraphs(sk, merged, gen):
    return S.paragraphs(sk, T.place_member(sk, gen['lines']), merged)


def aligned_copy_kin(sk, merged, gen):
    """Descriptive: mean kin of a member's interior aligned copies (src A) to their source, off the diagonal."""
    inter = T.interior_line_indices(sk, merged)
    lines = T.place_member(sk, gen['lines'])
    ks = []
    for i in inter:
        if gen['src'][i] != 'A':
            continue
        a = lines[i - 1][0] if lines[i - 1] else None
        b = lines[i][0] if lines[i] else None
        if a and b and scoreable(a) and scoreable(b) and u1(a) != u1(b):
            ks.append(kin(a, b))
    return float(np.mean(ks)) if ks else float('nan'), len(ks)
