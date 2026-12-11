#!/usr/bin/env python3
"""PHASE_811 library: does the order of line-start glyphs carry anything beyond the same-glyph avoidance (C2101)?

Data unit: one paragraph's INTERIOR start sequence (lines 4 to the one before last, PHASE_788's definition), integer
glyph codes, -1 for an unreadable start (never equal to anything, never tabulated). Each interior line also carries
the TAIL of its first word (the word without its first glyph unit) as an integer id, -1 if empty or unreadable.

Null (N): inside each paragraph the readable interior lines are permuted uniformly among the arrangements that keep
the paragraph's count of adjacent same-start pairs; unreadable lines keep their slots (audit D12). The count condition
keeps the avoidance (C2101) in the null. Draws are exact (rejection sampling per paragraph). With
size=BLOCK_ROBUST the interior is cut into near-equal consecutive blocks of at most 4 lines and lines move only inside
their block (N_B4: keeps slow drift through the paragraph, C2112, out of the null; it also keeps much of any local
co-occurrence, so it has less power; descriptive).

Statistics (adjacent interior pairs with both starts readable; glyphs with fewer than MIN_GLYPH interior starts pooled
into OTHER):
  G2        deviance of the K x K table from quasi-independence (diagonal and OTHER->OTHER blanked; IPF fit)
  ASYM      Bowker asymmetry over off-diagonal cell pairs: sum (n_ab - n_ba)^2 / (n_ab + n_ba)
  LOOK      adjacent pairs whose starts are a look-alike pair (LOOKALIKE, unordered; raw glyphs, not pooled)
  G2L2      G2 at lag 2
  ASYM_TRIM ASYM over pairs touching neither the first nor the last interior slot (audit D7)
  ALIKE     adjacent pairs whose first words have the same non-empty tail (C2102-type likeness, audit D8);
            split into ALIKE_SAME (same start too: the same word) and ALIKE_DIFF (different starts)
  ALIKE_QO  pairs with different starts whose tails agree once a leading `o` is dropped from the tail of a `q` start
            (catches qokeedy/okeedy, which ALIKE cannot; confirmation pass E1)
  G2_NA, ASYM_NA    G2 and ASYM with the ALIKE pairs removed
  G2_NAQ, ASYM_NAQ  G2 and ASYM with the ALIKE and ALIKE_QO pairs removed
Nothing here is run at import.
"""
from __future__ import annotations

import math
import sys
from itertools import combinations
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'PHASE_788_LINE_START_POSITION' / 'scripts'))
import ls788 as L8  # noqa: E402

L6 = L8.L6
BLOCK = 10 ** 6          # primary: one block = the whole interior
BLOCK_ROBUST = 4
MIN_GLYPH = 15
GALLOWS = ('t', 'k', 'p', 'f')
BENCHED = ('cth', 'ckh', 'cph', 'cfh')
LOOKALIKE = ({'ch', 'sh'},) + tuple({a, b} for a, b in combinations(GALLOWS, 2)) + \
    tuple({a, b} for a, b in combinations(BENCHED, 2))
MAX_PROPOSALS = 2_000_000


class SlowSampler(RuntimeError):
    pass


# ------------------------------------------------------------------ data
def interior_corpus(paras, lang):
    """-> dict(seqs, tails, names, tcode, K, other, table_labels, look). seqs as ls788.interior(ls788.corpus(...))."""
    c = L8.corpus(paras, lang)
    names = {v: k for k, v in c['code'].items()}
    seqs = L8.interior(c['seqs'])
    # tails, built in parallel with ls788.corpus / ls788.interior and checked against them
    ps = [p for p in paras if p['lang'] == lang and len(p['lines']) - 1 >= 3]
    tid, tails, tails_qo = {}, [], []
    for p in ps:
        body = p['lines'][1:]                       # lines 2..n (head dropped), as L6.start_seqs
        if len(body) - 3 < 3:
            continue
        t, tq = [], []
        for ws in body[2:-1]:
            u = L6.eva_units(ws[0]) if ws and ws[0] else []
            ok = len(u) > 1 and '@' not in u
            tail = ''.join(u[1:]) if ok else ''
            tail_qo = ''.join(u[2:]) if ok and u[0] == 'q' and u[1] == 'o' else tail
            t.append(-1 if not tail else tid.setdefault(tail, len(tid)))
            tq.append(-1 if not tail_qo else tid.setdefault(tail_qo, len(tid)))
        tails.append(np.array(t, dtype=np.int64))
        tails_qo.append(np.array(tq, dtype=np.int64))
    assert [len(s) for s in seqs] == [len(t) for t in tails] == [len(t) for t in tails_qo]
    d = finish(seqs, names)
    d['tails'], d['tails_qo'] = tails, tails_qo
    return d


def finish(seqs, names):
    lab = np.concatenate(seqs)
    cnt = np.bincount(lab[lab >= 0], minlength=len(names))
    keep = [g for g in np.argsort(-cnt, kind='stable') if cnt[g] >= MIN_GLYPH]
    tcode = {int(g): i for i, g in enumerate(keep)}
    other = len(keep)
    look = np.zeros((len(names), len(names)), dtype=bool)
    for a in range(len(names)):
        for b in range(len(names)):
            if a != b and {names[a], names[b]} in LOOKALIKE:
                look[a, b] = True
    return {'seqs': seqs, 'names': names, 'tcode': tcode, 'K': other + 1, 'other': other,
            'table_labels': [names[g] for g in keep] + ['OTHER'], 'look': look}


def to_table_codes(x, d):
    out = np.full(x.shape, -1, dtype=np.int64)
    for g, t in d['tcode'].items():
        out[x == g] = t
    out[(x >= 0) & (out < 0)] = d['other']
    return out


# ------------------------------------------------------------------ null sampler
def blocks(m, size=BLOCK):
    nb = max(1, math.ceil(m / size))
    edges = np.linspace(0, m, nb + 1).round().astype(int)
    out = np.empty(m, dtype=np.int64)
    for b in range(nb):
        out[edges[b]:edges[b + 1]] = b
    return out


def same_adj(s):
    return int(np.sum((s[1:] == s[:-1]) & (s[1:] >= 0)))


def null_orders(s, n, rng, size=BLOCK, condition=True, maxbatch=200000):
    """n index arrays: s[idx] moves readable lines among readable slots (inside blocks), unreadable lines stay, and
    (condition=True) keeps the count of adjacent same-start pairs. Raises SlowSampler past MAX_PROPOSALS."""
    m = len(s)
    blk = blocks(m, size)
    r = np.flatnonzero(s >= 0)
    target = same_adj(s)
    out = []
    batch, proposed = 64, 0
    while len(out) < n:
        keys = blk[r][None, :] * 2.0 + rng.random((batch, len(r)))
        idx = np.tile(np.arange(m), (batch, 1))
        idx[:, r] = r[np.argsort(keys, axis=1)]
        t = s[idx]
        dd = np.sum((t[:, 1:] == t[:, :-1]) & (t[:, 1:] >= 0), axis=1)
        ok = idx[dd == target] if condition else idx
        out.extend(ok[: n - len(out)])
        proposed += batch
        if proposed > MAX_PROPOSALS and len(out) < n:
            raise SlowSampler(f'acceptance below {len(out) / proposed:.2e} for a paragraph of {m} lines')
        if len(ok) == 0:
            batch = min(batch * 4, maxbatch)
        else:
            batch = min(max(64, int(1.3 * (n - len(out)) * batch / len(ok)) + 16), maxbatch)
    return np.array(out[:n])


def null_index(seqs, n, rng, **kw):
    """-> list over paragraphs of (n, m) index arrays."""
    return [null_orders(s, n, rng, **kw) for s in seqs]


def null_draws(seqs, n, rng, **kw):
    return [s[i] for s, i in zip(seqs, null_index(seqs, n, rng, **kw))]


# ------------------------------------------------------------------ tables and statistics
def tables(draws, d, lag=1, masks=None):
    """draws: list over paragraphs of (n, m) arrays (raw codes) -> (n, K, K) count tables at `lag`.
    masks (lag 1 only): list of (n, m-1) boolean arrays, True = the pair counts."""
    n = draws[0].shape[0]
    K = d['K']
    T = np.zeros(n * K * K, dtype=np.int64)
    for j, D in enumerate(draws):
        if D.shape[1] <= lag:
            continue
        C = to_table_codes(D, d)
        a, b = C[:, :-lag], C[:, lag:]
        ok = (a >= 0) & (b >= 0)
        if masks is not None:
            ok &= masks[j]
        row = np.repeat(np.arange(n), a.shape[1]).reshape(a.shape)
        T += np.bincount((row[ok] * K * K + a[ok] * K + b[ok]), minlength=n * K * K)
    return T.reshape(n, K, K).astype(float)


def look_counts(draws, d):
    n = draws[0].shape[0]
    out = np.zeros(n)
    for D in draws:
        a, b = D[:, :-1], D[:, 1:]
        ok = (a >= 0) & (b >= 0)
        aa, bb = np.where(ok, a, 0), np.where(ok, b, 0)
        out += np.sum(d['look'][aa, bb] & ok, axis=1)
    return out


def same_counts(draws):
    return np.sum([np.sum((D[:, 1:] == D[:, :-1]) & (D[:, 1:] >= 0), axis=1) for D in draws], axis=0)


def g2_quasi(T, other, iters=200, tol=1e-10):
    """Deviance from quasi-independence; T (n, K, K). Diagonal and OTHER->OTHER are structural zeros."""
    n, K, _ = T.shape
    mask = np.ones((K, K))
    mask[np.arange(K), np.arange(K)] = 0
    mask[other, other] = 0
    O = T * mask
    r, c = O.sum(2), O.sum(1)
    M = np.broadcast_to(mask, O.shape).copy()
    for _ in range(iters):
        rs = M.sum(2)
        M *= np.where(rs > 0, r / np.where(rs > 0, rs, 1), 0)[:, :, None]
        cs = M.sum(1)
        M *= np.where(cs > 0, c / np.where(cs > 0, cs, 1), 0)[:, None, :]
        if np.max(np.abs(M.sum(2) - r)) < tol:
            break
    with np.errstate(divide='ignore', invalid='ignore'):
        term = np.where(O > 0, O * np.log(O / np.where(M > 0, M, 1)), 0.0)
    return 2 * term.sum((1, 2))


def asym(T):
    n, K, _ = T.shape
    iu = np.triu_indices(K, 1)
    a, b = T[:, iu[0], iu[1]], T[:, iu[1], iu[0]]
    s = a + b
    return np.sum(np.where(s > 0, (a - b) ** 2 / np.where(s > 0, s, 1), 0.0), axis=1)


def _summ(o, nul, low=False):
    mu, sd = float(nul.mean()), float(nul.std())
    return {'obs': float(o), 'null_mean': mu, 'null_sd': sd, 'z': (float(o) - mu) / sd if sd > 0 else float('nan'),
            'ratio': float(o) / mu if mu > 0 else float('nan'),
            'p_high': float((np.sum(nul >= o - 1e-9) + 1) / (len(nul) + 1)),
            'p_low': float((np.sum(nul <= o + 1e-9) + 1) / (len(nul) + 1))}


def evaluate(seqs, d, rng, nnull=2000, lag2=False, size=BLOCK, condition=True, tails=None, tails_qo=None):
    """Observed statistics and their null distributions under N (or N_B4 with size=BLOCK_ROBUST). The observed
    order is index 0 of a stacked set (observed + nnull draws), so observed and null are scored identically."""
    idx = null_index(seqs, nnull, rng, size=size, condition=condition)
    idx = [np.vstack([np.arange(len(s))[None, :], i]) for s, i in zip(seqs, idx)]
    D = [s[i] for s, i in zip(seqs, idx)]
    T = tables(D, d)
    stats = {'G2': g2_quasi(T, d['other']), 'ASYM': asym(T), 'LOOK': look_counts(D, d)}
    trim = []
    for X in D:
        mk = np.ones((X.shape[0], X.shape[1] - 1), dtype=bool)
        mk[:, 0] = False
        mk[:, -1] = False
        trim.append(mk)
    stats['ASYM_TRIM'] = asym(tables(D, d, masks=trim))
    if lag2:
        stats['G2L2'] = g2_quasi(tables(D, d, 2), d['other'])
    if tails is not None:
        TL = [t[i] for t, i in zip(tails, idx)]
        alike = [(X[:, 1:] == X[:, :-1]) & (X[:, 1:] >= 0) for X in TL]
        same = [(X[:, 1:] == X[:, :-1]) & (X[:, 1:] >= 0) for X in D]
        diff = [(X[:, 1:] != X[:, :-1]) & (X[:, 1:] >= 0) & (X[:, :-1] >= 0) for X in D]
        tot = lambda ms: np.sum([m.sum(1) for m in ms], axis=0).astype(float)  # noqa: E731
        stats['ALIKE'] = tot(alike)
        stats['ALIKE_SAME'] = tot([a & s for a, s in zip(alike, same)])
        stats['ALIKE_DIFF'] = tot([a & f for a, f in zip(alike, diff)])
        T_na = tables(D, d, masks=[~a for a in alike])
        stats['G2_NA'] = g2_quasi(T_na, d['other'])
        stats['ASYM_NA'] = asym(T_na)
        if tails_qo is not None:
            TQ = [t[i] for t, i in zip(tails_qo, idx)]
            aq = [(X[:, 1:] == X[:, :-1]) & (X[:, 1:] >= 0) & f for X, f in zip(TQ, diff)]
            stats['ALIKE_QO'] = tot(aq)
            T_nq = tables(D, d, masks=[~(a | q) for a, q in zip(alike, aq)])
            stats['G2_NAQ'] = g2_quasi(T_nq, d['other'])
            stats['ASYM_NAQ'] = asym(T_nq)
    out = {k: _summ(v[0], v[1:]) for k, v in stats.items()}
    out['pairs'] = int(T[0].sum())
    out['same_start'] = int(same_counts([X[:1] for X in D])[0])
    return out


# ------------------------------------------------------------------ plants and controls (calibration only)
def letter_stream(path):
    import json
    lines = json.load(open(path, encoding='utf-8'))['lines']
    return ''.join(''.join(w for w in r['words']) for r in lines)


def greedy_map(letters_freq, target, rng, jitter=0.0):
    """Many-to-one letter -> glyph map approximating the target glyph distribution. Letters in descending frequency
    (optionally jittered order) go to the glyph with the largest remaining deficit."""
    lets = sorted(letters_freq, key=lambda x: -letters_freq[x] * (1 + jitter * rng.standard_normal()))
    tot = sum(letters_freq.values())
    tgt = {g: v / sum(target.values()) for g, v in target.items()}
    got = {g: 0.0 for g in tgt}
    m = {}
    for x in lets:
        g = max(tgt, key=lambda g: tgt[g] - got[g])
        m[x] = g
        got[g] += letters_freq[x] / tot
    return m


def mapped_same_ratio(stream, lmap, nlet=60000):
    m = np.array([lmap[c] for c in stream[:nlet]])
    p = np.bincount(m) / len(m)
    return float(np.mean(m[1:] == m[:-1]) / np.sum(p * p))


def mapped_same_ratio_para(stream, lmap, lens, rng, reps=10, nlet=200000):
    """Same-start ratio of a mapped stream in B's metric: chunks of the given interior lengths from random offsets,
    observed adjacent same pairs / exact within-chunk shuffle expectation (ls788.exact_parts), summed over chunks."""
    arr = np.array([lmap[c] for c in stream[:nlet]])
    o = e = 0.0
    for _ in range(reps):
        ch = []
        for m in lens:
            k = int(rng.integers(0, len(arr) - m))
            ch.append(arr[k:k + m])
        oo, ee = L8.exact_parts(ch)
        o += oo.sum()
        e += ee.sum()
    return float(o / e)


def plant_message(seqs, stream, lmap, frac, rng):
    """Replace the interiors of a random `frac` of paragraphs by consecutive letters of `stream` (random offset per
    paragraph), mapped to glyph codes by lmap. Unreadable positions stay unreadable. -> (seqs, planted flags)."""
    out, flag = [], []
    for s in seqs:
        if rng.random() < frac:
            m = len(s)
            o = int(rng.integers(0, len(stream) - m))
            t = np.array([lmap[ch] for ch in stream[o:o + m]], dtype=np.int64)
            t[s < 0] = -1
            out.append(t)
            flag.append(True)
        else:
            out.append(s.copy())
            flag.append(False)
    return out, flag


def resample_null(seqs, rng, size=BLOCK):
    """The starts in one draw of N (H0-conforming base for plants and size checks)."""
    return [D[0] for D in null_draws(seqs, 1, rng, size=size)]


def _metropolis(s, logw, rng, sweeps, keep_same=True):
    """Swap readable lines; target proportional to exp(logw(arrangement)); keep_same keeps the same-start count."""
    t = s.copy()
    r = np.flatnonzero(t >= 0)
    target = same_adj(t)
    cur = logw(t)
    for _ in range(sweeps * len(t)):
        i, j = r[rng.integers(len(r))], r[rng.integers(len(r))]
        if i == j or t[i] == t[j]:
            continue
        u = t.copy()
        u[i], u[j] = u[j], u[i]
        if keep_same and same_adj(u) != target:
            continue
        new = logw(u)
        if math.log(rng.random() + 1e-300) < new - cur:
            t, cur = u, new
    return t


def plant_drift(seqs, slope, rng, gamma, sweeps=40):
    """Drift inside N's constraint set (avoidance kept): arrangements tilted by exp(gamma * sum slope[g_i] * depth_i),
    depth 0..1 through the interior (audit D9)."""
    nc = max(max(int(s.max()) for s in seqs), max(slope)) + 1
    w = np.array([slope.get(g, 0.0) for g in range(nc)])
    out = []
    for s in seqs:
        dep = np.arange(len(s)) / max(len(s) - 1, 1)

        def lw(u, dep=dep):
            ok = u >= 0
            return gamma * float(np.sum(w[u[ok]] * dep[ok]))
        out.append(_metropolis(s, lw, rng, sweeps))
    return out


def plant_glyph_avoid(seqs, lam, rng, sweeps=40):
    """H0' (audit D7): glyph-specific avoidance, arrangements proportional to prod_g lam[g]^(same-start pairs of g);
    no off-diagonal rule. lam: array over glyph codes."""
    loglam = np.log(np.maximum(lam, 1e-12))
    out = []
    for s in seqs:
        def lw(u):
            e = (u[1:] == u[:-1]) & (u[1:] >= 0)
            return float(np.sum(loglam[u[1:][e]]))
        t = s.copy()
        r = np.flatnonzero(t >= 0)
        t[r] = t[r][rng.permutation(len(r))]
        out.append(_metropolis(t, lw, rng, sweeps, keep_same=False))
    return out


def plant_interior_ends(seqs, w0, wl, rng):
    """H0' (audit D7): position-only process, the first interior line drawn with weights w0, the last with wl, the
    rest in random order (no adjacency rule). Unreadable lines are placed like the others."""
    out = []
    for s in seqs:
        idx = list(range(len(s)))

        def pick(w, pool):
            p = np.array([w.get(int(s[k]), 1.0) if s[k] >= 0 else 1.0 for k in pool], float)
            return pool[rng.choice(len(pool), p=p / p.sum())]
        a = pick(w0, idx)
        idx.remove(a)
        b = pick(wl, idx)
        idx.remove(b)
        out.append(s[[a] + list(rng.permutation(idx)) + [b]])
    return out


def plant_reversible(seqs, eps, rng):
    """A reversible (time-symmetric) dependence: each interior is redrawn as a stationary reversible chain over the
    POOLED interior start marginal (paragraph composition not kept); joint J = pi pi^T * exp(eps R), R symmetric
    N(0,1), IPF to pi. Expected tables are symmetric, so ASYM's null holds; G2 sees it."""
    lab = np.concatenate(seqs)
    codes = np.unique(lab[lab >= 0])
    pi = np.array([np.sum(lab == g) for g in codes], float)
    pi /= pi.sum()
    R = rng.standard_normal((len(codes), len(codes)))
    R = (R + R.T) / 2
    J = np.outer(pi, pi) * np.exp(eps * R)
    for _ in range(500):
        J *= (pi / J.sum(1))[:, None]
        J = (J + J.T) / 2
    P = J / J.sum(1, keepdims=True)
    out = []
    for s in seqs:
        t = np.empty(len(s), dtype=np.int64)
        x = rng.choice(len(codes), p=pi)
        for i in range(len(s)):
            t[i] = codes[x]
            x = rng.choice(len(codes), p=P[x])
        t[s < 0] = -1
        out.append(t)
    return out


def plant_lookalike_avoid(seqs, d, w, rng, sweeps=50):
    """Within N's constraint set (same-start count kept), arrangements tilted by w ** (look-alike pairs)."""
    lw_ = math.log(max(w, 1e-300))
    out = []
    for s in seqs:
        def lw(u):
            a, b = u[:-1], u[1:]
            ok = (a >= 0) & (b >= 0)
            return lw_ * int(np.sum(d['look'][np.where(ok, a, 0), np.where(ok, b, 0)] & ok))
        out.append(_metropolis(s, lw, rng, sweeps))
    return out
