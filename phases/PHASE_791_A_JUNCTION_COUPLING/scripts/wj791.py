#!/usr/bin/env python3
"""PHASE_791 library. Word-junction coupling inside Currier A lines.

Unit of analysis: the interior of a line (its words other than the first and the last), paragraph text, words before
the line's first drawing break, uncertain spaces (ZL commas) merged. Lines whose interior has MIN_INT words or more.

J  plug-in mutual information between the last glyph unit of an interior word and the first glyph unit of the next
   interior word, against the same lines with the interior permuted within position bands.
D  J in the written direction minus J in the reversed direction (last unit of the later word, first unit of the
   earlier word); against band permutations and against random reversal of whole interiors.
S  mean of Currier B's junction log-ratio table over Currier A's junctions, against band permutations; and its
   excess over them against the same excess taken with B's table relabelled.

Nothing here reads the manuscript at import.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'PHASE_786_LINE_START_AVOIDANCE' / 'scripts'))
import ls786 as L6  # noqa: E402

MIN_INT = 4      # interior words per line, at least
NBANDS = 3       # position bands of the interior
SMOOTH = 0.5     # added to counts in the log-ratio table


# ------------------------------------------------------------------ data
def load_zl(lang, merge=True, drop_comma_lines=False):
    """-> list of lines (lists of words) of a Currier language: ZL paragraph text, words before the first drawing
    break. merge=True joins words separated by an uncertain space (comma); merge=False splits there."""
    meta, out = {}, []
    for line in open(L6.ZL, encoding='utf-8'):
        m = re.match(r'<(f\w+)>\s+<!(.*)>', line)
        if m:
            g = re.search(r'\$L=(\w)', m.group(2))
            meta[m.group(1)] = g.group(1) if g else '?'
            continue
        m = re.match(r'<(f\w+)\.(\d+),([@+=*])(\w+)>\s+(.*)', line)
        if not m:
            continue
        pg, _, _, typ, raw = m.groups()
        if not typ.startswith('P') or meta.get(pg) != lang:
            continue
        i = raw.find('<->')
        if i >= 0:
            raw = raw[:i]
        t = L6._clean(raw)
        if drop_comma_lines and ',' in t:
            continue
        if merge:
            t = t.replace(',', '')
        words = [w for w in re.split(r'[.,]', t) if w]
        if words:
            out.append(words)
    return out


def load_h(lang):
    """H track paragraph text (no uncertain-space marks; drawing breaks not marked)."""
    return [[w for w in l] for p in L6.load_h() if p['lang'] == lang for l in p['lines']]


def usable(lines):
    """Lines whose words are all readable and whose interior has MIN_INT words or more -> interiors."""
    return [l[1:-1] for l in lines if len(l) - 2 >= MIN_INT and all(w and '@' not in w for w in l)]


class Code:
    """Shared glyph-unit code, so that tables of different corpora line up."""

    def __init__(self):
        self.u = {}

    def ft(self, w):
        us = L6.eva_units(w)
        return self.u.setdefault(us[0], len(self.u)), self.u.setdefault(us[-1], len(self.u))

    @property
    def n(self):
        return len(self.u)


def groups(interiors, code):
    """-> {m: (F, T)}: for interiors of m words, k x m arrays of first and last unit ids."""
    by = {}
    for l in interiors:
        by.setdefault(len(l), []).append([code.ft(w) for w in l])
    return {m: (np.array(v)[:, :, 0], np.array(v)[:, :, 1]) for m, v in sorted(by.items())}


# ------------------------------------------------------------------ statistics
def mi_counts(J):
    n = J.sum()
    if n == 0:
        return 0.0
    P = J / n
    E = P.sum(1, keepdims=True) @ P.sum(0, keepdims=True)
    m = P > 0
    return float((P[m] * np.log2(P[m] / E[m])).sum())


def joint(G, K, kind='fwd'):
    """Joint count table (K x K) over all interior pairs. fwd: last unit of word i, first unit of word i+1.
    rev: last unit of word i+1, first unit of word i. lag2: last unit of word i, first unit of word i+2."""
    J = np.zeros(K * K)
    for F, T in G.values():
        if kind == 'fwd':
            a, b = T[:, :-1], F[:, 1:]
        elif kind == 'rev':
            a, b = T[:, 1:], F[:, :-1]
        else:
            a, b = T[:, :-2], F[:, 2:]
        J += np.bincount((a * K + b).ravel(), minlength=K * K)
    return J.reshape(K, K)


def band_perm(G, rng, nbands=NBANDS):
    """Each interior permuted within its position bands (np.array_split of the positions)."""
    out = {}
    for m, (F, T) in G.items():
        band = np.concatenate([np.full(len(ix), b) for b, ix in enumerate(np.array_split(np.arange(m), nbands))])
        o = np.argsort(rng.random(F.shape) + band[None, :], axis=1)
        out[m] = (np.take_along_axis(F, o, 1), np.take_along_axis(T, o, 1))
    return out


def full_perm(G, rng):
    return band_perm(G, rng, 1)


def band_perm_mirror(G, rng, nbands=NBANDS):
    """band_perm with the bands laid out from the end of the interior."""
    R = {m: (F[:, ::-1], T[:, ::-1]) for m, (F, T) in G.items()}
    return {m: (F[:, ::-1], T[:, ::-1]) for m, (F, T) in band_perm(R, rng, nbands).items()}


def flip(G, rng):
    """Each interior reversed as a whole with probability one half."""
    out = {}
    for m, (F, T) in G.items():
        r = rng.random(len(F)) < 0.5
        F2, T2 = F.copy(), T.copy()
        F2[r], T2[r] = F[r][:, ::-1], T[r][:, ::-1]
        out[m] = (F2, T2)
    return out


def obs_exp(G, K, rng, nshuf=200):
    O = joint(G, K)
    E = np.zeros_like(O)
    for _ in range(nshuf):
        E += joint(band_perm(G, rng), K)
    return O, E / nshuf


def logratio(G, K, rng, nshuf=200):
    """Junction table of a corpus: log of observed over band-permutation expected counts (smoothed)."""
    O, E = obs_exp(G, K, rng, nshuf)
    return np.log((O + SMOOTH) / (E + SMOOTH))


def measures(G, K, W=None):
    Jc = joint(G, K)
    jf, jr = mi_counts(Jc), mi_counts(joint(G, K, 'rev'))
    out = {'J': jf, 'Jrev': jr, 'D': jf - jr, 'Jlag2': mi_counts(joint(G, K, 'lag2'))}
    if W is not None:
        out['S'] = float((Jc * W).sum() / Jc.sum())
    return out


def p_high(obs, null):
    null = np.asarray(null)
    return float((1 + np.sum(null >= obs)) / (len(null) + 1))


def test(G, K, rng, nperm, W=None, nbands=NBANDS):
    """-> dict. J, D (two nulls) and S with one-sided p; excess = observed minus band-permutation mean."""
    obs = measures(G, K, W)
    nb, E = [], np.zeros((K, K))
    for _ in range(nperm):
        Gp = band_perm(G, rng, nbands)
        nb.append(measures(Gp, K, W))
        E += joint(Gp, K)
    E /= nperm
    nf = [measures(flip(G, rng), K)['D'] for _ in range(nperm)]
    res = {'n_lines': int(sum(len(F) for F, _ in G.values())),
           'n_pairs': int(sum(F.shape[0] * (F.shape[1] - 1) for F, _ in G.values()))}
    for k in obs:
        x = np.array([q[k] for q in nb])
        res[k] = {'obs': obs[k], 'null_mean': float(x.mean()), 'null_sd': float(x.std()),
                  'excess': obs[k] - float(x.mean()), 'z': float((obs[k] - x.mean()) / x.std()) if x.std() > 0 else 0.0,
                  'p': p_high(obs[k], x)}
    x = np.array(nf)
    res['D']['p_flip'] = p_high(obs['D'], x)
    res['D']['flip_sd'] = float(x.std())
    if W is not None:
        Jc = joint(G, K)
        dev = (Jc - E) / Jc.sum()          # the junction table minus its band-permutation expectation
        sx = float((dev * W).sum())        # = the S excess
        x = np.array([(dev * scramble(W, rng)).sum() for _ in range(nperm)])
        res['S']['p_scr'] = p_high(sx, x)
        res['S']['scr_mean'], res['S']['scr_sd'] = float(x.mean()), float(x.std())
    return res


ALPHA_J = 0.002  # tightened in calibration: the band null is slightly lenient under A's exact position profile


def verdicts(res, alpha=0.01):
    v = {'J': 'PRESENT' if res['J']['p'] <= ALPHA_J else 'NOT DETECTED',
         'D': 'DIRECTIONAL' if max(res['D']['p'], res['D']['p_flip']) <= alpha else 'NOT SHOWN DIRECTIONAL'}
    if 'S' in res:
        v['S'] = "ALIGNED WITH B'S TABLE" if max(res['S']['p'], res['S']['p_scr']) <= alpha else 'NOT DETECTED'
    return v


def boot_excess(G, K, rng, nboot=400, nshuf=20):
    """Bootstrap over lines (within interior length) of the J excess -> array of nboot values."""
    out = []
    for _ in range(nboot):
        B = {}
        for m, (F, T) in G.items():
            ix = rng.integers(0, len(F), len(F))
            B[m] = (F[ix], T[ix])
        o = mi_counts(joint(B, K))
        out.append(o - np.mean([mi_counts(joint(band_perm(B, rng), K)) for _ in range(nshuf)]))
    return np.array(out)


# ------------------------------------------------------------------ worlds (calibration)
def pos_scores(G, K):
    """Mean relative position (0..1) of interior words by (first unit, last unit) class; unseen classes 0.5."""
    s, c = np.zeros((K, K)), np.zeros((K, K))
    for m, (F, T) in G.items():
        rel = np.tile(np.arange(m) / (m - 1), (len(F), 1))
        np.add.at(s, (F.ravel(), T.ravel()), rel.ravel())
        np.add.at(c, (F.ravel(), T.ravel()), 1)
    return np.where(c > 0, s / np.maximum(c, 1), 0.5)


def world_slot(G, rng):
    """No adjacency rule, A's exact position profile: at each position of the interior, words exchanged among
    the lines of the same interior length."""
    out = {}
    for m, (F, T) in G.items():
        o = np.argsort(rng.random(F.shape), axis=0)
        out[m] = (np.take_along_axis(F, o, 0), np.take_along_axis(T, o, 0))
    return out


def withinword_table(G, WB, K):
    """Calibration rule that is not B's and not random: last-by-first unit log ratio within the words of G (no order
    used), centred and scaled to W_B's spread over the cells active in W_B."""
    C = np.zeros((K, K))
    for F, T in G.values():
        np.add.at(C, (T.ravel(), F.ravel()), 1)
    E = C.sum(1, keepdims=True) @ C.sum(0, keepdims=True) / C.sum()
    act = (np.abs(WB).sum(1) > 0)[:, None] & (np.abs(WB).sum(0) > 0)[None, :]
    Wa = np.log((C + SMOOTH) / (E + SMOOTH))
    Wa = (Wa - Wa[act].mean()) * (WB[act].std() / Wa[act].std())
    return np.where(act, Wa, 0.0)


def world_position(G, M, beta, rng):
    """No adjacency rule: each interior ordered by beta * (class position score) plus Gumbel noise."""
    out = {}
    for m, (F, T) in G.items():
        o = np.argsort(beta * M[F, T] + rng.gumbel(size=F.shape), axis=1)
        out[m] = (np.take_along_axis(F, o, 1), np.take_along_axis(T, o, 1))
    return out


def pos_mi(G, K):
    """MI between an interior word's position band and its first unit, plus the same for its last unit."""
    tot = 0.0
    for which in (0, 1):
        J = np.zeros((NBANDS, K))
        for m, FT in G.items():
            band = np.concatenate([np.full(len(ix), b) for b, ix in enumerate(np.array_split(np.arange(m), NBANDS))])
            X = FT[which]
            np.add.at(J, (np.tile(band, (len(X), 1)).ravel(), X.ravel()), 1)
        tot += mi_counts(J)
    return tot


def world_rule(G, Wt, lam, rng, sweeps=8, start=None, sym=False):
    """Order made by a pair rule: from a full permutation, Metropolis swaps of interior words under
    score = lam * sum of Wt[last unit of word i, first unit of word i+1]. Wt is any K x K table.
    sym=True adds Wt[last unit of word i+1, first unit of word i]: a likeness of neighbours that reads the same
    forwards and backwards, so it is not a rule of the written direction."""
    out = {}
    for m, (F, T) in (start or full_perm(G, rng)).items():
        F, T = F.copy(), T.copy()
        k = len(F)
        rows = np.arange(k)
        for _ in range(sweeps * m):
            i = rng.integers(0, m, k)
            j = rng.integers(0, m, k)

            def score(F, T):
                s = (Wt[T[:, :-1], F[:, 1:]]).sum(1)
                return s + (Wt[T[:, 1:], F[:, :-1]]).sum(1) if sym else s
            s0 = score(F, T)
            F2, T2 = F.copy(), T.copy()
            F2[rows, i], F2[rows, j] = F[rows, j], F[rows, i]
            T2[rows, i], T2[rows, j] = T[rows, j], T[rows, i]
            acc = np.log(rng.random(k)) < lam * (score(F2, T2) - s0)
            F[acc], T[acc] = F2[acc], T2[acc]
        out[m] = (F, T)
    return out


def scramble(Wt, rng):
    """The same table with unit labels permuted on both sides (among the units that occur as a word's last unit,
    and among those that occur as a first unit): a rule of the same strength that is not B's."""
    r, c = np.flatnonzero(np.abs(Wt).sum(1) > 0), np.flatnonzero(np.abs(Wt).sum(0) > 0)
    out = Wt.copy()
    out[np.ix_(r, c)] = Wt[np.ix_(rng.permutation(r), rng.permutation(c))]
    return out


# ------------------------------------------------------------------ line edges (descriptive)
def edge_test(lines, code, rng, nperm, which='first'):
    """First pair (first word -> second word) or last pair (next-to-last -> last) of whole lines, against the
    interior permuted within bands with the line's first and last word fixed; for the last pair the bands are laid
    out from the end of the line."""
    K_local = None
    by = {}
    for l in lines:
        if len(l) - 2 >= MIN_INT and all(w and '@' not in w for w in l):
            by.setdefault(len(l), []).append([code.ft(w) for w in l])
    K_local = code.n
    A = {m: (np.array(v)[:, :, 0], np.array(v)[:, :, 1]) for m, v in by.items()}

    def stat(inner):
        J = np.zeros(K_local * K_local)
        for m, (F, T) in A.items():
            Fi, Ti = inner[m - 2]
            a, b = (T[:, 0], Fi[:, 0]) if which == 'first' else (Ti[:, -1], F[:, -1])
            J += np.bincount(a * K_local + b, minlength=K_local * K_local)
        return mi_counts(J.reshape(K_local, K_local))

    inner = {m - 2: (F[:, 1:-1], T[:, 1:-1]) for m, (F, T) in A.items()}
    obs = stat(inner)
    perm = band_perm if which == 'first' else band_perm_mirror
    x = np.array([stat(perm(inner, rng)) for _ in range(nperm)])
    return {'obs': obs, 'null_mean': float(x.mean()), 'null_sd': float(x.std()), 'excess': obs - float(x.mean()),
            'z': float((obs - x.mean()) / x.std()), 'p': p_high(obs, x), 'n': int(sum(len(F) for F, _ in A.values()))}
