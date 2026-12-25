"""PHASE_826 Q1 library: the search, the changed loss and the p-values (PRE_REGISTRATION sections 5 and 6-Q1, PLAN_Q1.md).
Uses markelov_fast (word-for-word equal to his code, check_markelov_fast.json). Measures nothing at import."""
from __future__ import annotations

import hashlib
import json
import math
import os
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import g826 as h  # noqa: E402
import markelov_fast as mf  # noqa: E402

S = h.S
SHUFFLES = 12                                      # every text that enters a target, a scale or a p-value, B included
M18 = [j for j, k in enumerate(mf.METRICS) if k != 'island stability']
NAMES18 = [mf.METRICS[j] for j in M18]
TOP = mf.SPREADS.index('top word share per page')
POP, SURV, RUNS, GENS = 32, 8, 20, 70              # his EvolutionarySearch settings
HIS_CHECK = dict(p_sample=0.25, p_local=0.75, p_unchanged=0.1, p_second_change=0.35, weight_similar_glyph=0.7,
                 weight_word_start=0.5, weight_word_end=0.9, weight_e_glyphs_count=0.8, weight_gallows=1.3, p_first=0.55,
                 p_last=0.15, p_par=0.45, habit_strength=1.1, habit_half_life_lines=300, bifolio_habit_shift=1.2,
                 weight_swap=0.5, judge_power=0.75)                     # his Appendix F


def ranges_default(fit, maxlen):
    r, d = dict(fit.Parameters.RANGES), dict(fit.Parameters.DEFAULT)
    r.update(fit.Parameters.HAND_RANGES)
    d.update(fit.Parameters.HAND_DEFAULT)
    d.update(minlen=1, maxlen=maxlen)
    assert len(r) == 17
    return r, d


# ================================================================================================ measuring texts
def measure(F, text, seed, shuffles=SHUFFLES):
    """19 metrics and the 4 x (mean, SD) spreads of one text; the shuffles use random.Random(seed)."""
    return F.metrics(text, mf.rng_state(random.Random(seed)), shuffles)


def text_id(text):
    """[sha256 of the numbered text, number of word types] (section 5)."""
    A, L = text
    return [hashlib.sha256(L.tobytes() + A.tobytes()).hexdigest(), len({(int(n), w[:n].tobytes()) for w, n in zip(A, L)})]


def ensemble(F, params, first_seed, n):
    """n texts of one parameter set: (n x 18 metrics, n x 19 metrics, n x 4 x 2 spreads, text ids). Metric seed = text seed + 1."""
    R, SP, ids = np.empty((n, 19)), np.empty((n, 4, 2)), []
    for i in range(n):
        s = first_seed + 2 * i
        t = F.write(params, s)
        ids.append(text_id(t))
        R[i], SP[i] = measure(F, t, s + 1)
    return R[:, M18], R, SP, ids


def scales(F, params, target18, first_seed, n=200):
    """Section 5: SD over 200 scribe texts at the published parameters, with his floors."""
    E, _, _, ids = ensemble(F, params, first_seed, n)
    sd = np.nanstd(E, axis=0, ddof=1)
    return np.maximum(np.maximum(sd, 0.03 * np.abs(target18)), 0.01), ids


# ================================================================================================ the loss
def loss(F, params, seeds, target18, scale18, top_mean):
    """Section 5: 18 metrics in scale units, plus the top-word part of his stability penalty."""
    R, SP = F.candidate(params, seeds)
    mean = R[:, M18].sum(axis=0) / len(seeds)
    z = (mean - target18) / scale18
    ok = ~np.isnan(mean)                                                # his rule: an undefined mean adds nothing
    out = float((z[ok] ** 2).sum())
    excess = float(SP[:, TOP, 0].sum() / len(seeds)) / top_mean - 1.5
    return out + (excess / 0.2) ** 2 if excess > 0 else out


# ================================================================================================ the search
def save(path, obj):
    """JSON, flushed to disk before it replaces the old file, so a stopped PC leaves the old or the new one whole."""
    tmp = Path(str(path) + '.tmp')
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(obj, f)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def search(lossfn, ranges, default, seed, generations=GENS, runs=RUNS, ckpt=None, meta=None, log=None, every=1):
    """His EvolutionarySearch.run, one process, with a checkpoint after every `every` generations.
    Returns (survivors, their losses, trace of best losses)."""
    rng = random.Random(seed)
    pop, first, trace, scored = [], 0, [], []
    for _ in range(POP):
        p = dict(default)
        for k in ranges:
            p[k] = rng.uniform(*ranges[k])
        pop.append(p)
    if ckpt is not None and Path(ckpt).exists():
        d = json.loads(Path(ckpt).read_text(encoding='utf-8'))
        assert d['meta'] == meta, 'checkpoint of another run'
        st = d['rng']
        rng.setstate((st[0], tuple(st[1]), st[2]))
        pop, first, trace, scored = d['pop'], d['next'], d['trace'], d['scored']
    for gen in range(first, generations):
        seeds = [1000 * gen + seed * 100000 + r for r in range(runs)]
        losses = [lossfn(p, seeds) for p in pop]
        order = sorted(range(len(pop)), key=lambda i: (losses[i], i))
        scored = [[losses[i], pop[i]] for i in order[:SURV]]
        best = [p for _, p in scored]
        trace.append(scored[0][0])
        if log and (gen % 10 == 0 or gen == generations - 1):
            log(gen, scored[0][0])
        step = 0.15 * (1 - gen / generations) + 0.02
        pop = list(best)
        while len(pop) < POP:
            a, b = rng.sample(best, 2)
            child = dict(default)
            for k in ranges:
                lo, hi = ranges[k]
                par = a if rng.random() < 0.5 else b
                child[k] = min(hi, max(lo, par[k] + rng.gauss(0, step * (hi - lo))))
            pop.append(child)
        if ckpt is not None and ((gen + 1) % every == 0 or gen == generations - 1):
            save(ckpt, dict(meta=meta, rng=rng.getstate(), pop=pop, next=gen + 1, trace=trace, scored=scored))
    return [p for _, p in scored], [x for x, _ in scored], trace


# ================================================================================================ p-values (section 6-Q1)
def clean(E):
    """Drop texts with an undefined metric; None if more than 1% are dropped."""
    ok = ~np.isnan(E).any(axis=1)
    return (E[ok] if (~ok).mean() <= 0.01 else None), int((~ok).sum())


def p_pool(x, E):
    """x in the pool with the ensemble E: share of the pool with T at least x's."""
    if E is None or np.isnan(x).any():
        return None
    P = np.vstack([x, E])
    sd = P.std(axis=0, ddof=1)
    assert (sd > 0).all(), 'a metric has no spread'
    T = (((P - P.mean(axis=0)) / sd) ** 2).sum(axis=1)
    return float((T >= T[0]).mean())


def p_bound(x, Et, Ef):
    """Held-out p widened by the fitting half's own noise. Texts are paired by index over the shorter clean ensemble."""
    if Et is None or Ef is None or np.isnan(x).any():
        return None
    m, s = Et.mean(axis=0), Et.std(axis=0, ddof=1)
    assert (s > 0).all(), 'a metric has no spread'
    n = min(len(Et), len(Ef))
    T = (((x - m) / s) ** 2).sum()
    Ti = (((Et[:n] - m - (Ef[:n] - Ef.mean(axis=0))) / s) ** 2).sum(axis=1)
    return float((1 + (Ti >= T).sum()) / (n + 1))


def label_q1(pf, pt, pb, chosen):
    """Section 6 table. pf, pt, pb: lists over the fitted sets (None = no p); chosen: index of the chosen set."""
    lt = lambda p, a: p is not None and p < a  # noqa: E731
    if all(lt(p, 0.01) for p in pf) or (lt(pb[chosen], 0.01) and all(lt(p, 0.01) for p in pt)):
        return 'DOES NOT FIT'
    if None not in (pf[chosen], pt[chosen]) and pf[chosen] >= 0.05 and pt[chosen] >= 0.05:
        return 'NOT DISTINGUISHED'
    return 'UNCLEAR'


# ================================================================================================ layouts
def interleaved(M):
    """The whole arm in manuscript order (T1 rest, T2, ...) and, for each half, which bifolia of it belong there."""
    out, where = [], {'fit': [], 'test': []}
    for i in range(max(len(M['fit']), len(M['test']))):
        for half in ('fit', 'test'):
            if i < len(M[half]):
                where[half].append(len(out))
                out.append(M[half][i])
    return out, where


def cut(F_all, text, bifolia):
    """The tokens of some bifolia of a text written on F_all's layout."""
    sel = np.concatenate([np.arange(F_all.LS[F_all.BL[b]], F_all.LS[F_all.BL[b + 1]]) for b in bifolia])
    return text[0][sel], text[1][sel]


def recovered(found, truth, ranges):
    """His Appendix F table: parameters whose mean over the survivors is within 12% of the range."""
    out = {}
    for k, (lo, hi) in ranges.items():
        m = sum(p[k] for p in found) / len(found)
        out[k] = [truth[k], m, abs(m - truth[k]) / (hi - lo) < 0.12]
    return out
