import json, sys, psutil
psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
R = sys.argv[1]; tau = json.load(open(f'{R}/size817.json'))['tau_T']
for arm, pt in (('UP', (24, 'paragraph')), ('UF', (80, 'folio'))):
    own = allg = d_own = d_all = 0
    for role in ('design', 'cert'):
        for r in json.load(open(f'{R}/cal817_{role}.json')).values():
            if r['kind'] == 'POS' and r['unit'] == 'rk' and r['lam'] < 1.0:
                det = r['res'][arm]['p'] <= 0.0025 and r['res'][arm]['T'] >= tau[arm]
                allg += 1; d_all += det
                if (r['P'], r['restart']) == pt:
                    own += 1; d_own += det
    print(arm, f'own grid point {d_own}/{own}; all lambda<1 runs {d_all}/{allg}')
