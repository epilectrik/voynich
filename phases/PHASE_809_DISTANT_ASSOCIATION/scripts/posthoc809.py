# -*- coding: utf-8 -*-
"""PHASE_809 POST HOC descriptive (written after the locked run on B was read; not part of the pre-registration).

Where does B's primary z (results/locked/run809.json) sit among (a) the size set's no-message runs and (b) the coded
controls of the power panel, overall by k and at each work's B-matched k? Same statistic and variant as the primary
(winsorised, raw). Descriptive only: no rule was registered for this comparison, and B is no longer blind for this
statistic family.
Output: results/posthoc/posthoc809.json, posthoc809.txt
"""
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

PH = Path(__file__).resolve().parents[1]
CAL = PH / 'results' / 'calib'
OUT = PH / 'results' / 'posthoc'


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    zB = json.load(open(PH / 'results' / 'locked' / 'run809.json', encoding='utf-8'))['primary']['winsor']['z']
    size = json.load(open(CAL / 'size809.json', encoding='utf-8'))
    power = json.load(open(CAL / 'power809.json', encoding='utf-8'))
    bmk = json.load(open(CAL / 'zrule809.json', encoding='utf-8'))['b_matched_k']
    out = {'z_B': zB}
    lines = [f'B primary z {zB:+.2f} (winsorised, raw)']
    zs = np.array([r['W']['winsor']['z'] for r in size if not r['meta'].get('boundary')])
    out['size_share_ge_B'] = float(np.mean(zs >= zB))
    lines.append(f'size set (no-message, 168 runs): share with z >= B {np.mean(zs >= zB):.3f}; '
                 f'median {np.median(zs):+.2f}')
    out['coded'] = {}
    for code in ('CB-S', 'CB-SR'):
        at = np.array([r['W']['winsor']['z'] for r in power
                       if r['meta']['code'] == code and bmk.get(r['meta']['work']) == r['meta']['k']])
        works_le = defaultdict(list)
        for r in power:
            m = r['meta']
            if m['code'] == code and bmk.get(m['work']) == m['k']:
                works_le[m['work']].append(r['W']['winsor']['z'] <= zB)
        d = {'at_b_matched_k': {'runs': int(len(at)), 'median_z': float(np.median(at)),
                                'share_le_B': float(np.mean(at <= zB)),
                                'works_with_any_run_le_B': int(sum(any(v) for v in works_le.values())),
                                'works': len(works_le)},
             'by_k': {}}
        lines.append(f'{code} at the B-matched k: {len(at)} runs, median z {np.median(at):+.2f}, share z <= B '
                     f'{np.mean(at <= zB):.3f}; works with any stretch <= B: {d["at_b_matched_k"]["works_with_any_run_le_B"]}'
                     f' of {len(works_le)}')
        for k in (1, 2, 4, 8, 12, 16, 24, 32):
            v = np.array([r['W']['winsor']['z'] for r in power if r['meta']['code'] == code and r['meta']['k'] == k])
            if len(v):
                d['by_k'][k] = {'runs': int(len(v)), 'median_z': float(np.median(v)), 'share_le_B': float(np.mean(v <= zB))}
                lines.append(f'    k {k:2d}: runs {len(v):2d}, median z {np.median(v):+.2f}, share z <= B {np.mean(v <= zB):.3f}')
        out['coded'][code] = d
    # added after the lean-expert results check (results/audit/lean_results_check.md section 3.1): B's z at each
    # locked split seed, and the coded placement at the k where CB-S rep reaches the middle (0.016) and the bottom
    # (0.012) of B's band, not only its top (0.020)
    run = json.load(open(PH / 'results' / 'locked' / 'run809.json', encoding='utf-8'))
    zseeds = {'809': run['primary']['winsor']['z'], '8091': run['split_seed_8091']['winsor']['z'],
              '8092': run['split_seed_8092']['winsor']['z']}
    rep = defaultdict(lambda: defaultdict(list))
    for r in power:
        m = r['meta']
        if m['code'] == 'CB-S':
            rep[m['work']][m['k']].append(r['page_stats']['rep'])
    out['split_seeds'] = {}
    out['band_positions'] = {}
    for cut, name in ((0.020, 'top'), (0.016, 'middle'), (0.012, 'bottom')):
        kk = {w: next((k for k in sorted(d) if np.median(d[k]) <= cut), None) for w, d in rep.items()}
        res = {'works_reaching': sum(v is not None for v in kk.values()), 'works': len(kk)}
        for code in ('CB-S', 'CB-SR'):
            v = np.array([r['W']['winsor']['z'] for r in power
                          if r['meta']['code'] == code and kk.get(r['meta']['work']) == r['meta']['k']])
            res[code] = {'runs': int(len(v)), 'median_z': float(np.median(v)) if len(v) else None,
                         'le_B_by_seed': {sd: int((v <= zz).sum()) for sd, zz in zseeds.items()}}
        out['band_positions'][name] = res
        lines.append(f"band {name} (CB-S median rep <= {cut}; {res['works_reaching']} of {res['works']} works reach it "
                     f"by k 32): " + '; '.join(f"{c} runs {res[c]['runs']}, median z {res[c]['median_z']:+.2f}, "
                                               f"at or below B by split seed {res[c]['le_B_by_seed']}"
                                               for c in ('CB-S', 'CB-SR')))
    out['split_seeds']['size_share_ge_B'] = {sd: float(np.mean(zs >= zz)) for sd, zz in zseeds.items()}
    lines.append(f"size-set share at or above B by split seed: {out['split_seeds']['size_share_ge_B']}")
    (OUT / 'posthoc809.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
    (OUT / 'posthoc809.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
