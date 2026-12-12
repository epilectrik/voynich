#!/usr/bin/env python3
"""PHASE_816 controls: position-keyed carriers written in B's forms (message present), their shuffled-plaintext twins,
and position-dependent generators with no message.

Position-keyed carrier (true key KZ, KI or KIL; key816): the hidden unit stream is written left to right into B's
certain slots; each token's table is chosen by the slot's place in the line. Table A_c maps the hidden unit of global
frequency rank j to the j-th most frequent B token at place c in B (B's per-place token lists: a position marginal,
the same class of exposure as PHASE_775's continuation lists), continuing into B's global list and then synthetic
B-like strings. With homophones = h, unit rank j owns h consecutive slots and one is drawn per occurrence.
Hidden units:
  words    the plaintext's words, one per token (a word code keyed by place);
  letters  the plaintext's letters, one per token (Trithemius's Polygraphia: each letter selects a word).
Nothing is run at import.
"""
from __future__ import annotations

import importlib.util
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PH = HERE.parents[1]
ROOT = PH.parent
sys.path.insert(0, str(HERE))
import key816 as KP  # noqa: E402

GK = KP._imp('gen775', 'phases/PHASE_775_BOUNDARY_KEY/scripts/gen775.py')
G = GK.G                                  # gen774
_PLACE = {}


_SK = {}


def b_skeleton():
    """Currier B, H track, P placement, uncertain words as blockers, lines keyed by the transcript line (line_key, in
    transcript order), so that lines reusing a number in another block are not merged (design consult C2: the
    (folio, line) skeleton merges 11 keys holding 33 transcript lines on 2 folios). Line type 'H' if the line holds a
    paragraph-initial token, else 'B'."""
    if 'sk' in _SK:
        return _SK['sk']
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from scripts.voynich import Transcript
    lines, fol, sec, head = {}, {}, {}, set()
    for t in Transcript().currier_b(exclude_uncertain=False):
        if not (t.placement and t.placement.startswith('P')):
            continue
        w = t.word.strip()
        if not w:
            continue
        k = t.line_key
        lines.setdefault(k, []).append(None if t.is_uncertain else w)
        fol[k], sec[k] = t.folio, t.section
        if t.par_initial:
            head.add(k)
    keys = list(lines)
    sk = {'lines': [lines[k] for k in keys], 'folios': [fol[k] for k in keys], 'sections': [sec[k] for k in keys],
          'types': ['H' if k in head else 'B' for k in keys], 'keys': keys}
    _SK['sk'] = sk
    return sk


def ef_groups(sk):
    """EF permutation groups: folio x line type (as PHASE_775)."""
    return [f'{f}|{t}' for f, t in zip(sk['folios'], sk['types'])]


def place_of(ln, p, key):
    L = len(ln)
    if key == 'KZ':
        return 0 if p == 0 else (2 if p == L - 1 else 1)
    if key == 'KI':
        return min(p, KP.IMAX)
    if key == 'KIL':
        return KP.IMAX + 1 if p == L - 1 and p > 0 else min(p, KP.IMAX)
    raise ValueError(key)


def b_place_lists(sk, key):
    """B's tokens at each place, by frequency (ties alphabetical), and B's global list (cache keyed by skeleton and key;
    design consult C6)."""
    ck = (id(sk), key)
    if ck in _PLACE:
        return _PLACE[ck]
    by, glob = defaultdict(Counter), Counter()
    for ln in sk['lines']:
        for p, w in enumerate(ln):
            if w is None:
                continue
            by[place_of(ln, p, key)][w] += 1
            glob[w] += 1
    lists = {c: [t for t, _ in sorted(v.items(), key=lambda x: (-x[1], x[0]))] for c, v in by.items()}
    gl = [t for t, _ in sorted(glob.items(), key=lambda x: (-x[1], x[0]))]
    _PLACE[ck] = (lists, gl)
    return _PLACE[ck]


def norm_letters(w):
    """Lower case, accents removed, a-z only (design consult C4)."""
    import unicodedata
    w = unicodedata.normalize('NFKD', w.lower())
    return [ch for ch in w if 'a' <= ch <= 'z']


def letter_stream(words, sk, offset=0):
    """The plaintext's letters, one per certain slot of the skeleton, from a word offset. Refuses to wrap the
    plaintext (design consult C3)."""
    n = sum(1 for ln in sk['lines'] for w in ln if w is not None)
    out, i = [], offset
    while len(out) < n:
        if i >= len(words):
            raise ValueError(f'plaintext too short for {n} letters from offset {offset}')
        out.extend(norm_letters(words[i]))
        i += 1
    return out[:n]


def position_keyed(stream, sk, key, seed, homophones=1):
    """Position-keyed carrier of `stream` (hidden units aligned with B's certain tokens) in B's skeleton."""
    rng = np.random.default_rng(seed)
    n_slots = sum(1 for ln in sk['lines'] for w in ln if w is not None)
    assert len(stream) == n_slots, (len(stream), n_slots)        # design consult C5
    lists, gl = b_place_lists(sk, key)
    uc = Counter(stream)
    units = sorted(uc, key=lambda u: (-uc[u], rng.random()))
    urank = {u: i for i, u in enumerate(units)}
    need = len(units) * homophones
    synth = G.synthetic_strings(gl, need, set(gl), seed + 17, 2, 10)
    alpha = {}

    def table(c):
        if c not in alpha:
            base = list(lists.get(c, []))
            seen = set(base)
            for src in (gl, synth):
                for t in src:
                    if len(base) >= need:
                        break
                    if t not in seen:
                        base.append(t)
                        seen.add(t)
            assert len(base) >= need
            alpha[c] = base
        return alpha[c]
    out, it = [], iter(stream)
    for ln in sk['lines']:
        cur = []
        for p, w in enumerate(ln):
            if w is None:
                cur.append(None)
                continue
            u = next(it)
            A = table(place_of(ln, p, key))
            j = urank[u] * homophones + (int(rng.integers(homophones)) if homophones > 1 else 0)
            cur.append(A[j])
        out.append(cur)
    return out


def shuffled_twin(stream, sk, seed):
    """The same hidden units shuffled within folio (as PHASE_774/775's twins; design consult C7): the carrier's tables
    and per-folio composition with no message order."""
    rng = np.random.default_rng(seed)
    fol = [f for ln, f in zip(sk['lines'], sk['folios']) for w in ln if w is not None]
    s = list(stream)
    out = list(s)
    by = {}
    for i, f in enumerate(fol):
        by.setdefault(f, []).append(i)
    for idx in by.values():
        perm = rng.permutation(len(idx))
        for a, b in zip(idx, perm):
            out[a] = s[idx[b]]
    return out


# ------------------------------------------------------------------ no-message controls (design consult A3)
def _halves(sk):
    """Folio halves by order of first appearance: 0 (even) and 1 (odd)."""
    order = list(dict.fromkeys(sk['folios']))
    h = {f: i % 2 for i, f in enumerate(order)}
    return [h[f] for f in sk['folios']]


def _end2(w):
    g = KP.K5.GLYPH_RE.findall(w)
    return ''.join(g[-2:])


def poschain(sk, seed, key='KI', min_ctx=5):
    """A3 (b): position-aware chain at the ending level, cross-fitted: tokens of one folio half are drawn from counts
    of the other half, context (place, last two glyph units of the previous token), backing off to place, then to the
    global list. No message; B's place-specific adjacency habits at the ending level, without replaying B's own token
    bigrams in the same folios."""
    rng = np.random.default_rng(seed)
    half = _halves(sk)
    ctx, plc, glob = [defaultdict(Counter), defaultdict(Counter)], [defaultdict(Counter), defaultdict(Counter)], \
        [Counter(), Counter()]
    for ln, h in zip(sk['lines'], half):
        prev = None
        for p, w in enumerate(ln):
            if w is None:
                prev = None
                continue
            c = place_of(ln, p, key)
            ctx[h][(c, '^' if prev is None else _end2(prev))][w] += 1
            plc[h][c][w] += 1
            glob[h][w] += 1
            prev = w

    def draw(cnt):
        ws, n = zip(*cnt.items())
        n = np.array(n, dtype=float)
        return ws[int(np.searchsorted(np.cumsum(n), rng.random() * n.sum(), side='right'))]
    out = []
    for ln, h in zip(sk['lines'], half):
        src = 1 - h
        cur, prev = [], None
        for p, w in enumerate(ln):
            if w is None:
                cur.append(None)
                prev = None
                continue
            c = place_of(ln, p, key)
            k = (c, '^' if prev is None else _end2(prev))
            cnt = ctx[src].get(k)
            if not cnt or sum(cnt.values()) < min_ctx:
                cnt = plc[src].get(c) or glob[src]
            t = draw(cnt)
            cur.append(t)
            prev = t
        out.append(cur)
    return out


def line_register(sk, seed, key='KI', bins=4):
    """A3 (c): line-latent plant: each line carries a register (quantile bin of its share of q-initial tokens in B's
    other folio half); its tokens are drawn by place from that register's pool in the other half. Line clustering and
    place dependence, no order."""
    rng = np.random.default_rng(seed)
    half = _halves(sk)
    share = []
    for ln in sk['lines']:
        ws = [w for w in ln if w]
        share.append(np.mean([w.startswith('q') for w in ws]) if ws else 0.0)
    share = np.array(share)
    reg = np.zeros(len(share), dtype=int)
    for h in (0, 1):
        idx = np.flatnonzero(np.array(half) == h)
        qs = np.quantile(share[idx], np.linspace(0, 1, bins + 1)[1:-1])
        reg[idx] = np.searchsorted(qs, share[idx], side='right')
    pools = [defaultdict(Counter), defaultdict(Counter)]
    regs = [Counter(), Counter()]
    for ln, h, r in zip(sk['lines'], half, reg):
        regs[h][r] += 1
        for p, w in enumerate(ln):
            if w is not None:
                pools[h][(r, place_of(ln, p, key))][w] += 1

    def draw(cnt):
        ws, n = zip(*cnt.items())
        n = np.array(n, dtype=float)
        return ws[int(np.searchsorted(np.cumsum(n), rng.random() * n.sum(), side='right'))]
    out = []
    for ln, h in zip(sk['lines'], half):
        src = 1 - h
        r = draw(regs[src])
        cur = []
        for p, w in enumerate(ln):
            if w is None:
                cur.append(None)
                continue
            cnt = pools[src].get((r, place_of(ln, p, key))) or pools[src].get((r, place_of(ln, min(p, 1), key)))
            cur.append(draw(cnt) if cnt else w)
        out.append(cur)
    return out


def place_scramble(sk, seed, level='section_type', key='KI'):
    """A3 (g): B's tokens permuted among positions sharing (section x line type, place) or (folio, place), ignoring the
    glyph signature: coarser than the null cell (breaks boundary coupling); no order."""
    rng = np.random.default_rng(seed)
    groups = defaultdict(list)
    for li, ln in enumerate(sk['lines']):
        g = (sk['sections'][li], sk['types'][li]) if level == 'section_type' else sk['folios'][li]
        for p, w in enumerate(ln):
            if w is not None:
                groups[(g, place_of(ln, p, key))].append((li, p))
    out = [list(ln) for ln in sk['lines']]
    for pos in groups.values():
        toks = [sk['lines'][li][p] for li, p in pos]
        perm = rng.permutation(len(toks))
        for (li, p), j in zip(pos, perm):
            out[li][p] = toks[j]
    return out
