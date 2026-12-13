import json, sys, numpy as np, psutil
from collections import defaultdict
psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
R = sys.argv[1]
sm = json.load(open(f'{R}/run817_smoke.json'))
for role in ('design', 'cert'):
    rows = json.load(open(f'{R}/cal817_{role}.json'))
    for arm in ('UF', 'UP'):
        fam = defaultdict(list)
        for k, r in rows.items():
            if r['kind'] not in ('NEG', 'CROSS'):
                continue
            z = np.array(r['res'][arm]['z']); P = np.arange(5, 5 + len(z))
            d = z[P % 2 == 1].mean() - z[P % 2 == 0].mean()
            f = r['unit'] + '|' + str(r.get('key')) + ('|' + str(r.get('plant')) if r.get('plant') else '')
            fam[f].append((d, r['res'][arm]['pairs'], r['res'][arm]['T'], r.get('movable')))
        print('==', role, arm)
        for f, v in sorted(fam.items(), key=lambda x: -np.mean([a[0] for a in x[1]])):
            print(f'  {f:32s} n {len(v):2d} odd-even mean {np.mean([a[0] for a in v]):+.2f} max {max(a[0] for a in v):+.2f} pairs med {int(np.median([a[1] for a in v]))} T max {max(a[2] for a in v):+.2f} mov {v[0][3]}')
for arm in ('UP','UF'):
    z = np.array(sm['arms'][arm]['z']); P = np.arange(5, 5+len(z))
    print('smoke', arm, 'odd-even', z[P%2==1].mean()-z[P%2==0].mean(), 'pairs', sm['arms'][arm]['pairs'])
