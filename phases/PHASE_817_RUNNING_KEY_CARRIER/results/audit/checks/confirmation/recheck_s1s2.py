# Independent re-computation of S1/S2 from the control results (no B statistic).
import json, sys, psutil
from collections import defaultdict
psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
R = sys.argv[1]
sz = json.load(open(f'{R}/size817.json')); tau = sz['tau_T']; A = 0.0025
for role in ('design', 'cert'):
    rows = json.load(open(f'{R}/cal817_{role}.json'))
    for arm in ('UP', 'UF'):
        neg = [r for r in rows.values() if r['kind'] in ('NEG', 'CROSS') and not (r['unit'] == 'scramble' and r.get('movable', 1) < 0.9)]
        ps = [r['res'][arm]['p'] for r in neg]
        det = [r for r in neg if r['res'][arm]['p'] <= A and r['res'][arm]['T'] >= tau[arm]]
        near = [(r['unit'], r.get('key'), r.get('pt'), r['res'][arm]['p'], round(r['res'][arm]['T'], 2)) for r in neg if r['res'][arm]['p'] <= A]
        maxT = max((r['res'][arm]['T'], r['unit'], r.get('key')) for r in neg)
        # in-scope
        lo, hi = (5, 40) if arm == 'UP' else (5, 120)
        ins = [r for r in rows.values() if r['kind'] == 'POS' and r['unit'] == 'rk' and r['form'] == 'class' and r['balance'] == 'random'
               and r['lam'] == 1.0 and r['eps'] == 0.0 and r['eta'] == 0.0 and lo <= r['P'] <= hi
               and (r['restart'] == 'paragraph' if arm == 'UP' else r['restart'] in ('folio', 'global'))]
        d = sum(r['res'][arm]['p'] <= A and r['res'][arm]['T'] >= tau[arm] for r in ins)
        perP = defaultdict(lambda: [0, 0])
        for r in ins:
            perP[(r['restart'], r['P'])][1] += 1
            perP[(r['restart'], r['P'])][0] += r['res'][arm]['p'] <= A and r['res'][arm]['T'] >= tau[arm]
        # failing in-scope: which criterion
        fails = [(r['P'], r['restart'], r['pt'], round(r['res'][arm]['p'], 4), round(r['res'][arm]['T'], 2), r['res'][arm]['P_hat']) for r in ins
                 if not (r['res'][arm]['p'] <= A and r['res'][arm]['T'] >= tau[arm])]
        print(f'{role} {arm}: neg/cross {len(neg)} det {len(det)} p<=.01 {sum(p<=.01 for p in ps)} p<=.05 {sum(p<=.05 for p in ps)/len(ps):.3f} '
              f'| p<=alpha (any T) {near} | max T {maxT[0]:.2f} {maxT[1]}|{maxT[2]} | S2 {d}/{len(ins)} perP {dict(perP)} | misses {fails}')
