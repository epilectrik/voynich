import json, sys, numpy as np, psutil
psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
R = sys.argv[1]
for role in ('design', 'cert'):
    rows = json.load(open(f'{R}/cal817_{role}.json'))
    print('==', role, len(rows))
    for arm, lo in (('UP', 5), ('UF', 5)):
        diffs = {'NEG': [], 'CROSS': [], 'POS': [], 'POSNM': []}
        Ts = []
        for k, r in rows.items():
            z = np.array(r['res'][arm]['z']); P = np.arange(lo, lo + len(z))
            d = z[P % 2 == 1].mean() - z[P % 2 == 0].mean()
            diffs[r['kind']].append(d)
        for kd, v in diffs.items():
            v = np.array(v)
            if len(v):
                print(f'{arm} {kd}: n {len(v)} mean(odd-even) {v.mean():+.3f} sd {v.std(ddof=1):.3f} min {v.min():+.2f} max {v.max():+.2f} frac>1.18 {(v>=1.18).mean():.3f} frac|d|>=1.18 {(abs(v)>=1.18).mean():.3f}')
    # strata / R check
    bad = [(k, r['res'][a]['strata'], r['res'][a]['R']) for k, r in rows.items() for a in ('UP','UF')
           if r['res'][a]['strata'] != 'paragraph' or r['res'][a]['R'] != (2000 if role=='design' else 4000)]
    print('strata/R mismatches', len(bad), bad[:3])
    print('statuses', {r['status'] for r in rows.values()}, 'zero-sd max', max(r['res'][a]['n_P_zero_sd'] for r in rows.values() for a in ('UP','UF')))
