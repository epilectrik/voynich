#!/usr/bin/env python3
"""PHASE_792 library. Is Currier A's word-junction coupling (PHASE_791) carried by a few frequent word pairs, or by
the glyph units generally?

Same unit of analysis as PHASE_791 (interiors of 4 or more words, ZL, uncertain spaces merged), but the arrangement
keeps word identity: G = {m: k x m array of word ids}.

J     PHASE_791's statistic (all junctions). Not a test here.
T1    J with every distinct ordered word pair counted once.
T2    J over the junctions in which neither word is one of the NTOP most frequent words.
Tnid  J over the junctions whose two words differ (descriptive).
R     number of junctions whose ordered word pair occurs more than once (descriptive).
H     generalisation across words: the word types are split into two halves (NSPLIT fixed splits, balanced by
      frequency); the junction table's departure from its band-permutation expectation among first-half words is
      multiplied, cell by cell, with the departure among second-half words. No junction and no word type
      contributes to both sides.
H2    H over the junctions in which neither word is one of the NTOP most frequent (descriptive).

Nothing here reads the manuscript at import.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'PHASE_791_A_JUNCTION_COUPLING' / 'scripts'))
import wj791 as W1  # noqa: E402

NTOP = 30
NSPLIT = 20
NBANDS = W1.NBANDS
SPLIT_SEED = 7920
ALPHA_T = 0.002   # J-type statistics (PHASE_791: the band null is slightly lenient for them)
ALPHA_H = 0.01
Z_H = 6.0         # set in calibration: worlds of single words' habits gave H z up to +4.7 by chance alignment
SCALARS = ('J', 'T1', 'T2', 'Tnid', 'R')


class Corpus:
    """Interiors as word-id arrays, with each word's first and last glyph unit, the NTOP most frequent words and
    the fixed half-splits of the word types."""

    def __init__(self, interiors, code, ntop=NTOP):
        self.vocab, by = {}, {}
        for l in interiors:
            by.setdefault(len(l), []).append([self.vocab.setdefault(w, len(self.vocab)) for w in l])
        self.G = {m: np.array(v) for m, v in sorted(by.items())}
        self.words = list(self.vocab)
        ft = np.array([code.ft(w) for w in self.words])
        self.first, self.last = ft[:, 0], ft[:, 1]
        self.V = len(self.words)
        self.count = sum(np.bincount(A.ravel(), minlength=self.V) for A in self.G.values())
        order = np.argsort(-self.count, kind='stable')
        self.top = np.zeros(self.V, bool)
        self.top[order[:ntop]] = True
        # splits: word types in order of frequency, taken two at a time, one of each two to the first half
        rng = np.random.default_rng(SPLIT_SEED)
        self.halves = np.zeros((NSPLIT, self.V), np.int64)
        for s in range(NSPLIT):
            coin = rng.integers(0, 2, (self.V + 1) // 2)
            h = np.empty(2 * len(coin), np.int64)
            h[0::2], h[1::2] = coin, 1 - coin
            self.halves[s, order] = h[:self.V]

    @property
    def n_pairs(self):
        return int(sum(A.shape[0] * (A.shape[1] - 1) for A in self.G.values()))

    @property
    def n_lines(self):
        return int(sum(len(A) for A in self.G.values()))


def junctions(G):
    return (np.concatenate([A[:, :-1].ravel() for A in G.values()]),
            np.concatenate([A[:, 1:].ravel() for A in G.values()]))


def band_perm(G, rng, nbands=NBANDS):
    out = {}
    for m, A in G.items():
        band = np.concatenate([np.full(len(ix), b) for b, ix in enumerate(np.array_split(np.arange(m), nbands))])
        out[m] = np.take_along_axis(A, np.argsort(rng.random(A.shape) + band[None, :], axis=1), 1)
    return out


def full_perm(G, rng):
    return band_perm(G, rng, 1)


def stats(c, G, K):
    """-> (dict of scalar statistics, half tables 2*NSPLIT x 2 x K*K)."""
    L, R = junctions(G)
    KK = K * K
    cell = c.last[L] * K + c.first[R]

    def mi(x):
        return W1.mi_counts(np.bincount(x, minlength=KK).reshape(K, K).astype(float))
    _, idx, cn = np.unique(L.astype(np.int64) * c.V + R, return_index=True, return_counts=True)
    out = {'J': mi(cell), 'T1': mi(cell[idx]), 'T2': mi(cell[~c.top[L] & ~c.top[R]]), 'Tnid': mi(cell[L != R]),
           'R': float(cn[cn > 1].sum())}
    hl, hr = c.halves[:, L], c.halves[:, R]
    flat = (np.arange(NSPLIT)[:, None] * 2 + hl) * KK + cell[None, :]
    same = hl == hr
    rare = (~c.top[L] & ~c.top[R])[None, :]
    Ht = np.concatenate([np.bincount(flat[k], minlength=NSPLIT * 2 * KK).reshape(NSPLIT, 2, KK)
                         for k in (same, same & rare)]).astype(float)
    return out, Ht      # first NSPLIT tables: all junctions; last NSPLIT: neither word among the NTOP


def gen(Ht, E):
    """H: mean over splits of the cell-by-cell product of the two halves' standardised departures."""
    r = (Ht - E) / np.sqrt(E + 0.5)
    return float((r[:, 0] * r[:, 1]).sum() / len(Ht))


def p_high(obs, null):
    null = np.asarray(null)
    return float((1 + np.sum(null >= obs)) / (len(null) + 1))


def summ(obs, x):
    x = np.asarray(x, float)
    sd = float(x.std())
    return {'obs': float(obs), 'null_mean': float(x.mean()), 'null_sd': sd, 'excess': float(obs - x.mean()),
            'z': float((obs - x.mean()) / sd) if sd > 0 else 0.0, 'p': p_high(obs, x)}


def test(c, G, K, rng, nperm, nbands=NBANDS):
    """Scalars against nperm band permutations (which also give the expected half tables); H against nperm further
    band permutations, with the same expected tables for the observed order and for every draw."""
    obs, Ho = stats(c, G, K)
    null = {k: [] for k in SCALARS}
    E = np.zeros_like(Ho)
    for _ in range(nperm):
        s, Ht = stats(c, band_perm(G, rng, nbands), K)
        E += Ht
        for k in SCALARS:
            null[k].append(s[k])
    E /= nperm
    res = {k: summ(obs[k], null[k]) for k in SCALARS}
    hn = [stats(c, band_perm(G, rng, nbands), K)[1] for _ in range(nperm)]
    S = NSPLIT
    res['H'] = summ(gen(Ho[:S], E[:S]), [gen(h[:S], E[:S]) for h in hn])
    res['H2'] = summ(gen(Ho[S:], E[S:]), [gen(h[S:], E[S:]) for h in hn])
    res['n_lines'], res['n_pairs'] = c.n_lines, c.n_pairs
    res['n_T2'] = int((~c.top[junctions(G)[0]] & ~c.top[junctions(G)[1]]).sum())
    return res


def verdicts(res):
    return {'T1': 'PRESENT' if res['T1']['p'] <= ALPHA_T else 'NOT DETECTED',
            'T2': 'PRESENT' if res['T2']['p'] <= ALPHA_T else 'NOT DETECTED',
            'H': 'GENERALISES ACROSS WORDS' if res['H']['p'] <= ALPHA_H and res['H']['z'] >= Z_H else 'NOT DETECTED'}


# ------------------------------------------------------------------ worlds (calibration)
def world_swap(G, score, lam, rng, sweeps=8):
    """From a full permutation, Metropolis swaps of interior words under lam * score(arrangement rows)."""
    out = {}
    for m, A in full_perm(G, rng).items():
        A = A.copy()
        k = len(A)
        rows = np.arange(k)
        for _ in range(sweeps * m):
            i, j = rng.integers(0, m, k), rng.integers(0, m, k)
            A2 = A.copy()
            A2[rows, i], A2[rows, j] = A[rows, j], A[rows, i]
            acc = np.log(rng.random(k)) < lam * (score(A2) - score(A))
            A[acc] = A2[acc]
        out[m] = A
    return out


def rule_score(c, Wt):
    """A rule on glyph units: Wt[last unit of word i, first unit of word i+1]."""
    return lambda A: Wt[c.last[A[:, :-1]], c.first[A[:, 1:]]].sum(1)


def rule_score_top(c, Wt, both):
    """The same rule acting only at junctions where both words (both=True) or at least one word (both=False) are
    among the NTOP most frequent: a coupling carried by the frequent words alone."""
    def f(A):
        a, b = c.top[A[:, :-1]], c.top[A[:, 1:]]
        return (Wt[c.last[A[:, :-1]], c.first[A[:, 1:]]] * ((a & b) if both else (a | b))).sum(1)
    return f


def pair_score(M):
    """A rule on words: M[word i, word i+1], a V x V table that knows nothing of glyph units."""
    return lambda A: M[A[:, :-1], A[:, 1:]].sum(1)


def habit_score(c, M):
    """Each word type has its own preference for the first unit of the next word: M[word i, first unit of word
    i+1], a V x K table. Habits of single words, not shared by words that end alike."""
    return lambda A: M[A[:, :-1], c.first[A[:, 1:]]].sum(1)


def habit_score_prev(c, M):
    """The mirror: each word type's own preference for the last unit of the word before it."""
    return lambda A: M[A[:, 1:], c.last[A[:, :-1]]].sum(1)


def glue_table(c, rng, npairs=40):
    """npairs ordered pairs of different words among the NTOP most frequent, each given weight 1."""
    top = np.flatnonzero(c.top)
    M = np.zeros((c.V, c.V), np.float32)
    n = 0
    while n < npairs:
        a, b = rng.choice(top, 2, replace=False)
        if M[a, b] == 0:
            M[a, b] = 1
            n += 1
    return M


def lexical_table(c, rng):
    """Every ordered word pair given an independent standard normal weight."""
    return rng.standard_normal((c.V, c.V), dtype=np.float32)


def world_slot(G, rng):
    return {m: np.take_along_axis(A, np.argsort(rng.random(A.shape), axis=0), 0) for m, A in G.items()}


def world_position(c, G, M, beta, rng):
    """No adjacency rule: each interior ordered by beta * (position score of the word's unit class) plus noise."""
    return {m: np.take_along_axis(A, np.argsort(beta * M[c.first[A], c.last[A]] + rng.gumbel(size=A.shape), axis=1), 1)
            for m, A in G.items()}


def units(c, G):
    """-> the PHASE_791 form {m: (F, T)} of an arrangement."""
    return {m: (c.first[A], c.last[A]) for m, A in G.items()}
