#!/usr/bin/env python3
"""PHASE_793 library. Is Currier A's word-junction coupling (PHASE_791/792) ordinary for written language?

Reference texts are laid word by word onto Currier A's own line skeleton (the 647 lines whose interior has 4 or more
words, in manuscript order) and measured exactly as Currier A was: interiors only, the band-permutation null of
PHASE_791, PHASE_792's statistics. A glyph unit in a reference text is one letter.

Nothing here reads the manuscript or a reference text at import.
"""
from __future__ import annotations

import hashlib
import re
import sys
import unicodedata
import zipfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parents[1] / 'PHASE_792_A_JUNCTION_WORD_PAIRS' / 'scripts'))
import wp792 as P  # noqa: E402
W1 = P.W1
L6 = W1.L6

GB_ZIP = ROOT / 'external/gaskell-bowern/data/meaningful.zip'
GB_SHA256 = '684edcf2a4e6abe08ce85b147c38d0e0dc5d48bd4d56cf81276c1251444342bd'
ANT_LAT = ROOT / 'sources/antidotarium_nicolai/antidotarium_nicolai_latin_plain.txt'
ANT_DUT = ROOT / 'sources/antidotarium_nicolai/antidotarium_nicolai_dutch.txt'
KMAX = 4            # segments per text, at most
A_TOP = 30          # Currier A's frequent-word cut in PHASE_792; its token share sets the cut in every text


# ------------------------------------------------------------------ cleaning
def clean_764(tok):
    """PHASE_764's cleaning (the primary): lower case, NFD, letters only (combining marks and digits dropped)."""
    w = unicodedata.normalize('NFD', tok.lower())
    return ''.join(ch for ch in w if ch.isalpha())


def clean_nfc(tok):
    """Variant: lower case, NFC, letters, marks and digits kept; a token with no letter is dropped."""
    w = unicodedata.normalize('NFC', tok.lower())
    w = ''.join(ch for ch in w if unicodedata.category(ch)[0] in 'LMN')
    return w if any(unicodedata.category(ch)[0] == 'L' for ch in w) else ''


def stream(text, clean=clean_764):
    """Running text -> list of cleaned non-empty words (line breaks ignored)."""
    return [w for w in (clean(t) for t in text.split()) if w]


# ------------------------------------------------------------------ reference texts
def gb_sha_ok():
    return hashlib.sha256(GB_ZIP.read_bytes()).hexdigest() == GB_SHA256


def gb_texts():
    """{name: raw text} for the Gaskell & Bowern (2022) meaningful corpus."""
    z = zipfile.ZipFile(GB_ZIP)
    out = {}
    for n in sorted(z.namelist()):
        if n.endswith('.txt') and n.replace('\\', '/').startswith('texts/'):
            out[Path(n).stem] = z.read(n).decode('utf-8', errors='replace')
    return out


def antidotarium_texts():
    """The two pharmacy texts of the project's own sources (target genre)."""
    lat = []
    for line in open(ANT_LAT, encoding='utf-8'):
        if line.startswith('#'):
            continue
        lat.append(re.sub(r'\(f\.\s*\d+\s*[rv]\.?\)', ' ', line))
    dut = []
    for line in open(ANT_DUT, encoding='utf-8'):
        s = line.strip()
        if not s or s.startswith(('---', '===')) or s.startswith('Antidotarium Nicolai -'):
            continue
        s = re.sub(r'\[[^\]]*\]', ' ', s)                      # editorial headings in brackets
        s = re.sub(r'\+?fol\.\s*\d+\s*[rv]\.?\s*[ab]?\.?', ' ', s)  # folio references
        dut.append(s.replace('+', ' '))
    return {'Historical - Latin - Technical - Antidotarium Nicolai (project source)': '\n'.join(lat),
            'Historical - Middle Dutch - Technical - Antidotarium Nicolai (project source)': '\n'.join(dut)}


def category(name):
    return name.split(' - ')[0]


# ------------------------------------------------------------------ Currier A's skeleton
def usable_lines(lines):
    return [l for l in lines if len(l) - 2 >= W1.MIN_INT and all(w and '@' not in w for w in l)]


def skeleton(lang='A'):
    """Line lengths (whole lines, first and last word included) of the usable lines, in manuscript order."""
    return [len(l) for l in usable_lines(W1.load_zl(lang))]


def wrap(words, skel, start=0):
    out, i = [], start
    for n in skel:
        out.append(words[i:i + n])
        i += n
    return out


def segment_starts(nwords, need, kmax=KMAX):
    """Up to kmax non-overlapping segments of `need` words, evenly spaced through the text."""
    k = min(kmax, nwords // need)
    if k == 0:
        return []
    if k == 1:
        return [0]
    return [int(round(i * (nwords - need) / (k - 1))) for i in range(k)]


# ------------------------------------------------------------------ measurement
class LetterCode:
    """first and last unit of a word: units are single characters (reference texts) or EVA glyph units."""

    def __init__(self, units=None):
        self.u = {}
        self.units = units or list

    def ft(self, w):
        us = self.units(w)
        return self.u.setdefault(us[0], len(self.u)), self.u.setdefault(us[-1], len(self.u))

    @property
    def n(self):
        return len(self.u)


def share_cut(interiors, share):
    """Smallest k whose k most frequent words (interior words) hold at least `share` of the interior words."""
    from collections import Counter
    cnt = np.array(sorted(Counter(w for l in interiors for w in l).values(), reverse=True), float)
    return int(np.searchsorted(np.cumsum(cnt) / cnt.sum(), share - 1e-12) + 1)


def entropies(c):
    """Entropy (bits) of the first unit and of the last unit over interior words (order-free)."""
    out = []
    for arr in (c.first, c.last):
        x = np.concatenate([arr[A].ravel() for A in c.G.values()])
        p = np.bincount(x) / len(x)
        p = p[p > 0]
        out.append(float(-(p * np.log2(p)).sum()))
    return out


def concat_pairs(c, attested):
    """Ordered word-pair ids (a * V + b) whose concatenation is an attested word type."""
    idx = c.vocab
    out = set()
    for w in attested:
        for i in range(1, len(w)):
            a, b = idx.get(w[:i]), idx.get(w[i:])
            if a is not None and b is not None:
                out.add(a * c.V + b)
    return np.array(sorted(out), np.int64)


def mi_cells(x, K):
    return W1.mi_counts(np.bincount(x, minlength=K * K).reshape(K, K).astype(float))


def keep_t2(c):
    return lambda L, R: ~c.top[L] & ~c.top[R]


def keep_t1(c):
    def f(L, R):
        m = np.zeros(len(L), bool)
        m[np.unique(L.astype(np.int64) * c.V + R, return_index=True)[1]] = True
        return m
    return f


def keep_noconcat(c, bad):
    return lambda L, R: ~np.isin(L.astype(np.int64) * c.V + R, bad)


def filtered_equal_n(c, G, K, rng, nperm, keep=None, nsub_obs=20, nsub_null=3, units=None):
    """J over the junctions that `keep` retains, at EQUAL junction counts in the observed order and in every
    band-permutation draw: each is subsampled (without replacement) to N* = floor(0.9 * the smallest count among
    the observed order and all draws); the observed value is the mean over nsub_obs subsamples, each draw's the mean
    over nsub_null. keep=None: all junctions, no subsampling. `units` (first, last arrays) overrides c's."""
    first, last = (c.first, c.last) if units is None else units

    def cells(G):
        L, R = P.junctions(G)
        x = last[L] * K + first[R]
        return x if keep is None else x[keep(L, R)]
    xo = cells(G)
    xs = [cells(P.band_perm(G, rng)) for _ in range(nperm)]
    if keep is None:
        obs, null, ns = mi_cells(xo, K), [mi_cells(x, K) for x in xs], len(xo)
    else:
        ns = int(0.9 * min(len(xo), min(len(x) for x in xs)))
        obs = float(np.mean([mi_cells(rng.choice(xo, ns, replace=False), K) for _ in range(nsub_obs)]))
        null = [float(np.mean([mi_cells(rng.choice(x, ns, replace=False), K) for _ in range(nsub_null)])) for x in xs]
    r = P.summ(obs, null)
    r.update(N_obs=int(len(xo)), N_null_mean=float(np.mean([len(x) for x in xs])), N_star=int(ns))
    return r


def coarse(c, ncat=11):
    """Each side keeps its ncat most frequent units (weighted by interior word counts); the rest pooled. K = ncat+1."""
    out = []
    for arr in (c.first, c.last):
        f = np.bincount(arr, weights=c.count)
        m = np.full(len(f), ncat)
        top = np.argsort(-f, kind='stable')[:ncat]
        m[top] = np.arange(len(top))
        out.append(m[arr])
    return tuple(out), ncat + 1


def measure(interiors, units, rng, nperm, share, attested=None, full=True):
    """Statistics of one corpus (interiors: lists of words). -> dict.
    Primary: J (excess, raw / normalised / coarse) and T2 at equal junction counts (raw / normalised / coarse)."""
    code = LetterCode(units)
    k = share_cut(interiors, share)
    c = P.Corpus(interiors, code, ntop=k)
    K = code.n
    out = {'K': K, 'k_cut': k, 'share_cut': float(c.count[c.top].sum() / c.count.sum()),
           'n_lines': c.n_lines, 'n_pairs': c.n_pairs, 'n_types': c.V}
    r1 = W1.test(P.units(c, c.G), K, rng, nperm)
    out['J'], out['D'], out['Jrev'] = r1['J'], r1['D'], r1['Jrev']
    hf, hl = entropies(c)
    out['H_first'], out['H_last'] = hf, hl
    norm = min(hf, hl)
    out['J_norm'] = out['J']['excess'] / norm
    if not full:
        return out
    out['T2'] = filtered_equal_n(c, c.G, K, rng, nperm, keep_t2(c))
    out['T2_norm'] = out['T2']['excess'] / norm
    cu, kc = coarse(c)
    out['J_coarse'] = filtered_equal_n(c, c.G, kc, rng, nperm, None, units=cu)
    out['T2_coarse'] = filtered_equal_n(c, c.G, kc, rng, nperm, keep_t2(c), units=cu)
    nd = max(100, nperm // 5)
    r = P.test(c, c.G, K, rng, nd)
    for key in ('H', 'H2', 'R', 'Tnid'):
        out[key] = r[key]
    out['T2_plugin'], out['T1_plugin'], out['n_T2'] = r['T2'], r['T1'], r['n_T2']
    out['T1'] = filtered_equal_n(c, c.G, K, rng, nd, keep_t1(c))
    if attested is not None:
        out['J_noconcat'] = filtered_equal_n(c, c.G, K, rng, nd, keep_noconcat(c, concat_pairs(c, attested)))
    return out


def dropped_share(raw):
    """Share of written characters (NFC; letters, marks, digits inside whitespace tokens) that the primary cleaning
    drops entirely (no letter survives NFD): vowel signs, viramas, vowel points, digits. Accents on letters are not
    counted (the base letter survives)."""
    tot = drop = 0
    for ch in unicodedata.normalize('NFC', raw.lower()):
        if unicodedata.category(ch)[0] in 'LMN':
            tot += 1
            drop += not any(x.isalpha() for x in unicodedata.normalize('NFD', ch))
    return drop / max(tot, 1)


def rechunk(words, rng):
    """The same letters, re-split at random: the words' own lengths in random order (spaces not at word ends)."""
    s = ''.join(words)
    lens = rng.permutation([len(w) for w in words])
    out, i = [], 0
    for n in lens:
        out.append(s[i:i + n])
        i += n
    return out
