#!/usr/bin/env python3
"""PHASE_813: an exact sampler for PHASE_811's null N that does not stall.

Target (lsq811.null_orders): inside each paragraph, readable interior lines are permuted uniformly among readable slots
(inside blocks of lsq811.blocks), unreadable lines keep their slots, and the paragraph's count of adjacent same-start
pairs (lsq811.same_adj, raw glyph codes) is kept. lsq811 samples this by rejection, which stalls when the observed
count is far above what a random order gives (PHASE_812 confirmation pass E5).

Method. Every glyph sequence (an arrangement of each block's multiset of start glyphs over the block's readable slots)
is produced by the same number of line permutations (the product over blocks and glyphs of n_bg!). So a uniform
line permutation conditioned on the count is: (1) a glyph sequence drawn uniformly among those with the count,
then (2) inside each block, each glyph's lines assigned to that glyph's positions in uniformly random order.
Step (1) is exact by dynamic programming: f(t, rem, prev, b) counts the ways to fill slots t..m-1 given the block's
remaining multiset rem, the glyph in slot t-1 (None if that slot is unreadable or t = 0) and b same-start pairs still
to make; the sequence is drawn slot by slot with probabilities proportional to f (Python integers, exact). Step (2)
is vectorised. Nothing is run at import.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PH = HERE.parents[1]
for _p in (PH / 'PHASE_811_LINE_START_SEQUENCE' / 'scripts',):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import lsq811 as Q  # noqa: E402

NONE = -2          # prev marker: no readable glyph directly before


class ParagraphSampler:
    """Exact sampler for one interior start sequence s (raw codes, -1 unreadable) under N (size=BLOCK) or N_B4."""

    def __init__(self, s, size=Q.BLOCK):
        s = np.asarray(s, dtype=np.int64)
        self.s, self.m = s, len(s)
        self.blk = Q.blocks(self.m, size)
        self.read = s >= 0
        self.k = Q.same_adj(s)
        self.nblocks = int(self.blk.max()) + 1 if self.m else 0
        self.bstart = {int(np.flatnonzero(self.blk == j)[0]): j for j in range(self.nblocks)}
        self.glyphs, self.full, self.lines = [], [], []
        for j in range(self.nblocks):
            pos = np.flatnonzero((self.blk == j) & self.read)
            g = sorted(set(int(x) for x in s[pos]))
            self.glyphs.append(g)
            self.full.append(tuple(int(np.sum(s[pos] == x)) for x in g))
            self.lines.append({x: pos[s[pos] == x] for x in g})
        # pairs (u-1, u) with both slots readable, counted from slot t on (upper bound on the pairs still to make)
        pair = np.zeros(self.m + 1, dtype=np.int64)
        for u in range(self.m - 1, 0, -1):
            pair[u] = pair[u + 1] + int(self.read[u] and self.read[u - 1])
        if self.m > 1:
            pair[0] = pair[1]                          # no pair ends at slot 0
        self.pairs_from = pair
        self.memo = {}
        self.cum = {}

    def _f(self, t, rem, prev, b):
        if t == self.m:
            return 1 if b == 0 else 0
        if b < 0 or b > self.pairs_from[t]:       # pairs_from[t]: readable pairs (u-1, u) with u >= t, a bound
            return 0
        key = (t, rem, prev, b)
        v = self.memo.get(key)
        if v is not None:
            return v
        if t in self.bstart and t > 0:
            rem = self.full[self.bstart[t]]
        j = int(self.blk[t])
        if not self.read[t]:
            v = self._f(t + 1, rem, NONE, b)
        else:
            v = 0
            for i, c in enumerate(rem):
                if c:
                    g = self.glyphs[j][i]
                    r2 = rem[:i] + (c - 1,) + rem[i + 1:]
                    v += self._f(t + 1, r2, g, b - (1 if g == prev else 0))
        self.memo[key] = v
        return v

    def count(self):
        """Number of glyph sequences that keep the same-start count."""
        return self._f(0, self.full[0] if self.m else (), NONE, self.k)

    def _choices(self, t, rem, prev, b):
        key = (t, rem, prev, b)
        c = self.cum.get(key)
        if c is None:
            j = int(self.blk[t])
            opts, w = [], []
            for i, cnt in enumerate(rem):
                if cnt:
                    g = self.glyphs[j][i]
                    same = 1 if g == prev else 0
                    r2 = rem[:i] + (cnt - 1,) + rem[i + 1:]
                    f = self._f(t + 1, r2, g, b - same)
                    if f:
                        opts.append((g, r2, b - same))
                        w.append(f)
            tot = sum(w)
            acc, cum = 0, []
            for x in w:
                acc += x
                cum.append(acc / tot)      # exact ratio of Python ints, rounded once to float
            cum[-1] = 1.0
            c = (opts, np.array(cum))
            self.cum[key] = c
        return c

    def glyph_draws(self, n, rng):
        """(n, m) glyph sequences, uniform among those with the observed same-start count."""
        if self.count() == 0:
            raise RuntimeError('no arrangement keeps the observed count (cannot happen for observed data)')
        out = np.full((n, self.m), -1, dtype=np.int64)
        u = rng.random((n, self.m))
        for d in range(n):
            rem, prev, b = (self.full[0] if self.m else ()), NONE, self.k
            for t in range(self.m):
                if t in self.bstart and t > 0:
                    rem = self.full[self.bstart[t]]
                if not self.read[t]:
                    prev = NONE
                    continue
                opts, cum = self._choices(t, rem, prev, b)
                g, rem, b = opts[int(np.searchsorted(cum, u[d, t], side='right'))]
                out[d, t] = g
                prev = g
        return out

    def index_draws(self, n, rng):
        """(n, m) index arrays: s[idx] is a draw of N (same contract as lsq811.null_orders)."""
        G = self.glyph_draws(n, rng)
        idx = np.tile(np.arange(self.m), (n, 1))
        for j in range(self.nblocks):
            inblk = self.blk == j
            for g, lines in self.lines[j].items():
                c = len(lines)
                mask = (G == g) & inblk[None, :]
                pos = np.nonzero(mask)[1].reshape(n, c)        # row-major: each draw's c positions, in order
                perm = np.argsort(rng.random((n, c)), axis=1)
                idx[np.arange(n)[:, None], pos] = lines[perm]
        return idx


def null_index(seqs, n, rng, size=Q.BLOCK):
    """Pure dynamic-programming sampler for every paragraph (reference; slow on long paragraphs with many glyphs)."""
    return [ParagraphSampler(s, size).index_draws(n, rng) for s in seqs]


REJECT_BUDGET = 400 * 500     # proposals per paragraph before the exact count takes over (any n: 400 per draw)
BIG_BUDGET = 40_000 * 500     # used instead when the exact count could be large (audit D13): 40,000 per draw
BIG_DP = 2_000_000            # predicted DP size above which BIG_BUDGET applies


def predicted_dp_size(s, size=Q.BLOCK):
    """An upper bound on the DP's states from the paragraph's composition alone: sum over blocks of the product of
    (n_g + 1) over the block's glyphs, times (glyphs + 1) for prev, times (k + 1) for the budget. Depends only on the
    composition, never on draws, so a budget chosen from it keeps the hybrid exact (audit D1, D13)."""
    s = np.asarray(s)
    blk = Q.blocks(len(s), size)
    tot, G = 0, len(set(int(x) for x in s[s >= 0]))
    for j in range(int(blk.max()) + 1 if len(s) else 0):
        x = s[(blk == j) & (s >= 0)]
        tot += int(np.prod([int(np.sum(x == g)) + 1 for g in set(int(v) for v in x)] or [1]))
    return tot * (G + 1) * (Q.same_adj(s) + 1)


def _rejection(s, n, rng, size, budget):
    """lsq811.null_orders with an explicit proposal budget; None if the budget runs out (draws so far discarded).
    Accepted draws are uniform on the constraint set whatever the number of proposals, so falling back to the exact
    count after a failed attempt leaves every draw exact."""
    m = len(s)
    blk = Q.blocks(m, size)
    r = np.flatnonzero(s >= 0)
    target = Q.same_adj(s)
    out, batch, proposed = [], 64, 0
    while len(out) < n:
        if proposed >= budget:
            return None
        b = min(batch, budget - proposed)
        keys = blk[r][None, :] * 2.0 + rng.random((b, len(r)))
        idx = np.tile(np.arange(m), (b, 1))
        idx[:, r] = r[np.argsort(keys, axis=1)]
        t = s[idx]
        dd = np.sum((t[:, 1:] == t[:, :-1]) & (t[:, 1:] >= 0), axis=1)
        ok = idx[dd == target]
        out.extend(ok[: n - len(out)])
        proposed += b
        if len(ok) == 0:
            batch = min(batch * 4, 200000)
        else:
            batch = min(max(64, int(1.3 * (n - len(out)) * b / len(ok)) + 16), 200000)
    return np.array(out[:n])


def null_index_hybrid(seqs, n, rng, size=Q.BLOCK, stats=None):
    """PHASE_813's sampler: per paragraph, rejection with REJECT_BUDGET * n / 500 proposals (BIG_BUDGET * n / 500 if
    the predicted DP size exceeds BIG_DP), else the exact count. stats (dict, optional) receives the number of
    paragraphs that needed the exact count, the largest DP (memo states) and the seconds spent in the exact branch."""
    import time
    out, nexact, maxdp, tex = [], 0, 0, 0.0
    for s in seqs:
        budget = (BIG_BUDGET if predicted_dp_size(s, size) > BIG_DP else REJECT_BUDGET) * n // 500
        idx = _rejection(s, n, rng, size, budget)
        if idx is None:
            t0 = time.time()
            P = ParagraphSampler(s, size)
            idx = P.index_draws(n, rng)
            nexact += 1
            maxdp = max(maxdp, len(P.memo))
            tex += time.time() - t0
        out.append(idx)
    if stats is not None:
        stats['exact_paragraphs'] = stats.get('exact_paragraphs', 0) + nexact
        stats['max_dp_states'] = max(stats.get('max_dp_states', 0), maxdp)
        stats['exact_sec'] = stats.get('exact_sec', 0.0) + tex
    return out
