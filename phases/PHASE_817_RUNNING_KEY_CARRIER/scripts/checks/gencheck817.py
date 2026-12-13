#!/usr/bin/env python3
"""PHASE_817 pre-run code check (no statistic on B; controls are generated, not scored, except one short decompose
on a running-key control). For each role: control names unique; one control of every (kind, unit) generated through
cal817.make_lines (shape on B's skeleton, types, movable share for the scrambles); every eta value of the grid
generated once. Then rk817.decompose at R 50 on one running-key control under both strata. Single process, Idle.
Writes results/checks/gencheck817.json.
"""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCR = HERE.parent
sys.path.insert(0, str(SCR))
sys.path.insert(1, str(SCR.parents[1] / 'PHASE_816_POSITION_KEYED_CARRIER' / 'scripts'))
OUT = SCR.parent / 'results' / 'checks'


def main():
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    import cal817 as CAL
    import gen816 as GN
    import rk817 as RK
    sk = GN.b_skeleton()
    shape = [len(ln) for ln in sk['lines']]
    out = {}
    for role in ('design', 'cert'):
        S = CAL.specs(role)
        names = [CAL.spec_name(sp) for sp in S]
        assert len(set(names)) == len(S), f'{role}: duplicate control names'
        seen, rows = set(), []
        picks = []
        for sp in S:
            key = (sp['kind'], sp['unit'])
            if key not in seen:
                seen.add(key)
                picks.append(sp)
        for eta in sorted({sp['eta'] for sp in S if sp['eta'] > 0}):
            picks.append(next(sp for sp in S if sp['eta'] == eta))
        for sp in picks:
            t0 = time.time()
            lines, groups, info = CAL.make_lines(sp)
            same_shape = [len(ln) for ln in lines] == shape
            row = {'name': CAL.spec_name(sp), 'lines': len(lines), 'groups': len(groups), 'same_shape_as_B': same_shape,
                   'tokens': sum(w is not None for ln in lines for w in ln),
                   'types': len({w for ln in lines for w in ln if w is not None}),
                   'info': {k: v for k, v in info.items() if k != 'types'}, 's': round(time.time() - t0, 1)}
            assert len(lines) == len(groups), f'{row["name"]}: lines and groups differ in length'
            rows.append(row)
            print(role, row, flush=True)
        out[role] = {'n_controls': len(S), 'checked': rows}
    sp = next(s for s in CAL.specs('design') if s['unit'] == 'rk' and s['P'] == 24 and s['restart'] == 'paragraph')
    lines, groups, _ = CAL.make_lines(sp)
    B = RK.build(lines, groups)
    out['decompose'] = {}
    for st in ('page', 'paragraph'):
        dec = RK.decompose(B, 24, 'UP', R=50, seed=1, strata=st)
        out['decompose'][st] = dec
        print('decompose', st, out['decompose'][st], flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / 'gencheck817.json').write_text(json.dumps(out, indent=1, default=str), encoding='utf-8')


if __name__ == '__main__':
    main()
