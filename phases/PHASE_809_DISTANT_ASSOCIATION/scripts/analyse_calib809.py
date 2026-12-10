# -*- coding: utf-8 -*-
"""PHASE_809: summaries of the calibration panels (controls only).

--size   per setting and residual kind: mean z, sd z, max z, rejection share at Mantel p < 0.01; page statistics
         (median rep, loc2 over seeds) against B's published PHASE_804 band; pooled z quantiles over the size set.
--power  per code, k and residual kind: share of works detected (a work counts once: majority of its stretches) at a
         given critical rule; median z; B-matched k per work (smallest k whose rep median <= 0.020, B's band top).
Usage: python analyse_calib809.py --size | --power [--zcrit X]
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve()
CAL = HERE.parents[1] / 'results' / 'calib'
RESID = ('pearson', 'ft', 'winsor', 'pearson_std', 'ft_std', 'winsor_std')
B_REP = (0.012, 0.020)
B_LOC2 = (2.03, 3.22)


def size():
    runs = json.load(open(CAL / 'size809.json', encoding='utf-8'))
    by = defaultdict(list)
    for r in runs:
        lab = r['label'].rsplit(' s', 1)[0]
        by[(r['meta'].get('boundary', False), lab)].append(r)
    lines = []
    pooled = {k: [] for k in RESID}
    for (bnd, lab), rs in sorted(by.items()):
        cells = []
        for k in RESID:
            z = np.array([x['W'][k]['z'] for x in rs])
            p = np.array([x['W'][k]['p'] for x in rs])
            cells.append(f"{k[:4] + ('s' if k.endswith('_std') else '')} mean {z.mean():+5.2f} sd {z.std(ddof=1):4.2f} max {z.max():+5.2f} rej {np.mean(p < 0.01):.2f}")
            if not bnd:
                pooled[k] += list(z)
        rep = np.median([x['page_stats']['rep'] for x in rs])
        loc2 = np.median([x['page_stats']['loc2'] for x in rs])
        lines.append(f"{'BOUNDARY ' if bnd else ''}{lab:34s} n {len(rs)}  " + ' | '.join(cells) +
                     f" | rep {rep:.4f} loc2 {loc2:.2f}")
    lines.append('')
    for k in RESID:
        z = np.array(pooled[k])
        lines.append(f"pooled size set {k:8s} n {len(z)} mean {z.mean():+.2f} sd {z.std(ddof=1):.2f} "
                     f"q95 {np.quantile(z, 0.95):.2f} q99 {np.quantile(z, 0.99):.2f} max {z.max():.2f}")
    lines.append(f"B band (PHASE_804): rep {B_REP}, loc2 {B_LOC2}")
    return lines


def power(zcrit):
    runs = json.load(open(CAL / 'power809.json', encoding='utf-8'))
    lines = []
    reps = defaultdict(dict)
    for r in runs:
        m = r['meta']
        reps[(m['code'], m['work'])].setdefault(m['k'], []).append(r['page_stats']['rep'])
    for k in RESID:
        det = defaultdict(lambda: defaultdict(list))
        zs = defaultdict(list)
        for r in runs:
            m = r['meta']
            ok = (r['W'][k]['z'] > zcrit) if zcrit is not None else (r['W'][k]['p'] < 0.01)
            det[(m['code'], m['k'])][m['work']].append(ok)
            zs[(m['code'], m['k'])].append(r['W'][k]['z'])
        lines.append(f"--- residual {k}, rule {'z > %.2f' % zcrit if zcrit is not None else 'Mantel p < 0.01'}")
        for (code, kk) in sorted(det):
            works = det[(code, kk)]
            share = np.mean([np.mean(v) > 0.5 for v in works.values()])
            lines.append(f"{code:6s} k {kk:3d}: works {len(works):2d} detected {share:.2f}  median z "
                         f"{np.median(zs[(code, kk)]):+.2f}")
    lines.append('--- B-matched k per work (smallest k with median rep <= 0.020)')
    for (code, wid), d in sorted(reps.items()):
        ks = sorted(d)
        bm = next((kk for kk in ks if np.median(d[kk]) <= B_REP[1]), None)
        lines.append(f"{code:6s} {wid:32s} B-matched k {bm}  rep by k " +
                     ' '.join(f"{kk}:{np.median(d[kk]):.3f}" for kk in ks))
    return lines


def main():
    zc = float(sys.argv[sys.argv.index('--zcrit') + 1]) if '--zcrit' in sys.argv else None
    if '--size' in sys.argv:
        out = size()
        (CAL / 'size809_summary.txt').write_text('\n'.join(out) + '\n', encoding='utf-8')
        print('\n'.join(out))
    if '--power' in sys.argv:
        out = power(zc)
        name = 'power809_summary' + (f'_z{zc:.2f}' if zc is not None else '') + '.txt'
        (CAL / name).write_text('\n'.join(out) + '\n', encoding='utf-8')
        print('\n'.join(out))


if __name__ == '__main__':
    main()
