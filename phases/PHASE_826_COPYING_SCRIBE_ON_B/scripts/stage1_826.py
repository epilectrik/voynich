"""PHASE_826 stage 1 (gate G2): does Q1's procedure recover a true scribe, and does it reject the Naibbe cipher?
B's own words are never measured: arm S supplies its exemplar, line lengths and the three constants.

usage: PYTHONHASHSEED=0 python stage1_826.py [--workers 4] [--smoke]
Jobs (one search each, one process each, checkpointed every generation):
  T1a T2a T3a  texts from known sets: published herbal A, his Appendix F, his published Naibbe set   (decide G2)
  NAI          his Naibbe text laid out on arm S                                                       (negative control)
  T1b T2b T3b  a second text from each known set                                                       (reported only)
"""
import argparse
import hashlib
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import g826 as h  # noqa: E402
import markelov_fast as mf  # noqa: E402
import q1_826 as q  # noqa: E402
import stage0_826 as s0  # noqa: E402

S, RES = h.S, h.PH / 'results'
JOBS = ['T1a', 'T2a', 'T3a', 'NAI', 'T1b', 'T2b', 'T3b']
SEEDS = dict(T1a=7, T2a=8, T3a=9, NAI=10, T1b=21, T2b=22, T3b=23)     # arm S's own searches use 11..16
BLOCK = {j: 826_500_000 + 1_000_000 * i for i, j in enumerate(JOBS)}


def tag():
    files = ('g826.py', 'markelov_fast.py', 'q1_826.py', 'stage1_826.py')
    paths = [h.HERE / f for f in files] + [h.g.EXT / 'data' / f for f in ('naibbe.txt', 'naibbe.params.json')]
    return '-'.join(hashlib.sha256(p.read_bytes()).hexdigest()[:8] for p in paths)


def material(job):
    """(exemplar, fit layout, test layout, const, truth parameters or None). Only NAI returns text to be measured."""
    M = h.arm_material('S')
    if job == 'NAI':
        other = sys.modules.get('other_languages_scribe') or __import__('other_languages_scribe')
        words = other.Cipher.load('naibbe', S.HERE / 'data', None)
        fit = S.Transcription.lay_out(words, M['fit'], 1000)
        test = S.Transcription.lay_out(words, M['test'], 10000)
        assert all(ln for b in fit + test for p in b['pages'] for _, ln in p['lines'])
        const = h.constants(fit)
        assert sum(const['ls_weights']) > 0
        return words[:361], fit, test, const, None
    truth = {'T1': h.published(), 'T2': q.HIS_CHECK, 'T3': h.published('naibbe')}[job[:2]]
    truth = dict(truth, minlen=1, maxlen=M['const']['maxlen'])
    return M['exemplar'], M['fit'], M['test'], M['const'], truth


def one(job, smoke, tg):
    s0.idle()
    t0, b = time.time(), BLOCK[job] + (500_000_000 if smoke else 0)
    n_ens, n_true, gens, n_sc = (40, 10, 3, 20) if smoke else (1000, 200, q.GENS, 200)
    ex, fit, test, const, truth = material(job)
    words = lambda lay: [w for bf in lay for p in bf['pages'] for _, ln in p['lines'] for w in ln]  # noqa: E731
    seen = words(fit) + words(test) if job == 'NAI' else []       # the cipher's text holds glyphs its exemplar lacks
    Ff, Ft = mf.Fast(S, ex, fit, const, seen), mf.Fast(S, ex, test, const, seen)
    if job == 'NAI':
        text, tests, cont = Ff._encode(words(fit)), [Ft._encode(words(test))], []
    else:
        text = Ff.write(truth, b)
        tests = [Ft.write(truth, b + 10_000 + 2 * i) for i in range(n_true)]
        lay, where = q.interleaved({'fit': fit, 'test': test})
        Fa = mf.Fast(S, ex, lay, const)
        cont = [Fa.write(truth, b + 20_000 + 2 * i) for i in range(n_true)]
    R, SP = q.measure(Ff, text, b + 1)
    x, top = R[q.M18], float(SP[q.TOP, 0])
    assert not np.isnan(x).any() and top > 0, 'the fitted text has an undefined metric'
    rg, df = q.ranges_default(s0.fit_module(), const['maxlen'])
    scale, ids_scale = q.scales(Ff, dict(h.published(), minlen=1, maxlen=const['maxlen']), x, b + 30_000, n_sc)
    ck = RES / ('smoke_stage1_cache' if smoke else 'stage1_cache')
    ck.mkdir(parents=True, exist_ok=True)
    t1 = time.time()
    surv, losses, trace = q.search(lambda p, sd: q.loss(Ff, p, sd, x, scale, top), rg, df, SEEDS[job], gens,
                                   ckpt=ck / f'{job}.json', meta=[job, tg, gens])
    t2 = time.time()
    best = surv[0]
    Ef, _, _, ids_f = q.ensemble(Ff, best, b + 100_000, n_ens)
    Et, _, _, ids_t = q.ensemble(Ft, best, b + 200_000, n_ens)
    (Ef, df_), (Et, dt_) = q.clean(Ef), q.clean(Et)
    pf = q.p_pool(x, Ef)

    def score(F, texts, sd):
        out = []
        for i, t in enumerate(texts):
            y = q.measure(F, t, sd + 2 * i + 1)[0][q.M18]
            pt, pb = q.p_pool(y, Et), q.p_bound(y, Et, Ef)
            out.append([pt, pb, q.label_q1([pf], [pt], [pb], 0)])
        return out
    res = dict(job=job, const=const, truth=truth, best=best, survivors=surv, losses=losses, trace=trace, p_fit=pf,
               dropped=[df_, dt_], tests=score(Ft, tests, b + 10_000), secs=[t1 - t0, t2 - t1, time.time() - t2],
               scale=dict(zip(q.NAMES18, scale.tolist())), x=dict(zip(q.NAMES18, x.tolist())))
    halves = [q.cut(Fa, t, where['test']) for t in cont] if truth is not None else []
    res['texts'] = dict(glyphs=Ff.glyphs, target=q.text_id(text), scale=ids_scale, fit=ids_f, test=ids_t,
                        tests=[q.text_id(t) for t in tests], continuous=[q.text_id(t) for t in halves])
    if Ef is not None:
        z = (x - Ef.mean(axis=0)) / Ef.std(axis=0, ddof=1)
        res['z_fit'] = dict(zip(q.NAMES18, z.tolist()))
    if truth is not None:
        res['recovered'] = q.recovered(surv, truth, rg)
        res['continuous'] = score(Ft, halves, b + 20_000)
    return res


def rates(rows):
    """Label rates over the texts that have p-values; None if more than 1% have none (section 6)."""
    ok = [r for r in rows if r[0] is not None and r[1] is not None]
    if len(ok) < 0.99 * len(rows):
        return None
    return {k: sum(r[2] == k for r in ok) / len(ok) for k in ('DOES NOT FIT', 'NOT DISTINGUISHED', 'UNCLEAR')}


def main():
    a = argparse.ArgumentParser()
    a.add_argument('--workers', type=int, default=4)
    a.add_argument('--smoke', action='store_true')
    a.add_argument('--jobs', default=','.join(JOBS))
    a = a.parse_args()
    s0.idle()
    assert os.environ.get('PYTHONHASHSEED') == '0' and sys.version.startswith('3.11.4')
    s0.check_freeze()
    pre = 'smoke_' if a.smoke else ''
    out_f, tg, t0 = RES / f'{pre}stage1_826.json', tag(), time.time()
    out = {'tag': tg, 'jobs': {}}
    if out_f.exists():
        old = json.loads(out_f.read_text(encoding='utf-8'))
        assert old['tag'] == tg, 'results of other code exist: rename the file and record why'
        out = old
    todo = [j for j in a.jobs.split(',') if j not in out['jobs']]
    print(time.strftime('%H:%M:%S'), 'stage 1', 'SMOKE' if a.smoke else 'RUN', tg, 'jobs', todo, flush=True)
    with ProcessPoolExecutor(a.workers) as ex:
        fs = {ex.submit(one, j, a.smoke, tg): j for j in todo}
        for f in as_completed(fs):
            try:
                r = f.result()
            except Exception as e:  # noqa: BLE001
                print(fs[f], 'FAILED', repr(e), flush=True)
                continue
            out['jobs'][r['job']] = r
            out_f.write_text(json.dumps(out, indent=1), encoding='utf-8')
            print(time.strftime('%H:%M:%S'), r['job'], 'loss', round(r['losses'][0], 2), 'p_fit', r['p_fit'],
                  rates(r['tests']), 'secs', [round(x) for x in r['secs']], flush=True)
    J = out['jobs']
    if all(j in J for j in JOBS[:4]):
        T, N = [J[j] for j in JOBS[:3]], J['NAI']
        rt = [rates(r['tests']) for r in T]
        judged = all(x is not None for x in rt) and all(r['p_fit'] is not None for r in T)
        mean = lambda k: float(np.mean([x[k] for x in rt])) if judged else None  # noqa: E731
        dnf, c_judged = mean('DOES NOT FIT'), N['p_fit'] is not None and rates(N['tests']) is not None
        out['G2'] = dict(p_fit=[r['p_fit'] for r in T], does_not_fit=dnf, by_set=rt,
                         power_not_distinguished=mean('NOT DISTINGUISHED'), recovery_judged=judged,
                         recovery_pass=bool(judged and all(r['p_fit'] >= 0.05 for r in T) and dnf <= 0.05),
                         naibbe=N['tests'][0], naibbe_p_fit=N['p_fit'], control_judged=c_judged,
                         control_pass=bool(c_judged and N['tests'][0][2] != 'NOT DISTINGUISHED'))
        print('G2', json.dumps(out['G2']), flush=True)
        out_f.write_text(json.dumps(out, indent=1), encoding='utf-8')
    print(time.strftime('%H:%M:%S'), 'done in', round(time.time() - t0), 's', flush=True)


if __name__ == '__main__':
    main()
