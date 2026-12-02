"""PHASE_795 runner (v2).

  python run795.py --calib            plant weights, g_reg, continuous plant, plant power, T6 certification (pre-lock)
  python run795.py --dry              the locked pipeline on data replaced by one N0 replicate (plumbing check)
  python run795.py --locked           the locked run on the real data
  python run795.py --locked --resume  resume a crashed locked run from its log (same seeds; disclosed)

Heavy work runs in a pool of 4 workers at Idle priority; the corpus is loaded once, in the parent.
"""
import os
os.environ.setdefault('OMP_NUM_THREADS', '1')
os.environ.setdefault('MKL_NUM_THREADS', '1')
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import sys, json, time, argparse, hashlib
from pathlib import Path
from multiprocessing import Pool
import numpy as np
import psutil

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
RES = HERE.parent / 'results'
ROOT = HERE.parents[2]

ARMS_P1 = ['registered', 'current']                           # registered decides withdrawals
ARMS_P2 = ['registered_textsort', 'registered', 'current']    # textsort = replication; registered (corrected) decides
GAPS = [0.05, 0.10, 0.125, 0.15, 0.175, 0.20, 0.275]
# Real C1231 centroid gaps that define g_reg (public before the lock): registered = the registered row's value;
# current = the value C1231's procedure gives under the current parser (seen in the pre-lock smoke test).
REAL_GAP = {'registered': 0.2749, 'current': 0.2972}
NEAR_TARGETS = [0.014, 0.03]   # adjacent-Jaccard excess over N0 for the nearness plant (0.014 = C670's value)

R_P1, R_PLANT, R_P2 = 1000, 200, 1000
R_CERT_PLANTS, R_CERT_NULL = 200, 200
N_WORKERS = 4

P1_FULL = ['S1229_sil', 'S1229_win', 'S1231_refit', 'S1231_gsil', 'S1231_F', 'S1231_gap', 'D', 'V', 'KURT']
P1_INT = ['D_int', 'refit_int', 'gap_int', 'sil_int']
P1_PRIMARY = ['S1229_sil', 'S1231_refit']
SHAPE_STATS = ['S1229_sil', 'S1231_refit', 'S1231_gap', 'KURT', 'D']
P2_STATS = ['T1A', 'T1B', 'T2A', 'T2B', 'T3A', 'T3B', 'T4AB', 'T4BA', 'T5', 'T6', 'T6A', 'T6B', 'T6s', 'T6h', 'T7',
            'T4SAME', 'ADJ']
T6_CANDIDATES = ['T6', 'T6s', 'T6h']      # certification order

SHA = {'scripts/voynich_registered_90ddca37.py': '485deee7098cf04efe811ac579d68fb3dda1d66466c251849448a38d3d6079f0',
       'data/transcriptions/interlinear_full_words.txt': '13c9441d8cd1f6883b3b8f47aa88df84d8c5a6ef30606734e5665e98a2671915'}
REPLICATION = {'S1229_sil': 0.4586, 'S1229_win': 55 / 57, 'S1231_F': 4.5598, 'S1231_gsil': 0.2925,
               'S1231_refit': 0.4281, 'raw_JB': 0.1970, 'raw_JA': 0.1741, 'n_withinA': 315, 'n_withinB': 509,
               'n_cross': 425}

# ---- set from the calibration before the lock (results/calib/calib_results.json, 2026-12-02) ----
WEIGHTS = {           # arm -> gap -> w
    'registered': {0.05: 1.1436433782454332, 0.10: 1.316654387083968, 0.125: 1.4070175958300442,
                   0.15: 1.512223533523725, 0.175: 1.6077341884303187, 0.20: 1.716844235171135,
                   0.275: 2.1596512007701474},
    'current': {0.05: 1.1300711160331374, 0.10: 1.2497983362353526, 0.125: 1.3209053484883813,
                0.15: 1.3968915731249907, 0.175: 1.4907134790368117, 0.20: 1.5622289981614812,
                0.275: 1.8849607286834398}}
G_REG = {'registered': 0.1551502138784373, 'current': 0.1341669071859448}      # planted gap matching REAL_GAP
W_REG = {'registered': 1.5314240403779136, 'current': 1.3482754660278975}      # w at G_REG
CONT = {'registered': (-0.08523960957490272, 0.4456787109375),                 # (mu, sigma) of the continuous plant
        'current': (-0.05976526865318066, 0.2984619140625)}
PRIMARY_T6 = {'registered': 'T6', 'current': 'T6'}   # certified (false MODE-SPECIFIC rate <= 0.025 in both arms)
CALIB_SET = True

SEEDS = {'calib': 79501, 'dry': 79502, 'locked': 795}
_D = None


def _init(data):
    global _D
    _D = data
    try:
        psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    except Exception:
        pass
    import modes795  # noqa: F401


def _task(job):
    import modes795 as M
    kind, arm, a, seed = job
    rng = np.random.default_rng(seed)
    d = _D[arm]
    if kind == 'p1':
        how = a
        out = M.part1_full(M.shuffle_p1(d['p1229'], rng, how), M.shuffle_p1(d['p1231'], rng, how))
        out.update(M.part1_int(M.shuffle_p1(M.interior(d['p1229']), rng, how),
                               M.shuffle_p1(M.interior(d['p1231']), rng, how)))
        return job, out
    if kind == 'plant':
        typ, par, strat = a
        fn = M.two_type(par) if typ == 'two' else M.continuous(*par)
        s1, g1 = M.plant(d['p1229'], rng, fn, stratify_pos=strat)
        s2, g2 = M.plant(d['p1231'], rng, fn, stratify_pos=strat)
        out = M.part1_full(s1, s2)
        out['achieved_gap'], out['achieved_gap2'] = g1, g2
        return job, out
    if kind == 'wsearch':
        return job, [M.plant(d['p1229'], rng, M.two_type(w))[1] for w in a]
    if kind == 'p2':
        return job, M.part2(d['p1258'], rng, null=a)
    if kind == 'p2fast':
        return job, M.part2_fast(d['p1258'], rng, null=a)
    if kind == 'near':
        q = [M.nearness_plant(p, a, rng) for p in d['p1258']]
        return job, M.part2_fast(q, rng, None)
    if kind == 'cert':
        c, n_null = a
        q = [M.nearness_plant(p, c, rng) for p in d['p1258']]
        real = M.part2_fast(q, rng, None)
        nulls = [M.part2_fast(q, rng, 'N1') for _ in range(n_null)]
        return job, {'real': {k: real[k] for k in T6_CANDIDATES + ['ADJ']},
                     'p': {k: p_emp(real[k], [n[k] for n in nulls]) for k in T6_CANDIDATES}}
    raise ValueError(kind)


def p_emp(real, null):
    null = np.asarray(null, dtype=float)
    if real is None or np.isnan(real):
        return float('nan')
    null = null[~np.isnan(null)]
    return float((1 + np.sum(null >= real)) / (1 + len(null)))


def label3(p, hi=0.05, lo=0.01):
    if np.isnan(p):
        return 'NA'
    return 'WITHIN' if p > hi else ('EXCEEDS' if p <= lo else 'MARGINAL')


def seeds(base, n):
    return [int(s.generate_state(1)[0]) for s in np.random.SeedSequence(base).spawn(n)]


def arm_base(base, arm, k):
    return base * 1000 + {'registered': 1, 'current': 2, 'registered_textsort': 3}[arm] * 100 + k


def auc(a, b):
    """P(a > b) + 0.5 P(a == b)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    a, b = a[~np.isnan(a)], b[~np.isnan(b)]
    if not len(a) or not len(b):
        return float('nan')
    gt = (a[:, None] > b[None, :]).mean()
    eq = (a[:, None] == b[None, :]).mean()
    return float(gt + 0.5 * eq)

# =============================================================================================== evaluation

def _lab(real, nulls, s):
    a = np.array([n[s] for n in nulls], dtype=float)
    p = p_emp(real[s], a)
    return {'real': real[s], 'null_mean': float(np.nanmean(a)), 'null_p2.5': float(np.nanpercentile(a, 2.5)),
            'null_p97.5': float(np.nanpercentile(a, 97.5)), 'p_emp': p, 'label': label3(p)}


def evaluate_part1(arm, real, n0, n0f, plants):
    out = {'real': real, 'N0': {}, 'N0f': {}}
    for s in P1_FULL + P1_INT:
        out['N0'][s] = _lab(real, n0, s)
        out['N0f'][s] = _lab(real, n0f, s)
    pp = [out['N0'][s]['p_emp'] for s in P1_PRIMARY]
    out['verdict_clustering'] = ('CLUSTERING EXCEEDS RANDOM LINES' if any(p <= 0.005 for p in pp) else
                                 'TWO MODES NOT DISTINGUISHED FROM RANDOM LINES' if all(p > 0.05 for p in pp) else
                                 'MARGINAL')
    out['C1229_own'] = ('REPRODUCED BY RANDOM LINES' if all(out['N0'][s]['p_emp'] > 0.05 for s in ['S1229_sil', 'S1229_win'])
                        else 'NOT REPRODUCED')
    out['C1231_own'] = ('REPRODUCED BY RANDOM LINES' if all(out['N0'][s]['p_emp'] > 0.05 for s in ['S1231_gsil', 'S1231_F'])
                        else 'NOT REPRODUCED')
    pD, pDi = out['N0']['D']['p_emp'], out['N0']['D_int']['p_emp']
    out['verdict_heterogeneity'] = ('LINES DIFFER MORE THAN CHANCE' if pD <= 0.01 and pDi <= 0.01 else
                                    'EDGE LINES ONLY' if pD <= 0.01 else
                                    'NO EXCESS' if pD > 0.05 else 'MARGINAL')
    out['prefix_reading'] = {s: ('EXPLAINED BY PREFIX-FAMILY MAKE-UP' if out['N0'][s]['label'] != 'WITHIN'
                                 and out['N0f'][s]['label'] == 'WITHIN' else
                                 'NOT EXPLAINED BY PREFIX FAMILY' if out['N0f'][s]['label'] == 'EXCEEDS' else
                                 'NO EXCESS OVER N0' if out['N0'][s]['label'] == 'WITHIN' else 'MARGINAL')
                             for s in ['D', 'D_int', 'S1231_refit', 'S1231_gap']}
    # plants
    pl = {}
    for key, reps in plants.items():
        Ds = np.array([r['D'] for r in reps])
        pl[key] = {'achieved_gap': float(np.nanmean([r['achieved_gap'] for r in reps])),
                   'achieved_gap2': float(np.nanmean([r['achieved_gap2'] for r in reps])),
                   'D_mean': float(Ds.mean()), 'D_p5': float(np.percentile(Ds, 5)),
                   'frac_D_le_real': float(np.mean(Ds <= real['D'])),
                   'power_primary': {s: float(np.mean([p_emp(r[s], [n[s] for n in n0]) <= 0.005 for r in reps]))
                                     for s in P1_PRIMARY},
                   'either_primary': float(np.mean([any(p_emp(r[s], [n[s] for n in n0]) <= 0.005 for s in P1_PRIMARY)
                                                     for r in reps])),
                   'means': {s: float(np.nanmean([r[s] for r in reps])) for s in P1_FULL}}
    out['plants'] = pl
    two, strat, cont = pl['two@g_reg'], pl['two@g_reg/pos'], pl['cont@g_reg']
    out['g_reg'] = G_REG[arm]
    out['verdict_size'] = ('TWO-TYPE GAP g_reg EXCLUDED' if two['frac_D_le_real'] < 0.05 and strat['frac_D_le_real'] < 0.05
                           else 'TWO-TYPE GAP g_reg NOT EXCLUDED')
    out['clustering_power_at_g_reg'] = two['either_primary']
    out['clustering_cannot_detect_g_reg'] = bool(two['either_primary'] < 0.5)
    shape = {s: auc([r[s] for r in plants['two@g_reg']], [r[s] for r in plants['cont@g_reg']]) for s in SHAPE_STATS}
    out['shape_auc_two_vs_cont'] = shape
    out['shape_verdict'] = ('DISCRETE AND CONTINUOUS NOT DISTINGUISHABLE' if all(abs(v - 0.5) < 0.3 for v in shape.values()
                                                                                 if not np.isnan(v))
                            else 'SOME STATISTIC SEPARATES DISCRETE FROM CONTINUOUS')
    out['real_vs_shape_plants'] = {s: {'frac_two_le_real': float(np.mean([r[s] <= real[s] for r in plants['two@g_reg']])),
                                       'frac_cont_le_real': float(np.mean([r[s] <= real[s] for r in plants['cont@g_reg']]))}
                                   for s in SHAPE_STATS}
    xs = [0.0] + GAPS
    ys = [float(np.mean([n['D'] for n in n0]))] + [pl[f'two@{g}']['D_mean'] for g in GAPS]
    out['D_curve'] = list(zip(xs, ys))
    out['D_curve_monotone'] = bool(all(b > a for a, b in zip(ys, ys[1:])))
    out['g_equiv'] = (float(np.interp(real['D'], ys, xs)) if out['D_curve_monotone'] and real['D'] <= ys[-1]
                      else float('nan'))
    return out


def evaluate_part2(arm, real, nulls):
    out = {'real': real, 'stats': {}}
    for s in P2_STATS:
        out['stats'][s] = {name: _lab(real, nulls[name], s) for name in ('N0', 'N1c', 'N1')}
    prim = PRIMARY_T6.get('registered' if arm == 'registered_textsort' else arm)
    out['primary'] = prim
    st = out['stats']
    if prim is not None and st[prim]['N1']['label'] == 'EXCEEDS':
        v = 'MODE-SPECIFIC COUPLING BEYOND LINE ENDINGS'
    else:
        p_or_t6 = prim if prim is not None else 'T6'
        if st[p_or_t6]['N1c']['label'] == 'WITHIN' and st['T5']['N1c']['label'] == 'WITHIN':
            v = 'TWO TRACKS NOT SUPPORTED'
        elif st[p_or_t6]['N1c']['label'] == 'EXCEEDS' and st[p_or_t6]['N1']['label'] == 'WITHIN':
            v = 'MIXED (carried by exact suffix strings)'
        else:
            v = 'MIXED'
    out['verdict_tracks'] = v
    out['verdict_cross_mode'] = {s: ('REFLECTS PARAGRAPH MAKE-UP' if st[s]['N0']['label'] == 'WITHIN' else
                                     'EXCEEDS RANDOM LINES' if st[s]['N0']['label'] == 'EXCEEDS' else 'MARGINAL')
                                 for s in ['T4AB', 'T4BA']}
    return out

# =============================================================================================== driver

def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def check_lock(mode, resume):
    for rel, want in SHA.items():
        path = (HERE / Path(rel).name) if rel.startswith('scripts/') else ROOT / rel
        if sha256(path) != want:
            sys.exit(f'refusing: SHA-256 of {path} does not match the pre-registration')
    if mode == 'calib':
        return
    if not CALIB_SET:
        sys.exit('refusing: calibration constants not set')
    for arm in ARMS_P1:
        if set(WEIGHTS.get(arm, {})) != set(GAPS) or min(WEIGHTS[arm].values()) <= 0:
            sys.exit(f'refusing: WEIGHTS incomplete for {arm}')
        if arm not in G_REG or arm not in W_REG or arm not in CONT:
            sys.exit(f'refusing: g_reg / continuous plant not set for {arm}')
    for arm in ['registered', 'current']:
        if arm not in PRIMARY_T6:
            sys.exit(f'refusing: certification not recorded for {arm}')
    if mode != 'locked':
        return
    files = [RES / f for f in ['phase795_results.json', 'phase795_results.partial.json', 'phase795_log.txt']]
    if resume:
        if (RES / 'phase795_results.json').exists():
            sys.exit('refusing: the locked run is already complete')
        if not (RES / 'phase795_log.txt').exists():
            sys.exit('refusing: nothing to resume')
        return
    for f in files:
        if f.exists():
            sys.exit(f'refusing: {f} exists (locked run already made; use --resume after a crash)')


def run_jobs(pool, jobs, log, tag, done=None):
    out = {}
    todo = []
    for j in jobs:
        key = json.dumps([j[0], j[1], j[2], j[3]])
        if done is not None and key in done:
            out[j] = done[key]
        else:
            todo.append(j)
    t = time.time()
    for k, (job, res) in enumerate(pool.imap_unordered(_task, todo, chunksize=2)):
        out[job] = res
        if log is not None:
            log.write(json.dumps({'tag': tag, 'key': [job[0], job[1], job[2], job[3]], 'res': res}) + '\n')
            log.flush()
        if (k + 1) % 200 == 0:
            print(f'  {tag}: {k + 1}/{len(todo)}  {time.time() - t:.0f}s', flush=True)
    return out


def _tuplify(x):
    return tuple(_tuplify(v) for v in x) if isinstance(x, list) else x


def bisect(pool, f_mean, target, lo, hi, steps, log_scale=False):
    for _ in range(steps):
        mid = np.sqrt(lo * hi) if log_scale else (lo + hi) / 2
        if f_mean(mid) < target:
            lo = mid
        else:
            hi = mid
    return float(np.sqrt(lo * hi) if log_scale else (lo + hi) / 2)


CACHE_FILE = RES / 'calib' / 'calib_stages.json'


def _code_sig():
    """Stage cache is valid only for identical library, task and calibration code and settings."""
    import inspect
    import modes795
    h = hashlib.sha256()
    h.update(open(modes795.__file__, 'rb').read())
    for f in (calibrate, _task, bisect, seeds, arm_base, p_emp):
        h.update(inspect.getsource(f).encode())
    h.update(repr((GAPS, REAL_GAP, NEAR_TARGETS, R_P1, R_PLANT, R_CERT_PLANTS, R_CERT_NULL, T6_CANDIDATES,
                   SEEDS['calib'])).encode())
    return h.hexdigest()


def calibrate(pool, data, base):
    """Each finished stage is cached in results/calib/calib_stages.json (same seeds, so a stage read from the cache is
    the stage that would be recomputed); a stopped calibration restarts from the first unfinished stage."""
    sig = _code_sig()
    cache = json.load(open(CACHE_FILE)) if CACHE_FILE.exists() else None
    if cache is None or cache.get('code') != sig:
        cache = {'code': sig, 'stages': {}}

    def stage(name, fn):
        if name in cache['stages']:
            print(f'  [cached] {name}', flush=True)
            return cache['stages'][name]
        v = fn()
        cache['stages'][name] = v
        tmp = CACHE_FILE.with_suffix('.tmp')
        json.dump(cache, open(tmp, 'w'), default=float)
        os.replace(tmp, CACHE_FILE)
        return v

    res = {'weights': {}, 'g_reg': {}, 'w_reg': {}, 'cont': {}, 'p1': {}, 'cert': {}}
    for arm in ARMS_P1:
        it = [0]

        def gap_of(w):
            it[0] += 1
            jobs = [('wsearch', arm, (float(w),), s) for s in seeds(arm_base(base, arm, 10) + it[0], 20)]
            return float(np.nanmean([r[0] for r in run_jobs(pool, jobs, None, 'w').values()]))
        wl = stage(f'weights/{arm}', lambda: [bisect(pool, gap_of, g, 1.0, 50.0, 16, log_scale=True) for g in GAPS])
        res['weights'][arm] = dict(zip(GAPS, wl))
        print(f'  {arm} weights', {g: round(w, 3) for g, w in res['weights'][arm].items()}, flush=True)
        n0 = stage(f'n0/{arm}', lambda: list(run_jobs(pool, [('p1', arm, 'N0', s) for s in seeds(arm_base(base, arm, 1), R_P1)],
                                                     None, f'{arm} calib N0').values()))
        plants = {}
        for g in GAPS:
            plants[g] = stage(f'plants/{arm}/{g}', lambda: list(run_jobs(
                pool, [('plant', arm, ('two', res['weights'][arm][g], False), s)
                       for s in seeds(arm_base(base, arm, 20) + int(g * 1000), R_PLANT)], None, f'{arm} plant {g}').values()))
        xs = [0.0] + GAPS
        gy = [float(np.mean([n['S1231_gap'] for n in n0]))] + [float(np.mean([r['S1231_gap'] for r in plants[g]]))
                                                              for g in GAPS]
        mono = all(b > a for a, b in zip(gy, gy[1:]))
        g_reg = float(np.interp(REAL_GAP[arm], gy, xs)) if mono else float('nan')
        w_reg = float(np.exp(np.interp(g_reg, GAPS, np.log([res['weights'][arm][g] for g in GAPS]))))
        res['g_reg'][arm], res['w_reg'][arm] = g_reg, w_reg
        two = stage(f'two_greg/{arm}', lambda: list(run_jobs(
            pool, [('plant', arm, ('two', w_reg, False), s) for s in seeds(arm_base(base, arm, 30), R_PLANT)],
            None, f'{arm} two@g_reg').values()))
        d_target = float(np.mean([r['D'] for r in two]))
        mu = float((2 * 0.40 - 1) * np.log(w_reg))
        it2 = [0]

        def d_of(sig):
            it2[0] += 1
            jobs = [('plant', arm, ('cont', (mu, float(sig)), False), s)
                    for s in seeds(arm_base(base, arm, 40) + it2[0], 30)]
            return float(np.mean([r['D'] for r in run_jobs(pool, jobs, None, 'sig').values()]))
        sigma = stage(f'sigma/{arm}', lambda: bisect(pool, d_of, d_target, 0.0, 3.0, 12))
        res['cont'][arm] = (mu, sigma)
        null_by = {s: [n[s] for n in n0] for s in P1_PRIMARY + ['D']}
        res['p1'][arm] = {
            'N0_mean': {s: float(np.nanmean([n[s] for n in n0])) for s in P1_FULL + P1_INT},
            'gap_curve': list(zip(xs, gy)), 'gap_curve_monotone': mono,
            'plants': {g: {'achieved_gap': float(np.nanmean([r['achieved_gap'] for r in plants[g]])),
                           'D_mean': float(np.mean([r['D'] for r in plants[g]])),
                           'S1231_gap': float(np.mean([r['S1231_gap'] for r in plants[g]])),
                           'either_primary': float(np.mean([any(p_emp(r[s], null_by[s]) <= 0.005 for s in P1_PRIMARY)
                                                            for r in plants[g]])),
                           'D_power': float(np.mean([p_emp(r['D'], null_by['D']) <= 0.01 for r in plants[g]]))}
                       for g in GAPS},
            'two@g_reg': {'D_mean': d_target,
                          'either_primary': float(np.mean([any(p_emp(r[s], null_by[s]) <= 0.005 for s in P1_PRIMARY)
                                                           for r in two])),
                          'D_power': float(np.mean([p_emp(r['D'], null_by['D']) <= 0.01 for r in two]))}}
        print(f'  {arm}: g_reg {g_reg:.4f}  w_reg {w_reg:.3f}  cont mu {mu:.3f} sigma {sigma:.3f}', flush=True)
    # Part 2 certification of the T6 candidates against a nearness-only plant
    for arm in ['registered', 'current']:
        n0adj = stage(f'n0adj/{arm}', lambda: float(np.mean([r['ADJ'] for r in run_jobs(
            pool, [('p2fast', arm, 'N0', s) for s in seeds(arm_base(base, arm, 50), 200)],
            None, f'{arm} N0 ADJ').values()])))
        res['cert'][arm] = {'N0_ADJ': n0adj, 'c': {}, 'rates': {}}
        for tgt in NEAR_TARGETS:
            it3 = [0]

            def adj_of(c):
                it3[0] += 1
                jobs = [('near', arm, float(c), s) for s in seeds(arm_base(base, arm, 60) + it3[0], 20)]
                return float(np.mean([r['ADJ'] for r in run_jobs(pool, jobs, None, 'c').values()])) - n0adj
            c = stage(f'c/{arm}/{tgt}', lambda: bisect(pool, adj_of, tgt, 0.0, 0.6, 12))
            res['cert'][arm]['c'][tgt] = c
            reps = stage(f'cert/{arm}/{tgt}', lambda: list(run_jobs(
                pool, [('cert', arm, (c, R_CERT_NULL), s)
                       for s in seeds(arm_base(base, arm, 70) + int(tgt * 1000), R_CERT_PLANTS)],
                None, f'{arm} cert {tgt}').values()))
            res['cert'][arm]['rates'][tgt] = {k: float(np.mean([r['p'][k] <= 0.01 for r in reps if not np.isnan(r['p'][k])]))
                                              for k in T6_CANDIDATES}
            res['cert'][arm]['rates'][tgt]['achieved_ADJ_excess'] = float(np.mean([r['real']['ADJ'] for r in reps])) - n0adj
            print(f'  {arm} cert target {tgt}: c {c:.4f}  false rates {res["cert"][arm]["rates"][tgt]}', flush=True)
        cert = [k for k in T6_CANDIDATES if all(res['cert'][arm]['rates'][t][k] <= 0.05 for t in NEAR_TARGETS)]
        res['cert'][arm]['primary'] = cert[0] if cert else None
        print(f'  {arm}: certified primary {res["cert"][arm]["primary"]}', flush=True)
    return res


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--calib', action='store_true')
    g.add_argument('--dry', action='store_true')
    g.add_argument('--locked', action='store_true')
    ap.add_argument('--resume', action='store_true')
    args = ap.parse_args()
    mode = 'calib' if args.calib else 'dry' if args.dry else 'locked'
    check_lock(mode, args.resume)
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    free = psutil.virtual_memory().available / 2 ** 30
    print(f'mode {mode}; free memory {free:.1f} GB', flush=True)
    if free < 6:
        sys.exit('refusing: less than 6 GB free (4 GB must stay free)')

    import modes795 as M
    data = {arm: M.load_all(arm) for arm in ['registered', 'current', 'registered_textsort']}
    base = SEEDS[mode]

    # replication check on the registered arm, before any log is opened (prints nothing from Part 2)
    r1 = M.part1_full(data['registered']['p1229'], data['registered']['p1231'])
    rf = M.registered_fields(data['registered_textsort']['p1258'])
    for k, v in REPLICATION.items():
        got = r1.get(k, rf.get(k))
        if abs(got - v) > (0 if isinstance(v, int) else 5e-4):
            sys.exit(f'refusing: replication failed for {k}: {got} vs registered {v}')
    print('replication check passed', flush=True)

    outdir = RES / {'calib': 'calib', 'dry': 'dryrun', 'locked': ''}[mode]
    outdir.mkdir(parents=True, exist_ok=True)

    if mode == 'calib':
        with Pool(N_WORKERS, initializer=_init, initargs=(data,)) as pool:
            res = calibrate(pool, data, base)
        json.dump(res, open(outdir / 'calib_results.json', 'w'), indent=1, default=float)
        print(json.dumps({'weights': res['weights'], 'g_reg': res['g_reg'], 'w_reg': res['w_reg'], 'cont': res['cont'],
                          'primary': {a: res['cert'][a]['primary'] for a in res['cert']}}, default=float), flush=True)
        return

    if mode == 'dry':
        rng = np.random.default_rng(base + 1)
        for arm in ['registered', 'current']:
            data[arm]['p1229'] = M.shuffle_p1(data[arm]['p1229'], rng, 'N0')
            data[arm]['p1231'] = M.shuffle_p1(data[arm]['p1231'], rng, 'N0')
        for arm in ARMS_P2:
            data[arm]['p1258'] = [M.apply_order(p, M.order_n0(p, rng)) for p in data[arm]['p1258']]

    real1 = {arm: dict(M.part1_full(data[arm]['p1229'], data[arm]['p1231']),
                       **M.part1_int(M.interior(data[arm]['p1229']), M.interior(data[arm]['p1231']))) for arm in ARMS_P1}
    real2 = {arm: M.part2(data[arm]['p1258'], np.random.default_rng(arm_base(base, arm, 9))) for arm in ARMS_P2}

    logname = 'phase795_log.txt' if mode == 'locked' else 'dry_log.txt'
    done = {}
    if args.resume:
        for line in open(outdir / logname, encoding='utf-8'):
            r = json.loads(line)
            done[json.dumps(r['key'])] = r['res']
        print(f'resuming: {len(done)} logged replicates', flush=True)
    log = open(outdir / logname, 'a' if args.resume else 'w', encoding='utf-8')
    r_p1, r_pl, r_p2 = (R_P1, R_PLANT, R_P2) if mode == 'locked' else (200, 50, 200)
    results = {'mode': mode, 'resumed': bool(args.resume), 'p1': {}, 'p2': {}}
    part = outdir / ('phase795_results.partial.json' if mode == 'locked' else 'dry_results.partial.json')
    with Pool(N_WORKERS, initializer=_init, initargs=(data,)) as pool:
        for arm in ARMS_P1:
            print(f'== Part 1 {arm}', flush=True)
            n0 = list(run_jobs(pool, [('p1', arm, 'N0', s) for s in seeds(arm_base(base, arm, 1), r_p1)], log,
                               f'{arm} p1 N0', done).values())
            n0f = list(run_jobs(pool, [('p1', arm, 'N0f', s) for s in seeds(arm_base(base, arm, 2), r_p1)], log,
                                f'{arm} p1 N0f', done).values())
            specs = {f'two@{g}': ('two', WEIGHTS[arm][g], False) for g in GAPS}
            specs['two@g_reg'] = ('two', W_REG[arm], False)
            specs['two@g_reg/pos'] = ('two', W_REG[arm], True)
            specs['cont@g_reg'] = ('cont', tuple(CONT[arm]), False)
            plants = {}
            for i, (key, spec) in enumerate(specs.items()):
                plants[key] = list(run_jobs(pool, [('plant', arm, spec, s) for s in seeds(arm_base(base, arm, 20 + i), r_pl)],
                                            log, f'{arm} {key}', done).values())
            results['p1'][arm] = evaluate_part1(arm, real1[arm], n0, n0f, plants)
            json.dump(results, open(part, 'w'), indent=1, default=float)
        for arm in ARMS_P2:
            print(f'== Part 2 {arm}', flush=True)
            nulls = {name: list(run_jobs(pool, [('p2', arm, name, s) for s in seeds(arm_base(base, arm, 3 + k), r_p2)],
                                         log, f'{arm} p2 {name}', done).values())
                     for k, name in enumerate(['N0', 'N1c', 'N1'])}
            results['p2'][arm] = evaluate_part2(arm, real2[arm], nulls)
            json.dump(results, open(part, 'w'), indent=1, default=float)
    log.close()
    final = outdir / ('phase795_results.json' if mode == 'locked' else 'dry_results.json')
    json.dump(results, open(final, 'w'), indent=1, default=float)
    part.unlink()
    print_summary(results)


def print_summary(results):
    for arm, p1 in results['p1'].items():
        print(f'\n===== Part 1 {arm}')
        for s in P1_FULL + P1_INT:
            v, f = p1['N0'][s], p1['N0f'][s]
            print(f"  {s:12s} real {v['real']:.4f}  N0 {v['null_mean']:.4f} p {v['p_emp']:.4f} {v['label']:8s}"
                  f"  N0f {f['null_mean']:.4f} p {f['p_emp']:.4f} {f['label']}")
        for k, v in p1['plants'].items():
            print(f"  plant {k:14s} gap {v['achieved_gap']:.3f}  D {v['D_mean']:.3f} (p5 {v['D_p5']:.3f})  "
                  f"frac D<=real {v['frac_D_le_real']:.3f}  clustering power {v['either_primary']:.2f}")
        print(f"  clustering: {p1['verdict_clustering']} | C1229 own: {p1['C1229_own']} | C1231 own: {p1['C1231_own']}")
        print(f"  heterogeneity: {p1['verdict_heterogeneity']} | prefix: {p1['prefix_reading']}")
        print(f"  size: {p1['verdict_size']} (g_reg {p1['g_reg']:.3f}) | clustering power at g_reg "
              f"{p1['clustering_power_at_g_reg']:.2f} | g_equiv {p1['g_equiv']:.3f}")
        print(f"  shape: {p1['shape_verdict']} {p1['shape_auc_two_vs_cont']}")
    for arm, p2 in results['p2'].items():
        print(f'\n===== Part 2 {arm} (primary {p2["primary"]})')
        for s in P2_STATS:
            v = p2['stats'][s]
            print(f"  {s:6s} real {v['N0']['real']:+.4f}  " + '  '.join(
                f"{n} {v[n]['null_mean']:+.4f} p {v[n]['p_emp']:.3f} {v[n]['label']:8s}" for n in ('N0', 'N1c', 'N1')))
        print(f"  tracks: {p2['verdict_tracks']} | cross-mode: {p2['verdict_cross_mode']}")


if __name__ == '__main__':
    main()
