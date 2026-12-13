#!/usr/bin/env python3
"""PHASE_817 controls: running-key carriers written in B's skeleton (POS), and adapters for the no-message and
message-without-running-key controls of PHASES 812-816 (NEG, CROSS). Currier B's own token order is never scored here.

Running-key carrier (POS). Hidden units: a plaintext's letters, one per certain slot of B's skeleton (gen816's letter
stream). A counter n runs over every word position (uncertain ones included) and restarts at each paragraph, at each
page, or never; the table of a slot is c = n mod P. With slip rate eps, at each line start the counter slips by +1 or -1
(equal odds) with probability eps, for the rest of the restart unit.
  form 'class' (the carrier wave on B's own choices): each column c hashes B's vocabulary into the 26 letter classes;
      a slot with letter u takes a token from B's list at its place (exact slot, KI), restricted to the types that
      column c puts in class u, with B's place counts as weights (fallback: B's global list, same restriction).
      balance 'random': uniform random hash (a type's frequency is modulated by the column);
      balance 'balanced': classes filled greedily so that each letter's class carries B mass in proportion to the
      letter's frequency in the stream (column-independent type frequencies: the declared blind spot).
  form 'table' (Polygraphia's Ave Maria tables): each column is a table of 26 letters x h distinct words drawn from
      B's global list by frequency without replacement; a slot takes table_c[u] (one of the h at random). No place
      structure.
  lam < 1: each certain slot is free with probability 1 - lam (a token from B's place list, no key, no letter used);
      the counter still advances.
Nothing is run at import.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PH = HERE.parents[0]
ROOT = HERE.parents[2]
D816 = ROOT / 'phases' / 'PHASE_816_POSITION_KEYED_CARRIER' / 'scripts'
for d in (str(HERE), str(D816)):
    if d not in sys.path:
        sys.path.insert(0, d)
import gen816 as GN  # noqa: E402

G = GN.G
LETTERS = [chr(c) for c in range(ord('a'), ord('z') + 1)]
LIDX = {ch: i for i, ch in enumerate(LETTERS)}


def _imp(name, rel):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


# ------------------------------------------------------------------ B's skeleton and marginals
def skeleton():
    return GN.b_skeleton()


def groups_of(sk):
    return GN.ef_groups(sk)


_MARG = {}


def b_marginals(sk):
    """B's vocabulary (global frequency order), global counts and per-slot (KI) counts as index arrays. A position
    marginal, the exposure class of PHASE_775/816's lists."""
    if 'm' in _MARG:
        return _MARG['m']
    glob = Counter(w for ln in sk['lines'] for w in ln if w is not None)
    vocab = [t for t, _ in sorted(glob.items(), key=lambda x: (-x[1], x[0]))]
    vi = {t: i for i, t in enumerate(vocab)}
    gc = np.array([glob[t] for t in vocab], float)
    by = {}
    for ln in sk['lines']:
        for p, w in enumerate(ln):
            if w is not None:
                by.setdefault(GN.place_of(ln, p, 'KI'), Counter())[vi[w]] += 1
    place = {c: (np.array(list(v.keys()), np.int64), np.array(list(v.values()), float)) for c, v in by.items()}
    _MARG['m'] = (vocab, gc, place)
    return _MARG['m']


# ------------------------------------------------------------------ the running counter
def counters(sk, restart, P, eps, rng):
    """Column of every word position (list of lists aligned with sk['lines'])."""
    groups = groups_of(sk)
    page = [g.rsplit('|', 1)[0] for g in groups]
    head = [g.rsplit('|', 1)[1] == 'H' for g in groups]
    out, n, prev = [], 0, None
    for i, ln in enumerate(sk['lines']):
        new_page = i == 0 or page[i] != prev
        if restart == 'paragraph' and (new_page or head[i]):
            n = 0
        elif restart == 'folio' and new_page:
            n = 0
        elif eps > 0 and rng.random() < eps and i > 0 and not new_page:
            n += 1 if rng.random() < 0.5 else -1
        out.append([(n + p) % P for p in range(len(ln))])
        n += len(ln)
        prev = page[i]
    return out


# ------------------------------------------------------------------ hashes
def random_hash(V, rng):
    return rng.integers(0, 26, size=V)


def balanced_hash(gc, lfreq, rng):
    """Greedy: types in descending B frequency (ties random) go to the letter with the largest remaining deficit."""
    target = lfreq / lfreq.sum() * gc.sum()
    have = np.zeros(26)
    h = np.zeros(gc.shape[0], np.int64)
    order = np.lexsort((rng.random(gc.shape[0]), -gc))
    for t in order:
        d = target - have
        best = np.flatnonzero(d == d.max())
        u = int(best[int(rng.integers(best.shape[0]))])
        h[t] = u
        have[u] += gc[t]
    return h


# ------------------------------------------------------------------ the carrier
def running_key(stream, sk, P, seed, form='class', balance='random', restart='paragraph', h=1, lam=1.0, eps=0.0):
    rng = np.random.default_rng(seed)
    n_slots = sum(1 for ln in sk['lines'] for w in ln if w is not None)
    assert len(stream) == n_slots, (len(stream), n_slots)
    assert form in ('class', 'table') and balance in ('random', 'balanced') and restart in ('paragraph', 'folio', 'global')
    vocab, gc, place = b_marginals(sk)
    V = len(vocab)
    lf = np.bincount([LIDX[u] for u in stream], minlength=26).astype(float)
    col = counters(sk, restart, P, eps, rng)
    hashes, tables = {}, {}

    def hash_of(c):
        if c not in hashes:
            hashes[c] = random_hash(V, rng) if balance == 'random' else balanced_hash(gc, lf, rng)
        return hashes[c]

    def table_of(c):
        if c not in tables:
            idx = rng.choice(V, size=26 * h, replace=False, p=gc / gc.sum())
            tables[c] = idx.reshape(26, h)
        return tables[c]

    out, it = [], iter(stream)
    for i, ln in enumerate(sk['lines']):
        cur = []
        for p, w in enumerate(ln):
            if w is None:
                cur.append(None)
                continue
            u = LIDX[next(it)]
            c = col[i][p]
            pl_idx, pl_w = place.get(GN.place_of(ln, p, 'KI'), (None, None))
            if lam < 1.0 and rng.random() >= lam:
                t = int(pl_idx[int(rng.choice(pl_idx.shape[0], p=pl_w / pl_w.sum()))])
            elif form == 'table':
                t = int(table_of(c)[u, int(rng.integers(h))])
            else:
                hc = hash_of(c)
                m = hc[pl_idx] == u
                if m.any():
                    ci, cw = pl_idx[m], pl_w[m]
                else:
                    gm = np.flatnonzero(hc == u)
                    if gm.shape[0] == 0:          # no type of B in this class under column c (cannot happen in practice)
                        gm = np.arange(V)
                    ci, cw = gm, gc[gm]
                t = int(ci[int(rng.choice(ci.shape[0], p=cw / cw.sum()))])
            cur.append(vocab[t])
        out.append(cur)
    return out


def letters_for(pt, sk, offset):
    st, end = GN.letter_stream(G.plaintext_words(pt), sk, offset=offset, return_end=True)
    return st, end


def iid_letters(stream, seed):
    """No message: i.i.d. letters at the stream's own letter frequencies (same length)."""
    rng = np.random.default_rng(seed)
    f = np.bincount([LIDX[u] for u in stream], minlength=26).astype(float)
    return [LETTERS[i] for i in rng.choice(26, size=len(stream), p=f / f.sum())]


def lag_copier(sk, seed, k=24, rho=0.1):
    """No message, no table: a habit3 stream (PHASE_768) in which each certain token is, with probability rho,
    replaced by the token k positions earlier in the running word count of its paragraph (when that position exists
    and is certain; copies of copies allowed). A running-count dependence without a key."""
    rng = np.random.default_rng(seed)
    base = G.HR.habit3_lines(sk, seed + 1)
    groups = groups_of(sk)
    page = [g.rsplit('|', 1)[0] for g in groups]
    head = [g.rsplit('|', 1)[1] == 'H' for g in groups]
    out, run, prev = [], [], None
    for i, ln in enumerate(base):
        if i == 0 or page[i] != prev or head[i]:
            run = []
        cur = []
        for w in ln:
            if w is not None and len(run) >= k and run[-k] is not None and rng.random() < rho:
                w = run[-k]
            cur.append(w)
            run.append(w)
        out.append(cur)
        prev = page[i]
    return out


# ------------------------------------------------------------------ PHASE_813's stored Timm members (no message)
GEN813 = ROOT / 'external' / 'phase813_gen'
_SK812 = {}


def timm813(name, k):
    """Member k (0-based) of PHASE_813's stored ensemble `name` (ts_page, ts_position, ts_align25/50/100), placed in
    PHASE_812's skeleton; groups page|H for paragraph-initial lines."""
    if 'sk' not in _SK812:
        L2 = _imp('lsq812', 'phases/PHASE_812_LINE_START_GENERATORS/scripts/lsq812.py')
        _SK812['sk'] = L2.skeleton()
        _SK812['L2'] = L2
    sk, L2 = _SK812['sk'], _SK812['L2']
    path = GEN813 / f'run813_{name}.jsonl'
    with open(path, 'rb') as f:
        for j, raw in enumerate(f):
            if j == k:
                x = json.loads(raw.decode('utf-8'))
                break
        else:
            raise IndexError(k)
    assert 'error' not in x
    gen = x['lines']
    assert len(gen) == len(sk['lines'])
    lines = []
    for ws, g in zip(sk['lines'], gen):
        assert len(g) == sum(1 for w in ws if w is not None)
        itg = iter(g)
        lines.append([None if w is None else next(itg) for w in ws])
    L2.check_alignment(sk, lines, f'{name}:{k}')
    groups = [f'{f}|{"H" if pi else "B"}' for f, pi in zip(sk['folio'], sk['par_initial'])]
    return lines, groups, x['seed']
