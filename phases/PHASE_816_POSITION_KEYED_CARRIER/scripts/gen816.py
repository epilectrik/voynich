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
