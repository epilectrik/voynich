"""PHASE_823 power pilot (PRE_REGISTRATION v0.2 section 6). Held-out pilot texts, controls and the d5 PUBLISHED grille
variants only: B, the decisive natural texts and the two survivors are never scored here.

Stages (each logged with flush and saved to results/pilot823.json before the next starts):
  P5  code checks (C4) on 5 pilot windows and 5 control members
  P2  strata level: C1 size on G-EDGE, G-EDGE2 (primary skeleton) and R2aL (PHASE_779 skeleton), M = 100, K = 200,
      all four levels; C2 power on R2L (M = 50)
  P1  window size N in {2000, 4000, 8000} at the chosen level: W = 50, K = 100
  P3  substitution plant on pilot windows at the chosen N (p grid), W = 20, K = 100
  P4  the same plant on R2aL members (B-side window power), 20 members x 1 window
  P6  family pilot: PUBLISHED d5 variants vi 40, 41, 48, 49, 50 members each, Q1 skeleton, K = 200
Usage: PYTHONHASHSEED=0 python scripts/pilot823.py [--workers 4] [--stages P5,P2,P1,P3,P4,P6]
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import math
import re
import sys
import time
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.stats import kstest

HERE = Path(__file__).resolve().parent
PH = HERE.parent
ROOT = PH.parents[1]
RES = PH / 'results'
P821 = ROOT / 'phases/PHASE_821_NL_EXCLUSION_BASIS'
P822 = ROOT / 'phases/PHASE_822_NL_EXCLUSION_REDESIGN'
OUTF = RES / 'pilot823.json'
LOGF = RES / 'pilot823_log.txt'
SEED = 823_000_000
LEVELS = ('S1', 'S2', 'S3', 'S4')
N_MENU = (2000, 4000, 8000)
P_GRID = (0.02, 0.05, 0.1, 0.2, 0.3)
TARGET_R = 0.010
CONTROLS_SIZE = ('G-EDGE', 'G-EDGE2', 'R2aL')
P6_VI = (40, 41, 48, 49)
SZ = {'M': 100, 'M2L': 50, 'W1': 50, 'W3': 10, 'M4': 20, 'M6': 50}


def _imp(name, path):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


G = _imp('g823', HERE / 'g823.py')
GEN = _imp('gen823', HERE / 'gen823.py')
g821 = _imp('g821', P821 / 'scripts/g821.py')
_W = {}


def log(*a):
    s = time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a)
    print(s, flush=True)
    with open(LOGF, 'a', encoding='utf-8') as f:
        f.write(s + '\n')


def idle():
    for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
        import os
        os.environ[v] = '1'
    try:
        import psutil
        psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    except Exception:
        pass


# ================================================================================================ pilot texts
def decisive_ids():
    r1 = json.load(open(P821 / 'results/build821_report.json', encoding='utf-8'))
    r2 = json.load(open(P822 / 'results/build822_report.json', encoding='utf-8'))
    return list(r1['decisive_final']), list(r2['decisive_S']), r1, r2


def pilot_selection():
    """Section 3.3: pool = PHASE_822 alternates_S + PHASE_821 texts with an alt_rank; exclude texts sharing a work or a
    ref_Fnnn number with a decisive text; eligible = >= 8000 within-line pairs on retained lines; the four largest per
    (language, class)."""
    d1, d2, r1, r2 = decisive_ids()
    dec = set(d1) | set(d2)
    meta = {}
    for t in r1['texts']:
        meta[t['text_id']] = {'ph': P821, 'lang': t['language'], 'cls': t['class'], 'work': t.get('work'),
                              'alt': t.get('alt_rank')}
    for t in r2['texts']:
        meta.setdefault(t['text_id'], {})
        meta[t['text_id']].update({'ph': P822, 'lang': t['language'], 'cls': t['class'], 'work': t.get('work'),
                                   'status822': t.get('status_at_build')})
    dec_works = {meta[i]['work'] for i in dec if meta.get(i, {}).get('work')}
    fnum = re.compile(r'ref_F(\d+)')
    dec_f = {fnum.match(i).group(1) for i in dec if fnum.match(i)}
    pool = [i for i in r2['alternates_S']] + [t['text_id'] for t in r1['texts'] if t.get('alt_rank') is not None]
    rows, excluded = [], []
    for tid in dict.fromkeys(pool):
        m = meta[tid]
        fm = fnum.match(tid)
        if tid in dec or (m.get('work') and m['work'] in dec_works) or (fm and fm.group(1) in dec_f):
            excluded.append(tid)
            continue
        ph = P822 if (P822 / f'data/built/{tid}.json').exists() and m.get('status822') == 'alternate' else P821
        built = json.load(open(ph / f'data/built/{tid}.json', encoding='utf-8'))
        raw, _ = G.nl_raw(built, g821.retain)
        T = G.pair_table(G.corpus_from_lines(raw['lines'], raw['page'], raw['ltype'], G.units_nl))
        rows.append({'text_id': tid, 'lang': m['lang'], 'cls': built.get('class') or m['cls'], 'pairs': int(T['n']),
                     'path': str(ph / f'data/built/{tid}.json')})
    elig = [r for r in rows if r['pairs'] >= 8000]
    by = defaultdict(list)
    for r in elig:
        by[(r['lang'], r['cls'])].append(r)
    sel = []
    for k in sorted(by):
        sel += sorted(by[k], key=lambda r: -r['pairs'])[:4]
    return sel, {'pool': len(rows) + len(excluded), 'excluded_decisive_overlap': excluded,
                 'eligible': len(elig), 'groups': {f'{k[0]}|{k[1]}': len(v) for k, v in by.items()}}


def load_text(path, orth=False):
    built = json.load(open(path, encoding='utf-8'))
    raw, _ = G.nl_raw(built, g821.retain)
    fn = (lambda w: G.units_nl(w, orth=True)) if orth else G.units_nl
    return raw, G.corpus_from_lines(raw['lines'], raw['page'], raw['ltype'], fn)


# ================================================================================================ plant
def make_plant(C, seed):
    """Fixed random map m: (L2, L1) -> start unit (from the text's F1 distribution); vocabulary pool by (unit length,
    first unit) with token frequencies."""
    rng = np.random.default_rng(seed)
    toks = [w for ln in C['lines'] for w in ln if w is not None]
    f1 = Counter(w[0] for w in toks)
    units, probs = zip(*sorted(f1.items(), key=lambda x: (-x[1], x[0])))
    probs = np.array(probs, float) / sum(probs)
    pool = defaultdict(Counter)
    for w in toks:
        pool[(len(w), w[0])][w] += 1
    pool = {k: (list(v.keys()), np.array(list(v.values()), float) / sum(v.values())) for k, v in pool.items()}
    cells = sorted({(w[-2] if len(w) >= 2 else '#', w[-1]) for w in toks})
    mp = {c: units[rng.choice(len(units), p=probs)] for c in cells}
    return mp, pool


def plant_lines(lines, mp, pool, p, rng):
    out = []
    for ln in lines:
        new = list(ln)
        for j in range(1, len(new)):
            a, b = new[j - 1], new[j]
            if a is None or b is None or len(a) < 2:
                continue
            if rng.random() >= p:
                continue
            key = (len(b), mp.get((a[-2], a[-1])))
            if key in pool:
                ws, pr = pool[key]
                new[j] = ws[rng.choice(len(ws), p=pr)]
        out.append(new)
    return out


def window_lines(C, T, s, N):
    l0, l1 = int(T['line'][s]), int(T['line'][s + N - 1])
    return {'lines': C['lines'][l0:l1 + 1], 'page': C['page'][l0:l1 + 1], 'ltype': C['ltype'][l0:l1 + 1]}


# ================================================================================================ workers
def init_worker(need):
    idle()
    if 'controls' in need:
        GEN.init_controls()
    if 'device' in need:
        GEN.init_device()
    if 'grille' in need:
        GEN.init_grille()
    _W['texts'] = {}


def get_text(path):
    if path not in _W['texts']:
        raw, C = load_text(path)
        T = G.pair_table(C)
        _W['texts'][path] = (C, T, G.coarse_maps(T))
    return _W['texts'][path]


def task_control(args):
    kind, m, levels, K = args
    seed = SEED + {'G-EDGE': 100_000, 'G-EDGE2': 200_000, 'R2aL': 300_000, 'R2L': 400_000}[kind] + m
    raw = GEN.control_member(kind, seed)
    T = G.pair_table(G.corpus_from_lines(raw['lines'], raw['page'], raw['ltype'], G.units_glyph))
    cm = G.coarse_maps(T)
    rng = np.random.default_rng(seed + 7)
    return {'kind': kind, 'm': m, 'res': {lev: G.stats_block(T, lev, K, rng, cm, True) for lev in levels}}


def task_window(args):
    path, tidx, N, w, level, K = args
    C, T, cm = get_text(path)
    rng = np.random.default_rng([SEED, tidx, N, w])
    starts = G.window_starts(T, N)
    if len(starts) == 0:
        return {'path': path, 'N': N, 'w': w, 'res': None}
    s = int(starts[rng.integers(len(starts))])
    idx = np.arange(s, s + N)
    Tw = G.take(T, idx)
    cw = {k: v[idx] for k, v in cm.items()}
    return {'path': path, 'N': N, 'w': w, 'res': G.stats_block(Tw, level, K, rng, cw, True)}


def task_plant(args):
    path, tidx, N, w, level, K, p = args
    C, T, cm = get_text(path)
    rng = np.random.default_rng([SEED + 1, tidx, N, w])
    starts = G.window_starts(T, N)
    s = int(starts[rng.integers(len(starts))])
    sub = window_lines(C, T, s, N)
    mp, pool = make_plant(C, SEED + 2 + tidx)
    first = int(T['linefirst'][s])
    out = {'path': path, 'w': w, 'p': p}
    for tag, pp in (('base', 0.0), ('plant', p)):
        r2 = np.random.default_rng([SEED + 3, tidx, N, w, int(pp * 1000)])
        lines = plant_lines(sub['lines'], mp, pool, pp, r2) if pp > 0 else sub['lines']
        Ts = G.pair_table({'lines': lines, 'page': sub['page'], 'ltype': sub['ltype']})
        Tw = G.take(Ts, np.arange(0, N))
        out[tag] = G.stats_block(Tw, level, K, np.random.default_rng([SEED + 4, tidx, w]), None, True)
    return out


def task_plant_device(args):
    m, N, level, K, p = args
    seed = SEED + 500_000 + m
    raw = GEN.control_member('R2aL', seed)
    C = G.corpus_from_lines(raw['lines'], raw['page'], raw['ltype'], G.units_glyph)
    T = G.pair_table(C)
    rng = np.random.default_rng(seed + 1)
    starts = G.window_starts(T, N)
    s = int(starts[rng.integers(len(starts))])
    sub = window_lines(C, T, s, N)
    mp, pool = make_plant(C, seed + 2)
    out = {'m': m, 'p': p}
    for tag, pp in (('base', 0.0), ('plant', p)):
        r2 = np.random.default_rng([seed, int(pp * 1000)])
        lines = plant_lines(sub['lines'], mp, pool, pp, r2) if pp > 0 else sub['lines']
        Ts = G.pair_table({'lines': lines, 'page': sub['page'], 'ltype': sub['ltype']})
        out[tag] = G.stats_block(G.take(Ts, np.arange(0, N)), level, K, np.random.default_rng(seed + 3), None, True)
    return out


def task_grille(args):
    vi, m, level, K = args
    raw = GEN.grille_member(vi, m, 0)
    T = G.pair_table(G.corpus_from_lines(raw['lines'], raw['page'], raw['ltype'], G.units_glyph))
    cm = G.coarse_maps(T)
    return {'vi': vi, 'm': m, 'res': G.stats_block(T, level, K, np.random.default_rng([SEED + 6, vi, m]), cm, True)}


# ================================================================================================ stages
CACHE = RES / 'pilot_cache'


def run_tasks(stage, fn, tasks, need, workers, chunksize=2):
    """Resumable: results are appended to results/pilot_cache/<stage>.jsonl keyed by the task tuple; on restart, done
    tasks are skipped. Returns all results for `tasks`."""
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / f'{stage}.jsonl'
    done = {}
    if f.exists():
        for line in f.read_text(encoding='utf-8').splitlines():
            if line.strip():
                d = json.loads(line)
                done[d['key']] = d['res']
    keys = [json.dumps(list(t)) for t in tasks]
    todo = [t for t, k in zip(tasks, keys) if k not in done]
    log(f'  {stage}: {len(tasks)} tasks, {len(done)} cached, {len(todo)} to run')
    if todo:
        with Pool(workers, initializer=init_worker, initargs=(need,)) as pool, open(f, 'a', encoding='utf-8') as fo:
            for i, (t, r) in enumerate(pool.imap_unordered(_keyed, [(fn, t) for t in todo], chunksize=chunksize)):
                k = json.dumps(list(t))
                done[k] = r
                fo.write(json.dumps({'key': k, 'res': r}, default=float) + chr(10))
                fo.flush()
                if (i + 1) % 25 == 0:
                    log(f'  {stage} {i + 1}/{len(todo)}')
    return [done[k] for k in keys]


def _keyed(arg):
    fn, t = arg
    return t, globals()[fn](t)


def save(out):
    OUTF.write_text(json.dumps(out, indent=1, default=float), encoding='utf-8')


def size_check(vals, ps):
    vals, ps = np.asarray(vals, float), np.asarray(ps, float)
    se = vals.std(ddof=1) / math.sqrt(len(vals))
    ks = kstest(ps, 'uniform').pvalue
    return {'mean': float(vals.mean()), 'se': float(se), 'mean_ok': bool(abs(vals.mean()) < 2 * se),
            'ks_p': float(ks), 'ks_ok': bool(ks > 0.01), 'share_p_lt_0.05': float((ps < 0.05).mean()),
            'pass': bool(abs(vals.mean()) < 2 * se and ks > 0.01)}


STATS = (('R', 'p'), ('R_coarse', 'p_coarse'), ('Rxv', 'Rxv_p'), ('Rxv_coarse', 'Rxv_coarse_p'))


def stage_P5(out, sel):
    log('P5 code checks')
    rng = np.random.default_rng(SEED + 9)
    rows = []
    for i, t in enumerate(sel[:5]):
        raw, C = load_text(t['path'])
        T = G.pair_table(C)
        starts = G.window_starts(T, 2000)
        s = int(starts[rng.integers(len(starts))])
        Tw = G.take(T, np.arange(s, s + 2000))
        rows.append(code_check(Tw, f"text:{t['text_id']}", rng))
    GEN.init_controls()
    for m in range(5):
        raw = GEN.control_member('G-EDGE2', SEED + 900_000 + m)
        T = G.pair_table(G.corpus_from_lines(raw['lines'], raw['page'], raw['ltype'], G.units_glyph))
        rows.append(code_check(T, f'G-EDGE2:{m}', rng))
    ok = all(r['pass'] for r in rows)
    out['P5'] = {'rows': rows, 'pass': ok}
    log('P5 pass', ok, [(r['what'], r['cmi_diff'], r['rxv_diff'], round(r['null_mean_z'], 2)) for r in rows])
    # reproducibility: same seed twice
    a = G.stats_block(Tw, 'S2', 50, np.random.default_rng(1), None, True)
    b = G.stats_block(Tw, 'S2', 50, np.random.default_rng(1), None, True)
    out['P5']['reproducible'] = bool(abs(a['R'] - b['R']) < 1e-12 and abs(a['Rxv'] - b['Rxv']) < 1e-12)
    save(out)


def code_check(T, what, rng):
    st = G.strata(T, 'S3')
    base, perm = G.repairings(st, 40, rng)
    Fn = G.apply_perm(T['F1n'], base, perm)
    ra = G.r_stat(T['L1'], T['L2'], T['F1n'], Fn)
    cref = G.cmi_reference(T['L1'], T['L2'], T['F1n'])
    nref = G.null_reference(T['L1'], T['L2'], T['F1n'], st, 40, rng)
    masks = G.vocab_splits(T['pred'], rng, 1)
    xa = float(G.rxv_rows(T['L1'], T['L2'], T['F1n'][None, :], masks)[0])
    xr = float(G.rxv_reference(T['L1'], T['L2'], T['F1n'], masks[0]))
    se = math.sqrt(np.var(nref, ddof=1) / len(nref) + ra['null_sd'] ** 2 / 40)
    z = (ra['null_mean'] - nref.mean()) / se if se > 0 else 0.0
    d = {'what': what, 'cmi_diff': abs(ra['cmi'] - cref), 'rxv_diff': abs(xa - xr), 'null_mean_z': float(z)}
    d['pass'] = bool(d['cmi_diff'] < 1e-10 and d['rxv_diff'] < 1e-10 and abs(z) < 4)
    return d


def stage_P2(out, workers):
    log('P2 strata/size: controls', CONTROLS_SIZE, 'M=100 K=200; R2L power M=50')
    tasks = [(k, m, LEVELS, 200) for k in CONTROLS_SIZE for m in range(SZ['M'])] + [('R2L', m, LEVELS, 200) for m in range(SZ['M2L'])]
    res = run_tasks('P2', 'task_control', tasks, {'controls', 'device'}, workers)
    summ = {}
    for lev in LEVELS:
        summ[lev] = {}
        for k in CONTROLS_SIZE:
            rr = [r['res'][lev] for r in res if r['kind'] == k]
            summ[lev][k] = {s: size_check([x[s] for x in rr], [x[p] for x in rr]) for s, p in STATS}
        rr = [r['res'][lev] for r in res if r['kind'] == 'R2L']
        summ[lev]['R2L_power'] = {s: float(np.mean([x[p] < 0.01 for x in rr])) for s, p in STATS}
        summ[lev]['pass_all_size'] = all(summ[lev][k][s]['pass'] for k in CONTROLS_SIZE for s, _ in STATS)
        summ[lev]['singleton_share_mean'] = float(np.mean([r['res'][lev]['singleton_share'] for r in res]))
    chosen = next((lev for lev in LEVELS if summ[lev]['pass_all_size']), None)
    out['P2'] = {'summary': summ, 'chosen_level': chosen,
                 'raw': [{'kind': r['kind'], 'm': r['m'], 'res': r['res']} for r in res]}
    log('P2 chosen level', chosen, {lev: summ[lev]['pass_all_size'] for lev in LEVELS})
    for lev in LEVELS:
        log('  ', lev, {k: {s: (round(v['mean'], 4), round(v['ks_p'], 3), v['pass']) for s, v in summ[lev][k].items()}
                        for k in CONTROLS_SIZE}, 'R2L power', summ[lev]['R2L_power'])
    save(out)
    return chosen


def stage_P1(out, sel, level, workers):
    log('P1 window size at', level, 'texts', len(sel))
    tasks = [(t['path'], i, N, w, level, 100) for i, t in enumerate(sel) for N in N_MENU for w in range(SZ['W1'])]
    res = run_tasks('P1', 'task_window', tasks, set(), workers, chunksize=5)
    per = defaultdict(dict)
    for N in N_MENU:
        for t in sel:
            rr = [r['res'] for r in res if r['path'] == t['path'] and r['N'] == N and r['res']]
            if not rr:
                continue
            per[N][t['text_id']] = {s: {'median': float(np.median([x[s] for x in rr])),
                                        'sd': float(np.std([x[s] for x in rr], ddof=1)),
                                        'q025': float(np.quantile([x[s] for x in rr], 0.025)),
                                        'q975': float(np.quantile([x[s] for x in rr], 0.975)),
                                        'share_p_lt_0.01': float(np.mean([x[p] < 0.01 for x in rr]))}
                                    for s, p in STATS}
    crit = {}
    for N in N_MENU:
        crit[N] = {}
        for s, _ in STATS:
            sds = [v[s]['sd'] for v in per[N].values()]
            meds = [v[s]['median'] for v in per[N].values()]
            crit[N][s] = {'sd_w': float(np.median(sds)), 'sd_b': float(np.std(meds, ddof=1)),
                          'ratio': float(np.median(sds) / np.std(meds, ddof=1))}
    chosen = next((N for N in N_MENU if crit[N]['R']['ratio'] <= 0.25), None)
    out['P1'] = {'per_text': {str(k): v for k, v in per.items()}, 'criterion': {str(k): v for k, v in crit.items()},
                 'chosen_N': chosen or 8000, 'low_resolution': chosen is None}
    log('P1 criterion', {N: {s: round(v['ratio'], 3) for s, v in crit[N].items()} for N in N_MENU}, 'chosen', chosen)
    save(out)
    return chosen or 8000


def stage_P3(out, sel, level, N, workers):
    log('P3 plant at N', N)
    tasks = [(t['path'], i, N, w, level, 100, p) for i, t in enumerate(sel) for w in range(SZ['W3']) for p in P_GRID]
    res = run_tasks('P3', 'task_plant', tasks, set(), workers, chunksize=5)
    grid = {}
    for p in P_GRID:
        rr = [r for r in res if r['p'] == p]
        eq = [r['plant']['R'] - r['base']['R'] for r in rr]
        eqx = [r['plant']['Rxv'] - r['base']['Rxv'] for r in rr]
        grid[str(p)] = {'eqR_median': float(np.median(eq)), 'eqRxv_median': float(np.median(eqx)),
                        'detect_R': float(np.mean([r['plant']['p'] < 0.01 for r in rr])),
                        'detect_Rxv': float(np.mean([r['plant']['Rxv_p'] < 0.01 for r in rr])),
                        'base_detect_R': float(np.mean([r['base']['p'] < 0.01 for r in rr]))}
    out['P3'] = {'grid': grid, 'note': 'descriptive (v0.2 A2): unplanted NL windows already detect R, so plant detection '
                                       'on natural windows is uninformative; C3 is read on the B-side plant (P4)'}
    log('P3', grid)
    save(out)


def stage_P4(out, level, N, workers):
    log('P4 device-side plant at N', N)
    tasks = [(m, N, level, 100, p) for m in range(SZ['M4']) for p in P_GRID]
    res = run_tasks('P4', 'task_plant_device', tasks, {'device'}, workers)
    grid = {}
    for p in P_GRID:
        rr = [r for r in res if r['p'] == p]
        grid[str(p)] = {'eqR_median': float(np.median([r['plant']['R'] - r['base']['R'] for r in rr])),
                        'eqRxv_median': float(np.median([r['plant']['Rxv'] - r['base']['Rxv'] for r in rr])),
                        'detect_R': float(np.mean([r['plant']['p'] < 0.01 for r in rr])),
                        'detect_Rxv': float(np.mean([r['plant']['Rxv_p'] < 0.01 for r in rr])),
                        'base_detect_R': float(np.mean([r['base']['p'] < 0.01 for r in rr]))}
    p_star = min(P_GRID, key=lambda p: abs(grid[str(p)]['eqR_median'] - TARGET_R))
    out['P4'] = {'grid': grid, 'p_at_target': p_star, 'power_at_target_R': grid[str(p_star)]['detect_R'],
                 'power_at_target_Rxv': grid[str(p_star)]['detect_Rxv'],
                 'C3_pass': grid[str(p_star)]['detect_R'] >= 0.80 and grid[str(p_star)]['base_detect_R'] <= 0.05}
    log('P4', grid)
    save(out)


def stage_P6(out, level, workers):
    log('P6 family pilot vi', P6_VI, 'at', level)
    tasks = [(vi, m, level, 200) for vi in P6_VI for m in range(SZ['M6'])]
    res = run_tasks('P6', 'task_grille', tasks, {'grille'}, workers)
    summ = {}
    for vi in P6_VI:
        rr = [r['res'] for r in res if r['vi'] == vi]
        summ[str(vi)] = {s: {'mean': float(np.mean([x[s] for x in rr])), 'sd': float(np.std([x[s] for x in rr], ddof=1)),
                             'share_p_lt_0.01': float(np.mean([x[p] < 0.01 for x in rr]))} for s, p in STATS}
    out['P6'] = {'summary': summ, 'raw': [{'vi': r['vi'], 'm': r['m'], 'res': r['res']} for r in res]}
    log('P6', {vi: {s: (round(v['mean'], 4), round(v['sd'], 4)) for s, v in d.items()} for vi, d in summ.items()})
    save(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--workers', type=int, default=4)
    ap.add_argument('--stages', default='P5,P2,P1,P3,P4,P6')
    ap.add_argument('--dry', action='store_true')
    ap.add_argument('--force-level', default=None)
    ap.add_argument('--force-N', type=int, default=None)
    a = ap.parse_args()
    global OUTF, LOGF
    if a.dry:
        SZ.update({'M': 3, 'M2L': 2, 'W1': 3, 'W3': 2, 'M4': 2, 'M6': 2})
        global CACHE
        OUTF, LOGF, CACHE = RES / 'dryrun/pilot823_dry.json', RES / 'dryrun/pilot823_dry_log.txt', RES / 'dryrun/cache'
        (RES / 'dryrun').mkdir(parents=True, exist_ok=True)
    idle()
    RES.mkdir(exist_ok=True)
    out = json.loads(OUTF.read_text(encoding='utf-8')) if OUTF.exists() else {}
    stages = a.stages.split(',')
    log('=== pilot823 start', stages, 'workers', a.workers)
    sel, info = pilot_selection()
    out['selection'] = {'texts': sel, 'info': info}
    log('pilot texts', len(sel), [(t['text_id'], t['lang'], t['cls'], t['pairs']) for t in sel])
    save(out)
    if 'P5' in stages:
        stage_P5(out, sel)
    level = out.get('P2', {}).get('chosen_level')
    if 'P2' in stages:
        level = stage_P2(out, a.workers)
    if a.force_level:
        level = a.force_level
        log('forced level', level)
    if level is None:
        log('STOP: no strata level passes C1 on all three controls')
        return
    N = out.get('P1', {}).get('chosen_N')
    if 'P1' in stages:
        N = stage_P1(out, sel, level, a.workers)
    if a.force_N:
        N = a.force_N
    if 'P3' in stages:
        stage_P3(out, sel, level, N, a.workers)
    if 'P4' in stages:
        stage_P4(out, level, N, a.workers)
    if 'P6' in stages:
        stage_P6(out, level, a.workers)
    log('=== pilot823 done')


if __name__ == '__main__':
    main()
