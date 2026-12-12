#!/usr/bin/env python3
"""PHASE_816 certification verdict (criteria written before the certification runs; design consult D3). Reads
results/thresholds816.json and results/cal816_cert.json; writes results/cert816_verdict.json and a log.

A run is PRESENT on arm K when G_K >= tau_K and p_G <= alpha (one-sided); ORDERED when also its ordered index
(G_lag1 - mean G_lag3..5) >= delta_K, CLUSTERED otherwise. Scope of arm K: in-scope carriers (POS, word units, h = 1,
aligned tables, true key in TARGET[K], O >= O_S_K).
  R1 (sensitivity, per arm): at least 3 in-scope certification carriers, and every one is PRESENT on arm K (fewer than
     3: R1 fails, sensitivity not certified; design audit S2).
  R2 (specificity, per arm): no no-message run, within-folio twin, K1/K2-keyed cipher, plain word code, Naibbe run or
     junction-only PHASE_815 cipher (audit S7) is PRESENT on arm K. (PHASE_815's fully steered cipher in real order is
     zone-steered: reported, not counted. Within-line twins are keyed carriers without order: R3.)
  R3 (lag wording, per arm): delta_K defined, no within-line twin reads PRESENT-ORDERED, every PRESENT in-scope carrier
     reads ORDERED, and at least one does (audit S2).
  R4: the confusion matrix (carriers by true key x arm, share PRESENT) and the power map are reported.
Refuses to write a verdict if any certification run failed (audit B1).
Consequences (no threshold is re-tuned on these segments):
  R1 fails on arm K: the arm stays, one-sided; its reading states the measured certification rate.
  R2 fails on arm K: the arm becomes descriptive (no call); alpha is not recomputed.
  R3 fails on arm K (or delta_K is undefined): PRESENT on that arm carries no ORDERED / CLUSTERED wording.
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
OUT = HERE.parent / 'results'
TARGET = {'KZ': ('KZ',), 'KB': ('KI', 'KB'), 'KBL': ('KIL', 'KBL')}
R2_UNITS = ('K1', 'K2', 'codebook', 'naibbe', 'cipher815J')


def main():
    th = json.loads((OUT / 'thresholds816.json').read_text(encoding='utf-8'))
    rows = json.loads((OUT / 'cal816_cert.json').read_text(encoding='utf-8'))
    bad = [k for k, r in rows.items() if r['status'] != 'ok']
    if bad:
        raise SystemExit(f'{len(bad)} certification runs failed; no verdict is written (audit B1): {bad}')
    if th.get('errors'):
        raise SystemExit('the design thresholds record errors')
    ok = list(rows.values())
    alpha = th['alpha']
    armed = th['armed']
    out = {'alpha': alpha, 'armed': armed, 'errors': [k for k, r in rows.items() if r['status'] != 'ok'], 'arms': {}}

    def present(r, arm):
        e = r['res']['EFP'][arm]
        return e['G'] >= th['arms'][arm]['tau'] and e['G_p'] <= alpha

    def ordered(r, arm):
        d = th['arms'][arm].get('delta')
        return d is not None and r['res']['EFP'][arm]['ordered_index'] >= d

    def tag(r):
        return f"{r['kind']}|{r['unit']}|{r.get('key')}|{r.get('pt')}|{r.get('seg')}|h{r.get('h')}|{r['seed']}"
    for arm in armed:
        a = th['arms'][arm]
        scope = [r for r in ok if r['kind'] == 'POS' and r['unit'] == 'words' and r['h'] == 1
                 and r['table'] == 'aligned' and r['key'] in TARGET[arm] and r['O'] >= a['O_S']]
        miss = [tag(r) for r in scope if not present(r, arm)]
        spec = [r for r in ok if (r['kind'] in ('NEG', 'TWIN')) or (r['kind'] == 'CROSS' and r['unit'] in R2_UNITS)]
        fp = [tag(r) for r in spec if present(r, arm)]
        ltw = [tag(r) for r in ok if r['kind'] == 'LTWIN' and present(r, arm) and ordered(r, arm)]
        clus = [tag(r) for r in scope if present(r, arm) and not ordered(r, arm)]
        n_ord = sum(1 for r in scope if present(r, arm) and ordered(r, arm))
        r3 = a.get('delta') is not None and not ltw and not clus and n_ord >= 1
        out['arms'][arm] = {
            'R1': {'pass': len(scope) >= 3 and not miss, 'n_in_scope': len(scope),
                   'n_present': len(scope) - len(miss), 'misses': miss},
            'R2': {'pass': not fp, 'n_runs': len(spec), 'false_present': fp},
            'R3': {'pass': r3, 'twins_ordered': ltw, 'carriers_clustered': clus, 'carriers_ordered': n_ord,
                   'delta': a.get('delta')},
            'call_available': not fp, 'lag_wording': r3,
            'cross815_real_order': [f"{tag(r)} G {r['res']['EFP'][arm]['G']:+.5f} p {r['res']['EFP'][arm]['G_p']:.4f}"
                                    for r in ok if r['kind'] == 'CROSS' and r['unit'] == 'cipher815']}
    conf = defaultdict(lambda: defaultdict(list))
    pm = defaultdict(lambda: defaultdict(list))
    for r in ok:
        if r['kind'] != 'POS':
            continue
        for arm in armed:
            if r['unit'] == 'words' and r['h'] == 1 and r['table'] == 'aligned':
                conf[r['key']][arm].append(present(r, arm))
            pm[f"{r['unit']}|key {r['key']}|h {r['h']}|{r['table']}"][arm].append(present(r, arm))
    out['R4_confusion'] = {k: {a: f'{sum(v)}/{len(v)}' for a, v in d.items()} for k, d in sorted(conf.items())}
    out['power_map_cert'] = {c: {a: f'{sum(v)}/{len(v)}' for a, v in d.items()} for c, d in sorted(pm.items())}
    out['PASS'] = {arm: all(out['arms'][arm][k]['pass'] for k in ('R1', 'R2', 'R3')) for arm in armed}
    (OUT / 'cert816_verdict.json').write_text(json.dumps(out, indent=1, default=float), encoding='utf-8')
    with open(OUT / 'cert816_verdict_log.txt', 'w', encoding='utf-8') as fh:
        for arm, d in out['arms'].items():
            fh.write(f'{arm}: R1 {d["R1"]["pass"]} ({d["R1"]["n_present"]}/{d["R1"]["n_in_scope"]}); R2 '
                     f'{d["R2"]["pass"]} ({len(d["R2"]["false_present"])} of {d["R2"]["n_runs"]}); R3 {d["R3"]["pass"]}\n')
            for k in ('misses',):
                for m in d['R1'][k]:
                    fh.write(f'   R1 miss: {m}\n')
            for m in d['R2']['false_present']:
                fh.write(f'   R2 false PRESENT: {m}\n')
            for m in d['R3']['twins_ordered'] + d['R3']['carriers_clustered']:
                fh.write(f'   R3: {m}\n')
            for m in d['cross815_real_order']:
                fh.write(f'   815 real order (reported): {m}\n')
        fh.write(f"R4 confusion: {json.dumps(out['R4_confusion'])}\n")
        for c, d in out['power_map_cert'].items():
            fh.write(f'power {c}: {d}\n')
        fh.write(f"PASS per arm: {out['PASS']}; errors {out['errors']}\n")
    print((OUT / 'cert816_verdict_log.txt').read_text(encoding='utf-8'))


if __name__ == '__main__':
    main()
