#!/usr/bin/env python3
"""PHASE_816 machinery: is Currier B a position-keyed carrier? (rank decoding with position keys)

Idea (the user's "carrier wave", 2026-12-11; Trithemius's Polygraphia c. 1508). Suppose each token is
t_i = A_{c_i}(u_i): a hidden unit u_i (a message letter or word) written with a table A_c chosen by the token's place
in the line, c_i. Within one place the table is a relabelling, so the tokens seen at place c have the frequency profile
of the hidden units. Replacing every token by its frequency RANK among the tokens at the same place ("rank decoding",
PHASE_775's method with a different key) maps equal hidden units to equal symbols across places, and the hidden text's
order reappears as order among the ranks. If B's position dependence is only a writing habit, ranking within places
gains nothing over global ranks.

Keys (the context c_i of token i; slot positions count uncertain words, which are words of the manuscript):
  K0   none: global frequency rank (the reference)
  KZ   zone: first slot of the line, last slot, other (PHASE_757's zones)
  KI   slot index in the line, 0..IMAX (IMAX and beyond pooled)
  KIL  slot index as KI, with the last slot of a line as its own context
Statistic and key gain as PHASE_775 (key775.Decoder.stat): S = plug-in mutual information of consecutive decoded
symbols within a line (ranks 1..20, 21+ pooled); dS = S - mean S(null); key gain G_K = dS_K - dS_K0.
Null EF-P_K (design consult A1): PHASE_774's exact edge-frame permutation within folio x line type, with the key's
context added to the cell: (group, zone, key context, first glyph unit, last two glyph units). Under EF-P_K every
position keeps both its global-rank symbol's token multiset and its key context, so the place -> vocabulary marginal
(which a place-keyed table and B's own position habits both create) is held, and dS is an order statistic. G_K uses
K0 rescored under the same EF-P_K samples. Plain EF (PHASE_775's cells, shared samples) is kept as a descriptive arm
comparable with C2093. Nothing is run at import.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PH = HERE.parents[1]
ROOT = PH.parent


def _imp(name, rel):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


K5 = _imp('key775', 'phases/PHASE_775_BOUNDARY_KEY/scripts/key775.py')
E = K5.E                                   # ef774
IMAX = 10
KEYS = ('K0', 'KZ', 'KI', 'KIL')


def slot_index(C):
    """Slot index of every position within its line (0-based; blockers count)."""
    n = len(C.tok)
    idx = np.zeros(n, dtype=np.int64)
    start = np.r_[0, np.flatnonzero(np.diff(C.line_of)) + 1]
    for s, e in zip(start, np.r_[start[1:], n]):
        idx[s:e] = np.arange(e - s)
    return idx


class PosDecoder(K5.Decoder):
    """key775.Decoder with position contexts; decode() and stat() are inherited unchanged."""

    def __init__(self, C, key):
        super().__init__(C, 'K0')          # builds pairs, global counts; K0 contexts
        self.key = key
        idx = slot_index(C)
        if key == 'K0':
            ctx = np.zeros(len(C.tok), dtype=np.int64)
        elif key == 'KZ':
            ctx = C.zone.copy()
        elif key == 'KI':
            ctx = np.minimum(idx, IMAX)
        elif key == 'KIL':
            ctx = np.where(C.zone == 2, IMAX + 1, np.minimum(idx, IMAX))
        else:
            raise ValueError(key)
        self._ctx = ctx

    def contexts(self, tok):
        return self._ctx


def key_context(C, key):
    idx = slot_index(C)
    if key in ('K0', 'KZ'):
        return np.zeros(len(C.tok), dtype=np.int64)      # zone is already in the EF cell
    if key == 'KI':
        return np.minimum(idx, IMAX)
    if key == 'KIL':
        return np.where(C.zone == 2, IMAX + 1, np.minimum(idx, IMAX))
    raise ValueError(key)


class PCorpus(E.Corpus):
    """ef774.Corpus whose cells also hold a per-position extra key (the key context): EF-P."""

    def __init__(self, lines, folios, key, sig=E.sig_fl2, ns=(2,)):
        super().__init__(lines, folios, sig=sig, ns=ns)
        extra = key_context(self, key)
        sig_id = {}
        vsig = np.array([sig_id.setdefault(sig(w), len(sig_id)) for w in self.vocab], dtype=np.int64)
        n = len(self.tok)
        cell_key, cell = {}, np.full(n, -1, dtype=np.int64)
        for q in range(n):
            if self.tok[q] >= 0:
                k = (int(self.fol_of[q]), int(self.zone[q]), int(extra[q]), int(vsig[self.tok[q]]))
                cell[q] = cell_key.setdefault(k, len(cell_key))
        self.cell = cell
        self.n_cells = len(cell_key)
        movable = cell >= 0
        self.mpos = np.flatnonzero(movable)
        self.P = self.mpos[np.argsort(cell[self.mpos], kind='stable')]
        cs = np.bincount(cell[self.mpos], minlength=len(cell_key))
        self.cell_sizes = cs
        self.frac_movable = float(cs[cs >= 2].sum() / max(1, movable.sum()))
        # effective movable: positions in cells holding at least two distinct tokens
        distinct = {}
        for q in self.mpos:
            distinct.setdefault(int(cell[q]), set()).add(int(self.tok[q]))
        eff = np.array([len(distinct[int(cell[q])]) >= 2 for q in self.mpos])
        self.frac_effective = float(eff.mean()) if len(eff) else 0.0


def run(lines, groups, keys=KEYS, R=2000, seed=0):
    """Primary: for each key K, EF-P_K samples; dS_K and dS_K0 on the same samples; G_K = dS_K - dS_K0.
    Descriptive: PHASE_775's plain EF with shared samples (comparable with C2093)."""
    rng = np.random.default_rng(seed)
    out = {'EFP': {}, 'EF_plain': None}
    for k in keys:
        if k == 'K0':
            continue
        Ck = PCorpus(lines, groups, k)
        D0, Dk = PosDecoder(Ck, 'K0'), PosDecoder(Ck, k)
        o0, ok_, o0_2, ok_2 = D0.stat(Ck.tok), Dk.stat(Ck.tok), D0.stat(Ck.tok, lag=2), Dk.stat(Ck.tok, lag=2)
        n0, nk, n0_2, nk_2 = [], [], [], []
        for _ in range(R):
            t = Ck.sample(rng)
            n0.append(D0.stat(t))
            nk.append(Dk.stat(t))
            n0_2.append(D0.stat(t, lag=2))
            nk_2.append(Dk.stat(t, lag=2))
        n0, nk = np.array(n0), np.array(nk)
        gv = nk - n0
        g_obs = ok_ - o0
        out['EFP'][k] = {'S_K': ok_, 'S_K0': o0, 'dS_K': ok_ - float(nk.mean()), 'dS_K0': o0 - float(n0.mean()),
                         'z_K': (ok_ - float(nk.mean())) / max(float(nk.std(ddof=1)), 1e-12),
                         'G': g_obs - float(gv.mean()), 'G_sd': float(gv.std(ddof=1)),
                         'G_p': float((1 + (gv >= g_obs).sum()) / (1 + R)),
                         'G_lag2': (ok_2 - o0_2) - float((np.array(nk_2) - np.array(n0_2)).mean()),
                         'cells': {'n_cells': Ck.n_cells, 'frac_movable': Ck.frac_movable,
                                   'frac_effective': Ck.frac_effective}}
    out['EF_plain'] = run_plain(lines, groups, keys, R=min(R, 500), seed=seed + 1)
    return out


def run_plain(lines, groups, keys=KEYS, R=200, seed=0):
    """Descriptive: S, the plain EF null and G for each key with shared samples (PHASE_775's run with PosDecoder)."""
    rng = np.random.default_rng(seed)
    C = E.Corpus(lines, groups, sig=E.sig_fl2, ns=(2,))
    Ds = {k: PosDecoder(C, k) for k in keys}
    obs = {k: D.stat(C.tok) for k, D in Ds.items()}
    obs2 = {k: D.stat(C.tok, lag=2) for k, D in Ds.items()}
    null = {k: [] for k in keys}
    null2 = {k: [] for k in keys}
    for _ in range(R):
        t = C.sample(rng)
        for k, D in Ds.items():
            null[k].append(D.stat(t))
            null2[k].append(D.stat(t, lag=2))
    out = {}
    for k in keys:
        v = np.array(null[k])
        out[k] = {'S': obs[k], 'null_mean': float(v.mean()), 'null_sd': float(v.std(ddof=1)),
                  'dS': obs[k] - float(v.mean()), 'z': (obs[k] - float(v.mean())) / max(float(v.std(ddof=1)), 1e-12),
                  'p': float((1 + (v >= obs[k]).sum()) / (1 + R))}
    v0 = np.array(null['K0'])
    for k in keys:
        if k == 'K0':
            continue
        g_obs = obs[k] - obs['K0']
        gv = np.array(null[k]) - v0
        out[k]['G'] = g_obs - float(gv.mean())
        out[k]['G_p'] = float((1 + (gv >= g_obs).sum()) / (1 + R))
        g2_obs = obs2[k] - obs2['K0']
        g2v = np.array(null2[k]) - np.array(null2['K0'])
        out[k]['G_lag2'] = g2_obs - float(g2v.mean())
    out['_cells'] = {'n_cells': C.n_cells, 'frac_movable': C.frac_movable}
    return out
