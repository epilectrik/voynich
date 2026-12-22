"""PHASE_825 pilot (PRE_REGISTRATION v0.1, section 7). Never runs R on the herbal material's adjacency, the exemplar, or
any text written by Markelov's Scribe. His Scribe is called only in P0, to hash generated texts (repeatability).

Stages:
  P0    code checks: hashes, his words and selection reproduced with boundary types, the audit's boundary counts, unit
        fixtures, R on a PHASE_823 fixture window equals PHASE_823's cached value, generation repeatability (text
        hashes only), layouts and pair counts equal on both sides.
  Q     near-copy rate q of the device, calibrated so that its near-repeat ratio (his statistic: adjacent words one
        glyph apart, against words shuffled within lines) matches his generator's published value (1.082) and, as a
        descriptive second setting, the manuscript's published value (1.219).
  ENS   σ_gen stand-in ensemble: M = 1,000 first-order junction chains in his units (t+1 drawn given his last unit of t
        and the zone, from a pooled stock per layout bifolio), R at K = 200, at page, leaf and bifolio blocks.
  DEV   P2: 200 routing-free page-stock devices (each layout page filled from its own stock page; t+1 drawn given t's
        last and first g823 unit and the zone; near copies at rate q), R and p at K = 1,000, three blocks.
  PLANT P1: PHASE_823's substitution plant (pilot823.make_plant / plant_lines, unchanged) on each device at p in
        P_GRID + P_GRID_FINE, page blocks, K = 1,000. P_GRID_FINE was added after the first pass because the nearest
        coarse grid point to the 0.010 target gave 0.0118; power at the target and the 80% MDE are interpolated.
  AONLY realism check (added after the first pass, E15): the device's stocks are mostly B chunks (19 A pages for
        ~90 layout pages), and B's strata are far less sparse than herbal A's. Here every layout page draws an A stock
        page (with replacement) and the stand-in pools only A pages: ENS_A (page, K 200), DEV_A (page, K 1,000; P2
        repeated), PLANT_A (P_GRID_A). Scored against ENS_A and, for comparison, ENS.
Scoring: section 6's rule against the ENS ensemble at the same block.

usage: PYTHONHASHSEED=0 python pilot825.py [--workers 4] [--stages P0,Q,ENS,DEV,PLANT]
"""
from __future__ import annotations

import argparse
import json
import os
import random
import sys
import time
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import g825 as g  # noqa: E402

G, S = g.G, g.S
PH = HERE.parent
RES = PH / 'results'
CACHE = RES / 'pilot_cache'
LOGF = RES / 'pilot825_log.txt'
OUTF = RES / 'pilot825.json'
SEED = 825_000_000
K_MS, K_GEN = 1000, 200
M_ENS, M_DEV = 1000, 200
P_GRID = (0.05, 0.1, 0.15, 0.2, 0.3)
P_GRID_FINE = (0.08, 0.09)
P_GRID_A = (0.08, 0.1, 0.12, 0.15, 0.2)
TARGET_R = 0.010
BLOCKS = ('page', 'leaf', 'bifolio')
Z_BAR = 3.09
NR_GEN, NR_MS = 1.082, 1.219          # his published near-repeat ratios (generator mean; manuscript), test half
STOCK_B_TOKENS = 70
_W = {}


def log(*a):
    s = time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a)
    print(s, flush=True)
    with open(LOGF, 'a', encoding='utf-8') as f:
        f.write(s + '\n')


def idle():
    for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
        os.environ[v] = '1'
    try:
        import psutil
        psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    except Exception:
        pass


# ================================================================================================ material and stocks
def material():
    if 'M' not in _W:
        M = g.herbal_material()
        both = M['train'] + M['test']
        M['both'] = both
        M['mask'] = g.slot_mask(both, M['flags'])
        herbal_pages = {p['name'] for bf in M['herbal'] for p in bf['pages']}
        stA, stB = [], []
        pages = defaultdict(list)
        for ln in M['parsed']:
            pages[(ln['variables'].get('L'), ln['page'])].append(ln['words'])
        for (lang, pname), lines in pages.items():
            if lang == 'A' and pname not in herbal_pages:
                stA.append(lines)
            elif lang == 'B':
                cur, n = [], 0
                for ln in lines:
                    cur.append(ln)
                    n += len(ln)
                    if n >= STOCK_B_TOKENS:
                        stB.append(cur)
                        cur, n = [], 0
        M['stA'] = [index_stock(s) for s in stA]
        M['stB'] = [index_stock(s) for s in stB]
        _W['M'] = M
    return _W['M']


def zone(j, n):
    return 0 if j == 0 else (2 if j + 1 == n - 1 else 1)


def gu(w):
    return G.units_glyph(g.word_str(w))


def index_stock(lines):
    starts, toks = [], []
    k3, k2, k1 = defaultdict(list), defaultdict(list), defaultdict(list)
    h2, h1 = defaultdict(list), defaultdict(list)
    for ln in lines:
        if not ln:
            continue
        starts.append(ln[0])
        for j in range(len(ln) - 1):
            a, b = ln[j], ln[j + 1]
            ua, z = gu(a), zone(j, len(ln))
            k3[(ua[-1], ua[0], z)].append(b)
            k2[(ua[-1], z)].append(b)
            k1[ua[-1]].append(b)
            h2[(a[-1], z)].append(b)
            h1[a[-1]].append(b)
            toks.append(b)
    return dict(starts=starts, toks=toks or starts, k3=k3, k2=k2, k1=k1, h2=h2, h1=h1)


def pick(lst, rng):
    return lst[int(rng.integers(len(lst)))]


def front_edit(w, rng):
    if len(w) > 1 and w[0] in g.FRONT:
        return w[1:]
    return (g.FRONT[int(rng.integers(len(g.FRONT)))],) + tuple(w)


def device_text(layout, M, rng, q, amode=False):
    """Routing-free page-stock device on the layout: each layout page gets its own stock page (all A stocks, then B
    chunks drawn without replacement), t+1 given t's last and first g823 unit and the zone; near copies at rate q.
    amode: every layout page draws an A stock page, with replacement (AONLY check)."""
    npages = sum(len(bf['pages']) for bf in layout)
    if amode:
        chosen = [M['stA'][int(i)] for i in rng.integers(len(M['stA']), size=npages)]
    else:
        nb = npages - len(M['stA'])
        chosen = list(M['stA']) + [M['stB'][i] for i in rng.choice(len(M['stB']), nb, replace=False)]
    order = rng.permutation(len(chosen))
    out, pi = [], 0
    for bf in layout:
        pages = []
        for pg in bf['pages']:
            st = chosen[int(order[pi])]
            pi += 1
            lines = []
            for ps, ws in pg['lines']:
                n = len(ws)
                line = [pick(st['starts'], rng)]
                for j in range(n - 1):
                    a = line[-1]
                    if q > 0 and rng.random() < q:
                        line.append(front_edit(a, rng))
                        continue
                    ua, z = gu(a), zone(j, n)
                    for key, d in (((ua[-1], ua[0], z), st['k3']), ((ua[-1], z), st['k2']), (ua[-1], st['k1'])):
                        if key in d:
                            line.append(pick(d[key], rng))
                            break
                    else:
                        line.append(pick(st['toks'], rng))
                lines.append((ps, line))
            pages.append(dict(name=pg['name'], lines=lines))
        out.append(dict(key=bf['key'], pages=pages))
    return out


def standin_text(layout, M, rng, amode=False):
    """σ_gen stand-in: first-order junction chain in HIS units (t+1 given his last unit of t and the zone) from one pooled
    stock per layout bifolio (as many stock pages as the bifolio has pages), no near copies. amode: A stocks only."""
    allst = M['stA'] if amode else M['stA'] + M['stB']
    out = []
    for bf in layout:
        idx = rng.choice(len(allst), len(bf['pages']), replace=False)
        sts = [allst[int(i)] for i in idx]
        starts = [w for s in sts for w in s['starts']]
        toks = [w for s in sts for w in s['toks']]
        h2, h1 = defaultdict(list), defaultdict(list)
        for s in sts:
            for k, v in s['h2'].items():
                h2[k].extend(v)
            for k, v in s['h1'].items():
                h1[k].extend(v)
        pages = []
        for pg in bf['pages']:
            lines = []
            for ps, ws in pg['lines']:
                n = len(ws)
                line = [pick(starts, rng)]
                for j in range(n - 1):
                    a, z = line[-1], zone(j, n)
                    if (a[-1], z) in h2:
                        line.append(pick(h2[(a[-1], z)], rng))
                    elif a[-1] in h1:
                        line.append(pick(h1[a[-1]], rng))
                    else:
                        line.append(pick(toks, rng))
                lines.append((ps, line))
            pages.append(dict(name=pg['name'], lines=lines))
        out.append(dict(key=bf['key'], pages=pages))
    return out


def near_ratio(text, rng, shuffles=6):
    lines = [ws for _, _, _, ws in g.layout_lines(text)]
    real = S.Metrics.adjacent_word_stats(lines)[2]
    sh = 0.0
    for _ in range(shuffles):
        sh += S.Metrics.adjacent_word_stats([rng.sample(ln, len(ln)) for ln in lines])[2] / shuffles
    return real / sh if sh else float('nan')


# ================================================================================================ tasks
def init_worker():
    idle()
    material()
    _W['P'] = g._imp('pilot823', g.P823 / 'scripts' / 'pilot823.py')


def stats(T, K, seed):
    b = G.stats_block(T, 'S4', K, np.random.default_rng(seed), None, False)
    return {'R': b['R'], 'p': b['p'], 'singleton_share': b['singleton_share'], 'n': b['n_pairs']}


def t_ens(args):
    (i,) = args
    M = material()
    text = standin_text(M['both'], M, np.random.default_rng([SEED, 1, i]))
    assert g.same_layout(text, M['both'])
    return {blk: stats(g.table(text, M['mask'], blk), K_GEN, [SEED, 2, i]) for blk in BLOCKS}


def t_dev(args):
    j, q = args
    M = material()
    text = device_text(M['both'], M, np.random.default_rng([SEED, 3, j, int(round(q * 10000))]), q)
    assert g.same_layout(text, M['both'])
    return {blk: stats(g.table(text, M['mask'], blk), K_MS, [SEED, 4, j]) for blk in BLOCKS}


def t_plant(args):
    j, q, p = args
    M = material()
    P = _W['P']
    text = device_text(M['both'], M, np.random.default_rng([SEED, 3, j, int(round(q * 10000))]), q)
    C = g.corpus(text, 'page')
    mp, pool = P.make_plant(C, SEED + 5000 + j)
    lines = P.plant_lines(C['lines'], mp, pool, p, np.random.default_rng([SEED, 6, j, int(round(p * 1000))]))
    T = G.pair_table({'lines': lines, 'page': C['page'], 'ltype': C['ltype'], 'n_lines': len(lines)})
    T = G.take(T, np.nonzero(M['mask'])[0])
    r = stats(T, K_MS, [SEED, 4, j])
    f1 = Counter(int(x) for x in T['F1n'])
    r['F1_top5_share'] = sum(c for _, c in f1.most_common(5)) / T['n']
    return r


def t_ens_a(args):
    (i,) = args
    M = material()
    text = standin_text(M['both'], M, np.random.default_rng([SEED, 11, i]), amode=True)
    assert g.same_layout(text, M['both'])
    return stats(g.table(text, M['mask'], 'page'), K_GEN, [SEED, 12, i])


def dev_a_text(j, q):
    M = material()
    return device_text(M['both'], M, np.random.default_rng([SEED, 13, j, int(round(q * 10000))]), q, amode=True)


def t_dev_a(args):
    j, q = args
    M = material()
    text = dev_a_text(j, q)
    assert g.same_layout(text, M['both'])
    return stats(g.table(text, M['mask'], 'page'), K_MS, [SEED, 14, j])


def t_plant_a(args):
    j, q, p = args
    M = material()
    P = _W['P']
    C = g.corpus(dev_a_text(j, q), 'page')
    mp, pool = P.make_plant(C, SEED + 15000 + j)
    lines = P.plant_lines(C['lines'], mp, pool, p, np.random.default_rng([SEED, 16, j, int(round(p * 1000))]))
    T = G.pair_table({'lines': lines, 'page': C['page'], 'ltype': C['ltype'], 'n_lines': len(lines)})
    T = G.take(T, np.nonzero(M['mask'])[0])
    return stats(T, K_MS, [SEED, 14, j])


def power_curve(o):
    """Linear interpolation of power against median equivalent R: power at TARGET_R and the 80% MDE."""
    pts = sorted((v['equiv_R_median'], v['power_NOT_REPRODUCED']) for v in o.values())
    xs, ys = [x for x, _ in pts], [y for _, y in pts]
    at = float(np.interp(TARGET_R, xs, ys)) if xs[0] <= TARGET_R <= xs[-1] else None
    mde = None
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if y0 < 0.80 <= y1:
            mde = float(x0 + (0.80 - y0) * (x1 - x0) / (y1 - y0))
            break
    return {'power_at_target_interp': at, 'mde80_equiv_R': mde, 'curve': pts}


def _keyed(arg):
    fn, t = arg
    return t, globals()[fn](t)


def run_tasks(stage, fn, tasks, workers):
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / f'{stage}.jsonl'
    done = {}
    if f.exists():
        for line in f.read_text(encoding='utf-8').splitlines():
            try:
                d = json.loads(line)
            except json.JSONDecodeError:
                continue
            done[d['key']] = d['res']
    keys = [json.dumps(list(t)) for t in tasks]
    todo = [t for t, k in zip(tasks, keys) if k not in done]
    log(f'  {stage}: {len(tasks)} tasks, {len(done)} cached, {len(todo)} to run')
    if todo:
        t0 = time.time()
        with Pool(workers, initializer=init_worker) as pool, open(f, 'a', encoding='utf-8') as fo:
            for i, (t, r) in enumerate(pool.imap_unordered(_keyed, [(fn, t) for t in todo], chunksize=2)):
                k = json.dumps(list(t))
                done[k] = r
                fo.write(json.dumps({'key': k, 'res': r}, default=float) + chr(10))
                fo.flush()
                if (i + 1) % max(1, len(todo) // 10) == 0:
                    log(f'  {stage} {i + 1}/{len(todo)} ({time.time() - t0:.0f}s)')
    return [done[k] for k in keys]


# ================================================================================================ scoring
def label(R, p, ens):
    ens = np.asarray(ens, float)
    m, sd = ens.mean(), ens.std(ddof=1)
    z = (R - m) / sd
    ge = (1 + (ens >= R).sum()) / (1 + len(ens))
    le = (1 + (ens <= R).sum()) / (1 + len(ens))
    pmc = min(1.0, 2 * min(ge, le))
    if p < 0.01 and R > ens.max() and z >= Z_BAR:
        lab = 'NOT REPRODUCED'
    elif R < ens.min() and z <= -Z_BAR:
        lab = 'OVERSHOOT'
    elif p < 0.01 and pmc >= 0.05:
        lab = 'REPRODUCED'
    elif p < 0.01:
        lab = 'QUESTIONABLE'
    else:
        lab = 'UNRESOLVED'
    return lab, float(z), float(pmc)


def wilson(k, n, zc=1.96):
    if n == 0:
        return [None, None]
    ph = k / n
    d = 1 + zc ** 2 / n
    c = (ph + zc ** 2 / (2 * n)) / d
    h = zc * np.sqrt(ph * (1 - ph) / n + zc ** 2 / (4 * n * n)) / d
    return [float(c - h), float(c + h)]


# ================================================================================================ stages
def stage_P0():
    out = {'hashes': g.check_hashes()}
    M = material()
    out['boundary_counts_both'] = g.boundary_counts(M['both'], M['kinds'])
    out['boundary_counts_test'] = g.boundary_counts(M['test'], M['kinds'])
    assert out['boundary_counts_both'] == {'certain': 5487, 'uncertain': 537, 'markup_break': 451, 'dropped_word': 7}
    assert int(M['mask'].sum()) == 5487
    # unit fixtures
    fx = {('q', 'o', 'k', 'ee', 'd', 'y'): ('q', 'o', 'k', 'e', 'e', 'd', 'y'),
          ('ch', 'e', 'iin'): ('ch', 'e', 'iin'), ('cth', 'o', 'l'): ('cth', 'o', 'l')}
    for w, want in fx.items():
        assert gu(w) == want, (w, gu(w))
    wz = ('{cto}', 'd', 'y')
    assert len(gu(wz)) == 3 and gu(wz)[1:] == ('d', 'y') and gu(wz)[0] == g.unit_char('{cto}')
    assert gu(('@123;', 'o')) == (g.unit_char('@123;'), 'o')
    out['unit_fixtures'] = 'pass'
    # R fixture: one PHASE_823 size-curve window recomputed through this import path
    r6 = g.P823 / 'results' / 'r6dev' / 'cache' / 'curve.jsonl'
    cached = {json.loads(json.loads(l)['key'])[0] * 1000 + json.loads(json.loads(l)['key'])[1]: json.loads(l)['res']
              for l in r6.read_text(encoding='utf-8').splitlines()}
    raw = G.b_primary_raw()
    T = G.pair_table(G.corpus_from_lines(raw['lines'], raw['page'], raw['ltype'], G.units_glyph))
    size, i = 2000, 3
    rng = np.random.default_rng([823_700_000, 990, size, i])
    st = G.window_starts(T, size)
    s = int(st[rng.integers(len(st))])
    b = G.stats_block(G.take(T, np.arange(s, s + size)), 'S4', 200, rng, None, False)
    want = cached[size * 1000 + i]
    assert s == want['start'] and abs(b['R'] - want['R']) < 1e-12 and b['p'] == want['p'], (b['R'], want)
    out['R_fixture'] = {'size': size, 'i': i, 'R': b['R'], 'cached_R': want['R']}
    # generation repeatability (text hashes only; no statistic on generated text)
    params = S.Scribe.load_params(g.EXT / 'data' / 'ZL3b-n.params.json')
    exemplar = S.Transcription.words_of(M['exemplar'])
    reps = {}
    for half, layout, seeds in (('test', M['test'], (9000, 9001)), ('fit', M['train'], (19000, 19001))):
        for sd in seeds:
            h = [g.text_sha(S.Scribe(exemplar, params, random.Random(sd)).write(layout)) for _ in range(2)]
            assert h[0] == h[1], ('generation not repeatable', half, sd)
            txt = S.Scribe(exemplar, params, random.Random(sd)).write(layout)
            assert g.same_layout(txt, layout), ('generated layout differs', half, sd)
            reps[f'{half}:{sd}'] = h[0]
    out['generation_repeatable'] = reps
    # equal pair counts: a device text and the manuscript layout give the same masked pair count
    dv = device_text(M['both'], M, np.random.default_rng([SEED, 0]), 0.0)
    assert g.same_layout(dv, M['both'])
    assert g.table(dv, M['mask'])['n'] == 5487
    out['equal_pair_counts'] = 5487
    out['stocks'] = {'A_pages': len(M['stA']), 'B_chunks': len(M['stB'])}
    log('P0 pass', json.dumps({k: v for k, v in out.items() if k != 'generation_repeatable'}))
    return out


def stage_Q():
    M = material()
    res = {}
    for q in (0.0, 0.01, 0.02, 0.03, 0.04, 0.05, 0.06, 0.08, 0.1):
        vals = [near_ratio(device_text(M['both'], M, np.random.default_rng([SEED, 7, r, int(q * 10000)]), q),
                           random.Random(r)) for r in range(10)]
        res[q] = float(np.mean(vals))
    qs = sorted(res)
    def solve(target):
        for a, b in zip(qs, qs[1:]):
            if (res[a] - target) * (res[b] - target) <= 0:
                return round(a + (target - res[a]) * (b - a) / (res[b] - res[a]), 4) if res[b] != res[a] else a
        return qs[-1] if res[qs[-1]] < target else qs[0]
    q_gen, q_ms = solve(NR_GEN), solve(NR_MS)
    log('Q near-repeat ratio by q', {k: round(v, 3) for k, v in res.items()}, 'q_gen', q_gen, 'q_ms', q_ms)
    return {'ratio_by_q': res, 'q_gen': q_gen, 'q_ms': q_ms}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--workers', type=int, default=4)
    ap.add_argument('--stages', default='P0,Q,ENS,DEV,PLANT')
    a = ap.parse_args()
    idle()
    assert os.environ.get('PYTHONHASHSEED') == '0', 'run with PYTHONHASHSEED=0'
    RES.mkdir(parents=True, exist_ok=True)
    stages = a.stages.split(',')
    out = json.loads(OUTF.read_text(encoding='utf-8')) if OUTF.exists() else {}
    log('=== pilot825 start', stages)
    if 'P0' in stages:
        out['P0'] = stage_P0()
    if 'Q' in stages:
        out['Q'] = stage_Q()
    q_gen, q_ms = out['Q']['q_gen'], out['Q']['q_ms']
    if 'ENS' in stages:
        ens = run_tasks('ENS', 't_ens', [(i,) for i in range(M_ENS)], a.workers)
        out['ENS'] = {blk: {'mean': float(np.mean([e[blk]['R'] for e in ens])),
                            'sd': float(np.std([e[blk]['R'] for e in ens], ddof=1)),
                            'share_p_lt_0.01': float(np.mean([e[blk]['p'] < 0.01 for e in ens])),
                            'singleton_share': float(np.mean([e[blk]['singleton_share'] for e in ens]))}
                      for blk in BLOCKS}
        log('ENS', json.dumps(out['ENS']))
    ensR = None
    if 'DEV' in stages or 'PLANT' in stages or 'AONLY' in stages:
        ens = run_tasks('ENS', 't_ens', [(i,) for i in range(M_ENS)], a.workers)
        ensR = {blk: [e[blk]['R'] for e in ens] for blk in BLOCKS}
    if 'DEV' in stages:
        out['DEV'] = {}
        for qtag, q in (('q_gen', q_gen), ('q_ms', q_ms), ('q0', 0.0)):
            dev = run_tasks(f'DEV_{qtag}', 't_dev', [(j, q) for j in range(M_DEV)], a.workers)
            o = {}
            for blk in BLOCKS:
                labs = [label(d[blk]['R'], d[blk]['p'], ensR[blk])[0] for d in dev]
                c = Counter(labs)
                n = len(labs)
                cert = sum(d[blk]['p'] < 0.01 for d in dev)
                o[blk] = {'q': q, 'labels': dict(c), 'certified': cert / n, 'certified_wilson': wilson(cert, n),
                          'NOT_REPRODUCED': c['NOT REPRODUCED'] / n, 'OVERSHOOT': c['OVERSHOOT'] / n,
                          'R_mean': float(np.mean([d[blk]['R'] for d in dev])),
                          'R_sd': float(np.std([d[blk]['R'] for d in dev], ddof=1)),
                          'singleton_share': float(np.mean([d[blk]['singleton_share'] for d in dev]))}
            out['DEV'][qtag] = o
            log('DEV', qtag, json.dumps({b: {k: v for k, v in o[b].items() if k != 'labels'} for b in o}))
        d = out['DEV']['q_gen']['page']
        out['P2_pass_page'] = bool(d['certified'] <= 0.01 and d['NOT_REPRODUCED'] <= 0.01 and d['OVERSHOOT'] <= 0.01)
        log('P2 (page blocks, q_gen):', out['P2_pass_page'])
    if 'PLANT' in stages:
        base = run_tasks('DEV_q_gen', 't_dev', [(j, q_gen) for j in range(M_DEV)], a.workers)
        o = {}
        for p in sorted(P_GRID + P_GRID_FINE):
            pl = run_tasks(f'PLANT_{p}', 't_plant', [(j, q_gen, p) for j in range(M_DEV)], a.workers)
            eq = [x['R'] - b['page']['R'] for x, b in zip(pl, base)]
            labs = [label(x['R'], x['p'], ensR['page'])[0] for x in pl]
            n = len(labs)
            nr = sum(l_ == 'NOT REPRODUCED' for l_ in labs)
            o[p] = {'equiv_R_median': float(np.median(eq)), 'power_NOT_REPRODUCED': nr / n,
                    'power_wilson': wilson(nr, n), 'certified': float(np.mean([x['p'] < 0.01 for x in pl])),
                    'labels': dict(Counter(labs)),
                    'singleton_share': float(np.mean([x['singleton_share'] for x in pl])),
                    'F1_top5_share': float(np.mean([x['F1_top5_share'] for x in pl]))}
            log('PLANT p', p, json.dumps({k: v for k, v in o[p].items() if k != 'labels'}))
        pstar = min(o, key=lambda p: abs(o[p]['equiv_R_median'] - TARGET_R))
        half = min(o, key=lambda p: abs(o[p]['equiv_R_median'] - TARGET_R / 2))
        pc = power_curve(o)
        out['PLANT'] = {'grid': {str(k): v for k, v in o.items()}, 'p_star': pstar, 'p_half': half,
                        'power_at_p_star': o[pstar]['power_NOT_REPRODUCED'],
                        'equiv_R_at_p_star': o[pstar]['equiv_R_median'],
                        'power_at_half_target': o[half]['power_NOT_REPRODUCED'], **pc,
                        'base_singleton_share': float(np.mean([b['page']['singleton_share'] for b in base])),
                        'base_F1_top5_note': 'planted F1 top-5 share reported per p'}
        out['P1_pass'] = bool(o[pstar]['power_NOT_REPRODUCED'] >= 0.80)
        out['P1_pass_interp'] = bool(pc['power_at_target_interp'] is not None and pc['power_at_target_interp'] >= 0.80)
        log('P1: p*', pstar, 'equiv R', round(o[pstar]['equiv_R_median'], 5), 'power', o[pstar]['power_NOT_REPRODUCED'],
            'pass', out['P1_pass'], '| interpolated at target', pc['power_at_target_interp'], 'MDE80',
            pc['mde80_equiv_R'])
    if 'AONLY' in stages:
        ensA = run_tasks('ENS_A', 't_ens_a', [(i,) for i in range(M_ENS)], a.workers)
        eA = [e['R'] for e in ensA]
        oA = {'ENS_A': {'mean': float(np.mean(eA)), 'sd': float(np.std(eA, ddof=1)),
                        'share_p_lt_0.01': float(np.mean([e['p'] < 0.01 for e in ensA])),
                        'singleton_share': float(np.mean([e['singleton_share'] for e in ensA]))}}
        log('ENS_A', json.dumps(oA['ENS_A']))
        devA = run_tasks('DEV_A', 't_dev_a', [(j, q_gen) for j in range(M_DEV)], a.workers)
        for tag, ref in (('vs_ENS_A', eA), ('vs_ENS', ensR['page'])):
            labs = Counter(label(d['R'], d['p'], ref)[0] for d in devA)
            n = len(devA)
            cert = sum(d['p'] < 0.01 for d in devA)
            oA[f'DEV_A_{tag}'] = {'certified': cert / n, 'certified_wilson': wilson(cert, n), 'labels': dict(labs),
                                  'NOT_REPRODUCED': labs['NOT REPRODUCED'] / n, 'OVERSHOOT': labs['OVERSHOOT'] / n}
        oA['DEV_A'] = {'R_mean': float(np.mean([d['R'] for d in devA])),
                       'R_sd': float(np.std([d['R'] for d in devA], ddof=1)),
                       'singleton_share': float(np.mean([d['singleton_share'] for d in devA]))}
        log('DEV_A', json.dumps({k: v for k, v in oA.items() if k.startswith('DEV_A')}))
        for tag, ref in (('vs_ENS_A', eA), ('vs_ENS', ensR['page'])):
            o = {}
            for p in P_GRID_A:
                pl = run_tasks(f'PLANT_A_{p}', 't_plant_a', [(j, q_gen, p) for j in range(M_DEV)], a.workers)
                eq = [x['R'] - b['R'] for x, b in zip(pl, devA)]
                labs = [label(x['R'], x['p'], ref)[0] for x in pl]
                n = len(labs)
                nr = sum(l_ == 'NOT REPRODUCED' for l_ in labs)
                o[p] = {'equiv_R_median': float(np.median(eq)), 'power_NOT_REPRODUCED': nr / n,
                        'power_wilson': wilson(nr, n), 'certified': float(np.mean([x['p'] < 0.01 for x in pl])),
                        'labels': dict(Counter(labs)),
                        'singleton_share': float(np.mean([x['singleton_share'] for x in pl]))}
                if tag == 'vs_ENS_A':
                    log('PLANT_A p', p, json.dumps({k: v for k, v in o[p].items() if k != 'labels'}))
            pc = power_curve(o)
            oA[f'PLANT_A_{tag}'] = {'grid': {str(k): v for k, v in o.items()}, **pc}
            log('PLANT_A', tag, 'interpolated power at target', pc['power_at_target_interp'], 'MDE80',
                pc['mde80_equiv_R'])
        out['AONLY'] = oA
    OUTF.write_text(json.dumps(out, indent=1, default=float), encoding='utf-8')
    log('=== pilot825 written', OUTF)


if __name__ == '__main__':
    main()
