# -*- coding: utf-8 -*-
"""PHASE_806 statistic: the same-page look-alike ratio (PHASE_801's near) split by where in the word the one-unit edit
lies. Reading rule: PLAN.md.

For a text given as pages (lists of tokens) and a unit splitter:
  private type  occurs on exactly one page (of the pages in use) and has >= 3 units
  neighbour     any type of the text at unit edit distance 1
  edit position taken in the longer word; for an insertion/deletion inside a run of identical units, the run's midpoint;
                r = p / (L - 1): FRONT r < 0.5, BACK r > 0.5, MID r = 0.5; FIRST (run includes unit 0), LAST (run
                includes unit L-1), INNER otherwise; SUB / INDEL; FREQP / RAREP (partner in / outside the text's top
                types covering 1 - 0.3041 of tokens)
  near_X        share of private types with a class-X neighbour on their own page / mean over all other pages of the
                share with a class-X neighbour on that page (exact, no sampling)
Page sets are Python-int bitmasks, so any subset of pages (half-samples) is scored from one precomputation.
"""
import re
from collections import Counter

import numpy as np

GL = re.compile(r'c[tkpf]h|[cs]h|i+[nrlm]|.')
H_RARE = 0.3041
BITS = {'FRONT': 1, 'BACK': 2, 'MID': 4, 'FIRST': 8, 'LAST': 16, 'INNER': 32, 'SUB': 64, 'INDEL': 128,
        'FREQP': 256, 'RAREP': 512}
CLASSES = ('all',) + tuple(BITS)


def glyph_units(t):
    return tuple(GL.findall(t))


def letter_units(t):
    return tuple(t)


def _pos_bits(lo, hi, L):
    p = (lo + hi) / 2.0
    r = p / (L - 1) if L > 1 else 0.5
    b = BITS['FRONT'] if r < 0.5 else BITS['BACK'] if r > 0.5 else BITS['MID']
    if lo == 0:
        b |= BITS['FIRST']
    if hi == L - 1:
        b |= BITS['LAST']
    if lo != 0 and hi != L - 1:
        b |= BITS['INNER']
    return b


class LookAlikes:
    def __init__(self, pages, units, min_len=3):
        self.P = len(pages)
        self.units = units
        idx, utup, mask, cnt = {}, [], [], Counter()
        for p, pg in enumerate(pages):
            for t in pg:
                u = units(t)
                if not u:
                    continue
                cnt[u] += 1
                if u not in idx:
                    idx[u] = len(utup)
                    utup.append(u)
                    mask.append(0)
                mask[idx[u]] |= 1 << p
        self.idx, self.utup, self.mask = idx, utup, mask
        # frequent partners: the text's own top types covering 1 - H_RARE of tokens
        n = sum(cnt.values())
        acc, top = 0, set()
        for u, v in cnt.most_common():
            if acc >= (1 - H_RARE) * n:
                break
            top.add(u)
            acc += v
        self.top = top
        alpha = sorted({a for u in utup for a in u})
        self.nbrs = {}
        for i, w in enumerate(utup):
            if len(w) < min_len:
                continue
            found = {}            # neighbour index -> [lo, hi, L, kind]
            L = len(w)

            def add(v, pos, Lv, kind):
                j = idx.get(v)
                if j is None or j == i:
                    return
                f = found.get(j)
                if f is None:
                    found[j] = [pos, pos, Lv, kind]
                else:
                    f[0], f[1] = min(f[0], pos), max(f[1], pos)
            for k in range(L):
                add(w[:k] + w[k + 1:], k, L, 'INDEL')                       # deletion from w: position in w
                for a in alpha:
                    if a != w[k]:
                        add(w[:k] + (a,) + w[k + 1:], k, L, 'SUB')
            for k in range(L + 1):
                for a in alpha:
                    add(w[:k] + (a,) + w[k:], k, L + 1, 'INDEL')           # insertion: position in the longer word
            lst = []
            for j, (lo, hi, Lv, kind) in found.items():
                b = _pos_bits(lo, hi, Lv) | BITS[kind]
                b |= BITS['FREQP'] if utup[j] in top else BITS['RAREP']
                lst.append((j, b))
            self.nbrs[i] = lst

    def page_sums(self, sub=None, classes=CLASSES):
        """per-page sums over the private types: n, same[c], other[c] (pages outside sub are zero)."""
        if sub is None:
            sub = (1 << self.P) - 1
        psub = bin(sub).count('1')
        n = np.zeros(self.P)
        same = {c: np.zeros(self.P) for c in classes}
        other = {c: np.zeros(self.P) for c in classes}
        cbits = [(c, None if c == 'all' else BITS[c]) for c in classes]
        for i, lst in self.nbrs.items():
            m = self.mask[i] & sub
            if m == 0 or m & (m - 1):
                continue                                   # not private within sub
            p = m.bit_length() - 1
            n[p] += 1
            unions = {c: 0 for c in classes}
            for j, b in lst:
                mj = self.mask[j] & sub
                if not mj:
                    continue
                for c, cb in cbits:
                    if cb is None or b & cb:
                        unions[c] |= mj
            for c in classes:
                u = unions[c]
                if u:
                    same[c][p] += (u >> p) & 1
                    other[c][p] += bin(u & ~m).count('1') / (psub - 1)
        return n, same, other

    def near(self, sub=None, classes=CLASSES):
        n, same, other = self.page_sums(sub, classes)
        return {c: (same[c].sum() / other[c].sum() if other[c].sum() else float('nan')) for c in classes}, \
            int(n.sum())


def bootstrap(n, same, other, classes, rng, ndraw=2000):
    """page bootstrap of near_c and Q = near_BACK / near_FRONT; returns point, 2.5%, 97.5% per statistic."""
    pages = np.flatnonzero(n > 0)
    draws = rng.integers(0, len(pages), size=(ndraw, len(pages)))
    out = {}
    est = {}
    for c in classes:
        s, o = same[c][pages], other[c][pages]
        est[c] = (s[draws].sum(1) / o[draws].sum(1), s.sum() / o.sum() if o.sum() else float('nan'))
    for c in classes:
        b, pt = est[c]
        out[c] = (float(pt), float(np.nanpercentile(b, 2.5)), float(np.nanpercentile(b, 97.5)))
    if 'FRONT' in est and 'BACK' in est:
        qb = est['BACK'][0] / est['FRONT'][0]
        out['Q'] = (float(est['BACK'][1] / est['FRONT'][1]), float(np.nanpercentile(qb, 2.5)),
                    float(np.nanpercentile(qb, 97.5)))
    for c in classes:            # raw rates, for reading
        out['rate_' + c] = (float(same[c].sum() / n.sum()), float(other[c].sum() / n.sum()))
    out['n_private'] = int(n.sum())
    out['n_pages'] = int(len(pages))
    return out
