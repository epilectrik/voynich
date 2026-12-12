#!/usr/bin/env python3
"""PHASE_816: thresholds from the design calibration (rules written before the design results were read; committed
with this file). Reads results/cal816_design.json; writes results/thresholds816.json and a log.

Rules (design consult B1, B2, D2):
  NEG_K   = max G_K over the design no-message runs (kind NEG).
  In-scope design carriers of arm K: POS, word units, one spelling per unit and place (h = 1), aligned tables, true key
          in TARGET[K] (KZ <- KZ; KB <- KI, KB; KBL <- KIL).
  O_S_K   = the smallest o on the grid 0.000, 0.005, ..., 0.200 such that every in-scope carrier with O >= o has
          G_K > NEG_K and at least 3 such carriers remain; none -> the arm has no threshold and stays descriptive.
  POS_K   = min G_K over the in-scope carriers with O >= O_S_K;  tau_K = (NEG_K + POS_K) / 2.
  alpha   = 0.01 / (number of arms with a threshold), one-sided (p_G <= alpha).
  Lag rule: ORD_K = min ordered index (G_lag1 - mean G_lag3..5) over the in-scope carriers that reach tau_K and alpha
          on arm K; LTW_K = max ordered index over the within-line twins on arm K that reach tau_K; delta_K =
          (LTW_K + ORD_K) / 2 if LTW_K < ORD_K (or no twin reaches tau_K: delta_K = ORD_K / 2); otherwise no lag wording.
  Size check: SIZE runs' p_G on their arm (expected uniform); reported, with the count below 0.10.
  Power map: for every POS class, the share PRESENT on each arm (G_K >= tau_K and p_G <= alpha).
  Design specificity notes: any TWIN / CROSS / SIZE run PRESENT on an arm is listed (certification R2 decides).
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
OUT = HERE.parent / 'results'
ARMS = ('KZ', 'KB', 'KBL')
DESC = ('KI', 'KIL')
TARGET = {'KZ': ('KZ',), 'KB': ('KI', 'KB'), 'KBL': ('KIL',)}
O_GRID = np.round(np.arange(0, 0.2001, 0.005), 3)


def in_scope(r, arm):
    return (r['kind'] == 'POS' and r['unit'] == 'words' and r['h'] == 1 and r['table'] == 'aligned'
            and r['key'] in TARGET[arm])


def derive(rows):
    ok = [r for r in rows.values() if r['status'] == 'ok']
    out = {'n_runs': len(rows), 'n_ok': len(ok), 'errors': [k for k, r in rows.items() if r['status'] != 'ok'],
           'arms': {}, 'descriptive_arms': {}}
    neg = [r for r in ok if r['kind'] == 'NEG']
    for arm in ARMS + DESC:
        vals = [(r['res']['EFP'][arm]['G'], r) for r in neg]
        g, r = max(vals, key=lambda x: x[0])
        rec = {'NEG': g, 'NEG_run': f"{r['unit']}|{r.get('key')}|{r.get('pt')}|{r.get('plant')}|{r['seed']}"}
        if arm in DESC:
            out['descriptive_arms'][arm] = rec
            continue
        cand = [(x['O'], x['res']['EFP'][arm]['G'], x) for x in ok if in_scope(x, arm)]
        rec['n_candidates'] = len(cand)
        os_ = None
        for o in O_GRID:
            sel = [c for c in cand if c[0] >= o]
            if len(sel) >= 3 and all(c[1] > g for c in sel):
                os_ = float(o)
                break
        rec['O_S'] = os_
        if os_ is None:
            rec['tau'] = None
            rec['note'] = 'no O_S on the grid separates the in-scope carriers from NEG: descriptive arm'
        else:
            sel = [c for c in cand if c[0] >= os_]
            rec['POS'] = min(c[1] for c in sel)
            rec['tau'] = (g + rec['POS']) / 2
            rec['n_in_scope'] = len(sel)
            rec['excluded_below_O_S'] = sorted([(round(c[0], 4), round(c[1], 5), f"{c[2]['key']}|{c[2]['pt']}")
                                                for c in cand if c[0] < os_])
        out['arms'][arm] = rec
    armed = [a for a in ARMS if out['arms'][a]['tau'] is not None]
    alpha = 0.01 / len(armed) if armed else None
    out['alpha'] = alpha
    out['armed'] = armed

    def present(r, arm):
        e = r['res']['EFP'].get(arm)
        t = out['arms'][arm]['tau']
        return e is not None and t is not None and e['G'] >= t and e['G_p'] <= alpha
    # lag rule
    for arm in armed:
        rec = out['arms'][arm]
        os_ = rec['O_S']
        car = [r for r in ok if in_scope(r, arm) and r['O'] >= os_ and present(r, arm)]
        tw = [r for r in ok if r['kind'] == 'LTWIN' and r['res']['EFP'][arm]['G'] >= rec['tau']]
        if not car:
            rec['delta'] = None
            continue
        ORD = min(r['res']['EFP'][arm]['ordered_index'] for r in car)
        LTW = max((r['res']['EFP'][arm]['ordered_index'] for r in tw), default=None)
        rec['ORD'], rec['LTW'] = ORD, LTW
        if LTW is None:
            rec['delta'] = ORD / 2
        elif LTW < ORD:
            rec['delta'] = (LTW + ORD) / 2
        else:
            rec['delta'] = None
            rec['lag_note'] = 'within-line twins reach the carriers\' ordered index: no ORDERED / CLUSTERED wording'
    # size check
    size = defaultdict(list)
    for r in ok:
        if r['kind'] == 'SIZE':
            size[r['key']].append(r['res']['EFP'][r['key']]['G_p'])
    out['size_check'] = {a: {'p': sorted(v), 'n_below_0.10': int(sum(p < 0.10 for p in v))} for a, v in size.items()}
    # power map
    pm = defaultdict(lambda: defaultdict(list))
    for r in ok:
        if r['kind'] != 'POS':
            continue
        cls = f"{r['unit']}|key {r['key']}|h {r['h']}|{r['table']}"
        for arm in armed:
            pm[cls][arm].append(bool(present(r, arm)))
    out['power_map'] = {c: {a: f'{sum(v)}/{len(v)}' for a, v in d.items()} for c, d in sorted(pm.items())}
    # design specificity notes
    notes = []
    for r in ok:
        if r['kind'] in ('TWIN', 'LTWIN', 'CROSS', 'SIZE', 'NEG'):
            for arm in armed:
                if arm in r['res']['EFP'] and present(r, arm):
                    notes.append(f"{r['kind']}|{r['unit']}|{r.get('key')}|{r.get('pt')}|{r['seed']} PRESENT on {arm}")
    out['design_present_non_carriers'] = notes
    return out


def main():
    rows = json.loads((OUT / 'cal816_design.json').read_text(encoding='utf-8'))
    out = derive(rows)
    (OUT / 'thresholds816.json').write_text(json.dumps(out, indent=1, default=float), encoding='utf-8')
    with open(OUT / 'thresholds816_log.txt', 'w', encoding='utf-8') as fh:
        for arm, rec in out['arms'].items():
            fh.write(f'{arm}: {json.dumps(rec, default=float)}\n')
        fh.write(f"armed {out['armed']} alpha {out['alpha']}\n")
        fh.write(f"descriptive arms: {json.dumps(out['descriptive_arms'], default=float)}\n")
        fh.write(f"size check: {json.dumps(out['size_check'], default=float)}\n")
        for c, d in out['power_map'].items():
            fh.write(f'power {c}: {d}\n')
        for n in out['design_present_non_carriers']:
            fh.write(f'design note: {n}\n')
        fh.write(f"errors: {out['errors']}\n")
    print((OUT / 'thresholds816_log.txt').read_text(encoding='utf-8'))


if __name__ == '__main__':
    main()
