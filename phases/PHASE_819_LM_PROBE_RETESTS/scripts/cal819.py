#!/usr/bin/env python3
"""PHASE_819 gates (PRE_REGISTRATION §5): controls and synthetic strings only, before the lock.

Gate A (descriptive of the instrument): the within-line letter shuffle of VOY-ALL and of ENG-691 (full size, every
  split shuffled), fitted and scored exactly as arm A's primary (line-bounded context); U-signal with its 95% unit-
  bootstrap interval. On the same shuffles, this wrapper's fit is checked against entropy810.run's own output
  ((k, beta) and bits per letter): an implementation check that needs no real text.
Gate B: the ByT5 sanity set; PASS iff mean bpc repeated-word < random a-z < random printable ASCII. run819 refuses to
  start without a passed gate B.
Also logged (no bits): line lengths of every corpus, the eligible-line counts of arm B, the device and environment.
No per-position bits of a real corpus and no ByT5 score of a real line are computed here.
Any non-empty PHASE819_SMOKE: gate A on a quarter of the units, gate B with 2 strings per group; writes
  cal819_smoke.json and cal819_smoke_log.txt. Otherwise writes results/cal819.json and cal819_log.txt.
Idle priority, single process.
"""
import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
OUT = HERE.parent / 'results'
import pos819 as A  # noqa: E402
import byt5_819 as B  # noqa: E402

SMOKE = bool(os.environ.get('PHASE819_SMOKE'))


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
    res = {'smoke': SMOKE, 'environment': B.env_fingerprint(), 'python': sys.executable}
    log(f"PHASE_819 gates{' (SMOKE)' if SMOKE else ''}; {res['environment']}")
    res['line_lengths'] = {n: A.line_lengths(A.load_lines(n), ('test',)) for n in A.ALL_A}
    res['armB_eligible_lines'] = {n: len(B.eligible(A.load_lines(n))) for n in A.PRIMARY}
    for n in A.ALL_A:
        ll = res['line_lengths'][n]
        log(f"  {n:<11s} test lines {ll['lines']}: words/line p50 {ll['words_per_line']['p50']:.0f}; letters/line "
            f"p10 {ll['letters_per_line']['p10']:.0f} p50 {ll['letters_per_line']['p50']:.0f} "
            f"p90 {ll['letters_per_line']['p90']:.0f}"
            + (f"; arm B eligible (test+val, 5-30 words) {res['armB_eligible_lines'][n]}" if n in A.PRIMARY else ''))
    atomic(OUT / f'{stem}.json', res)
    ta = time.time()
    log('GATE A: within-line letter shuffle (U should be near 0; any edge artefact is reported, not subtracted)')
    res['gate_A'] = A.gate_letter_shuffle(subset=SMOKE, log=log)
    res['gate_A_seconds'] = time.time() - ta
    res['gate_A_wrapper_matches_entropy810_run'] = all(r['fidelity_vs_entropy810_run']['ok']
                                                       for r in res['gate_A'].values())
    log(f"  wrapper reproduces entropy810.run on the shuffles: {res['gate_A_wrapper_matches_entropy810_run']} "
        f"({res['gate_A_seconds']:.0f} s)")
    atomic(OUT / f'{stem}.json', res)
    log('GATE B: ByT5 sanity order')
    device = B.setup_device()
    model, tok, info = B.load_model(device, B.DTYPE)
    res['model'] = info
    log(f"  model {info}")
    res['gate_B'] = B.gate_sanity(model, tok, device, n_per=2 if SMOKE else 5, log=log)
    res['memory'] = B.mem_snapshot()
    res['runtime_s'] = time.time() - t0
    atomic(OUT / f'{stem}.json', res)
    log(f"runtime {res['runtime_s']:.0f} s; memory {res['memory']}")


if __name__ == '__main__':
    main()
