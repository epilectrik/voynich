# -*- coding: utf-8 -*-
"""PHASE_809 (controls only): the critical z by the pre-registered rule (v2 section 6) for every variant, power at it,
K* by works, and power at each work's B-matched k.

Z_CRIT = max(pooled 99th percentile of the size set, max over size settings of mean + 2.054 sd). A work is detected
at (code, k) when the majority of its stretches have z > Z_CRIT; K* = largest k with >= 80% of works detected (and
every smaller k too). B-matched k = smallest k whose CB-S median rep (over stretches) <= 0.020.
Output: results/calib/zrule809.json, zrule809.txt
"""
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

CAL = Path(__file__).resolve().parents[1] / 'results' / 'calib'
VARIANTS = ('pearson', 'ft', 'winsor', 'pearson_std', 'ft_std', 'winsor_std')
KS = (1, 2, 4, 8, 12, 16, 24, 32)


def main():
    size = json.load(open(CAL / 'size809.json', encoding='utf-8'))
    power = json.load(open(CAL / 'power809.json', encoding='utf-8'))
    by = defaultdict(list)
    for r in size:
        if not r['meta'].get('boundary'):
            by[r['label'].rsplit(' s', 1)[0]].append(r)
    rep = defaultdict(lambda: defaultdict(list))
    for r in power:
        m = r['meta']
        if m['code'] == 'CB-S':
            rep[m['work']][m['k']].append(r['page_stats']['rep'])
    bmk = {w: next((k for k in sorted(d) if np.median(d[k]) <= 0.020), None) for w, d in rep.items()}
    out = {'b_matched_k': bmk, 'variants': {}}
    lines = ['B-matched k (CB-S median rep <= 0.020): ' + ', '.join(f'{w} {k}' for w, k in sorted(bmk.items()))]
    for v in VARIANTS:
        pooled = np.array([r['W'][v]['z'] for rs in by.values() for r in rs])
        q99 = float(np.quantile(pooled, 0.99))
        per = {lab: (float(np.mean([r['W'][v]['z'] for r in rs])), float(np.std([r['W'][v]['z'] for r in rs], ddof=1)))
               for lab, rs in by.items()}
        worst_lab = max(per, key=lambda l: per[l][0] + 2.054 * per[l][1])
        worst = per[worst_lab][0] + 2.054 * per[worst_lab][1]
        zc = max(q99, worst)
        det = defaultdict(lambda: defaultdict(list))
        for r in power:
            m = r['meta']
            det[(m['code'], m['k'])][m['work']].append(r['W'][v]['z'] > zc)
        share = {f'{c} {k}': float(np.mean([np.mean(x) > 0.5 for x in det[(c, k)].values()]))
                 for (c, k) in det}
        kstar = {}
        for c in ('CB-S', 'CB-SR'):
            ks = [k for k in KS if f'{c} {k}' in share]
            ok = 0
            for k in ks:
                if share[f'{c} {k}'] >= 0.8:
                    ok = k
                else:
                    break
            kstar[c] = ok
        at_bm = {}
        for c in ('CB-S', 'CB-SR'):
            hits = [np.mean(det[(c, k)][w]) > 0.5 for w, k in bmk.items() if k is not None and w in det[(c, k)]]
            at_bm[c] = [int(sum(hits)), len(hits)]
        pooled_rej = float(np.mean(pooled > zc))
        worst_rej = max(1 - __import__('math').erf((zc - m_) / (s_ * 2 ** 0.5)) / 2 - 0.5 for m_, s_ in per.values())
        out['variants'][v] = {'q99': q99, 'worst_setting': worst_lab, 'worst_value': worst, 'z_crit': zc,
                              'pooled_sd': float(pooled.std(ddof=1)), 'pooled_rejection': pooled_rej,
                              'max_setting_normal_rejection': worst_rej, 'power_share': share, 'K_star': kstar,
                              'power_at_b_matched_k': at_bm}
        lines.append(f"{v:12s} Z_CRIT {zc:.2f} (q99 {q99:.2f}; worst {worst:.2f}, {worst_lab}); pooled sd "
                     f"{pooled.std(ddof=1):.2f}; pooled rejection {pooled_rej:.3f}; worst-setting normal rejection "
                     f"{worst_rej:.3f}; K* {kstar}; at B-matched k {at_bm}")
        for c in ('CB-S', 'CB-SR'):
            lines.append('      ' + c + ' ' + ' '.join(f"{k}:{share[f'{c} {k}']:.2f}" for k in KS if f'{c} {k}' in share))
    (CAL / 'zrule809.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
    (CAL / 'zrule809.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
