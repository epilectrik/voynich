"""PHASE_826 stage 0 (PRE_REGISTRATION v0.2, section 9). Order: CONST, G1, REF, G3, G4, [freeze A], ENV, CAND, B, LABEL.

  CONST  arm S's material checks and the three constants from B's fitting half (inputs, not metrics)
  G1     wrapper reproduces PHASE_825's main table and his search loss
  REF    1,000 texts at the published parameters, K 200
  G3     400 page-stock device texts, K 1,000, labelled against REF
  G4     PHASE_823's plant on the first 200 device texts, 9 rates, K 1,000; power at the planted targets
  ENV    200 parameter sets, one text each, K 200           } these four refuse to run unless freeze826A_hashes.json
  CAND   up to 20 candidate sets, 100 texts each, K 200     } exists and every hash in it matches
  B      B's R, R_nr, R_x30, R_xv on arm S, K 1,000         }
  LABEL  section 6's stage 0 rule                           }

--smoke: a device text stands in for B in stage B, tiny counts, separate outputs; never measures B.
--time N: times N REF texts and N device texts at full K, prints times only.
usage: PYTHONHASHSEED=0 python stage0_826.py --stages CONST,G1,REF,G3,G4 [--workers 4] [--smoke] [--time 5]
"""
from __future__ import annotations

import argparse
import json
import os
import random
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import g826 as h  # noqa: E402

g, G, S = h.g, h.G, h.S
RES = h.PH / 'results'
FREEZE = h.PH / 'freeze826A_hashes.json'
SEED = 826
FIT0, TEST0 = 826_100_000, 826_200_000          # section 5
ENV0, CAND0 = 826_300_000, 826_400_000          # text seeds: fit = base + 2i, test = base + 2i + 1
K_GEN, K_MS = 200, 1000
N = {'REF': 1000, 'G3': 400, 'G4': 200, 'ENV': 200, 'CAND': 100}
P_GRID = (0.04, 0.06, 0.08, 0.10, 0.13, 0.17, 0.22, 0.28, 0.36)
TARGETS = {'R': 0.010, 'R_x30': 0.012, 'R_xv': 0.30}
STREAM = {'REF': 1, 'G3': 2, 'G4': 3, 'ENV': 4, 'CAND': 5, 'B': 6, 'DEVTEXT': 7, 'PLANTMAP': 8, 'PLANT': 9, 'LS': 10}
LOCKED = ('ENV', 'CAND', 'B', 'LABEL')
_P826 = 'phases/PHASE_826_COPYING_SCRIBE_ON_B/'
_EXT = g.EXT.relative_to(h.ROOT).as_posix() + '/'
REQUIRED = [_P826 + x for x in ('PRE_REGISTRATION.md', 'scripts/g826.py', 'scripts/fast826.py', 'scripts/stage0_826.py',
                                'scripts/freeze826A.py', 'results/parameter_sets_826.json', 'results/gates826A.json',
                                'results/check_fast826.json')] + [
    'phases/PHASE_825_COPYING_SCRIBE_ROUTING/scripts/g825.py',
    'phases/PHASE_825_COPYING_SCRIBE_ROUTING/results/repro_main_table.txt',
    'phases/PHASE_823_ENDING_ROUTING_PLACEMENT/scripts/g823.py',
    'phases/PHASE_823_ENDING_ROUTING_PLACEMENT/scripts/pilot823.py',
    'phases/PHASE_786_LINE_START_AVOIDANCE/scripts/ls786.py',
    _EXT + 'voynich_scribe.py', _EXT + 'fit.py', _EXT + 'other_languages_scribe.py', _EXT + 'data/ZL3b-n.txt',
    _EXT + 'data/ZL3b-n.params.json']
_W = {}


def paths(smoke):
    t = 'smoke_stage0' if smoke else 'stage0'
    return RES / f'{t}_826.json', RES / f'{t}_826_log.txt', RES / f'{t}_cache'


def log(*a):
    s = time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a)
    print(s, flush=True)
    with open(_W['log'], 'a', encoding='utf-8') as f:
        f.write(s + '\n')


def idle():
    for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
        os.environ[v] = '1'
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)


def fit_module():
    sys.path.insert(0, str(g.EXT))
    import fit
    return fit


def init(smoke):
    global SEED, FIT0, TEST0, ENV0, CAND0
    idle()
    if smoke:                                    # smoke mode has its own seeds
        SEED, FIT0, TEST0, ENV0, CAND0 = 827, 827_100_000, 827_200_000, 827_300_000, 827_400_000
    _W['smoke'] = smoke
    M = h.arm_material('S')
    M['stock'], M['stock_n'] = h.stocks(M['parsed'])
    _W['M'] = M
    _W['sets'] = h.parameter_sets(fit_module())
    _W['P823'] = h._imp('pilot823', g.P823 / 'scripts' / 'pilot823.py')


# ================================================================================================ tasks
def t_REF(i):
    M = _W['M']
    fit, test = h.write_text(M, h.published(), FIT0 + i, TEST0 + i)
    r = h.measure_text(M, fit + test, K_GEN, [SEED, STREAM['REF'], 0, i])
    r['line_starts'] = h.line_starts(M, fit + test, [SEED, STREAM['LS'], STREAM['REF'], 0, i])
    return r


def dev(j):
    M = _W['M']
    return h.device_text(M['both'], M['stock'], np.random.default_rng([SEED, STREAM['DEVTEXT'], j]))


def t_G3(j):
    return h.measure_text(_W['M'], dev(j), K_MS, [SEED, STREAM['G3'], 0, j])


def t_G4(j, p):
    M, P = _W['M'], _W['P823']
    C = g.corpus(dev(j), 'page')
    mp, pool = P.make_plant(C, [SEED, STREAM['PLANTMAP'], j])
    pc = int(round(p * 1000))
    lines = P.plant_lines(C['lines'], mp, pool, p, np.random.default_rng([SEED, STREAM['PLANT'], pc, j]))
    T = G.pair_table({'lines': lines, 'page': C['page'], 'ltype': C['ltype'], 'n_lines': len(lines)})
    T = G.take(T, np.nonzero(M['mask'])[0])
    return h.measure_table(T, None, K_MS, [SEED, STREAM['G4'], pc, j])


def t_ENV(k):
    M = _W['M']
    fit, test = h.write_text(M, _W['sets'][k], ENV0 + 2 * k, ENV0 + 2 * k + 1)
    r = h.measure_text(M, fit + test, K_GEN, [SEED, STREAM['ENV'], k, 0])
    r['line_starts'] = h.line_starts(M, fit + test, [SEED, STREAM['LS'], STREAM['ENV'], k, 0])
    return r


def t_CAND(k, i):
    M, s = _W['M'], CAND0 + 2 * (1000 * k + i)
    fit, test = h.write_text(M, _W['sets'][k], s, s + 1)
    return h.measure_text(M, fit + test, K_GEN, [SEED, STREAM['CAND'], k, i])


def _call(a):
    stage, t = a
    return t, globals()['t_' + stage](*t)


def run(stage, tasks, workers, tag):
    cache = _W['cache']
    cache.mkdir(parents=True, exist_ok=True)
    f, done = cache / f'{stage}.jsonl', {}
    if f.exists():
        for line in f.read_text(encoding='utf-8').splitlines():
            try:
                d = json.loads(line)
            except json.JSONDecodeError:
                continue
            assert d['tag'] == tag, ('cache from other code or constants', stage)
            done[tuple(d['t'])] = d['r']
    todo = [t for t in tasks if t not in done]
    log(f'{stage}: {len(tasks)} tasks, {len(tasks) - len(todo)} cached')
    t0 = time.time()
    if f.exists() and f.stat().st_size and not f.read_bytes().endswith(b'\n'):
        with open(f, 'a', encoding='utf-8') as fo:
            fo.write('\n')
    if todo:
        with Pool(workers, initializer=init, initargs=(_W['smoke'],)) as pool, open(f, 'a', encoding='utf-8') as fo:
            for n, (t, r) in enumerate(pool.imap_unordered(_call, [(stage, t) for t in todo])):
                if 'const' in r:
                    assert r['const'] == _W['M']['const'], ('worker used other constants', r['const'])
                done[tuple(t)] = r
                fo.write(json.dumps({'t': t, 'tag': tag, 'r': r}, default=float) + '\n')
                fo.flush()
                if (n + 1) % max(1, len(todo) // 10) == 0:
                    log(f'  {stage} {n + 1}/{len(todo)} ({time.time() - t0:.0f}s)')
    return [done[t] for t in tasks]


# ================================================================================================ stages
def stage_CONST():
    M = _W['M']
    pages = sum(len(b['pages']) for b in M['both'])
    r = {'herbal_check': h.herbal_constants_check(), 'const': M['const'], 'exemplar_words': len(M['exemplar']),
         'pairs': int(M['mask'].sum()), 'sides': pages, 'stocks': M['stock_n'], 'cut_lines': M['cut_lines']}
    assert (r['exemplar_words'], r['pairs'], pages) == (366, 8254, 22), r
    assert r['stocks'] == {'A': 24, 'B': 14}, r['stocks']
    return r


def his_table():
    """His main table from the wrapper with herbal A constants, serial, same seeds as voynich_scribe.main()."""
    H = g.herbal_material()
    ex = S.Transcription.words_of(H['exemplar'])
    rng = random.Random(S.STATISTICS_SEED)
    S.Metrics.jackknife(H['train'], rng)
    real, err = S.Metrics.jackknife(H['test'], rng)
    runs = []
    for i in range(100):
        sd = S.FIRST_RUN_SEED + i
        t = h.ArmScribe(ex, h.published(), random.Random(sd), h.HERBAL_CONST).write(H['test'])
        runs.append((S.Metrics.whole_text_metrics(t, random.Random(sd + 1), shuffles=6), None, None))
    return S.Comparison.compute_table_rows(real, err, runs)


def wrapper_loss(params, seeds, ctx, const):
    """His loss (fit.EvolutionarySearch.loss) with ArmScribe in place of his scribe."""
    fit = fit_module()
    rng = random.Random(seeds[0] * 7 + 1)
    ms, texts = [], []
    for sd in seeds:
        t = h.ArmScribe(ctx['exemplar'], params, random.Random(sd), const).write(ctx['layout'])
        ms.append(S.Metrics.whole_text_metrics(t, rng, shuffles=4))
        texts.append(t)
    mean = {k: sum(m[k] for m in ms) / len(ms) for k in ms[0]}
    dv = sum(((mean[k] - ctx['target'][k]) / ctx['scale'][k]) ** 2 for k in ctx['target'] if mean[k] == mean[k])
    sp = [S.Metrics.calculate_spreads_between_bifolia(t) for t in texts]
    return dv + S.Metrics.stability_penalty(fit.EvolutionarySearch.average_stability(sp), ctx['stability'])


def stage_G1():
    want = (g.PH / 'results' / 'repro_main_table.txt').read_text(encoding='utf-8')
    norm = lambda s: ' '.join(s.split())  # noqa: E731
    lines = {norm(x) for x in want.splitlines()}
    rows = his_table()
    miss = [k for _, k, v, e, m, s, z in rows
            if norm(f'| {k} | {v:.3f} ± {e:.3f} | {m:.3f} ± {s:.3f} | {z:+.1f}σ | {S.Comparison.give_verdict(z)} |') not in lines]
    fit = fit_module()
    H = g.herbal_material()
    target, err = S.Metrics.jackknife(H['train'], random.Random(S.STATISTICS_SEED))
    ctx = dict(layout=H['train'], exemplar=S.Transcription.words_of(H['exemplar']), edit=None, target=target,
               scale={k: max(err[k], 0.03 * abs(target[k]), 0.01) for k in target},
               stability=S.Metrics.calculate_spreads_between_bifolia(H['train']))
    fit.EvolutionarySearch.CONTEXT.update(ctx)
    losses = []
    for k in (0, 1, 2):
        p = dict(_W['sets'][k], maxlen=8)
        sd = [1100000 + r for r in range(20)]
        losses.append([wrapper_loss(p, sd, ctx, h.HERBAL_CONST), fit.EvolutionarySearch.loss((p, sd))])
    return {'table_rows': len(rows), 'rows_not_matching': miss, 'losses_wrapper_his': losses,
            'pass': not miss and len(rows) == 19 and all(a == b for a, b in losses)}


def values(rs, s):
    return [r[s]['v'] for r in rs if r[s]['scored']]


def summary(rs):
    return {s: {'scored': len(values(rs, s)), 'mean': float(np.mean(values(rs, s))), 'sd': float(np.std(values(rs, s), ddof=1)),
                'max': float(np.max(values(rs, s)))} for s in h.STATS if all(s in r for r in rs)}


def labels(rs, ref, s):
    return [h.label825(r[s]['v'], r[s]['p'], values(ref, s))['label'] if r[s]['scored'] else 'not scored' for r in rs]


def stage_G3(rs, ref):
    out = {'summary': summary(rs), 'stats': {}}
    for s in h.STATS:
        L = labels(rs, ref, s)
        k = L.count('NOT REPRODUCED')
        w = h.wilson(k, len(L))
        out['stats'][s] = {'labels': {x: L.count(x) for x in sorted(set(L))}, 'rate': k / len(L), 'wilson': w,
                           'pass': k / len(L) <= 0.01 and w[1] < 0.03}
    out['pass'] = out['stats']['R']['pass']
    return out


def stage_G4(by_p, base, ref):
    out = {}
    for s, target in TARGETS.items():
        pts = []
        for p, rs in by_p.items():
            eq = float(np.median([a[s]['v'] - b[s]['v'] for a, b in zip(rs, base) if a[s]['scored'] and b[s]['scored']]))
            pts.append((eq, labels(rs, ref, s).count('NOT REPRODUCED') / len(rs), p))
        pts.sort()
        xs, ys = [x for x, _, _ in pts], [y for _, y, _ in pts]
        pw = float(np.interp(target, xs, ys)) if xs[0] <= target <= xs[-1] else None
        out[s] = {'target': target, 'curve_size_power_p': pts, 'power': pw, 'pass': pw is not None and pw >= 0.80}
    out['pass'] = out['R']['pass']
    return out


def check_freeze():
    assert FREEZE.exists(), 'stages ENV, CAND, B and LABEL need freeze826A_hashes.json (freeze A)'
    fz = json.loads(FREEZE.read_text(encoding='utf-8'))
    missing = [k for k in REQUIRED if k not in fz['files']]
    assert not missing, ('freeze A lacks required files', missing)
    bad = [k for k, v in fz['files'].items() if g.sha256(h.ROOT / k) != v]
    assert not bad, ('files differ from freeze A', bad)


def code_tag():
    return '-'.join(g.sha256(HERE / f)[:10] for f in ('g826.py', 'fast826.py', 'stage0_826.py'))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--stages', default='CONST,G1,REF,G3,G4')
    ap.add_argument('--workers', type=int, default=4)
    ap.add_argument('--smoke', action='store_true')
    ap.add_argument('--time', type=int, default=0)
    a = ap.parse_args()
    assert os.environ.get('PYTHONHASHSEED') == '0', 'run with PYTHONHASHSEED=0'
    assert sys.version.startswith('3.11.4'), sys.version
    stages = a.stages.split(',')
    if not a.smoke and set(stages) & set(LOCKED):
        check_freeze()
    RES.mkdir(exist_ok=True)
    outf, _W['log'], _W['cache'] = paths(a.smoke)
    init(a.smoke)
    if a.time:
        for st, fn in (('REF', t_REF), ('G3', t_G3), ('G4', lambda j: t_G4(j, 0.1))):
            t0 = time.time()
            for i in range(a.time):
                fn(i)
            print(st, 'seconds per text', round((time.time() - t0) / a.time, 2), flush=True)
        return
    if a.smoke:
        N.update(REF=8, G3=6, G4=4, ENV=12, CAND=4)
    grid = (0.06, 0.17) if a.smoke else P_GRID
    out = json.loads(outf.read_text(encoding='utf-8')) if outf.exists() else {}
    tag = code_tag()
    out['tag'] = tag
    save = lambda: outf.write_text(json.dumps(out, indent=1, default=float), encoding='utf-8')  # noqa: E731
    log('=== stage0_826', stages, 'SMOKE' if a.smoke else 'RUN', tag)
    if 'CONST' in stages:
        out['CONST'] = stage_CONST()
        log('CONST', json.dumps(out['CONST']))
        (RES / 'parameter_sets_826.json').write_text(json.dumps(_W['sets'], indent=1), encoding='utf-8')
    if 'G1' in stages:
        out['G1'] = {**stage_G1(), 'tag': tag}
        log('G1', json.dumps(out['G1']))
    save()
    if set(stages) <= {'CONST', 'G1'}:
        return
    ref = run('REF', [(i,) for i in range(N['REF'])], a.workers, tag)
    out['REF'] = summary(ref)
    log('REF', json.dumps(out['REF']))
    save()
    if 'G3' in stages or 'G4' in stages:
        g3 = run('G3', [(j,) for j in range(N['G3'])], a.workers, tag)
        out['G3'] = {**stage_G3(g3, ref), 'tag': tag}
        log('G3', json.dumps(out['G3']))
        save()
    if 'G4' in stages:
        rs = run('G4', [(j, p) for p in grid for j in range(N['G4'])], a.workers, tag)
        n = N['G4']
        out['G4'] = stage_G4({p: rs[i * n:(i + 1) * n] for i, p in enumerate(grid)}, g3[:n], ref)
        out['G4']['tag'] = tag
        log('G4', json.dumps(out['G4']))
        save()
    if not set(stages) & set(LOCKED):
        return
    if not a.smoke:
        assert all(out[x]['tag'] == tag for x in ('G1', 'G3', 'G4')), 'gate results come from other code'
        assert out['G1']['pass'] and out['G3']['pass'] and out['G4']['pass'], 'a gate failed: Q2 stops (section 8)'
    env = run('ENV', [(k,) for k in range(N['ENV'])], a.workers, tag)
    out['ENV'] = {**summary(env), 'not_scored': {s: sum(not r[s]['scored'] for r in env) for s in h.STATS}}
    top = {s: sorted((k for k, r in enumerate(env) if r[s]['scored']), key=lambda k: -env[k][s]['v'])[:5] for s in h.STATS}
    sets = sorted({k for v in top.values() for k in v})
    out['candidates_by_stat'] = top
    log('ENV', json.dumps(out['ENV']), 'candidates', sets)
    save()
    n = N['CAND']
    cr = run('CAND', [(k, i) for k in sets for i in range(n)], a.workers, tag)
    cand = {k: cr[i * n:(i + 1) * n] for i, k in enumerate(sets)}
    out['CAND'] = {k: summary(v) if all(values(v, s) and len(values(v, s)) > 1 for s in h.STATS) else 'partly not scored'
                   for k, v in cand.items()}
    log('CAND done')
    save()
    if 'B' in stages:
        M = _W['M']
        text = dev(10_000) if a.smoke else M['both']
        b = h.measure_text(M, text, K_MS, [SEED, STREAM['B'], 0, 0])
        sealed = {'near_share': b.pop('near_share'), 'types': b.pop('types'), 'n_all': b['R']['n'],
                  'R_nr': {k: b['R_nr'].pop(k) for k in ('n', 'singleton_share') if k in b['R_nr']}}
        (RES / ('smoke_sealed_826.json' if a.smoke else 'SEALED_until_stage3_826.json')).write_text(json.dumps(sealed))
        out['B'] = b
        save()
        log('B measured')
    if 'LABEL' in stages:
        lab, bar = {}, max(2, n // 2)
        for s in h.STATS:
            if not out['B'][s]['scored']:
                lab[s] = {'label': 'B NOT SCORED'}
                continue
            cv = {k: values(v, s) for k, v in cand.items()}
            short = {k: len(x) for k, x in cv.items() if len(x) < bar}
            lab[s] = h.label_stage0(out['B'][s]['v'], out['B'][s]['p'], values(ref, s), values(env, s),
                                    {k: x for k, x in cv.items() if len(x) >= bar}, [k for k in top[s] if k in short])
            lab[s]['not_judged_sets'] = short
        L = {s: lab[s]['label'] for s in h.STATS}
        g3s, nro = out['G3']['stats'], 'NOT REPRODUCED OVER HIS RANGES'
        out['LABEL'] = {
            'final': L['R'],
            'routing_allowed': bool(L['R'] == L['R_nr'] == L['R_x30'] == nro and out['G4']['R_x30']['pass']
                                    and g3s['R_nr']['pass'] and g3s['R_x30']['pass']),
            'ending_allowed': bool(L['R'] == L['R_xv'] == nro and out['G4']['R_xv']['pass'] and g3s['R_xv']['pass']),
            'stats': lab}
        log('LABEL', json.dumps({'final': L['R'], 'by_statistic': L, 'routing': out['LABEL']['routing_allowed'],
                                 'ending': out['LABEL']['ending_allowed']}))
        save()
    log('=== done')


if __name__ == '__main__':
    main()
