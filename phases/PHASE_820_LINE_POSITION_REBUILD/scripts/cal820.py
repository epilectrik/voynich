#!/usr/bin/env python3
"""PHASE_820 v2 calibration gates (PRE_REGISTRATION §5): run before the lock; run820 refuses unless every gate passed.

G1 corpora: (a) in data/ (primary), VOY-ALL, VOY-ALL__B, LAT-691, ENG-691, LAT-EBEN, LAT-PICC and ITA-DANTE are
   sha256-identical to PHASE_810's data/ and to PHASE_819's input_checksums819.json, and GER-BR1500 differs from both;
   (b) the in-place GER-BR1500 has exactly PHASE_810's line count, units and splits, in order, and differs from it on
   exactly the 23 recorded lines (inplace_repair820.json); no line is emptied; data_ref/GER-BR1500.json is
   PHASE_810's file; (c) build820_report.json records the re-drawn build's pattern.
G2 rotation null on the in-place GER-BR1500: PHASE_819's gate A2 code (pos819.gate_rotation_null, R 10, its seeds).
   Passes iff |D_rot(rot0)| <= 1.96 x the paired unit-bootstrap sd (one corpus, two-sided 0.05). Only D_rot and its
   interval are formed.
G3 fidelity: PHASE_819's A1 code, totals only at KMAX 4, on the seven unchanged corpora (entropy810.json) and C2016's
   three scoring sets (posthoc810_checks.json R3). Passes iff every row matches.
Also recorded: whether pos819.py equals its phase819-lock checksum, and the environment line.
Any non-empty PHASE820_SMOKE (any value, "0" included; harmless, separate files): G1 unchanged (hashing and line
   comparison only); G2 on a letter-shuffled quarter of the in-place GER-BR1500 with R = PHASE820_SMOKE_R (default 2);
   G3 as the wrapper against entropy810.run on one letter-shuffled quarter corpus. Writes cal820_smoke.json / _log.txt;
   otherwise cal820.json / _log.txt.
CPU only, Idle priority, single process. The JSON is rewritten (atomically) after every gate.
"""
import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
OUT = HERE.parent / 'results'
import common820 as C  # noqa: E402

A = C.A
SMOKE = bool(os.environ.get('PHASE820_SMOKE'))
SMOKE_R = int(os.environ.get('PHASE820_SMOKE_R', '2'))
SMOKE_SEED = 820_910
RULES = {
    'G1_corpora': 'data/: the 7 unchanged corpora sha256-identical to PHASE_810 data/ and PHASE_819 '
                  'input_checksums819.json, GER-BR1500 differing from both; in-place GER-BR1500 with PHASE_810\'s line '
                  f'count, units and splits in order, differing on exactly the {C.EXPECTED_CHANGED_LINES} recorded lines, '
                  'none emptied; data_ref/GER-BR1500.json = PHASE_810\'s file; build820_report pattern == '
                  f'{C.PATTERN!r}',
    'G2_rotation_null': f'|D_rot(rot0)| <= {C.Z_G2} x paired unit-bootstrap sd for the in-place GER-BR1500 '
                        '(PHASE_819 gate A2 code, R 10, its seeds)',
    'G3_fidelity': 'PHASE_819 A1 (totals only, KMAX 4): (k, beta) equal, |bits/letter - ref| <= 1e-9, test letters '
                   'equal, on the 7 unchanged corpora (entropy810.json) and the 3 R3 sets',
}


def atomic(path, obj):
    tmp = path.with_name(path.name + '.tmp')
    tmp.write_text(json.dumps(obj, indent=1, default=float), encoding='utf-8')
    os.replace(tmp, path)


def main():
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    OUT.mkdir(parents=True, exist_ok=True)
    C.use_data(C.DATA820)
    A.check_data()
    stem = 'cal820' + ('_smoke' if SMOKE else '')
    fh = open(OUT / f'{stem}_log.txt', 'w', encoding='utf-8')

    def log(s):
        print(s, flush=True)
        fh.write(s + '\n')
        fh.flush()
    t0 = time.time()
    tf = A.smoke_transform(SMOKE_SEED) if SMOKE else None
    res = {'smoke': SMOKE, 'environment': C.env_fingerprint(), 'python': sys.executable, 'rules': RULES, 'gates': {},
           'pos819_matches_phase819_lock': C.pos819_matches_lock(), 'data_dir': C.rel(A.DATA810)}
    log(f"PHASE_820 gates{' (SMOKE)' if SMOKE else ''}; {res['environment']}; pos819.py = phase819-lock: "
        f"{res['pos819_matches_phase819_lock']}; data {res['data_dir']}")
    atomic(OUT / f'{stem}.json', res)

    def gate(key, passes, detail, secs):
        res['gates'][key] = {'passes': bool(passes), 'rule': RULES[key], 'seconds': secs, **detail}
        res['all_passed'] = all(g['passes'] for g in res['gates'].values()) and len(res['gates']) == len(RULES)
        atomic(OUT / f'{stem}.json', res)
        log(f"  -> {key}: {'PASS' if passes else 'FAIL'} ({secs:.0f} s)")

    ta = time.time()
    log('GATE G1: corpora')
    ident = C.identity(C.DATA820)
    ip = C.inplace_check()
    rep = json.loads(C.REPORT.read_text(encoding='utf-8'))
    ok = (all(ident[n]['identical_to_810'] and ident[n]['identical_to_819_lock'] for n in C.UNCHANGED)
          and not ident[C.CHANGED]['identical_to_810'] and not ident[C.CHANGED]['identical_to_819_lock']
          and ip['same_count_units_splits'] and ip['differing_equals_record'] and ip['differing_equals_expected']
          and not ip['excluded'] and ip['reference_ok'] and rep['new_pattern'] == C.PATTERN)
    for n, r in ident.items():
        log(f"  {n:<11s} identical to PHASE_810 data {r['identical_to_810']}, to PHASE_819 lock "
            f"{r['identical_to_819_lock']}")
    log(f"  in-place check: {ip}")
    log(f"  re-drawn build pattern {rep['new_pattern']!r}")
    gate('G1_corpora', ok, {'identity': ident, 'inplace': ip, 'pattern': rep['new_pattern']}, time.time() - ta)

    ta = time.time()
    log(f"GATE G2: rotation null, in-place {C.CHANGED} (R {SMOKE_R if SMOKE else A.R_ROT}; z {C.Z_G2}; only D_rot "
        f"formed)")
    g2 = A.gate_rotation_null((C.CHANGED,), SMOKE_R if SMOKE else A.R_ROT, tf, log=lambda s: None)
    s = g2[C.CHANGED]
    s['half_width_820'] = C.Z_G2 * s['D_rot_boot_sd']
    s['covers_0_820'] = bool(abs(s['D_rot']) <= s['half_width_820'])
    log(f"  {C.CHANGED:<11s} D_rot(rot0) {s['D_rot']:+.4f}; half-width {s['half_width_820']:.4f} covers 0: "
        f"{s['covers_0_820']}  (k {s['K']}, KMAX {s['kmax']}, {s['units']} units)")
    gate('G2_rotation_null', s['covers_0_820'], {'corpora': g2}, time.time() - ta)

    ta = time.time()
    log('GATE G3: fidelity, totals only (KMAX 4)')
    if SMOKE:
        rows = {'ENG-691#smoke': A.fidelity_run810('ENG-691#smoke', tf(A.load_lines('ENG-691'), 'ENG-691'))}
        det = {'smoke_vs_entropy810_run': rows}
    else:
        r810, r3 = A.fidelity_810(C.UNCHANGED), A.fidelity_r3()
        det = {'vs_entropy810': r810, 'vs_R3': r3}
        rows = {**r810, **r3}
    for n, r in rows.items():
        log(f"  {n:<14s} k {r['K']} beta {r['beta']} bits {r['bits']:.6f} (ref k {r['ref_K']} beta {r['ref_beta']} "
            f"bits {r['ref_bits']:.6f}; |diff| {r['abs_diff']:.1e}) {'ok' if r['ok'] else 'MISMATCH'}")
    gate('G3_fidelity', all(r['ok'] for r in rows.values()), det, time.time() - ta)
    res['memory'] = C.mem_snapshot()
    res['runtime_s'] = time.time() - t0
    atomic(OUT / f'{stem}.json', res)
    log(f"ALL GATES PASSED: {res['all_passed']}; runtime {res['runtime_s']:.0f} s; memory {res['memory']}")


if __name__ == '__main__':
    main()
