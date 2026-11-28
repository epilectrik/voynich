#!/usr/bin/env python3
"""PHASE_783 calibration (v2): false-call rate under independent and structured nulls, and power on planted sets,
at the run's own settings (R_REF, J_REF).

Takes from the real sets ONLY the number of words in each item, in file order. Vocabulary comes from the ring texts
of the zodiac pages (none of the tested sets is there); the drift nulls use running text (Currier B paragraphs, and
the zodiac ring text). No real label is compared with any other.

Usage: python cal783.py [--smoke]
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dia783 as d  # noqa: E402

PHASE = Path(__file__).resolve().parents[1]
SMOKE = '--smoke' in sys.argv
SEED = 7831
N_NULL = 30 if SMOKE else 1000
N_STRUCT = 20 if SMOKE else 300
N_PLANT = 10 if SMOKE else 200
PHIS = (0.25, 0.33, 0.5, 0.67, 1.0)
LAMS = (0.0, 1.0, 2.0)
TESTS = ('minP', 'Fisher')


def wilson(k, n, z=1.96):
    if n == 0:
        return [0.0, 1.0]
    p = k / n
    c = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5)
    den = 1 + z * z / n
    return [max(0.0, (p + z * z / (2 * n) - c) / den), min(1.0, (p + z * z / (2 * n) + c) / den)]


def main():
    t0 = time.time()
    rng = np.random.default_rng(SEED)
    pool = d.zodiac_pool()
    name_pool = sorted({w for w in pool if len(d.units(w)) >= 4})
    btext = d.b_paragraph_text()
    ztext = {f'z{i}': pool[i:i + 104] for i in range(0, len(pool) - 103, 104)}     # non-overlapping blocks
    sizes = {fam: {n: [len(it) for it in items] for n, items in d.load_family(fam).items()} for fam in d.FAMILIES}
    out = {'seed': SEED, 'R': d.R_REF, 'J': d.J_REF, 'pool_tokens': len(pool), 'pool_types': len(set(pool)),
           'name_pool_types': len(name_pool), 'b_pages': len(btext), 'z_blocks': len(ztext), 'sizes': sizes,
           'alpha_test': d.ALPHA_TEST, 'alpha_guard': d.ALPHA_GUARD, 'scenarios': {}}
    path = PHASE / ('results/cal783_smoke.json' if SMOKE else 'results/cal783.json')
    print(f'pool {len(pool)} tokens / {len(set(pool))} types; names {len(name_pool)}; B pages {len(btext)}; '
          f'zodiac blocks {len(ztext)}; R = J = {d.R_REF}', flush=True)

    def run(label, fam, model, n, phi=0.0, lam=0.0, texts=None):
        counts = {d.CORR: 0, d.UNRES: 0, d.NOTDET: 0}
        fires = {t: 0 for t in TESTS}
        p05 = {t: 0 for t in TESTS}
        p01 = {t: 0 for t in TESTS}
        by_pair = {}
        for _ in range(n):
            sets, info = d.simulate(sizes[fam], pool, name_pool, rng, model, phi, lam, texts)
            r = d.family_test(sets, rng)
            v, guarded, fired = d.verdict(r)
            counts[v] += 1
            for t in TESTS:
                fires[t] += t in fired
                p05[t] += r[t] < 0.05
                p01[t] += r[t] < 0.01
            if 'pair' in info:
                k = ' + '.join(info['pair'])
                by_pair.setdefault(k, [0, 0])
                by_pair[k][0] += 1
                by_pair[k][1] += v == d.CORR
        k = counts[d.CORR]
        out['scenarios'][label] = {
            'family': fam, 'model': model, 'phi': phi, 'm': int(round(phi * d.FAMILIES[fam][0])), 'lam': lam, 'n': n,
            'rate_correspondence': k / n, 'wilson95': wilson(k, n), 'rate_not_resolved': counts[d.UNRES] / n,
            'fires': {t: fires[t] / n for t in TESTS}, 'p_lt_0.05': {t: p05[t] / n for t in TESTS},
            'p_lt_0.01': {t: p01[t] / n for t in TESTS}, 'by_pair': by_pair}
        path.write_text(json.dumps(out, indent=1))
        print(f'{label:30s} CORR {k / n:.3f} [{wilson(k, n)[0]:.3f},{wilson(k, n)[1]:.3f}] notres '
              f'{counts[d.UNRES] / n:.3f}  p<.05 minP {p05["minP"] / n:.3f} Fisher {p05["Fisher"] / n:.3f}  '
              f'p<.01 {p01["minP"] / n:.3f} {p01["Fisher"] / n:.3f}  [{time.time() - t0:.0f}s]', flush=True)

    for fam in d.FAMILIES:
        run(f'{fam}|null', fam, 'null', N_NULL)
        run(f'{fam}|periodic', fam, 'periodic', N_STRUCT)
        run(f'{fam}|start', fam, 'start', N_STRUCT)
        run(f'{fam}|drift_B', fam, 'drift', N_STRUCT, texts=btext)
        run(f'{fam}|drift_Z', fam, 'drift', N_STRUCT, texts=ztext)
        for model in ('pair', 'all'):
            for lam in LAMS:
                for phi in PHIS:
                    run(f'{fam}|{model}|phi{phi}|lam{lam}', fam, model, N_PLANT, phi, lam)
    out['runtime_s'] = time.time() - t0
    path.write_text(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
