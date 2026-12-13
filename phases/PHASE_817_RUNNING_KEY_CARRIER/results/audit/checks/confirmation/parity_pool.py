import json, sys, numpy as np, psutil
psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
R = sys.argv[1]
rows = json.load(open(f'{R}/cal817_cert.json'))
sm = json.load(open(f'{R}/run817_smoke.json'))
for arm in ('UP', 'UF'):
    v = []
    for r in rows.values():
        if r['kind'] in ('NEG', 'CROSS'):
            z = np.array(r['res'][arm]['z']); P = np.arange(5, 5 + len(z))
            v.append(z[P % 2 == 1].mean() - z[P % 2 == 0].mean())
    v = np.array(v)
    z = np.array(sm['arms'][arm]['z']); P = np.arange(5, 5 + len(z)); s = z[P % 2 == 1].mean() - z[P % 2 == 0].mean()
    print(arm, f'n {len(v)} mean {v.mean():+.3f} sd {v.std(ddof=1):.3f} min {v.min():+.2f} max {v.max():+.2f} | smoke {s:+.2f} rank-from-top {int((v >= s).sum()) + 1}/{len(v) + 1}')
