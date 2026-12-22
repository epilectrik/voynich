"""PHASE_825 run (PRE_REGISTRATION v1, sections 4-6). Markelov's published scribe against herbal A (Scribe 1) on R.

Stages (in this order; the manuscript is measured after the generator ensemble):
  S0     checks: hashes (g823 against PHASE_823's freeze, ZL against his README, every file in freeze825_hashes.json),
         PYTHONHASHSEED = 0, slot-mask counts, generation repeatability (two seeds per half generated twice give
         identical text hashes, equal to the pilot's P0 hashes).
  GEN    M = 1,000 generated texts. Text i = a fresh Scribe(exemplar, params, random.Random(19000 + i)) writing the
         fitting-half layout plus a fresh Scribe(..., random.Random(9000 + i)) writing the test-half layout (his
         protocol for each half). Every variant of measure() at K = 200; sha256 of every text.
  MS     the manuscript (fitting half without the exemplar + test half, his formatting) at K = 1,000, every variant,
         plus delete-one-bifolio jackknifes with common random numbers (primary: 23 bifolia; test half: 12).
  SCORE  section 6's rule on the primary; sensitivities; R_xv qualifier; NOT ROBUST; descriptives; his equation 10.

measure() variants (each S4 strata, page-side blocks unless named; mask = certain-space slots of the manuscript):
  primary  g823 units, masked, R and R_xv               nr      primary without pairs t+1 == t or near(t, t+1)
  x30      primary without top-30-type pairs             len3    primary with lenT >= 3
  his      his units (no join and re-split), masked      all     g823 units, all pairs (no mask)
  leaf, bifolio   blocks (descriptive)                   fine    zone replaced by joint position bins of t, t+1
  test, fit       each half alone, masked by its own slots (descriptive)

--smoke: the same code on routing-free page-stock device texts (pilot825.device_text) in place of BOTH the generated
texts and the manuscript; small M and K; separate cache and output. Never calls his Scribe, never reads the herbal
material's adjacency.

usage: PYTHONHASHSEED=0 python run825.py [--workers 4] [--stages S0,GEN,MS,SCORE] [--smoke]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import random
import sys
import time
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import g825 as g  # noqa: E402

G, S = g.G, g.S
PH = HERE.parent
RES = PH / 'results'
FREEZE = PH / 'freeze825_hashes.json'
SEED = 825_100_000
K_MS, K_GEN, M_GEN = 1000, 200, 1000
SEED_TEST0, SEED_FIT0 = 9000, 19000
MS_SID = 10_000_000
Z_BAR = 3.09
T19_REPRO = 13.1                      # his T on 19 metrics, reproduced here (results/repro_main_table.txt)
CODES = {'primary': 1, 'nr': 2, 'x30': 3, 'len3': 4, 'his': 5, 'all': 6, 'leaf': 7, 'bifolio': 8, 'fine': 9,
         'test': 10, 'fit': 11, 'jk_primary': 21, 'jk_test': 22}
ROBUST = ('nr', 'x30', 'all')
SPLIT_UNITS = ('ee', 'eee', 'ii')     # his units that g823's units_glyph splits (E7); {..} and @nnn; map to one unit
SMOKE = {'M': 8, 'K_GEN': 20, 'K_MS': 50}
_W = {}


def paths(smoke, kgen=K_GEN):
    tag = f'smoke825_k{kgen}' if smoke else 'run825'
    return {'log': RES / f'{tag}_log.txt', 'out': RES / f'{tag}.json',
            'cache': RES / (f'smoke_cache_k{kgen}' if smoke else 'run_cache')}


def log(*a):
    s = time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a)
    print(s, flush=True)
    with open(_W['paths']['log'], 'a', encoding='utf-8') as f:
        f.write(s + '\n')


def idle():
    for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
        os.environ[v] = '1'
    try:
        import psutil
        psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    except Exception:
        pass


# ================================================================================================ material
def material():
    if 'M' not in _W:
        M = g.herbal_material()
        M['both'] = M['train'] + M['test']
        M['mask'] = g.slot_mask(M['both'], M['flags'])
        M['mask_test'] = g.slot_mask(M['test'], M['flags'])
        M['mask_fit'] = g.slot_mask(M['train'], M['flags'])
        M['line_bf'] = {k: np.asarray([b for b, _, _, _ in g.layout_lines(M[k])]) for k in ('both', 'test')}
        M['fine'] = fine_bins(M['both'])
        M['params'] = S.Scribe.load_params(g.EXT / 'data' / 'ZL3b-n.params.json')
        M['exemplar_words'] = S.Transcription.words_of(M['exemplar'])
        _W['M'] = M
    return _W['M']


def pos_bin(j, n):
    if j == 0:
        return 0
    if j == n - 1:
        return 4
    if j == 1:
        return 1
    if j == n - 2:
        return 3
    return 2


def fine_bins(layout):
    """Joint position bin of (t, t+1) for every within-line pair, full pair order (E12): bins 0, 1, interior, n-2, n-1."""
    out = []
    for _, _, _, ws in g.layout_lines(layout):
        n = len(ws)
        out.extend(pos_bin(j, n) * 5 + pos_bin(j + 1, n) for j in range(n - 1))
    return np.asarray(out, dtype=np.int64)


def near_flags(text):
    """t+1 == t or his near(t, t+1), his units, full pair order."""
    out = []
    for _, _, _, ws in g.layout_lines(text):
        out.extend(a == b or S.Metrics.near(a, b) for a, b in zip(ws, ws[1:]))
    return np.asarray(out, dtype=bool)


def split_last_share(text):
    words = [w for _, _, _, ws in g.layout_lines(text) for w in ws]
    return sum(w[-1] in SPLIT_UNITS for w in words) / len(words)


# ================================================================================================ texts
def gen_halves(i):
    """Text i in run mode: his scribe, fresh per half; in smoke mode: routing-free device texts on each half layout."""
    M = material()
    if _W.get('smoke'):
        P = _W['P8']
        fit = P.device_text(M['train'], M['pilot'], np.random.default_rng([SEED, 90, i]), 0.0013)
        test = P.device_text(M['test'], M['pilot'], np.random.default_rng([SEED, 91, i]), 0.0013)
        return fit, test
    fit = S.Scribe(M['exemplar_words'], M['params'], random.Random(SEED_FIT0 + i)).write(M['train'])
    test = S.Scribe(M['exemplar_words'], M['params'], random.Random(SEED_TEST0 + i)).write(M['test'])
    return fit, test


def ms_halves():
    M = material()
    if _W.get('smoke'):
        P = _W['P8']
        return (P.device_text(M['train'], M['pilot'], np.random.default_rng([SEED, 92]), 0.0069),
                P.device_text(M['test'], M['pilot'], np.random.default_rng([SEED, 93]), 0.0069))
    return M['train'], M['test']


# ================================================================================================ statistics
def sb(T, K, seed, xv=False):
    b = G.stats_block(T, 'S4', K, np.random.default_rng(seed), None, xv)
    keys = ('R', 'p', 'Rn', 'singleton_share', 'n_pairs', 'null_sd') + (('Rxv', 'Rxv_p', 'Rxv_null_sd') if xv else ())
    return {k: b[k] for k in keys}


def measure(fit, test, K, sid):
    """Every variant on one text (fit half + test half). sid: text index (MS_SID for the manuscript)."""
    M = material()
    text = fit + test
    assert g.same_layout(text, M['both']) and g.same_layout(test, M['test']) and g.same_layout(fit, M['train'])
    sd = lambda v: [SEED, CODES[v], sid]  # noqa: E731
    idx = np.nonzero(M['mask'])[0]
    T = g.table(text, M['mask'], 'page')
    assert T['n'] == int(M['mask'].sum())
    nr = near_flags(text)[idx]
    r = {'sha256': g.text_sha(text), 'sha256_fit': g.text_sha(fit), 'sha256_test': g.text_sha(test),
         'near_share': float(nr.mean()), 'split_last_share': split_last_share(text)}
    r['primary'] = sb(T, K, sd('primary'), xv=True)
    r['nr'] = sb(G.take(T, np.nonzero(~nr)[0]), K, sd('nr'))
    r['x30'] = sb(G.take(T, np.nonzero(G.x30_mask(T))[0]), K, sd('x30'))
    r['len3'] = sb(G.take(T, np.nonzero(T['lenT'] >= 3)[0]), K, sd('len3'))
    r['his'] = sb(g.table(text, M['mask'], 'page', 'his'), K, sd('his'))
    r['all'] = sb(g.table(text, None, 'page'), K, sd('all'))
    r['leaf'] = sb(g.table(text, M['mask'], 'leaf'), K, sd('leaf'))
    r['bifolio'] = sb(g.table(text, M['mask'], 'bifolio'), K, sd('bifolio'))
    Tf = dict(T)
    Tf['zone'] = M['fine'][idx]
    r['fine'] = sb(Tf, K, sd('fine'))
    r['test'] = sb(g.table(test, M['mask_test'], 'page'), K, sd('test'))
    r['fit'] = sb(g.table(fit, M['mask_fit'], 'page'), K, sd('fit'))
    return r


def jackknife(T, pair_bf, K, seed, want_R):
    """Delete-one-bifolio jackknife of R with common random numbers (E11): K null rows drawn once on the full table,
    each replicate uses the same rows restricted to its pairs (strata nest in pages, pages in bifolia)."""
    rng = np.random.default_rng(seed)
    st = G.strata(T, 'S4')
    base, perm = G.repairings(st, K, rng)
    F = T['F1n']
    Fn = G.apply_perm(F, base, perm)
    full = G.r_stat(T['L1'], T['L2'], F, Fn)
    assert abs(full['R'] - want_R) < 1e-12, ('jackknife full R differs from stats_block R', full['R'], want_R)
    bfs = sorted(set(pair_bf.tolist()))
    vals = []
    for b in bfs:
        keep = pair_bf != b
        vals.append(G.r_stat(T['L1'][keep], T['L2'][keep], F[keep], Fn[:, keep])['R'])
    vals = np.asarray(vals)
    B = len(vals)
    return {'B': B, 'R_full': full['R'], 'replicates': vals.tolist(),
            'sigma_jk': float(math.sqrt((B - 1) / B * ((vals - vals.mean()) ** 2).sum()))}


# ================================================================================================ workers
def init_worker(smoke):
    idle()
    _W['smoke'] = smoke
    material()
    if smoke:
        _W['P8'] = g._imp('pilot825', HERE / 'pilot825.py')
        _W['M']['pilot'] = _W['P8'].material()


def t_gen(args):
    (i,) = args
    fit, test = gen_halves(i)
    return measure(fit, test, _W['K_GEN'], i)


def _init(smoke, kgen):
    init_worker(smoke)
    _W['K_GEN'] = kgen


def run_gen(M, K, workers, smoke):
    cache = _W['paths']['cache']
    cache.mkdir(parents=True, exist_ok=True)
    f = cache / 'gen.jsonl'
    ftag = None if smoke else g.sha256(FREEZE)
    done = {}
    if f.exists():
        for line in f.read_text(encoding='utf-8').splitlines():
            try:
                d = json.loads(line)
            except json.JSONDecodeError:
                continue
            assert d.get('K') == K, ('cache line from a different K', d.get('K'), K)
            assert d.get('freeze') == ftag, ('cache line from a different freeze', d.get('freeze'), ftag)
            done[d['i']] = d['res']
    todo = [i for i in range(M) if i not in done]
    log(f'GEN: {M} texts, {len(done)} cached, {len(todo)} to run, K {K}')
    if todo:
        t0 = time.time()
        with Pool(workers, initializer=_init, initargs=(smoke, K)) as pool, open(f, 'a', encoding='utf-8') as fo:
            for n, (i, r) in enumerate(pool.imap_unordered(_keyed, todo, chunksize=1)):
                done[i] = r
                fo.write(json.dumps({'i': i, 'K': K, 'freeze': ftag, 'res': r}, default=float) + chr(10))
                fo.flush()
                if (n + 1) % max(1, len(todo) // 20) == 0:
                    log(f'  GEN {n + 1}/{len(todo)} ({time.time() - t0:.0f}s)')
    return [done[i] for i in range(M)]


def _keyed(i):
    return i, t_gen((i,))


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
    return {'label': lab, 'R_ms': float(R), 'p_ms': float(p), 'mean_g': float(m), 'sd_g': float(sd),
            'max_g': float(ens.max()), 'min_g': float(ens.min()), 'z_gen': float(z), 'p_MC': float(pmc),
            'threshold': float(max(ens.max(), m + Z_BAR * sd)),
            'gen_certified_share': None}


DECISIVE = ('NOT REPRODUCED', 'OVERSHOOT', 'REPRODUCED')


def places_differently(prim, v):
    """Section 6 NOT ROBUST (confirmation pass): a variant contradicts the primary only when it places differently;
    a variant that only loses certification or the 3.09 bar on a smaller or sparser pair set is 'below power'."""
    if prim == 'NOT REPRODUCED':
        return v['label'] in ('REPRODUCED', 'OVERSHOOT') or v['p_MC'] >= 0.05
    if prim in ('REPRODUCED', 'OVERSHOOT'):
        return v['label'] in DECISIVE and v['label'] != prim
    return v['label'] in DECISIVE


def score(gen, ms):
    out = {'M': len(gen)}
    for v in ('primary',) + ROBUST + ('len3', 'his', 'leaf', 'bifolio', 'fine', 'test', 'fit'):
        ens = [x[v]['R'] for x in gen]
        L = label(ms[v]['R'], ms[v]['p'], ens)
        L['gen_certified_share'] = float(np.mean([x[v]['p'] < 0.01 for x in gen]))
        L['gen_singleton_share'] = float(np.mean([x[v]['singleton_share'] for x in gen]))
        L['ms_singleton_share'] = ms[v]['singleton_share']
        L['n_pairs_ms'] = ms[v]['n_pairs']
        out[v] = L
    # R_xv qualifier ("ending" only if R_xv places the same way; E10)
    ensx = [x['primary']['Rxv'] for x in gen]
    out['Rxv'] = label(ms['primary']['Rxv'], ms['primary']['Rxv_p'], ensx)
    out['Rxv']['gen_certified_share'] = float(np.mean([x['primary']['Rxv_p'] < 0.01 for x in gen]))
    prim = out['primary']['label']
    out['not_robust'] = [v for v in ROBUST if places_differently(prim, out[v])]
    out['below_power'] = [v for v in ROBUST + ('fine',)
                          if out[v]['label'] != prim and not places_differently(prim, out[v])]
    out['fine_places_differently'] = places_differently(prim, out['fine'])
    out['Rxv_same_label'] = out['Rxv']['label'] == prim
    out['Rxv_below_power'] = (not out['Rxv_same_label']) and not places_differently(prim, out['Rxv'])
    out['final'] = prim + (' / NOT ROBUST (' + ', '.join(out['not_robust']) + ')' if out['not_robust'] else '')
    # descriptives
    out['near_share'] = {'ms': ms['near_share'], 'gen_mean': float(np.mean([x['near_share'] for x in gen]))}
    out['split_last_share'] = {'ms': ms['split_last_share'],
                               'gen_mean': float(np.mean([x['split_last_share'] for x in gen]))}
    # his equation 10 (his yardstick, conservative: both errors contain the sampling error)
    eq = {}
    for v, jk in (('primary', 'jk_primary'), ('test', 'jk_test')):
        ens = np.asarray([x[v]['R'] for x in gen])
        s_ms, s_g = ms[jk]['sigma_jk'], float(ens.std(ddof=1))
        z = (float(ens.mean()) - ms[v]['R']) / math.sqrt(s_ms ** 2 + s_g ** 2)
        eq[v] = {'z_eq10': z, 'sigma_ms_jk': s_ms, 'sigma_gen': s_g, 'his_band': S.Comparison.give_verdict(z)}
    eq['T19_plus_zR2_test'] = {'T19': T19_REPRO, 'zR2': eq['test']['z_eq10'] ** 2,
                               'sum': T19_REPRO + eq['test']['z_eq10'] ** 2,
                               'note': 'arithmetic only, not his simulated global test (E17 dropped)'}
    out['eq10'] = eq
    shas = [x['sha256'] for x in gen]
    out['gen_sha256_of_shas'] = hashlib.sha256('\n'.join(shas).encode()).hexdigest()
    out['gen_unique_texts'] = len(set(shas))
    return out


# ================================================================================================ stages
def check_freeze():
    if not FREEZE.exists():
        raise SystemExit('run mode needs freeze825_hashes.json (the freeze); use --smoke before the freeze')
    fz = json.loads(FREEZE.read_text(encoding='utf-8'))
    root = PH.parents[1]
    bad = [k for k, v in fz['files'].items() if g.sha256(root / k) != v]
    if bad:
        raise SystemExit(f'files differ from the freeze: {bad}')
    return len(fz['files'])


def stage_S0(smoke):
    out = {'hashes': g.check_hashes(), 'PYTHONHASHSEED': os.environ.get('PYTHONHASHSEED'),
           'versions': {'python': sys.version, 'numpy': np.__version__}}
    assert out['PYTHONHASHSEED'] == '0'
    if not smoke:
        assert sys.version.split()[0] == '3.11.4', sys.version
    if not smoke:
        out['freeze_files_checked'] = check_freeze()
    M = material()
    out['mask_counts'] = {'both': int(M['mask'].sum()), 'test': int(M['mask_test'].sum()),
                          'fit': int(M['mask_fit'].sum())}
    assert out['mask_counts']['both'] == 5487 and out['mask_counts']['test'] == 2733
    assert out['mask_counts']['fit'] + out['mask_counts']['test'] == 5487
    assert len(M['fine']) == len(M['mask'])
    if not smoke:
        pilot = json.loads((RES / 'pilot825.json').read_text(encoding='utf-8'))['P0']['generation_repeatable']
        reps = {}
        for half, layout, sd in (('test', M['test'], 9000), ('test', M['test'], 9001),
                                 ('fit', M['train'], 19000), ('fit', M['train'], 19001)):
            h = [g.text_sha(S.Scribe(M['exemplar_words'], M['params'], random.Random(sd)).write(layout))
                 for _ in range(2)]
            assert h[0] == h[1] == pilot[f'{half}:{sd}'], ('generation not repeatable or differs from pilot', half, sd)
            reps[f'{half}:{sd}'] = h[0]
        out['generation_repeatable'] = reps
    log('S0 pass', json.dumps({k: v for k, v in out.items() if k != 'generation_repeatable'}))
    return out


def stage_MS(K):
    M = material()
    fit, test = ms_halves()
    t0 = time.time()
    ms = measure(fit, test, K, MS_SID)
    T = g.table(fit + test, M['mask'], 'page')
    bf = M['line_bf']['both'][T['line']]
    ms['jk_primary'] = jackknife(T, bf, K, [SEED, CODES['primary'], MS_SID], ms['primary']['R'])
    Tt = g.table(test, M['mask_test'], 'page')
    ms['jk_test'] = jackknife(Tt, M['line_bf']['test'][Tt['line']], K, [SEED, CODES['test'], MS_SID],
                              ms['test']['R'])
    assert ms['jk_primary']['B'] == 23 and ms['jk_test']['B'] == 12
    log(f'MS measured ({time.time() - t0:.0f}s)')
    return ms


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--workers', type=int, default=4)
    ap.add_argument('--stages', default='S0,GEN,MS,SCORE')
    ap.add_argument('--smoke', action='store_true')
    ap.add_argument('--smoke-kgen', type=int, default=SMOKE['K_GEN'])
    a = ap.parse_args()
    idle()
    assert os.environ.get('PYTHONHASHSEED') == '0', 'run with PYTHONHASHSEED=0'
    _W['paths'] = paths(a.smoke, a.smoke_kgen)
    RES.mkdir(parents=True, exist_ok=True)
    if not a.smoke:
        check_freeze()                 # every stage subset, before any material is loaded or any text generated
    init_worker(a.smoke)
    m_gen = SMOKE['M'] if a.smoke else M_GEN
    k_gen = a.smoke_kgen if a.smoke else K_GEN
    k_ms = SMOKE['K_MS'] if a.smoke else K_MS
    stages = a.stages.split(',')
    outf = _W['paths']['out']
    out = json.loads(outf.read_text(encoding='utf-8')) if outf.exists() else {}
    log('=== run825 start', stages, 'smoke' if a.smoke else 'RUN', f'M {m_gen} K_gen {k_gen} K_ms {k_ms}')
    if 'S0' in stages:
        out['S0'] = stage_S0(a.smoke)
    gen = None
    if 'GEN' in stages or 'SCORE' in stages:
        gen = run_gen(m_gen, k_gen, a.workers, a.smoke)
        out['GEN_summary'] = {v: {'mean': float(np.mean([x[v]['R'] for x in gen])),
                                  'sd': float(np.std([x[v]['R'] for x in gen], ddof=1)),
                                  'certified_share': float(np.mean([x[v]['p'] < 0.01 for x in gen]))}
                              for v in CODES if not v.startswith('jk')}
        log('GEN summary', json.dumps(out['GEN_summary']['primary']))
        if not a.smoke:
            assert 'S0' in out, 'run mode: S0 results needed to check worker texts'
            rep = out['S0']['generation_repeatable']
            for i in (0, 1):
                assert gen[i]['sha256_test'] == rep[f'test:{9000 + i}'] and gen[i]['sha256_fit'] == rep[f'fit:{19000 + i}'],                     ('worker text differs from the S0 hash', i)
    if 'MS' in stages:
        out['MS'] = stage_MS(k_ms)
    if 'SCORE' in stages:
        out['SCORE'] = score(gen, out['MS'])
        log('SCORE', out['SCORE']['final'], json.dumps({k: out['SCORE']['primary'][k]
                                                       for k in ('R_ms', 'p_ms', 'mean_g', 'sd_g', 'z_gen', 'p_MC')}))
    outf.write_text(json.dumps(out, indent=1, default=float), encoding='utf-8')
    log('=== run825 written', outf)


if __name__ == '__main__':
    main()
