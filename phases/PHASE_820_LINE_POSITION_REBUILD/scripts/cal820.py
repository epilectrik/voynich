#!/usr/bin/env python3
"""PHASE_820 v3 calibration (PRE_REGISTRATION §5): run before the lock; run820 refuses unless every gate passed.

G1 corpora (zero-bit): in data/, the seven unchanged corpora sha256-identical to PHASE_810's data/ and to PHASE_819's
   input_checksums819.json, GER-BR1500 differing from both; the repaired GER-BR1500 has PHASE_810's line count (5,809),
   units and splits in order, and equals PHASE_810's lines with exactly the recorded moves applied (765 lines changed,
   65 in test, none emptied); the marked-only descriptive likewise (23 lines); data_ref/ is PHASE_810's file; the
   rotation offsets for the reference and the repaired corpus agree on every line whose word count is unchanged (locked
   rotation seeds and G2's rot0 seed); the data manifest matches; build820_report records the re-drawn pattern.
G2 rotation null on the repaired GER-BR1500: PHASE_819's gate A2 code (pos819.gate_rotation_null, R 10, its seeds).
   Passes iff |D_rot(rot0)| <= 2.69 x the paired unit-bootstrap sd (PHASE_819's rule; design audit D2). PHASE_819's
   value on the unrepaired corpus, -0.1373 with sd 0.0710 (|z| 1.93), is disclosed in PRE_REGISTRATION §9.
G3 fidelity: PHASE_819's A1 code, totals only at KMAX 4, on the seven unchanged corpora and the three R3 sets.
G4 quality recorded: the 50-flag precision sample is complete and matches the seeded draw; recall (per corpus),
   precision, the residual estimate in the window and the Voynich descriptive (flags against within-folio re-pairing)
   are recorded. The values themselves carry no threshold.
Any non-empty PHASE820_SMOKE (any value, "0" included; harmless, separate files): G1 and G4 unchanged (text only); G2 on
   a letter-shuffled quarter of the repaired GER-BR1500 with R = PHASE820_SMOKE_R (default 2); G3 as the wrapper against
   entropy810.run on one letter-shuffled quarter corpus. Writes cal820_smoke.*; otherwise cal820.json / _log.txt.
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
    'G1_corpora': 'data/: 7 unchanged corpora sha256-identical to PHASE_810 data/ and PHASE_819 lock, GER-BR1500 differing; '
                  f"repaired GER-BR1500 = PHASE_810 lines + recorded moves ({C.EXPECTED['lines_changed']} lines, "
                  f"{C.EXPECTED['test_lines_changed']} test, none emptied; same count, units, splits); marked-only "
                  f"likewise ({C.EXPECTED['marked_lines_changed']} lines); data_ref = PHASE_810 file; rotation offsets "
                  f'aligned on unchanged-count lines; manifest matches; re-drawn pattern == {C.PATTERN!r}',
    'G2_rotation_null': f'|D_rot(rot0)| <= {C.Z_G2} x paired unit-bootstrap sd, repaired GER-BR1500 (PHASE_819 A2 code)',
    'G3_fidelity': 'PHASE_819 A1 (totals only, KMAX 4) exact on the 7 unchanged corpora and the 3 R3 sets',
    'G4_quality': 'precision sample complete (50, matching the seeded draw, every row judged); recall, precision, '
                  'residual estimate and Voynich descriptive recorded',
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
    log(f"PHASE_820 v3 gates{' (SMOKE)' if SMOKE else ''}; {res['environment']}; pos819.py = phase819-lock: "
        f"{res['pos819_matches_phase819_lock']}")
    atomic(OUT / f'{stem}.json', res)

    def gate(key, passes, detail, secs):
        res['gates'][key] = {'passes': bool(passes), 'rule': RULES[key], 'seconds': secs, **detail}
        res['all_passed'] = all(g['passes'] for g in res['gates'].values()) and len(res['gates']) == len(RULES)
        atomic(OUT / f'{stem}.json', res)
        log(f"  -> {key}: {'PASS' if passes else 'FAIL'} ({secs:.0f} s)")

    ta = time.time()
    log('GATE G1: corpora (zero-bit)')
    ident = C.identity(C.DATA820)
    ip, al, mf = C.inplace_checks(), C.offset_alignment(), C.manifest_ok()
    pat = json.loads(C.REPORT.read_text(encoding='utf-8'))['new_pattern']
    ok = (all(ident[n]['identical_to_810'] and ident[n]['identical_to_819_lock'] for n in C.UNCHANGED)
          and not ident[C.CHANGED]['identical_to_810'] and not ident[C.CHANGED]['identical_to_819_lock']
          and ip['ok'] and al['ok'] and mf['ok'] and pat == C.PATTERN and C.pos819_matches_lock())
    log(f"  identity: " + ', '.join(f"{n} {'same' if r['identical_to_810'] and r['identical_to_819_lock'] else 'CHANGED'}"
                                    for n, r in ident.items()))
    log(f"  in-place: {ip}")
    log(f"  offsets: {al}; manifest: {mf['ok']} ({mf['files']} files); re-drawn pattern {pat!r}")
    gate('G1_corpora', ok, {'identity': ident, 'inplace': ip, 'offsets': al, 'manifest': mf, 'pattern': pat},
         time.time() - ta)

    ta = time.time()
    log(f"GATE G2: rotation null, repaired {C.CHANGED} (R {SMOKE_R if SMOKE else A.R_ROT}; z {C.Z_G2}; only D_rot formed)")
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
        log(f"  {n:<14s} k {r['K']} beta {r['beta']} bits {r['bits']:.6f} (ref {r['ref_bits']:.6f}; |diff| "
            f"{r['abs_diff']:.1e}) {'ok' if r['ok'] else 'MISMATCH'}")
    gate('G3_fidelity', all(r['ok'] for r in rows.values()), det, time.time() - ta)

    ta = time.time()
    log('GATE G4: quality recorded (text only)')
    q = C.quality()
    log(f"  flags by corpus {q['flags_by_corpus']}")
    log(f"  recall by corpus " + ', '.join(f"{n} {r['recovered']}/{r['marked']}" for n, r in q['recall_by_corpus'].items()))
    log(f"  precision strict {q['precision_strict']:.2f}, inclusive {q['precision_inclusive']:.2f} {q['precision_counts']}")
    log(f"  residual estimate in the window {q['residual_estimate_in_window']}")
    log(f"  Voynich descriptive {q['voynich_descriptive']}")
    gate('G4_quality', q['complete'], {'quality': q}, time.time() - ta)
    res['memory'] = C.mem_snapshot()
    res['runtime_s'] = time.time() - t0
    atomic(OUT / f'{stem}.json', res)
    log(f"ALL GATES PASSED: {res['all_passed']}; runtime {res['runtime_s']:.0f} s; memory {res['memory']}")


if __name__ == '__main__':
    main()
