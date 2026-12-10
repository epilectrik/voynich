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
    (OUT / 'posthoc809.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
    (OUT / 'posthoc809.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
