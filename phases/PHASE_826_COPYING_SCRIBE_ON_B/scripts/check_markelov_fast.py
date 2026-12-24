"""PHASE_826: does markelov_fast.py equal his voynich_scribe.py? One process, Idle priority, herbal A and arm S layouts.
Generated texts only: nothing here is measured on B's own words (arm S supplies its exemplar, line lengths and constants).

usage: PYTHONHASHSEED=0 python check_markelov_fast.py [--sets K] [--first J] [--loss] [--out FILE]
--first J --sets K: parameter sets J..J+K-1 of the frozen 200 (0 published, 1-99 uniform, 100-199 at range limits).
"""
import argparse
import hashlib
import json
import math
import random
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import g826 as h  # noqa: E402
import markelov_fast as mf  # noqa: E402
import stage0_826 as s0  # noqa: E402

S = h.S


def same(a, b):
    return (math.isnan(a) and math.isnan(b)) or a == b


def compare(F, make, layout, p, seed, r):
    """One text: his write + metrics against the fast ones."""
    t0 = time.perf_counter()
    his = make(p, seed).write(layout)
    rng = random.Random(seed + 1)
    try:
        m = S.Metrics.whole_text_metrics(his, rng, shuffles=4)
        sp = S.Metrics.calculate_spreads_between_bifolia(his)
    except ZeroDivisionError:
        m = sp = None
    t1 = time.perf_counter()
    text = F.write(p, seed)
    st = mf.rng_state(random.Random(seed + 1))
    R, SP = F.metrics(text, st, 4)
    t2 = time.perf_counter()
    r['his_s'] += t1 - t0
    r['fast_s'] += t2 - t1
    r['texts'] += 1
    r['texts_same'] += F.words(text) == S.Transcription.words_of(his)
    if m is None:
        r['his_metrics_undefined'] += 1
        return
    assert list(m) == mf.METRICS and list(sp) == mf.SPREADS
    pairs = [(m[k], float(R[j])) for j, k in enumerate(mf.METRICS)]
    pairs += [(sp[k][i], float(SP[j, i])) for j, k in enumerate(mf.SPREADS) for i in (0, 1)]
    r['values'] += len(pairs)
    r['values_same'] += sum(same(a, b) for a, b in pairs)
    for a, b in pairs:
        if math.isnan(a) != math.isnan(b):
            r['nan_mismatch'] += 1
        elif not math.isnan(a):
            r['max_diff'] = max(r['max_diff'], abs(a - b))
    r['rng_same'] += list(rng.getstate()[1]) == [int(x) for x in st[0]] + [int(st[1][0])]


def main():
    a = argparse.ArgumentParser()
    a.add_argument('--sets', type=int, default=3)
    a.add_argument('--first', type=int, default=0)
    a.add_argument('--loss', action='store_true')
    a.add_argument('--out')
    a = a.parse_args()
    s0.idle()
    fit = s0.fit_module()
    sets = h.parameter_sets(fit)
    H, M = h.g.herbal_material(), h.arm_material('S')
    ex = S.Transcription.words_of(H['exemplar'])
    layouts = {'herbal A': (mf.Fast(S, ex, H['train']), H['train'], 8, lambda p, s: S.Scribe(ex, p, random.Random(s)))}
    for half in ('fit', 'test'):
        layouts['arm S ' + half] = (mf.Fast(S, M['exemplar'], M[half], M['const']), M[half], M['const']['maxlen'],
                                    lambda p, s: h.ArmScribe(M['exemplar'], p, random.Random(s), M['const']))
    for F, _, ml, _ in layouts.values():                       # compile (or load) before timing
        F.metrics(F.write(dict(sets[0], maxlen=ml), 1), mf.rng_state(random.Random(1)), 4)
    out = {'sets': [a.first, a.first + a.sets - 1],
           'sha256': hashlib.sha256((Path(__file__).resolve().parent / 'markelov_fast.py').read_bytes()).hexdigest()}
    for name, (F, lay, ml, make) in layouts.items():
        r = dict(texts=0, texts_same=0, values=0, values_same=0, max_diff=0.0, nan_mismatch=0, rng_same=0,
                 his_metrics_undefined=0, his_s=0.0, fast_s=0.0)
        for k in range(a.first, a.first + a.sets):
            compare(F, make, lay, dict(sets[k], maxlen=ml), 826_900_000 + k, r)
        r['speedup'] = round(r['his_s'] / r['fast_s'], 1)
        out[name] = r
        print(name, json.dumps(r), flush=True)
    if a.loss:
        target, err = S.Metrics.jackknife(H['train'], random.Random(S.STATISTICS_SEED))
        scale = {k: max(err[k], 0.03 * abs(target[k]), 0.01) for k in target}
        stab = S.Metrics.calculate_spreads_between_bifolia(H['train'])
        fit.EvolutionarySearch.CONTEXT.update(dict(layout=H['train'], exemplar=ex, edit=None, target=target, scale=scale,
                                                   stability=stab))
        F, out['loss'] = layouts['herbal A'][0], []
        for k in (0, a.first or 1):
            p, sd = dict(sets[k], maxlen=8), [1100000 + r for r in range(20)]
            t0 = time.perf_counter()
            x = fit.EvolutionarySearch.loss((p, sd))
            t1 = time.perf_counter()
            y = F.loss(p, sd, target, scale, stab)
            out['loss'].append(dict(set=k, his=x, fast=y, same=x == y, his_s=t1 - t0, fast_s=time.perf_counter() - t1))
            print('loss', json.dumps(out['loss'][-1]), flush=True)
    if a.out:
        Path(a.out).write_text(json.dumps(out, indent=1), encoding='utf-8')


if __name__ == '__main__':
    main()
