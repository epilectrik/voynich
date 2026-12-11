#!/usr/bin/env python3
"""PHASE_811 locked run (PRE_REGISTRATION.md section 5). Run once, after the tag phase811-lock.

Confirmatory: T1 (ZL B, G2, alpha 0.01; partly not blind, PRE_REGISTRATION section 2). Characterisation: T1-dir
(ZL B, ASYM, alpha 0.01, read only if T1 fires). Everything else is descriptive and carries no call: LOOK, G2L2,
ASYM_TRIM, ALIKE and the statistics without ALIKE pairs, the N_B4 variants (computed always, read only if T1 fires),
observed/expected tables, look-alike cells, Currier A (largely not blind), H track.
Output: results/run811.json, results/run811_log.txt. Nothing runs at import.
"""
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lsq811 as Q  # noqa: E402

PH = Q.HERE.parent
OUT = PH / 'results'
SEED = 811
NNULL = 5000
NDESC = 1000


def call(e):
    """ZL B only."""
    t1 = e['G2']['p_high'] <= 0.01
    return {'T1': 'SEQUENTIAL DEPENDENCE DETECTED' if t1 else 'NOT DETECTED',
            'T1_dir': (('DIRECTIONAL' if e['ASYM']['p_high'] <= 0.01 else 'NO DIRECTION DETECTED') if t1
                       else 'not read (T1 did not fire)')}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def provenance():
    git = lambda *a: subprocess.run(['git', *a], cwd=Q.HERE, capture_output=True, text=True).stdout.strip()  # noqa: E731
    return {'ZL_sha256': sha(Q.L6.ZL), 'H_sha256': sha(Q.L6.HFILE), 'git_head': git('rev-parse', 'HEAD'),
            'lock_tag': git('rev-parse', 'phase811-lock^{commit}'), 'lsq811_sha256': sha(Q.HERE / 'lsq811.py'),
            'run811_sha256': sha(Path(__file__))}


def describe(seqs, d, rng):
    """Observed and null-mean tables (lag 1), and look-alike cells, from NDESC fresh draws of N."""
    nd = Q.null_draws(seqs, NDESC, rng)
    T_o = Q.tables([s[None, :] for s in seqs], d)[0]
    T_e = Q.tables(nd, d).mean(0)
    names = d['names']
    look = []
    for a in range(len(names)):
        for b in range(len(names)):
            if d['look'][a, b]:
                o = sum(int(np.sum((s[:-1] == a) & (s[1:] == b))) for s in seqs)
                e = float(np.mean(sum(np.sum((D[:, :-1] == a) & (D[:, 1:] == b), axis=1) for D in nd)))
                if o or e > 0.05:
                    look.append({'pair': f'{names[a]}->{names[b]}', 'obs': o, 'exp': e})
    return {'labels': d['table_labels'], 'obs': T_o.astype(int).tolist(), 'exp_null_mean': np.round(T_e, 3).tolist(),
            'look_cells': look}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    ss = np.random.SeedSequence(SEED).spawn(12)
    fh = open(OUT / 'run811_log.txt', 'w', encoding='utf-8')

    def log(m):
        print(m, flush=True)
        fh.write(m + '\n')
        fh.flush()
    res = {'nnull': NNULL, 'seed': SEED, 'provenance': provenance()}
    if not res['provenance']['lock_tag'] and not globals().get('ALLOW_UNLOCKED'):
        raise SystemExit('tag phase811-lock not found: the locked run needs the lock')
    t0 = time.time()
    zl = Q.L6.load_zl()
    h = Q.L6.load_h()
    jobs = [('ZL', 'B', zl, 0), ('ZL', 'A', zl, 3), ('H', 'B', h, 6), ('H', 'A', h, 9)]
    for tr, lang, paras, k in jobs:
        d = Q.interior_corpus(paras, lang)
        seqs = d['seqs']
        e = Q.evaluate(seqs, d, np.random.default_rng(ss[k]), nnull=NNULL, lag2=True, tails=d['tails'],
                       tails_qo=d['tails_qo'])
        key = f'{tr}_{lang}'
        res[key] = {'N': e}
        if key == 'ZL_B':
            res[key]['calls'] = call(e)
        (OUT / 'run811.json').write_text(json.dumps(res, indent=1), encoding='utf-8')   # N saved before N_B4
        try:
            e4 = Q.evaluate(seqs, d, np.random.default_rng(ss[k + 1]), nnull=NNULL, lag2=True, size=Q.BLOCK_ROBUST,
                            tails=d['tails'], tails_qo=d['tails_qo'])
        except Q.SlowSampler as err:
            e4 = {'skipped': str(err)}
        res[key].update({'interiors': len(seqs), 'lines': int(sum(len(s) for s in seqs)), 'N_B4': e4,
                    'role': ('T1 confirmatory (partly not blind), T1-dir characterisation, rest descriptive'
                             if key == 'ZL_B' else 'descriptive (largely not blind)' if key == 'ZL_A'
                             else 'descriptive (second reading of the same pages)'),
                    'tables': describe(seqs, d, np.random.default_rng(ss[k + 2]))})
        log(f"== {key} ({res[key]['role']}): {len(seqs)} interiors, {e['pairs']} pairs, same-start {e['same_start']}")
        for nm, ee in (('N', e), ('N_B4', e4)):
            if 'skipped' in ee:
                log(f"   {nm}: skipped ({ee['skipped']})")
                continue
            log(f"   {nm:<5s} G2 {ee['G2']['obs']:.1f} vs {ee['G2']['null_mean']:.1f} (z {ee['G2']['z']:+.2f}, p {ee['G2']['p_high']:.4f}); "
                f"ASYM {ee['ASYM']['obs']:.1f} vs {ee['ASYM']['null_mean']:.1f} (z {ee['ASYM']['z']:+.2f}, p {ee['ASYM']['p_high']:.4f}); "
                f"LOOK {ee['LOOK']['obs']:.0f} vs {ee['LOOK']['null_mean']:.2f} (ratio {ee['LOOK']['ratio']:.2f}, p_low {ee['LOOK']['p_low']:.4f}); "
                f"G2L2 z {ee['G2L2']['z']:+.2f}, p {ee['G2L2']['p_high']:.4f}; ASYM_TRIM z {ee['ASYM_TRIM']['z']:+.2f}, "
                f"p {ee['ASYM_TRIM']['p_high']:.4f}; ALIKE {ee['ALIKE']['obs']:.0f} vs {ee['ALIKE']['null_mean']:.2f}; "
                f"without ALIKE pairs G2 z {ee['G2_NA']['z']:+.2f} (p {ee['G2_NA']['p_high']:.4f}), ASYM z "
                f"{ee['ASYM_NA']['z']:+.2f} (p {ee['ASYM_NA']['p_high']:.4f}); ALIKE_SAME {ee['ALIKE_SAME']['obs']:.0f} vs "
                f"{ee['ALIKE_SAME']['null_mean']:.2f}, ALIKE_DIFF {ee['ALIKE_DIFF']['obs']:.0f} vs {ee['ALIKE_DIFF']['null_mean']:.2f}, "
                f"ALIKE_QO {ee['ALIKE_QO']['obs']:.0f} vs {ee['ALIKE_QO']['null_mean']:.2f}; without ALIKE+QO pairs G2 z "
                f"{ee['G2_NAQ']['z']:+.2f} (p {ee['G2_NAQ']['p_high']:.4f}), ASYM z {ee['ASYM_NAQ']['z']:+.2f} "
                f"(p {ee['ASYM_NAQ']['p_high']:.4f})")
        if 'calls' in res[key]:
            log(f"   calls (N, ZL B only): {res[key]['calls']}")
        (OUT / 'run811.json').write_text(json.dumps(res, indent=1), encoding='utf-8')
    log(f'runtime {time.time() - t0:.0f} s')
    fh.close()


if __name__ == '__main__':
    main()
