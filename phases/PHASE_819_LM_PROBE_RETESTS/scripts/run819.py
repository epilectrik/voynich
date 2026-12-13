#!/usr/bin/env python3
"""PHASE_819 locked run, v2 (PRE_REGISTRATION.md): arm A (C2016) and arm B (C2022's NL-contrast clause), scored once.

Arm A: the totals-only fidelity check first (KMAX 4; no per-position bits; if it fails, arm A is not scored). Then, per
  corpus, D_rot (line context): the real fit (KMAX rule) and R_ROT within-line rotations, each refitted; PHASE_691's
  pooled U; paired unit bootstrap. Call on D_rot with per-pair difference intervals (SURVIVES / PARTIAL / NOT
  REPRODUCED [opposite sign]); raw U, the masked-junction variant and U_w20 beside it. JSON written after the call.
  Descriptives: stream context (not LAT-691 / ENG-691), the like-for-like run on C2016's own lines, line lengths.
Arm B: 300 lines per corpus; real against 3 within-line word shuffles (primary), a rotation and an across-line
  shuffle; each NL corpus also enciphered (fixed derangement of a-z) on the same lines. Call HOLDS / PARTIAL / FAILS /
  DESCRIPTIVE (fewer than 4 of 6 NL positive controls); unit bootstrap. VOY-ALL__B descriptive. JSON after the call.
Lock checks: tag phase819-lock; results/input_checksums819.json unchanged (files, environment line, model files'
  sha256) and equal to its copy at the tag; results/cal819.json non-smoke with every gate passed. --write-checksums
  writes the checksum file. The run refuses to start if run819.json or run819_log.txt exists (run once).
Any non-empty PHASE819_SMOKE (any value, "0" included; harmless: it writes separate files) runs on smoke data only:
  within-line letter shuffles of every corpus (a quarter of the units for arm A's PHASE_810 corpora), R =
  PHASE819_SMOKE_R rotations (default 2), PHASE819_SMOKE_NB lines per corpus in arm B (default 10). No real line is
  scored. Writes run819_smoke.json and run819_smoke_log.txt.
Interim JSON after every corpus: run819[_smoke].partial.json. Idle priority, single process.
"""
import hashlib
import json
import os
import random
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
PHD = HERE.parent
ROOT = PHD.parents[1]
OUT = PHD / 'results'
import pos819 as A  # noqa: E402
import byt5_819 as B  # noqa: E402

LOCK_TAG = 'phase819-lock'
CHECKSUMS = OUT / 'input_checksums819.json'
CAL = OUT / 'cal819.json'
SMOKE = bool(os.environ.get('PHASE819_SMOKE'))
SMOKE_NB = int(os.environ.get('PHASE819_SMOKE_NB', '10'))
SMOKE_R = int(os.environ.get('PHASE819_SMOKE_R', '2'))
SMOKE_SEED = 819_900


def git(*a):
    try:
        return subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    except Exception:
        return None


def inputs():
    fs = sorted(HERE.glob('*.py')) + [PHD / 'PRE_REGISTRATION.md', CAL, A.ENT810_JSON, A.R3_JSON, A.ENT810_PY,
                                      A.BUILD810_PY, A.DIAG810_PY, A.POSTHOC810_PY, A.DATA810 / 'build_report.json']
    fs += [A.corpus_path(n) for n in A.ALL_A] + list(B.P691_INPUTS)
    fs += [Path(m.__file__).resolve() for m in list(sys.modules.values())
           if getattr(m, '__file__', None) and 'phases' in str(Path(m.__file__).resolve())]
    return sorted({Path(f).resolve() for f in fs})


def rel(p):
    return str(Path(p).resolve().relative_to(ROOT.resolve())).replace('\\', '/')


def checksums():
    B.p691()
    A._p691_modules()
    out = {rel(p): (hashlib.sha256(Path(p).read_bytes()).hexdigest() if Path(p).exists() else None) for p in inputs()}
    out['_environment'] = B.env_fingerprint()
    out['_model_files_sha256'] = json.dumps(B.model_files_sha256(), sort_keys=True)
    return out


def atomic(path, obj):
    tmp = path.with_name(path.name + '.tmp')
    tmp.write_text(json.dumps(obj, indent=1, default=float), encoding='utf-8')
    os.replace(tmp, path)


def main():
    if '--write-checksums' in sys.argv:
        cs = checksums()
        missing = sorted(k for k, v in cs.items() if v is None)
        if missing or cs['_model_files_sha256'] == '{}':
            raise SystemExit(f'inputs missing, checksums not written: {missing or "model files"}')
        CHECKSUMS.write_text(json.dumps(cs, indent=1), encoding='utf-8')
        print(f'wrote {CHECKSUMS}')
        return
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    OUT.mkdir(parents=True, exist_ok=True)
    stem = 'run819' + ('_smoke' if SMOKE else '')
    if not SMOKE and ((OUT / f'{stem}.json').exists() or (OUT / f'{stem}_log.txt').exists()):
        raise SystemExit('the locked run exists: it is run once')
    A.check_data()
    cur = checksums()
    prov = {'git_head': git('rev-parse', 'HEAD'), 'lock_tag': git('rev-parse', f'{LOCK_TAG}^{{commit}}'),
            'python': sys.executable, 'checksums': cur}
    cal = None
    if not SMOKE:
        locked = json.loads(CHECKSUMS.read_text(encoding='utf-8')) if CHECKSUMS.exists() else None
        if not prov['lock_tag'] or locked is None:
            raise SystemExit('the lock tag or the checksum file is missing')
        changed = sorted(k for k in set(cur) | set(locked) if cur.get(k) != locked.get(k))
        if changed:
            raise SystemExit(f'inputs differ from the lock checksums: {changed}')
        tagged = git('show', f'{LOCK_TAG}:{rel(CHECKSUMS)}')
        if tagged is None or json.loads(tagged) != locked:
            raise SystemExit('the checksum file differs from the one at the lock tag')
        cal = json.loads(CAL.read_text(encoding='utf-8'))
        failed = [k for k, g in cal.get('gates', {}).items() if not g.get('passes')]
        if cal.get('smoke') or not cal.get('all_passed') or failed:
            raise SystemExit(f'cal819.json is a smoke file or a gate did not pass: {failed}')
    fh = open(OUT / f'{stem}_log.txt', 'w', encoding='utf-8')

    def log(s):
        print(s, flush=True)
        fh.write(s + '\n')
        fh.flush()
    t0 = time.time()
    partial = OUT / f'{stem}.partial.json'
    R = SMOKE_R if SMOKE else A.R_ROT
    tfA = A.smoke_transform(SMOKE_SEED) if SMOKE else None
    res = {'smoke': SMOKE, 'provenance': prov,
           'settings': {'R_rot': R, 'nboot_A': A.NBOOT_A, 'kmax_rule': [A.KMAX_START, A.KMAX_STEP, A.KMAX_LIMIT],
                        'n_B': SMOKE_NB if SMOKE else B.N_B, 'n_within': B.N_WITHIN, 'nboot_B': B.NBOOT_B,
                        'min_positive_controls': B.MIN_POS_CONTROLS, 'model': B.MODEL, 'dtype': B.DTYPE,
                        'smoke_seed': SMOKE_SEED if SMOKE else None},
           'gates_from_cal819': {k: g['passes'] for k, g in cal['gates'].items()} if cal else None}
    log(('SMOKE: letter-shuffled corpora only; no real line is scored' if SMOKE else 'PHASE_819 locked run')
        + f"  (git {prov['git_head']}, lock {prov['lock_tag']})")

    def a_lines(name):
        lines = A.load_lines(name)
        return tfA(lines, name) if SMOKE else lines

    # ------------------------------------------------------------------ arm A
    log('ARM A (C2016): fidelity first (totals only, KMAX 4)')
    ta = time.time()
    if SMOKE:
        fid = {'all_ok': None, 'note': 'smoke: not applicable to shuffled corpora (cal819 smoke checks the wrapper)'}
    else:
        r810, r3 = A.fidelity_810(), A.fidelity_r3()
        fid = {'vs_entropy810': r810, 'vs_R3': r3, 'all_ok': all(r['ok'] for r in {**r810, **r3}.values())}
    res['armA_fidelity'] = fid
    log(f"  fidelity: {fid['all_ok']}")
    atomic(partial, res)
    if fid['all_ok'] is False:
        res['armA_call'] = {'call': None, 'status': 'NOT SCORED (fidelity check failed in the locked run)'}
        log('  arm A not scored: fidelity failed')
    else:
        log(f'ARM A primary: D_rot, line context, R {R}')
        resA, bootsA = {}, {}
        for name in A.ALL_A:
            s, b = A.d_rot(name, a_lines(name), 'line', R, log=log)
            resA[name], bootsA[name] = s, b
            log(f"  {name:<11s} ({s['unit_type']}) D_rot {s['D_rot']:+.4f} [{s['D_rot_ci'][0]:+.4f}, "
                f"{s['D_rot_ci'][1]:+.4f}]  U_pool {s['U_pool']:+.4f} [{s['U_pool_ci'][0]:+.4f}, {s['U_pool_ci'][1]:+.4f}]"
                f"  rotated term {s['rot_term']:+.4f}  masked D {s['D_masked']:+.4f}  D_rot(w20) {s['D_rot_w20']:+.4f}  "
                f"k {s['K']} (KMAX {s['kmax']}{', ceiling' if s['kmax_ceiling_binds'] else ''})")
            res['armA_line'] = resA
            atomic(partial, res)
        ca = A.call_a(resA, bootsA)
        ca['status'] = 'CALL'
        res['armA_call'] = ca
        log(f"  CALL A: {ca['call']}  Voynich D_rot {ca['voynich_D_rot']:+.4f} [{ca['voynich_D_rot_ci'][0]:+.4f}, "
            f"{ca['voynich_D_rot_ci'][1]:+.4f}]; NL max {ca['nl_max_D_rot']:+.4f} ({ca['nl_max_corpus']}); pairs not "
            f"separated: {ca['pairs_not_separated']}; VOY-ALL__B agrees: {ca['voynich_B_direction_agrees']}; raw U holds: "
            f"{ca['raw_U_holds']}; masked holds: {ca['masked_holds']}")
        for n, p in ca['pairs_D_rot'].items():
            log(f"    Voynich - {n:<11s} D_rot {p['diff']:+.4f} [{p['ci'][0]:+.4f}, {p['ci'][1]:+.4f}]")
        atomic(OUT / f'{stem}.json', res)
        atomic(partial, res)
        log('  descriptive: stream context (LAT-691 and ENG-691 left out: random line order)')
        resS = {}
        for name in A.STREAM_DESC:
            s, _ = A.d_rot(name, a_lines(name), 'stream', R)
            resS[name] = s
            log(f"  {name:<11s} stream D_rot {s['D_rot']:+.4f} [{s['D_rot_ci'][0]:+.4f}, {s['D_rot_ci'][1]:+.4f}]  "
                f"U_pool {s['U_pool']:+.4f}")
            res['armA_stream'] = resS
            atomic(partial, res)
        lfl = A.like_for_like(transform=(lambda ls, n: tfA(ls, n, subset=False)) if SMOKE else None)
        res['armA_like_for_like'] = lfl
        log(f"  like-for-like (C2016's own corpora and first 300 test lines): {lfl['status']}; U_pool "
            + ', '.join(f"{n} {r['U_pool']:+.4f} [{r['U_pool_ci'][0]:+.4f}, {r['U_pool_ci'][1]:+.4f}]"
                        for n, r in lfl['rows'].items()))
        res['armA_line_lengths'] = {n: {'test': A.line_lengths(A.load_lines(n), ('test',)),
                                        'all': A.line_lengths(A.load_lines(n), ('train', 'val', 'test'))}
                                    for n in A.ALL_A}
    res['armA_seconds'] = time.time() - ta
    res['armA_memory'] = B.mem_snapshot()
    atomic(OUT / f'{stem}.json', res)
    atomic(partial, res)
    log(f"  arm A {res['armA_seconds']:.0f} s; memory {res['armA_memory']}")

    # ------------------------------------------------------------------ arm B
    log('ARM B: ByT5-small, real against within-line word shuffles; plain NL, enciphered NL, Voynich')
    tb = time.time()
    device = B.setup_device()
    model, tok, info = B.load_model(device, B.DTYPE)
    res['armB_model'] = info
    log(f"  model {info}")
    n_b = SMOKE_NB if SMOKE else B.N_B
    resB, bootsB = {}, {}
    for name in (A.VOY, A.VOY_B) + A.NL:
        lines = A.load_lines(name)
        if SMOKE:
            lines = A.letter_shuffle(lines, random.Random(A.name_seed(SMOKE_SEED, name)))
        r_, b_ = B.run_corpus(model, tok, device, name, lines, n=n_b, enciphered=name in A.NL, log=log)
        resB[name], bootsB[name] = r_, b_
        res['armB'] = resB
        atomic(partial, res)
    cb = B.call_b(resB, bootsB, A.NL, A.VOY)
    res['armB_call'] = cb
    log(f"  CALL B: {cb['call']}  positive controls {cb['n_positive_controls']}/6 (need {cb['min_positive_controls']}); "
        f"Voynich delta {cb['voynich_delta']:+.3f} [{cb['voynich_ci_unit'][0]:+.3f}, {cb['voynich_ci_unit'][1]:+.3f}]; "
        f"enciphered max {cb['enc_max_delta']:+.3f} ({cb['enc_max_corpus']}); pairs not separated: "
        f"{cb['pairs_not_separated']}; edge-placement route named: {cb['edge_placement_route_named']}")
    for n, p in cb['pairs_vs_enciphered'].items():
        log(f"    Voynich - enciphered {n:<11s} {p['diff']:+.3f} [{p['ci'][0]:+.3f}, {p['ci'][1]:+.3f}]")
    res['armB_passes'] = sum(r['passes'] for r in resB.values())
    res['armB_seconds_scoring'] = sum(r['seconds'] for r in resB.values())
    res['armB_seconds'] = time.time() - tb
    res['armB_memory'] = B.mem_snapshot()
    res['runtime_s'] = time.time() - t0
    atomic(OUT / f'{stem}.json', res)
    if partial.exists():
        partial.unlink()
    log(f"  arm B {res['armB_seconds']:.0f} s ({res['armB_passes']} scored strings in "
        f"{res['armB_seconds_scoring']:.0f} s); memory {res['armB_memory']}")
    log(f"runtime {res['runtime_s']:.0f} s")


if __name__ == '__main__':
    main()
