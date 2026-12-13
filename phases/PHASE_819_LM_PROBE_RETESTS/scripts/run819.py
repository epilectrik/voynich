#!/usr/bin/env python3
"""PHASE_819 locked run (PRE_REGISTRATION.md): arm A (C2016) and arm B (C2022 leg 3), each scored once.

Arm A: PHASE_810's cloze n-gram per corpus (line-bounded context), PHASE_691's 10-bin U-signal, unit bootstrap; the
  fidelity check against PHASE_810's G0 fit first; call SURVIVES / NOT REPRODUCED / PARTIAL; JSON written after the
  call. Descriptives after it: stream context, VOY-ALL__B, line lengths.
Arm B: G0 (PHASE_691's own samplers, float32; float16 as well on CUDA, descriptive), then 300 lines per corpus, real
  against within-line word shuffle (primary) and across-line shuffle (secondary); call HOLDS / FAILS / PARTIAL
  (DESCRIPTIVE if G0 fails); JSON written after the call.
Lock checks: tag phase819-lock, results/input_checksums819.json unchanged (files, environment, model commit), and
  results/cal819.json present with gate B passed. --write-checksums writes the checksum file. The run refuses to start
  if run819.json or run819_log.txt exists (run once).
Any non-empty PHASE819_SMOKE: every corpus is replaced by its within-line letter shuffle (seed SMOKE_SEED) and arm A
  uses a quarter of the units; arm B scores PHASE819_SMOKE_NB lines per corpus (default 10) and G0 scores the
  samplers' lines letter-shuffled. No real line is scored. Writes run819_smoke.json and run819_smoke_log.txt.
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
SMOKE_SEED = 819_900


def git(*a):
    try:
        return subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    except Exception:
        return None


def inputs():
    fs = sorted(HERE.glob('*.py')) + [PHD / 'PRE_REGISTRATION.md', CAL, A.ENT810_JSON, A.ENT810_PY, A.BUILD810_PY,
                                      A.DATA810 / 'build_report.json']
    fs += [A.corpus_path(n) for n in A.ALL_A] + list(B.P691_INPUTS)
    fs += [Path(m.__file__).resolve() for m in list(sys.modules.values())
           if getattr(m, '__file__', None) and 'phases' in str(Path(m.__file__).resolve())]
    return sorted({Path(f).resolve() for f in fs})


def rel(p):
    return str(Path(p).resolve().relative_to(ROOT.resolve())).replace('\\', '/')


def checksums():
    B.p691()  # the PHASE_691 modules count as inputs
    out = {rel(p): (hashlib.sha256(Path(p).read_bytes()).hexdigest() if Path(p).exists() else None) for p in inputs()}
    out['_environment'] = B.env_fingerprint()
    return out


def atomic(path, obj):
    tmp = path.with_name(path.name + '.tmp')
    tmp.write_text(json.dumps(obj, indent=1, default=float), encoding='utf-8')
    os.replace(tmp, path)


def main():
    if '--write-checksums' in sys.argv:
        cs = checksums()
        missing = sorted(k for k, v in cs.items() if v is None)
        if missing:
            raise SystemExit(f'inputs missing, checksums not written: {missing}')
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
        if cal.get('smoke') or not cal.get('gate_B', {}).get('order_ok'):
            raise SystemExit('cal819.json is a smoke file or gate B (sanity order) did not pass')
    fh = open(OUT / f'{stem}_log.txt', 'w', encoding='utf-8')

    def log(s):
        print(s, flush=True)
        fh.write(s + '\n')
        fh.flush()
    t0 = time.time()
    partial = OUT / f'{stem}.partial.json'
    res = {'smoke': SMOKE, 'provenance': prov,
           'settings': {'nboot_A': A.NBOOT_A, 'seed_A': A.SEED_A, 'n_B': SMOKE_NB if SMOKE else B.N_B,
                        'nboot_B': B.NBOOT_B, 'seed_B': B.SEED_B, 'model': B.MODEL, 'dtype': B.DTYPE,
                        'smoke_seed': SMOKE_SEED if SMOKE else None},
           'gates_from_cal819': {k: cal[k] for k in ('gate_A', 'gate_B') if k in cal} if cal else None}
    log(('SMOKE: within-line letter shuffles of every corpus; arm A on a quarter of the units; no real line is scored'
         if SMOKE else 'PHASE_819 locked run') + f"  (git {prov['git_head']}, lock {prov['lock_tag']})")

    def corpus_lines(name):
        lines = A.load_lines(name)
        if SMOKE:
            lines = A.letter_shuffle(lines, random.Random(A.name_seed(SMOKE_SEED, name)))
        return lines

    # ------------------------------------------------------------------ arm A
    log('ARM A (C2016): cloze n-gram, line-bounded context, PHASE_691 U-signal')
    ta = time.time()
    A_line = {}
    for name in A.ALL_A:
        lines = corpus_lines(name)
        if SMOKE:
            lines = A.smoke_subset(lines)
        r = A.run_corpus(name, lines, 'line')
        A_line[name] = r
        log(f"  {name:<11s} k {r['K']} beta {r['beta']:<4g} bits/letter {r['bits_per_letter']:.3f}  "
            f"U {r['U']:+.3f} [{r['U_ci'][0]:+.3f}, {r['U_ci'][1]:+.3f}]  bins "
            + ' '.join(f'{x:.2f}' for x in r['buckets']) + f"  ({r['positions']} positions, {r['units']} units)")
        res['armA_line'] = A_line
        atomic(partial, res)
    if SMOKE:
        fid = {'all_ok': None, 'note': 'not applicable to shuffled corpora (see cal819 for the entropy810.run check)'}
    else:
        fid = A.fidelity_810(A_line)
    res['armA_fidelity_810'] = fid
    log(f"  fidelity to PHASE_810's G0 fit (k, beta, bits/letter, test letters): {fid['all_ok']}")
    ca = A.call_a({n: A_line[n] for n in A.PRIMARY})
    ca['status'] = 'CALL' if (fid['all_ok'] or SMOKE) else 'DESCRIPTIVE (fidelity check failed)'
    res['armA_call'] = ca
    log(f"  CALL A: {ca['call']} [{ca['status']}]  Voynich U {ca['voynich_U']:+.3f} "
        f"[{ca['voynich_U_ci'][0]:+.3f}, {ca['voynich_U_ci'][1]:+.3f}]; NL max point {ca['nl_max_point']:+.3f} "
        f"({ca['nl_max_point_corpus']}); NL max upper {ca['nl_max_upper']:+.3f}; NL intervals reaching Voynich's lower "
        f"bound: {ca['nl_overlapping_voynich_lower']}")
    atomic(OUT / f'{stem}.json', res)
    atomic(partial, res)
    log('  descriptive: stream context')
    A_stream = {}
    for name in A.ALL_A:
        lines = corpus_lines(name)
        if SMOKE:
            lines = A.smoke_subset(lines)
        r = A.run_corpus(name, lines, 'stream')
        A_stream[name] = r
        log(f"  {name:<11s} stream k {r['K']} beta {r['beta']:<4g} bits/letter {r['bits_per_letter']:.3f}  "
            f"U {r['U']:+.3f} [{r['U_ci'][0]:+.3f}, {r['U_ci'][1]:+.3f}]")
        res['armA_stream'] = A_stream
        atomic(partial, res)
    res['armA_line_lengths'] = {n: {'test': A.line_lengths(A.load_lines(n), ('test',)),
                                    'all': A.line_lengths(A.load_lines(n), ('train', 'val', 'test'))}
                                for n in A.ALL_A}
    for n in A.ALL_A:
        ll = res['armA_line_lengths'][n]['test']['letters_per_line']
        log(f"  line length (letters, test) {n:<11s} p10 {ll['p10']:.0f} p50 {ll['p50']:.0f} p90 {ll['p90']:.0f} "
            f"max {ll['max']}")
    res['armA_seconds'] = time.time() - ta
    res['armA_memory'] = B.mem_snapshot()
    atomic(OUT / f'{stem}.json', res)
    atomic(partial, res)
    log(f"  arm A {res['armA_seconds']:.0f} s; memory {res['armA_memory']}")

    # ------------------------------------------------------------------ arm B
    log('ARM B (C2022 leg 3): ByT5-small bits per byte, real against within-line word shuffle')
    tb = time.time()
    device = B.setup_device()
    model, tok, info = B.load_model(device, B.DTYPE)
    res['armB_model'] = info
    log(f"  model {info}")
    res['armB_G0'] = B.g0(model, tok, device, n=SMOKE_NB if SMOKE else B.G0_N,
                          transform_seed=SMOKE_SEED if SMOKE else None, log=log)
    atomic(partial, res)
    n_b = SMOKE_NB if SMOKE else B.N_B
    B_res = {}
    for name in A.PRIMARY:
        B_res[name] = B.run_corpus(model, tok, device, name, corpus_lines(name), n=n_b, log=log)
        res['armB'] = B_res
        atomic(partial, res)
    g0_ok = res['armB_G0']['passes']
    cb = B.call_b(B_res, A.NL, A.VOY)
    cb['status'] = 'CALL' if g0_ok else 'DESCRIPTIVE (G0 failed)'
    if SMOKE:
        cb['status'] += ' [smoke: G0 on letter-shuffled lines, not a check]'
    res['armB_call'] = cb
    log(f"  CALL B: {cb['call']} [{cb['status']}]  Voynich delta {cb['voynich_delta']:+.3f} "
        f"[{cb['voynich_ci'][0]:+.3f}, {cb['voynich_ci'][1]:+.3f}]; NL max delta {cb['nl_max_delta']:+.3f} "
        f"({cb['nl_max_corpus']}); NL corpora whose interval is not below 0: {cb['nl_not_below_zero']}")
    for name in A.PRIMARY:
        da = B_res[name]['delta_across']
        log(f"  descriptive: across-line delta {name:<11s} {da['mean']:+.3f} [{da['ci'][0]:+.3f}, {da['ci'][1]:+.3f}]")
    res['armB_seconds_scoring'] = sum(r['seconds'] for r in B_res.values())
    res['armB_passes'] = sum(r['passes'] for r in B_res.values())
    atomic(OUT / f'{stem}.json', res)
    atomic(partial, res)
    if device == 'cuda':
        del model, tok
        B.release_memory()
        m16, t16, i16 = B.load_model(device, 'float16')
        res['armB_G0_float16'] = B.g0(m16, t16, device, n=SMOKE_NB if SMOKE else B.G0_N,
                                      transform_seed=SMOKE_SEED if SMOKE else None, log=log)
        res['armB_G0_float16']['model'] = i16
        del m16, t16
        B.release_memory()
    res['armB_seconds'] = time.time() - tb
    res['armB_memory'] = B.mem_snapshot()
    res['runtime_s'] = time.time() - t0
    atomic(OUT / f'{stem}.json', res)
    if partial.exists():
        partial.unlink()
    log(f"  arm B {res['armB_seconds']:.0f} s ({res['armB_passes']} scored lines in "
        f"{res['armB_seconds_scoring']:.0f} s); memory {res['armB_memory']}")
    log(f"runtime {res['runtime_s']:.0f} s")


if __name__ == '__main__':
    main()
