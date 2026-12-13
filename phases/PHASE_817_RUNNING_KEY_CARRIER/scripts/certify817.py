#!/usr/bin/env python3
"""PHASE_817 certification verdict (PRE_REGISTRATION v2 §5), applied mechanically to results/cal817_<role>.json.

Detection (a PRESENT on a control): p <= alpha AND T >= tau_T (tau_T and the strata from results/size817.json, S0).
S1 (size), per arm, over the NEG and CROSS runs (scrambles with movable share < 0.9 are excluded and listed):
   at most 2 detections; at most 4 runs with p <= 0.01; at most 10% with p <= 0.05; no family (unit name, with key for
   the keyed families) with two runs at p <= 0.01; each B-like family (>= 10 draws) with at most 3 runs at p <= 0.05.
   Fail in the certification -> the arm is DESCRIPTIVE. Fail in the design role -> a logged design revision (at most 2).
S2 (sensitivity), per arm: in-scope class = class / random letter carriers, lambda 1, eta 0, eps 0, P in the arm's range,
   restart paragraph (UP) or page / global (UF). Rate >= 0.8 -> certified; otherwise measured. Also: the H-F-matched point
   (lambda 1, eta 0.04), and the smallest lambda detected in >= 80% at eta 0 and at eta 0.04 (P 24 paragraph for UP, P 80
   page for UF).
S3: the no-message running keys (POSNM), recorded. Also the restart x arm table and the full power map.
Writes results/cert817_verdict.json (cert) or results/design817_tables.json (design), with _log.txt.
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
OUT = HERE.parent / 'results'
import rk817 as RK  # noqa: E402

ALPHA = 0.0025
BLIKE_FAMS = ('mind|R2L', 'poschain2|KBL', 'register|KBL', 'lenchain|None', 'parreglen|None')
LAM_POINT = {'UP': (24, 'paragraph'), 'UF': (80, 'folio')}


def fam(r):
    if r['unit'] == 'mind':
        return f"mind|{r.get('key')}" + (f"|{r.get('plant')}" if r.get('plant') else '')
    return f"{r['unit']}|{r.get('key')}"


def detected(r, arm, tau):
    v = r['res'][arm]
    return v['p'] <= ALPHA and v['T'] >= tau[arm]


def in_scope(r, arm):
    if r['kind'] != 'POS' or r['unit'] != 'rk' or r['form'] != 'class' or r['balance'] != 'random':
        return False
    if r['lam'] != 1.0 or r['eps'] != 0.0 or r.get('eta', 0.0) != 0.0:
        return False
    lo, hi = RK.P_RANGE[arm]
    if not lo <= r['P'] <= hi:
        return False
    return r['restart'] == 'paragraph' if arm == 'UP' else r['restart'] in ('folio', 'global')


def setting(r):
    return '|'.join(f'{k}={r.get(k)}' for k in ('form', 'balance', 'restart', 'P', 'h', 'lam', 'eps', 'eta'))


def main():
    role = sys.argv[1] if len(sys.argv) > 1 else 'cert'
    assert role in ('design', 'cert')
    sz = json.loads((OUT / 'size817.json').read_text(encoding='utf-8'))
    tau = sz['tau_T']
    rows = json.loads((OUT / f'cal817_{role}.json').read_text(encoding='utf-8'))
    import cal817 as CAL
    want = {CAL.spec_name(sp) for sp in CAL.specs(role)}
    if set(rows) != want:
        raise SystemExit(f'cal817_{role}.json does not match the spec list ({len(set(rows) & want)}/{len(want)} '
                         f'controls match, {len(set(rows) - want)} extra): not certified')
    stem = 'cert817_verdict' if role == 'cert' else 'design817_tables'
    fh = open(OUT / f'{stem}_log.txt', 'w', encoding='utf-8')

    def log(s):
        print(s, flush=True)
        fh.write(s + '\n')
    errors = [k for k, r in rows.items() if r['status'] != 'ok']
    ok = {k: r for k, r in rows.items() if r['status'] == 'ok'}
    out = {'role': role, 'alpha': ALPHA, 'tau_T': tau, 'strata': sz['strata'], 'n_runs': len(rows), 'errors': errors,
           'arms': {}}
    log(f'{role}: {len(rows)} runs, errors {len(errors)}; alpha {ALPHA}; tau_T {tau}; strata {sz["strata"]}')
    dropped = sorted(k for k, r in ok.items() if r['unit'] == 'scramble' and r.get('movable', 1.0) < 0.9)
    out['scrambles_dropped_movable_lt_0.9'] = dropped
    for arm in RK.ARMS:
        neg = [(k, r) for k, r in ok.items() if r['kind'] in ('NEG', 'CROSS') and k not in dropped]
        ps = [r['res'][arm]['p'] for _, r in neg]
        n_det = sum(detected(r, arm, tau) for _, r in neg)
        n01 = sum(p <= 0.01 for p in ps)
        rate05 = sum(p <= 0.05 for p in ps) / len(ps)
        f01, f05, fn = defaultdict(int), defaultdict(int), defaultdict(int)
        for _, r in neg:
            f = fam(r)
            fn[f] += 1
            f01[f] += r['res'][arm]['p'] <= 0.01
            f05[f] += r['res'][arm]['p'] <= 0.05
        bad01 = sorted(f for f, c in f01.items() if c >= 2)
        blike = {f: f'{f05[f]}/{fn[f]}' for f in BLIKE_FAMS}
        bad_blike = sorted(f for f in BLIKE_FAMS if fn[f] >= 10 and f05[f] > 3)
        s1 = n_det <= 2 and n01 <= 4 and rate05 <= 0.10 and not bad01 and not bad_blike
        hits = sorted((r['res'][arm]['p'], r['res'][arm]['T'], k) for k, r in neg if r['res'][arm]['p'] <= 0.05)
        pos = [r for r in ok.values() if in_scope(r, arm)]
        det = sum(detected(r, arm, tau) for r in pos)
        rate = det / len(pos) if pos else float('nan')
        P0, rs0 = LAM_POINT[arm]

        def rate_at(lam, eta):
            v = [detected(r, arm, tau) for r in ok.values() if r['kind'] == 'POS' and r['unit'] == 'rk'
                 and r['form'] == 'class' and r['balance'] == 'random' and r['P'] == P0 and r['restart'] == rs0
                 and r['lam'] == lam and r.get('eta', 0.0) == eta and r['eps'] == 0.0]
            return (sum(v), len(v))
        lam_tab = {f'lam={lam}|eta={eta}': rate_at(lam, eta) for eta in (0.0, 0.02, 0.04)
                   for lam in (0.2, 0.3, 0.4, 0.5, 1.0)}

        def smallest(eta):
            for lam in (0.2, 0.3, 0.4, 0.5, 1.0):
                d, n = rate_at(lam, eta)
                if n and d / n >= 0.8:
                    return lam
            return None
        pm = defaultdict(list)
        for r in ok.values():
            if r['kind'] in ('POS', 'POSNM'):
                pm[r['kind'] + ':' + r['unit'] + ':' + setting(r)].append(detected(r, arm, tau))
        conf = defaultdict(list)
        for r in ok.values():
            if r['kind'] == 'POS' and r['unit'] == 'rk' and r['form'] == 'class' and r['balance'] == 'random' \
                    and r['lam'] == 1.0 and r['eps'] == 0.0 and r.get('eta', 0.0) == 0.0:
                conf[f"restart={r['restart']}|P<=40={r['P'] <= 40}"].append(detected(r, arm, tau))
        out['arms'][arm] = {
            'S1': {'pass': s1, 'n_neg_cross': len(ps), 'n_detected': n_det, 'n_p_le_01': n01, 'rate_p_le_05': rate05,
                   'families_two_at_01': bad01, 'blike_p_le_05': blike, 'blike_failed': bad_blike,
                   'runs_p_le_05': hits},
            'call_available': s1,
            'S2': {'n_in_scope': len(pos), 'n_detected': det, 'rate': rate,
                   'sensitivity': 'certified' if pos and rate >= 0.8 else 'measured',
                   'HF_point_lam1_eta0.04': rate_at(1.0, 0.04) if rate_at(1.0, 0.04)[1] else None,
                   'lambda_table': lam_tab, 'smallest_lambda_ge_0.8': {'eta0': smallest(0.0), 'eta0.04': smallest(0.04)}},
            'S3_no_message': {k: f'{sum(v)}/{len(v)}' for k, v in pm.items() if k.startswith('POSNM')},
            'restart_x_arm': {k: f'{sum(v)}/{len(v)}' for k, v in sorted(conf.items())},
            'power_map': {k: f'{sum(v)}/{len(v)}' for k, v in sorted(pm.items())}}
        a = out['arms'][arm]
        log(f'{arm}: S1 {"pass" if s1 else "FAIL"} (detections {n_det}/{len(ps)}; p<=.01 {n01}; p<=.05 {rate05:.3f}; '
            f'families two at .01 {bad01}; B-like p<=.05 {blike}, failed {bad_blike}); S2 {det}/{len(pos)} = {rate:.2f} '
            f'-> {a["S2"]["sensitivity"]}; HF point {a["S2"]["HF_point_lam1_eta0.04"]}; smallest lambda >= 0.8 '
            f'{a["S2"]["smallest_lambda_ge_0.8"]}')
        for p, T, k in hits:
            log(f'   {arm} NEG/CROSS p {p:.4f} T {T:+.2f}: {k}')
        log(f'   {arm} lambda table: {lam_tab}')
        log(f'   {arm} restart x arm: {a["restart_x_arm"]}')
        for k, v in sorted(pm.items()):
            log(f'   {arm} power {k}: {sum(v)}/{len(v)}')
    if dropped:
        log(f'scrambles dropped (movable < 0.9): {dropped}')
    (OUT / f'{stem}.json').write_text(json.dumps(out, indent=1, default=float), encoding='utf-8')


if __name__ == '__main__':
    main()
