"""PHASE_823 smoke: code checks (C4) and timings on ONE held-out pilot text (hsms_CZM, a PHASE_822 alternate) and one
G-EDGE control member. B, decisive texts and survivors untouched. Writes results/smoke823.json."""
from __future__ import annotations

import importlib.util
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PH = HERE.parent
ROOT = PH.parents[1]


def _imp(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


G = _imp('g823', HERE / 'g823.py')
GEN = _imp('gen823', HERE / 'gen823.py')
g821 = _imp('g821', ROOT / 'phases/PHASE_821_NL_EXCLUSION_BASIS/scripts/g821.py')


def main():
    try:
        import psutil
        psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    except Exception:
        pass
    out = {}
    built = json.load(open(ROOT / 'phases/PHASE_822_NL_EXCLUSION_REDESIGN/data/built/hsms_CZM.json', encoding='utf-8'))
    raw, counts = G.nl_raw(built, g821.retain)
    ref_pages, ref_counts = g821.retain(built)
    assert counts['retained'] == ref_counts['retained'], (counts, ref_counts)
    C = G.corpus_from_lines(raw['lines'], raw['page'], raw['ltype'], G.units_nl)
    T = G.pair_table(C)
    out['czm'] = {'pairs': T['n'], 'retained_lines': counts['retained'], 'units': len(T['usym'])}
    print('CZM pairs', T['n'], 'units', len(T['usym']))
    rng = np.random.default_rng(823_000_001)
    cm = G.coarse_maps(T)
    starts = G.window_starts(T, 4000)
    checks = []
    for w in range(3):
        s = int(starts[rng.integers(len(starts))])
        idx = np.arange(s, s + 4000)
        Tw = G.take(T, idx)
        cw = {k: v[idx] for k, v in cm.items()}
        for level in G.LEVELS:
            st = G.strata(Tw, level)
            # implementation A
            base, perm = G.repairings(st, 50, rng)
            Fn = G.apply_perm(Tw['F1n'], base, perm)
            ra = G.r_stat(Tw['L1'], Tw['L2'], Tw['F1n'], Fn)
            cref = G.cmi_reference(Tw['L1'], Tw['L2'], Tw['F1n'])
            nref = G.null_reference(Tw['L1'], Tw['L2'], Tw['F1n'], st, 50, rng)
            # null rows of implementation A re-scored by the reference CMI
            nA = np.array([G.cmi_reference(Tw['L1'], Tw['L2'], Fn[k]) for k in range(5)])
            nA_fast = []
            for k in range(5):
                rk = G.r_stat(Tw['L1'], Tw['L2'], Fn[k], Fn[k:k + 1])
                nA_fast.append(rk['cmi'])
            masks = G.vocab_splits(Tw['pred'], rng, 2)
            gA = G.rxv_rows(Tw['L1'], Tw['L2'], Tw['F1n'][None, :], masks[:1])[0]
            gR = np.mean(G.rxv_reference(Tw['L1'], Tw['L2'], Tw['F1n'], masks[0]))
            se = np.sqrt(np.var(nref, ddof=1) / len(nref) + ra['null_sd'] ** 2 / 50)
            checks.append({'window': w, 'level': level, 'cmi_fast': ra['cmi'], 'cmi_ref': cref,
                           'cmi_diff': abs(ra['cmi'] - cref), 'null_rows_diff': float(np.max(np.abs(nA - nA_fast))),
                           'null_mean_fast': ra['null_mean'], 'null_mean_ref': float(nref.mean()),
                           'null_mean_z': float((ra['null_mean'] - nref.mean()) / se),
                           'rxv_fast': float(gA), 'rxv_ref': float(gR), 'rxv_diff': abs(float(gA) - float(gR)),
                           'R': ra['R'], 'p': ra['p'], 'n_strata': int(st.max()) + 1})
            print(checks[-1])
    out['code_checks'] = checks
    # timings on a 4,000-pair window, K = 200, all variants
    s = int(starts[0])
    idx = np.arange(s, s + 4000)
    Tw, cw = G.take(T, idx), {k: v[idx] for k, v in cm.items()}
    tim = {}
    for level in G.LEVELS:
        t0 = time.time()
        r = G.window_stats(Tw, cw, level, 200, rng, variants=('base', 'len3', 'x30'))
        tim[level] = {'sec': time.time() - t0, 'base': r['base']}
        print(level, round(time.time() - t0, 2), {k: round(v, 5) if isinstance(v, float) else v for k, v in r['base'].items()})
    out['timing_window4000_K200'] = tim
    # control member, full skeleton, K = 200
    GEN.init_controls()
    t0 = time.time()
    raw = GEN.control_member('G-EDGE', 823_100_000)
    Cc = G.corpus_from_lines(raw['lines'], raw['page'], raw['ltype'], G.units_glyph)
    Tc = G.pair_table(Cc)
    tg = time.time() - t0
    cmc = G.coarse_maps(Tc)
    t0 = time.time()
    rc = G.stats_block(Tc, 'S2', 200, rng, cmc, True)
    out['gedge_member'] = {'gen_sec': tg, 'stat_sec': time.time() - t0, 'pairs': Tc['n'], 'S2': rc}
    print('G-EDGE member', Tc['n'], 'pairs; gen', round(tg, 2), 's; stats', round(time.time() - t0, 2), 's', rc)
    (PH / 'results').mkdir(exist_ok=True)
    json.dump(out, open(PH / 'results/smoke823.json', 'w', encoding='utf-8'), indent=1)


if __name__ == '__main__':
    main()
