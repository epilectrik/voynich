#!/usr/bin/env python3
"""PHASE_819 calibration gates, v2 (PRE_REGISTRATION §5): run before the lock; run819 refuses unless every gate passed.

A1 fidelity (totals only; KMAX 4): on the eight PHASE_810 corpora, the wrapper's selected (k, beta), bits per letter
   (|diff| <= 1e-9) and test-letter count equal entropy810.json; on C2016's own scoring set (PHASE_691 corpora, first
   300 test lines) they equal posthoc810_checks.json R3. No per-position bits are formed.
A2 rotation null: for each of the seven primary corpora, rot0 = one within-line word rotation; D_rot(rot0) against
   R_ROT further rotations of rot0, refitted with the locked code (KMAX rule); the 95% paired unit-bootstrap CI must
   cover 0 in all seven. Only D_rot and its CI are formed for output (no U level).
B1 sanity: mean bpc repeated-word < random a-z < random printable ASCII (synthetic strings, 5 per group).
B2 G0: PHASE_691's own samplers (50 + 50 lines); means within 0.05 of 6.9608 / 6.6491 and SDs (population) within 0.05
   of 0.5201 / 0.3324, in float32. Aggregates only. float16 on CUDA as a descriptive.
B3 enciphered-control smoke: on 10 letter-shuffled lines of each NL corpus, the cipher is a derangement of a-z,
   deciphering restores every string, byte counts are kept, every bpc is finite.
Also logged (no bits): line lengths, arm B eligible counts, environment, device.
Any non-empty PHASE819_SMOKE selects the smoke (harmless for any value, including "0": it writes separate files):
   A1 = the wrapper against entropy810.run on letter-shuffled quarter corpora (VOY-ALL, ENG-691); A2 on letter-
   shuffled quarter corpora with R = PHASE819_SMOKE_R (default 2); B1 with 2 strings per group; B2 on letter-shuffled
   sampler lines (10 + 10); B3 unchanged. Writes cal819_smoke.json / _log.txt; otherwise cal819.json / _log.txt.
Idle priority, single process. The JSON is rewritten (atomically) after every gate.
"""
import json
import os
import random
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
OUT = HERE.parent / 'results'
import pos819 as A  # noqa: E402
import byt5_819 as B  # noqa: E402

SMOKE = bool(os.environ.get('PHASE819_SMOKE'))
SMOKE_R = int(os.environ.get('PHASE819_SMOKE_R', '2'))
SMOKE_SEED = 819_910
RULES = {
    'A1_fidelity': 'every corpus: (k, beta) equal, |bits/letter - ref| <= 1e-9, test letters equal (8 PHASE_810 '
                   'corpora vs entropy810.json; 3 PHASE_691 corpora vs posthoc810_checks.json R3), KMAX 4, totals only',
    'A2_rotation_null': 'D_rot(rot0) Bonferroni interval (|D_rot| <= 2.69 x bootstrap sd; family-wise 0.05 over 7) covers 0 in all 7 primary corpora (R = 10, KMAX rule)',
    'B1_sanity': 'mean bpc repeated-word < random a-z < random printable ASCII',
    'B2_G0': '|mean - ref| <= 0.05 and |SD - ref| <= 0.05 for real (6.9608, 0.5201) and shuffled (6.6491, 0.3324), '
             'float32',
    'B3_enciphered_smoke': 'every NL corpus: derangement key, exact round trip, byte counts kept, all bpc finite',
}


def atomic(path, obj):
    tmp = path.with_name(path.name + '.tmp')
    tmp.write_text(json.dumps(obj, indent=1, default=float), encoding='utf-8')
    os.replace(tmp, path)


def main():
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    OUT.mkdir(parents=True, exist_ok=True)
    A.check_data()
    stem = 'cal819' + ('_smoke' if SMOKE else '')
    fh = open(OUT / f'{stem}_log.txt', 'w', encoding='utf-8')

    def log(s):
        print(s, flush=True)
        fh.write(s + '\n')
        fh.flush()
    t0 = time.time()
    tf = A.smoke_transform(SMOKE_SEED) if SMOKE else None
    res = {'smoke': SMOKE, 'environment': B.env_fingerprint(), 'python': sys.executable, 'rules': RULES, 'gates': {}}
    log(f"PHASE_819 gates{' (SMOKE)' if SMOKE else ''}; {res['environment']}")
    res['line_lengths'] = {n: A.line_lengths(A.load_lines(n), ('test',)) for n in A.ALL_A}
    res['armB_eligible_lines'] = {n: len(B.eligible(A.load_lines(n))) for n in A.ALL_A}
    for n in A.ALL_A:
        ll = res['line_lengths'][n]
        log(f"  {n:<11s} ({A.UNIT_TYPE[n]}) test lines {ll['lines']}: letters/line p10 "
            f"{ll['letters_per_line']['p10']:.0f} p50 {ll['letters_per_line']['p50']:.0f} p90 "
            f"{ll['letters_per_line']['p90']:.0f}; arm B eligible {res['armB_eligible_lines'][n]}")
    atomic(OUT / f'{stem}.json', res)

    def gate(key, passes, detail, secs):
        res['gates'][key] = {'passes': bool(passes), 'rule': RULES[key], 'seconds': secs, **detail}
        res['all_passed'] = all(g['passes'] for g in res['gates'].values()) and len(res['gates']) == len(RULES)
        atomic(OUT / f'{stem}.json', res)
        log(f"  -> {key}: {'PASS' if passes else 'FAIL'} ({secs:.0f} s)")

    # A1
    ta = time.time()
    log('GATE A1: fidelity, totals only (KMAX 4)')
    if SMOKE:
        rows = {n: A.fidelity_run810(n + '#smoke', tf(A.load_lines(n), n)) for n in (A.VOY, 'ENG-691')}
        det = {'smoke_vs_entropy810_run': rows}
        ok = all(r['ok'] for r in rows.values())
    else:
        r810, r3 = A.fidelity_810(), A.fidelity_r3()
        det = {'vs_entropy810': r810, 'vs_R3': r3}
        rows = {**r810, **r3}
        ok = all(r['ok'] for r in rows.values())
    for n, r in rows.items():
        log(f"  {n:<14s} k {r['K']} beta {r['beta']} bits {r['bits']:.6f} (ref k {r['ref_K']} beta {r['ref_beta']} "
            f"bits {r['ref_bits']:.6f}; |diff| {r['abs_diff']:.1e}) {'ok' if r['ok'] else 'MISMATCH'}")
    gate('A1_fidelity', ok, det, time.time() - ta)
    # A2
    ta = time.time()
    log(f"GATE A2: rotation null (R {SMOKE_R if SMOKE else A.R_ROT}; only D_rot and its CI are formed)")
    g2 = A.gate_rotation_null(A.PRIMARY, SMOKE_R if SMOKE else A.R_ROT, tf, log)
    gate('A2_rotation_null', all(s['covers_0'] for s in g2.values()), {'corpora': g2}, time.time() - ta)
    # B
    device = B.setup_device()
    model, tok, info = B.load_model(device, B.DTYPE)
    res['model'] = info
    res['model_files_sha256'] = B.model_files_sha256()
    log(f"  model {info}")
    ta = time.time()
    log('GATE B1: sanity order')
    s1 = B.gate_sanity(model, tok, device, n_per=2 if SMOKE else 5, log=log)
    gate('B1_sanity', s1['passes'], {'detail': s1}, time.time() - ta)
    ta = time.time()
    log('GATE B2: G0, instrument identity (aggregates only)')
    g0 = B.g0(model, tok, device, n=10 if SMOKE else B.G0_N, transform_seed=SMOKE_SEED if SMOKE else None, log=log)
    gate('B2_G0', g0['passes'], {'detail': g0}, time.time() - ta)
    ta = time.time()
    log('GATE B3: enciphered-control smoke (letter-shuffled lines)')
    s3 = B.gate_enciphered_smoke(model, tok, device, {n: A.load_lines(n) for n in A.NL}, n=10, log=log)
    gate('B3_enciphered_smoke', s3['passes'], {'detail': s3}, time.time() - ta)
    if device == 'cuda':
        del model, tok
        B.release_memory()
        m16, t16, i16 = B.load_model(device, 'float16')
        res['G0_float16_descriptive'] = B.g0(m16, t16, device, n=10 if SMOKE else B.G0_N,
                                             transform_seed=SMOKE_SEED if SMOKE else None, log=log)
        del m16, t16
        B.release_memory()
    res['memory'] = B.mem_snapshot()
    res['runtime_s'] = time.time() - t0
    atomic(OUT / f'{stem}.json', res)
    log(f"ALL GATES PASSED: {res['all_passed']}; runtime {res['runtime_s']:.0f} s; memory {res['memory']}")


if __name__ == '__main__':
    main()
