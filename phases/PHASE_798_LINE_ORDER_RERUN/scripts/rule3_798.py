# -*- coding: utf-8 -*-
"""PHASE_798 post-run completion of locked rule 3 (SEED-UNCERTAIN) and the locked C1393 rule text.

Two mechanical gaps in eval798.py, found after the locked run and disclosed in INDEX.md:
1. Rule 3 needs the Monte Carlo p of a flipped leg. eval798.py only saw p for the 17 coded row-criterion legs, so it
   never applied rule 3 to script-verdict legs. Here every ORDER-SENSITIVE leg whose leg-map stat_kind is
   monte_carlo gets its p from the leg map's p-value sibling (the same leg id with the statistic suffix replaced by
   '_shuffle_p' / '_p' / '_perm_p', or the leg itself when it is the p), and rule 3 is applied as locked:
   SEED-UNCERTAIN if the A or B p lies within 2*sqrt(alpha(1-alpha)/N) of alpha.
2. C1393.T4.across_chi2 / across_p: the leg map's decision locator reads the p value itself, while its locked rule
   text reads "'CARRY-OVER CONFIRMED' if analytic chi-square p < 0.001 else 'NO CARRY-OVER'". The rule text is
   applied to the located p in both arms.
The locked eval798.json is left unchanged; the completed labels go to eval798_final.json.
"""
import json
import math
from collections import Counter
from pathlib import Path

RES = Path(__file__).resolve().parents[1] / 'results'
ev = json.load(open(RES / 'eval798.json', encoding='utf-8'))
lm = {o['leg_id']: o for o in json.load(open(RES / 'leg_map798.json', encoding='utf-8')) if 'leg_id' in o}
by_id = {o['leg_id']: o for o in ev['legs']}
changes = []

for o in ev['legs']:
    lid = o['leg_id']
    if lid in ('C1393.T4.across_chi2', 'C1393.T4.across_p'):
        pa, pb = float(o['decision_A']), float(o['decision_B'])
        da = 'CARRY-OVER CONFIRMED' if float(pa) < 0.001 else 'NO CARRY-OVER'
        db = 'CARRY-OVER CONFIRMED' if float(pb) < 0.001 else 'NO CARRY-OVER'
        new = 'ORDER-ROBUST' if da == db else 'ORDER-SENSITIVE'
        changes.append((lid, o['label'], new, f'locked rule text applied to p: A {pa:.4f} -> {da}; B {pb:.4f} -> {db}'))
        o['label'], o['decision_A'], o['decision_B'] = new, da, db
        o['why'] = 'post-run: locked rule text applied (locator read the p value)'
        continue
    if o['label'] != 'ORDER-SENSITIVE':
        continue
    lg = lm[lid]
    if lg.get('stat_kind') != 'monte_carlo' or not lg.get('alpha') or not lg.get('n_draws'):
        continue
    # find the p-value leg
    cands = [lid] if lid.endswith(('_p', 'shuffle_p', 'perm_p')) else []
    stem = lid.rsplit('_', 1)[0]
    for suf in ('_shuffle_p', '_p', '_perm_p'):
        cands.append(stem + suf)
    if lid.endswith('_rho'):
        cands.append(lid[:-4] + '_shuffle_p')
    pleg = next((by_id[c] for c in cands if c in by_id and isinstance(by_id[c].get('A'), (int, float))
                 and c.endswith(('_p',))), None)
    if pleg is None and isinstance(lg.get('locator'), dict) and str(lg['locator'].get('path', '')).endswith('_rho'):
        # no p leg in the map: read the sibling shuffle_p field of the same output object in both arms
        import sys as _s
        _s.path.insert(0, str(Path(__file__).parent))
        import eval798 as E
        loc = dict(lg['locator'])
        loc['path'] = loc['path'].rsplit('/', 1)[0] + '/shuffle_p'
        d = E.run_dir(lg['script'], lg['commit'])
        try:
            pleg = {'leg_id': f"{lid} (sibling {loc['path']})", 'A': float(E.resolve(loc, d, 'A', lg['commit'])),
                    'B': float(E.resolve(loc, d, 'B', lg['commit']))}
        except Exception:
            pleg = None
    if pleg is None:
        changes.append((lid, o['label'], o['label'], 'monte_carlo but no p found; rule 3 not applicable'))
        continue
    a, n = float(lg['alpha']), int(lg['n_draws'])
    band = 2 * math.sqrt(a * (1 - a) / n)
    pa, pb = float(pleg['A']), float(pleg['B'])
    if abs(pa - a) <= band or abs(pb - a) <= band:
        changes.append((lid, o['label'], 'SEED-UNCERTAIN',
                        f'p A {pa:.4g} B {pb:.4g}, alpha {a:.4g}, band {band:.4g} ({pleg["leg_id"]})'))
        o['label'] = 'SEED-UNCERTAIN'
        o['why'] = f'rule 3: p within 2 SE of alpha (p A {pa:.4g}, B {pb:.4g}, alpha {a:.4g}, N {n})'
    else:
        changes.append((lid, o['label'], o['label'], f'p A {pa:.4g} B {pb:.4g} outside band {band:.4g}'))

# composite legs whose decision is a count of the flipped tests (C963.s08.n_significant / verdict)
for lid in ('C963.s08.n_significant', 'C963.s08.verdict'):
    o = by_id.get(lid)
    if o and o['label'] == 'ORDER-SENSITIVE':
        parts = [x for x in ev['legs'] if x['leg_id'].startswith('C963.s08.') and x['leg_id'] != lid
                 and x['label'] in ('SEED-UNCERTAIN', 'ORDER-SENSITIVE') and x['leg_id'].endswith(('_rho',))]
        if parts and all(x['label'] == 'SEED-UNCERTAIN' for x in parts):
            changes.append((lid, o['label'], 'SEED-UNCERTAIN', 'composite of SEED-UNCERTAIN component tests'))
            o['label'] = 'SEED-UNCERTAIN'
            o['why'] = 'composite: every flipped component is SEED-UNCERTAIN'

rows_meta = {o['row']: o for o in json.load(open(RES / 'leg_map798.json', encoding='utf-8')) if 'leg_id' not in o}
for r, v in ev['rows'].items():
    L = [o for o in ev['legs'] if o['row'] == r]
    labels = [o['label'] for o in L]
    meta = rows_meta.get(r, {})
    if 'ORDER-SENSITIVE' in labels:
        verdict = 'ORDER-SENSITIVE'
    elif meta.get('coverage') == 'full' and all(l in ('ORDER-ROBUST', 'DESCRIPTIVE ONLY') for l in labels):
        verdict = 'ORDER-ROBUST' if 'ORDER-ROBUST' in labels else 'DESCRIPTIVE ONLY'
    else:
        verdict = 'PARTIAL'
    v.update({'verdict': verdict, 'counts': dict(Counter(labels)),
              'sensitive_legs': [o['leg_id'] for o in L if o['label'] == 'ORDER-SENSITIVE'],
              'seed_uncertain_legs': [o['leg_id'] for o in L if o['label'] == 'SEED-UNCERTAIN']})
ev['post_run_completion'] = [{'leg': c[0], 'locked_label': c[1], 'completed_label': c[2], 'basis': c[3]}
                             for c in changes]
(RES / 'eval798_final.json').write_text(json.dumps(ev, indent=1, default=str), encoding='utf-8')
for c in changes:
    print(c)
print()
for r, v in ev['rows'].items():
    print(r, v['verdict'], v['counts'], v['sensitive_legs'][:6], v['seed_uncertain_legs'][:6])
