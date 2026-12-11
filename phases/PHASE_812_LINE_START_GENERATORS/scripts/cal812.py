#!/usr/bin/env python3
"""PHASE_812 rule check (PRE_REGISTRATION section 6; lean-expert design audit D4). Ensembles built from Currier B's
own text on the skeleton, R members each, labelled exactly as the generator ensembles will be (lsq812.ensemble_label
against B's reference with the run's seed). No generator is run. The expected outcome of each plant is written in
EXPECTED below before the first run of this version, and the script prints it beside the result.

Plants (all on B's paragraphs on the skeleton; "interior" = lines 4 to n-1 of a paragraph with at least 7 lines):
  NEG        every interior permuted at random
  POS        each line keeps its first word; words 2..n are permuted among the paragraph's lines
  DIL_f      each paragraph's interior keeps B's order with probability f, else is permuted (f 0.25, 0.5, 0.75, 0.9)
  COPY       interior lines after the first: with probability 0.5 the first word is replaced by a word drawn
             uniformly from the (already planted) line above, as a copier would (a Timm-like start link built from
             B, not from the Timm port, which would unblind that ensemble)
  OVER       PHASE_811's M1: a first-order chain over B's interior starts fitted to B's own transition counts
             (+0.1, diagonal as observed); each interior is redrawn from its observed first start, and each line's
             first word is replaced by a B interior first word with the drawn first glyph
  INFL       15% of readable interior starts get a rare first glyph (x, v, b, j, u, z replacing the first unit):
             the D1 case (more start glyphs than B's ten above the pooling floor)
Output: results/cal812.json, results/cal812_log.txt, results/cal812_members.json.
"""
import hashlib
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lsq812 as S  # noqa: E402

OUT = S.HERE.parent / 'results'
R = 1000
NNULL = 500
WORKERS = 6
RARE = ('x', 'v', 'b', 'j', 'u', 'z')
PLANTS = ('NEG', 'POS', 'DIL_0.25', 'DIL_0.5', 'DIL_0.75', 'DIL_0.9', 'COPY', 'OVER', 'INFL')
EXPECTED = {
    'NEG': 'NOT REPRODUCED (B above)',
    'POS': 'REPRODUCED',
    'DIL_0.25': 'NOT REPRODUCED (B above)',
    'DIL_0.5': 'NOT REPRODUCED (B above)',
    'DIL_0.75': 'NOT REPRODUCED (B above) or TAIL (B high)',
    'DIL_0.9': 'TAIL (B high) or REPRODUCED; the share of members at or above B rises monotonically with f',
    'COPY': 'NOT REPRODUCED (B above), as in cal v2; the confinement qualifier fires on X_ROW_S_FK with B below '
            '(added after cal v2 on the confirmation pass E4, whose check put B below all 98 COPY members); '
            'X_W2_S_FK and X_L_S_FK do not fire (as in cal v2)',
    'OVER': 'NOT REPRODUCED (overshoot)',
    'INFL': 'FK: REPRODUCED or TAIL (B high); FK member median G2 z above the R15 member median (the D1 bias)',
}
_G = {}


def interior_slice(p):
    n = len(p['lines'])
    return (3, n - 1) if n - 1 - 3 >= 3 else None


def neg(paras, rng, f=0.0):
    out = []
    for p in paras:
        ls = [list(ws) for ws in p['lines']]
        sl = interior_slice(p)
        if sl and rng.random() >= f:
            inner = ls[sl[0]:sl[1]]
            ls[sl[0]:sl[1]] = [inner[i] for i in rng.permutation(len(inner))]
        out.append(dict(p, lines=ls))
    return out


def pos(paras, rng):
    out = []
    for p in paras:
        ls = p['lines']
        bodies = [list(ws[1:]) for ws in ls]
        perm = rng.permutation(len(ls))
        out.append(dict(p, lines=[list(ws[:1]) + bodies[j] for ws, j in zip(ls, perm)]))
    return out


def copy_plant(paras, rng, pi=0.5):
    out = []
    for p in paras:
        ls = [list(ws) for ws in p['lines']]
        sl = interior_slice(p)
        if sl:
            for j in range(sl[0] + 1, sl[1]):
                cand = [w for w in ls[j - 1] if w]
                if ls[j] and ls[j][0] and cand and rng.random() < pi:
                    ls[j][0] = cand[int(rng.integers(len(cand)))]
        out.append(dict(p, lines=ls))
    return out


def first_glyph(w):
    u = S.L6.eva_units(w) if w else []
    return u[0] if u and u[0] != '@' else None


def m1_fit(paras):
    """Transition probabilities over B's interior start glyphs (+0.1, diagonal as observed) and pools of B interior
    first words by first glyph."""
    pools = {}
    for p in paras:
        sl = interior_slice(p)
        if not sl:
            continue
        for ws in p['lines'][sl[0]:sl[1]]:
            g = first_glyph(ws[0]) if ws else None
            if g:
                pools.setdefault(g, []).append(ws[0])
    gl = sorted(pools)
    ix = {g: i for i, g in enumerate(gl)}
    T = np.full((len(gl), len(gl)), 0.1)
    for p in paras:
        sl = interior_slice(p)
        if not sl:
            continue
        gs = [first_glyph(ws[0]) if ws else None for ws in p['lines'][sl[0]:sl[1]]]
        for a, b in zip(gs[:-1], gs[1:]):
            if a and b:
                T[ix[a], ix[b]] += 1
    return {'glyphs': gl, 'P': T / T.sum(1, keepdims=True), 'pools': pools}


def over(paras, rng, fit):
    gl, P, pools = fit['glyphs'], fit['P'], fit['pools']
    ix = {g: i for i, g in enumerate(gl)}
    out = []
    for p in paras:
        ls = [list(ws) for ws in p['lines']]
        sl = interior_slice(p)
        if sl:
            x = None
            for j in range(sl[0], sl[1]):
                g = first_glyph(ls[j][0]) if ls[j] else None
                if j == sl[0]:
                    x = ix.get(g) if g else int(rng.integers(len(gl)))
                    continue
                x = int(rng.choice(len(gl), p=P[x]))
                if ls[j] and ls[j][0]:
                    pool = pools[gl[x]]
                    ls[j][0] = pool[int(rng.integers(len(pool)))]
        out.append(dict(p, lines=ls))
    return out


def infl(paras, rng, share=0.15):
    out = []
    for p in paras:
        ls = [list(ws) for ws in p['lines']]
        sl = interior_slice(p)
        if sl:
            for j in range(sl[0], sl[1]):
                w = ls[j][0] if ls[j] else ''
                if w and rng.random() < share:
                    u = S.L6.eva_units(w)
                    ls[j][0] = RARE[int(rng.integers(len(RARE)))] + ''.join(u[1:])
        out.append(dict(p, lines=ls))
    return out


def make(name, paras, rng):
    if name == 'NEG':
        return neg(paras, rng)
    if name == 'POS':
        return pos(paras, rng)
    if name.startswith('DIL_'):
        return neg(paras, rng, f=float(name.split('_')[1]))
    if name == 'COPY':
        return copy_plant(paras, rng)
    if name == 'OVER':
        return over(paras, rng, _G['fit'])
    if name == 'INFL':
        return infl(paras, rng)
    raise KeyError(name)


def _init(pB, fit):
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    _G['pB'], _G['fit'] = pB, fit


def one(task):
    i, m = task
    ps = make(PLANTS[i], _G['pB'], np.random.default_rng([8120, i, m]))
    r, status = S.measure_retry(ps, [8121, i, m], NNULL)
    if r is None:
        return {'i': i, 'm': m, 'status': status}
    z = {k: r[k]['z'] for k in S.STATS if k in r}
    z.update({f'{k}_EX': r[k]['excess'] for k in ('G2_FK', 'ASYM_FK', 'G2_R15', 'ASYM_R15')})
    return {'i': i, 'm': m, 'status': status, 'z': z,
            'K_R15': r['meta']['K_R15']}


def main():
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    OUT.mkdir(parents=True, exist_ok=True)
    fh = open(OUT / 'cal812_log.txt', 'w', encoding='utf-8')

    def log(msg):
        print(msg, flush=True)
        fh.write(msg + '\n')
        fh.flush()
    log(f'cal812.py sha256 {hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}; lsq812.py sha256 '
        f'{hashlib.sha256((S.HERE / "lsq812.py").read_bytes()).hexdigest()}')
    t0 = time.time()
    sk = S.skeleton()
    merged = S.merged_flags(sk)
    pB = S.paragraphs(sk, sk['lines'], merged)
    bref = S.measure(pB, np.random.default_rng([812, 99, 0]), NNULL)     # the run's placement reference (same seed)
    fit = m1_fit(pB)
    tasks = [(i, m) for i in range(len(PLANTS)) for m in range(R)]
    rows = []
    with Pool(WORKERS, initializer=_init, initargs=(pB, fit)) as pool:
        for r in pool.imap_unordered(one, tasks, chunksize=10):
            rows.append(r)
            if len(rows) % 1000 == 0:
                log(f'  {len(rows)} of {len(tasks)} ({time.time() - t0:.0f} s)')
    (OUT / 'cal812_members.json').write_text(json.dumps(rows), encoding='utf-8')
    res = {'R': R, 'nnull': NNULL, 'expected': EXPECTED, 'plants': {}}
    for i, name in enumerate(PLANTS):
        mine = [r for r in rows if r['i'] == i]
        lab = S.ensemble_label(bref, [r.get('z') for r in mine], R)
        med = {k: lab['placement'][k]['median'] for k in ('G2_FK', 'G2_R15', 'ASYM_FK', 'ASYM_R15')}
        res['plants'][name] = {**lab, 'K_R15_range': [min(r['K_R15'] for r in mine if 'K_R15' in r),
                                                      max(r['K_R15'] for r in mine if 'K_R15' in r)]}
        log(f'== {name}: {lab["label"]} {lab["direction"]}   (expected: {EXPECTED[name]})')
        log(f'   FK {lab["FK"]}, R15 {lab["R15"]}, n_bad {lab["n_bad"]}, notes {lab["notes"]}; K R15 '
            f'{res["plants"][name]["K_R15_range"]}')
        for k in ('G2_FK', 'ASYM_FK', 'G2_R15', 'ASYM_R15', 'X_S_W2_FK', 'X_W2_S_FK', 'X_L_S_FK', 'X_ROW_S_FK', 'G2L2_FK',
                  'G2_B4', 'ASYM_B4', 'ASYM_TRIM_FK'):
            p = lab['placement'][k]
            log(f'   {k:<12s} members median {p["median"]:+6.2f} [q05 {p["q05"]:+6.2f}, q95 {p["q95"]:+6.2f}] '
                f'n>=B {p["n_ge_B"]:4d}, n<=B {p["n_le_B"]:4d}, p2 {p["p_two_sided"]:.4f}')
        log(f'   qualifiers: {lab["qualifiers"]}; medians {med}')
        (OUT / 'cal812.json').write_text(json.dumps(res, indent=1), encoding='utf-8')
    log(f'runtime {time.time() - t0:.0f} s')
    fh.close()


if __name__ == '__main__':
    main()
