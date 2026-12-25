"""PHASE_826 gate G2R (PLAN_Q1.md section 6): Q1's whole procedure, six searches per text, on new texts.
B's own words are never measured: arm S supplies its exemplar, line lengths and the three constants.

usage: PYTHONHASHSEED=0 python stage1r_826.py [--workers 4] [--smoke] [--texts R1a,...]
Texts: R1a R1b (published herbal A set), R2a R2b (his Appendix F), R3a R3b (his Naibbe set), NAI2 (a new passage of the
Naibbe cipher). Steps per text: six searches (seeds 11-16) -> per set: loss over 100 re-runs, 1,000 fitting and 1,000 test
texts -> choice, p-values, label. Every step is cached; a search has a checkpoint after every fifth generation.
"""
import argparse
import hashlib
import json
import os
import sys
import time
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import g826 as h  # noqa: E402
import markelov_fast as mf  # noqa: E402
import q1_826 as q  # noqa: E402
import stage0_826 as s0  # noqa: E402

S, RES = h.S, h.PH / 'results'
TEXTS = ['R1a', 'R2a', 'R3a', 'NAI2', 'R1b', 'R2b', 'R3b']
KNOWN = [t for t in TEXTS if t != 'NAI2']
SEEDS = [11, 12, 13, 14, 15, 16]                          # the seeds B's searches will use
BLOCK = {t: 840_000_000 + 1_000_000 * i for i, t in enumerate(TEXTS)}
FULL = dict(gens=q.GENS, ens=1000, true=200, sc=200, rerun=100)
SMOKE = dict(gens=2, ens=30, true=8, sc=20, rerun=10)
_C = {}                                                    # per-process material


def tag():
    paths = [h.HERE / f for f in ('g826.py', 'markelov_fast.py', 'q1_826.py', 'stage1r_826.py')]
    paths += [h.g.EXT / 'data' / f for f in ('naibbe.txt', 'naibbe.params.json')]
    return '-'.join(hashlib.sha256(p.read_bytes()).hexdigest()[:8] for p in paths)


def words_of(lay):
    return [w for bf in lay for p in bf['pages'] for _, ln in p['lines'] for w in ln]


def material(name, smoke):
    """Everything about one text that its steps share: engines, the fitted text's metrics, scales, the test halves."""
    if (name, smoke) in _C:
        return _C[name, smoke]
    Z, b = SMOKE if smoke else FULL, BLOCK[name] + (50_000_000 if smoke else 0)
    M = h.arm_material('S')
    ex, fit, test, const, truth, seen = M['exemplar'], M['fit'], M['test'], M['const'], None, []
    if name == 'NAI2':
        import other_languages_scribe as other
        w = other.Cipher.load('naibbe', S.HERE / 'data', None)
        fit, test = S.Transcription.lay_out(w, fit, 16_000), S.Transcription.lay_out(w, test, 22_000)
        assert [len(x) for x in (words_of(fit), words_of(test))] == [len(words_of(M[k])) for k in ('fit', 'test')]
        ex, const, seen = w[:361], h.constants(fit), words_of(fit) + words_of(test)
        assert sum(const['ls_weights']) > 0
    else:
        truth = {'R1': h.published(), 'R2': q.HIS_CHECK, 'R3': h.published('naibbe')}[name[:2]]
        truth = dict(truth, minlen=1, maxlen=const['maxlen'])
    Ff, Ft = mf.Fast(S, ex, fit, const, seen), mf.Fast(S, ex, test, const, seen)
    if truth is None:
        text, tests = Ff._encode(words_of(fit)), [Ft._encode(words_of(test))]
    else:
        text, tests = Ff.write(truth, b), [Ft.write(truth, b + 10_000 + 2 * i) for i in range(Z['true'])]
    R, SP = q.measure(Ff, text, b + 1)
    x, top = R[q.M18], float(SP[q.TOP, 0])
    assert not np.isnan(x).any() and top > 0, 'the fitted text has an undefined metric'
    scale, ids_scale = q.scales(Ff, dict(h.published(), minlen=1, maxlen=const['maxlen']), x, b + 30_000, Z['sc'])
    rg, df = q.ranges_default(s0.fit_module(), const['maxlen'])
    _C.clear()                                             # one text at a time in memory
    _C[name, smoke] = dict(Z=Z, b=b, Ff=Ff, Ft=Ft, const=const, truth=truth, text=text, tests=tests, x=x, top=top,
                           scale=scale, ids_scale=ids_scale, rg=rg, df=df)
    return _C[name, smoke]


def step(kind, name, k, smoke, tg):
    """One cached step. kind: search (k = seed index), set (scores fitted set k), judge."""
    s0.idle()
    d = RES / ('smoke_stage1r_cache' if smoke else 'stage1r_cache')
    d.mkdir(parents=True, exist_ok=True)
    out = d / f'{kind}_{name}_{k}.json'
    if out.exists():
        r = json.loads(out.read_text(encoding='utf-8'))
        assert r['tag'] == tg, ('cache of other code', out.name)
        return kind, name, k, r
    t0, m = time.time(), material(name, smoke)
    Z, b = m['Z'], m['b']
    load = lambda kd, i: json.loads((d / f'{kd}_{name}_{i}.json').read_text(encoding='utf-8'))  # noqa: E731
    lossfn = lambda p, sd: q.loss(m['Ff'], p, sd, m['x'], m['scale'], m['top'])  # noqa: E731
    if kind == 'search':
        surv, losses, trace = q.search(lossfn, m['rg'], m['df'], SEEDS[k], Z['gens'], ckpt=d / f'ck_{name}_{k}.json',
                                       meta=[name, SEEDS[k], tg, Z['gens']], every=5)
        r = dict(seed=SEEDS[k], survivors=surv, losses=losses, trace=trace)
        if m['truth'] is not None:
            r['recovered'] = q.recovered(surv, m['truth'], m['rg'])
    elif kind == 'set':
        p = load('search', k)['survivors'][0]
        Ef, _, _, idf = q.ensemble(m['Ff'], p, b + 100_000 + 10_000 * k, Z['ens'])
        Et, _, _, idt = q.ensemble(m['Ft'], p, b + 200_000 + 10_000 * k, Z['ens'])
        with open(d / f'ens_{name}_{k}.tmp', 'wb') as f:
            np.savez(f, Ef=Ef, Et=Et)
            f.flush()
            os.fsync(f.fileno())
        os.replace(d / f'ens_{name}_{k}.tmp', d / f'ens_{name}_{k}.npz')
        r = dict(best=p, loss100=lossfn(p, [b + 300_000 + i for i in range(Z['rerun'])]), texts=dict(fit=idf, test=idt))
    else:
        sets = [load('set', i) for i in range(len(SEEDS))]
        chosen = min(range(len(SEEDS)), key=lambda i: (sets[i]['loss100'], i))
        E, dropped = [], []
        for i in range(len(SEEDS)):
            z = np.load(d / f'ens_{name}_{i}.npz')
            (Ef, a), (Et, c) = q.clean(z['Ef']), q.clean(z['Et'])
            E.append((Ef, Et))
            dropped.append([a, c])
        pf = [q.p_pool(m['x'], Ef) for Ef, _ in E]
        rows = []
        for i, t in enumerate(m['tests']):
            y = q.measure(m['Ft'], t, b + 10_000 + 2 * i + 1)[0][q.M18]
            pt = [q.p_pool(y, Et) for _, Et in E]
            pb = [q.p_bound(y, Et, Ef) for Ef, Et in E]
            judged = None not in pf and None not in pt and pb[chosen] is not None
            rows.append([pt, pb, q.label_q1(pf, pt, pb, chosen) if judged else None])
        r = dict(chosen=chosen, loss100=[s['loss100'] for s in sets], p_fit=pf, dropped=dropped, tests=rows,
                 const=m['const'], truth=m['truth'], x=dict(zip(q.NAMES18, m['x'].tolist())), top=m['top'],
                 scale=dict(zip(q.NAMES18, m['scale'].tolist())),
                 texts=dict(glyphs=m['Ff'].glyphs, target=q.text_id(m['text']), scale=m['ids_scale'],
                            tests=[q.text_id(t) for t in m['tests']]))
    r.update(tag=tg, secs=time.time() - t0)
    q.save(out, r)
    return kind, name, k, r


def rates(rows):
    """Label rates over the texts that have all their p-values; None if more than 1% lack one."""
    ok = [r[2] for r in rows if r[2] is not None]
    if len(ok) < 0.99 * len(rows):
        return None
    return {k: ok.count(k) / len(ok) for k in ('DOES NOT FIT', 'NOT DISTINGUISHED', 'UNCLEAR')}


def gate(J):
    """PLAN_Q1.md section 6."""
    rt = {t: rates(J[t]['tests']) for t in TEXTS}
    pf = {t: J[t]['p_fit'][J[t]['chosen']] for t in TEXTS}
    judged = all(rt[t] is not None and pf[t] is not None for t in KNOWN)
    mean = lambda k: float(np.mean([rt[t][k] for t in KNOWN])) if judged else None  # noqa: E731
    c_judged = rt['NAI2'] is not None and pf['NAI2'] is not None
    dnf = mean('DOES NOT FIT')
    dnf3 = float(np.mean([rt[t]['DOES NOT FIT'] for t in ('R1a', 'R2a', 'R3a')])) if judged else None
    rec = bool(judged and all(pf[t] >= 0.05 for t in KNOWN) and dnf <= 0.05 and dnf3 <= 0.05)
    alone = {t: [float(np.mean([J[t]['p_fit'][i] < 0.01 or (r[0][i] < 0.01 and r[1][i] < 0.01) for r in J[t]['tests']
                                if r[2] is not None])) for i in range(len(SEEDS))] if rt[t] is not None else None for t in TEXTS}
    con = bool(c_judged and J['NAI2']['tests'][0][2] != 'NOT DISTINGUISHED')
    return dict(p_fit_chosen=pf, by_text=rt, does_not_fit=dnf, does_not_fit_first_three=dnf3, alone=alone,
                power_not_distinguished=mean('NOT DISTINGUISHED'),
                recovery_judged=judged, recovery_pass=rec, control_judged=c_judged, control=J['NAI2']['tests'][0][2],
                control_pass=con)


def main():
    a = argparse.ArgumentParser()
    a.add_argument('--workers', type=int, default=4)
    a.add_argument('--smoke', action='store_true')
    a.add_argument('--texts', default=','.join(TEXTS))
    a = a.parse_args()
    s0.idle()
    assert os.environ.get('PYTHONHASHSEED') == '0' and sys.version.startswith('3.11.4')
    s0.check_freeze()
    tg, t0, names, n = tag(), time.time(), a.texts.split(','), len(SEEDS)
    out_f = RES / f"{'smoke_' if a.smoke else ''}stage1r_826.json"
    say = lambda *x: print(time.strftime('%H:%M:%S'), *x, flush=True)  # noqa: E731
    if out_f.exists():
        assert json.loads(out_f.read_text(encoding='utf-8'))['tag'] == tg, 'results of other code exist: rename the file'
    say('G2R', 'SMOKE' if a.smoke else 'RUN', tg, names)
    J, left, failed = {}, {t: n for t in names}, []
    with ProcessPoolExecutor(a.workers) as ex:
        go = lambda *x: ex.submit(step, *x, a.smoke, tg)  # noqa: E731
        fs = {go('search', t, k): ('search', t, k) for t in names for k in range(n)}
        while fs:
            for f in wait(fs, return_when=FIRST_COMPLETED)[0]:
                key = fs.pop(f)
                try:
                    kind, t, k, r = f.result()
                except Exception as e:  # noqa: BLE001
                    failed.append(key)
                    say(key, 'FAILED', repr(e))
                    continue
                if kind == 'search':
                    say('search', t, r['seed'], 'loss', round(r['losses'][0], 2), 'secs', round(r['secs']))
                    fs[go('set', t, k)] = ('set', t, k)
                elif kind == 'set':
                    left[t] -= 1
                    if left[t] == 0:
                        fs[go('judge', t, 0)] = ('judge', t, 0)
                else:
                    J[t] = r
                    say('TEXT', t, 'chosen', SEEDS[r['chosen']], 'p_fit', [round(x, 3) if x is not None else None
                                                                          for x in r['p_fit']], rates(r['tests']))
    out = dict(tag=tg, texts=J, failed=failed)
    if all(t in J for t in TEXTS):
        out['G2R'] = gate(J)
        say('G2R', json.dumps(out['G2R']))
    out_f.write_text(json.dumps(out, indent=1), encoding='utf-8')
    say('done in', round(time.time() - t0), 's; failed', failed)


if __name__ == '__main__':
    main()
