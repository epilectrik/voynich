#!/usr/bin/env python3
"""PHASE_816: thresholds from the design calibration. Rules written before the design results were read (commit
2e23f76c); revised after the lean-expert design audit of v1 (B1, S1, S5, N1, N2, S9), still before any design result was
read. Reads results/cal816_design.json; writes results/thresholds816.json and a log. Refuses to write anything if any
design run failed (audit B1).

Rules (design consult B1, B2, D2; audit S1):
  NEG_K   = max G_K over the design no-message runs (kind NEG). Also reported: the maximum over the runs on B's own
          skeleton only (audit N2).
  In-scope design carriers of arm K: POS, word units, one spelling per unit and place (h = 1), aligned tables, true key
          in TARGET[K] (KZ <- KZ; KB <- KI, KB; KBL <- KIL, KBL).
  O_S_K   = the smallest o on the grid 0.000, 0.005, ..., 0.200 such that every in-scope carrier with O >= o has
          G_K > NEG_K and at least 3 such carriers remain; none -> the arm has no threshold and stays descriptive.
  POS_K   = min G_K over the in-scope carriers with O >= O_S_K;  tau_K = (NEG_K + POS_K) / 2.
  alpha   = 0.01 / (number of arms with a threshold), one-sided (p_G <= alpha).
  Lag rule (audit S1): ORD_K = min ordered index (G_lag1 - mean G_lag3..5) over the in-scope carriers that are PRESENT
          on arm K. Calibrating runs: the design within-line twins and the line / paragraph-latent no-message runs
          (line registers; MIN-D with plants P1, P2, P10) with G_K >= tau_K / 2; LTW_K = the maximum ordered index over
          them. Lag wording only if ORD_K > 0, at least one calibrating run exists and LTW_K < ORD_K; then
          delta_K = (LTW_K + ORD_K) / 2. Otherwise no ORDERED / CLUSTERED wording on the arm.
  Size check: SIZE runs' p_G on their arm (a code check; expected uniform) and the within-folio twins' p_G (audit N1).
  Power map: for every POS class, the share PRESENT on each arm.
  Design specificity notes: any TWIN / CROSS / SIZE run PRESENT on an arm is listed (certification R2 decides).
  PHASE_815 pins: gen816.FIT815 must equal the verified family-A fits in fit815.json (audit S5).
  Reference descriptives (audit S9): transfer (key, K0, gain) and profile-shape excess per arm over the in-scope design
          carriers and over the NEG runs, for placing B's locked descriptives.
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
TARGET = {'KZ': ('KZ',), 'KB': ('KI', 'KB'), 'KBL': ('KIL', 'KBL')}
O_GRID = np.round(np.arange(0, 0.2001, 0.005), 3)
OTHER_SKELETON = ('M1', 'timm', 'mind', 'cipher815_shuffled', 'text')
LATENT = ('register',)
LATENT_PLANTS = ('P1', 'P2', 'P10')


def in_scope(r, arm):
    return (r['kind'] == 'POS' and r['unit'] == 'words' and r['h'] == 1 and r['table'] == 'aligned'
            and r['key'] in TARGET[arm])


def check_fit815():
    import gen816 as GN
    fits = json.loads((GN.ROOT / 'phases/PHASE_815_POSITIONAL_CIPHER_MODEL/results/fit815.json')
                      .read_text(encoding='utf-8'))['fits']
    out = {}
    for name, (lam, nu, _, _) in GN.FIT815.items():
        f = fits[name]
        passed = f['verification_pass']
        got = tuple(f['final'][k] for k in ('lJ', 'lZ', 'lL', 'lD'))
        assert got == tuple(lam) and f['final']['nu'] == nu, (name, got, lam)
        out[name] = {'lam': got, 'nu': nu, 'verified': bool(passed)}
        assert passed, f'{name} is not verified in fit815.json'
    return out


def derive(rows):
    bad = [k for k, r in rows.items() if r['status'] != 'ok']
    if bad:
        raise SystemExit(f'{len(bad)} design runs failed; no thresholds are written (audit B1): {bad}')
    ok = list(rows.values())
    out = {'n_runs': len(rows), 'errors': [], 'arms': {}, 'descriptive_arms': {}, 'fit815_pins': check_fit815()}
    neg = [r for r in ok if r['kind'] == 'NEG']
    for arm in ARMS + DESC:
        vals = [(r['res']['EFP'][arm]['G'], r) for r in neg]
        g, r = max(vals, key=lambda x: x[0])
        g_b = max(v for v, x in vals if x['unit'] not in OTHER_SKELETON)
        rec = {'NEG': g, 'NEG_B_skeleton_only': g_b,
               'NEG_run': f"{r['unit']}|{r.get('key')}|{r.get('pt')}|{r.get('plant')}|{r.get('lam')}|{r['seed']}",
               'NEG_run_G_sd': r['res']['EFP'][arm]['G_sd']}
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
    # lag rule (audit S1)
    for arm in armed:
        rec = out['arms'][arm]
        car = [r for r in ok if in_scope(r, arm) and r['O'] >= rec['O_S'] and present(r, arm)]
        calib = [r for r in ok if (r['kind'] == 'LTWIN'
                                   or (r['kind'] == 'NEG' and (r['unit'] in LATENT
                                                               or r.get('plant') in LATENT_PLANTS)))
                 and r['res']['EFP'][arm]['G'] >= rec['tau'] / 2]
        rec['lag_calibrating_runs'] = [f"{r['kind']}|{r['unit']}|{r.get('key')}|{r.get('plant')}|{r['seed']}: ord "
                                       f"{r['res']['EFP'][arm]['ordered_index']:+.5f} (sd "
                                       f"{r['res']['EFP'][arm]['ordered_sd']:.5f})" for r in calib]
        if not car:
            rec['delta'] = None
            rec['lag_note'] = 'no PRESENT in-scope carrier'
            continue
        ORD = min(r['res']['EFP'][arm]['ordered_index'] for r in car)
        rec['ORD'] = ORD
        rec['ORD_sd'] = float(np.median([r['res']['EFP'][arm]['ordered_sd'] for r in car]))
        if ORD <= 0 or not calib:
            rec['delta'] = None
            rec['lag_note'] = 'ORD <= 0' if ORD <= 0 else 'no calibrating run reaches tau/2'
            continue
        LTW = max(r['res']['EFP'][arm]['ordered_index'] for r in calib)
        rec['LTW'] = LTW
        if LTW < ORD:
            rec['delta'] = (LTW + ORD) / 2
        else:
            rec['delta'] = None
            rec['lag_note'] = "calibrating runs reach the carriers' ordered index"
    # size check (SIZE: code check; within-folio twins: audit N1)
    size = defaultdict(list)
    for r in ok:
        if r['kind'] == 'SIZE':
            size[r['key']].append(r['res']['EFP'][r['key']]['G_p'])
    out['size_check'] = {a: {'p': sorted(v), 'n_below_0.10': int(sum(p < 0.10 for p in v))} for a, v in size.items()}
    out['twin_p'] = {a: sorted(r['res']['EFP'][a]['G_p'] for r in ok if r['kind'] == 'TWIN') for a in ARMS}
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
    # reference descriptives (audit S9)
    ref = {}
    for arm in ARMS:
        groups = {'carriers': [r for r in ok if in_scope(r, arm) and 'transfer' in r],
                  'NEG': [r for r in ok if r['kind'] == 'NEG' and 'transfer' in r]}
        ref[arm] = {g: {'transfer_excess': sorted(r['transfer'][arm]['excess'] for r in rs),
                        'transfer_gain_excess': sorted(r['transfer'][arm]['gain']['excess'] for r in rs),
                        'profile_shape_excess': sorted(r['profile_shape'][arm]['excess'] for r in rs)}
                    for g, rs in groups.items()}
    out['reference_descriptives'] = ref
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
        fh.write(f"within-folio twins p_G: {json.dumps(out['twin_p'], default=float)}\n")
        for c, d in out['power_map'].items():
            fh.write(f'power {c}: {d}\n')
        for n in out['design_present_non_carriers']:
            fh.write(f'design note: {n}\n')
        fh.write(f"fit815 pins: {out['fit815_pins']}\n")
    print((OUT / 'thresholds816_log.txt').read_text(encoding='utf-8'))


if __name__ == '__main__':
    main()
