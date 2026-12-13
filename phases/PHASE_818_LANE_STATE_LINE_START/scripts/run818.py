#!/usr/bin/env python3
"""PHASE_818 locked run (PRE_REGISTRATION.md): Currier B scored once.

Confirmatory (ZL B, body pairs): SW against the CPT, one-sided, R 10,000; call DETECTED iff p <= ALPHA.
Locked descriptives (no call): switch direction (q -> c, c -> q); the omnibus G2 of X x S(N+1) (palettes inflate it);
PHASE_811's interior pairs; the H transcription; the q -> ch/sh start cell split by X; the within-line control (switch
against the FIRST lane word after word 1 in lines with at least two, beside the last); strata with line-length bins;
the within-line yardstick.
Lock checks: tag phase818-lock, results/input_checksums818.json unchanged. --write-checksums writes them. Any
non-empty PHASE818_SMOKE scores a within-paragraph body shuffle of B (control_palette) instead of B and skips nothing.
Writes results/run818.json (after the call, and again at the end) and results/run818_log.txt.
"""
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
PHD = HERE.parent
ROOT = PHD.parents[1]
OUT = PHD / 'results'
import lane818 as LN  # noqa: E402

ALPHA = 0.01
R_B, R_DESC = 10_000, 4_000
SEED = 818_818
LOCK_TAG = 'phase818-lock'
CHECKSUMS = OUT / 'input_checksums818.json'
SMOKE = bool(os.environ.get('PHASE818_SMOKE'))


def git(*a):
    try:
        return subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    except Exception:
        return None


def inputs():
    fs = sorted(HERE.glob('*.py')) + [PHD / 'PRE_REGISTRATION.md', OUT / 'cal818.json', LN.L6.ZL, LN.L6.HFILE]
    fs += [Path(m.__file__).resolve() for m in list(sys.modules.values())
           if getattr(m, '__file__', None) and 'phases' in str(Path(m.__file__).resolve())]
    return sorted({Path(f).resolve() for f in fs})


def rel(p):
    return str(Path(p).resolve().relative_to(ROOT.resolve())).replace('\\', '/')


def checksums():
    return {rel(p): hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in inputs()}


def atomic(path, obj):
    tmp = path.with_name(path.name + '.tmp')
    tmp.write_text(json.dumps(obj, indent=1, default=float), encoding='utf-8')
    os.replace(tmp, path)


def main():
    if '--write-checksums' in sys.argv:
        CHECKSUMS.write_text(json.dumps(checksums(), indent=1), encoding='utf-8')
        print(f'wrote {CHECKSUMS}')
        return
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    stem = 'run818' + ('_smoke' if SMOKE else '')
    if not SMOKE and ((OUT / f'{stem}.json').exists() or (OUT / f'{stem}_log.txt').exists()):
        raise SystemExit('the locked run exists: it is run once')
    cur = checksums()
    prov = {'git_head': git('rev-parse', 'HEAD'), 'lock_tag': git('rev-parse', f'{LOCK_TAG}^{{commit}}'),
            'checksums': cur}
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
    fh = open(OUT / f'{stem}_log.txt', 'w', encoding='utf-8')

    def log(s):
        print(s, flush=True)
        fh.write(s + '\n')
        fh.flush()
    t0 = time.time()
    rng = np.random.default_rng(SEED)
    zl, h = LN.L6.load_zl(), LN.L6.load_h()
    if SMOKE:
        zl = LN.control_palette(zl, 'B', np.random.default_rng(SEED + 1))
        h = LN.control_palette(h, 'B', np.random.default_rng(SEED + 2))
    A = LN.arrays(LN.body_pairs(zl, 'B'))
    res = {'smoke': SMOKE, 'alpha': ALPHA, 'R': R_B, 'seed': SEED, 'provenance': prov,
           'data': {'pairs': A['n_pairs'], 'X_defined': int((A['X'] >= 0).sum()),
                    'eligible': int(((A['X'] >= 0) & (A['Y'] >= 0)).sum()), 'strata': int(A['stratum'].max() + 1)}}
    log(f"{'SMOKE (within-paragraph body shuffle)' if SMOKE else 'ZL Currier B'} body pairs: {res['data']}")
    e = LN.evaluate(A, rng, R=R_B)
    res['primary'] = e
    res['call'] = 'DETECTED' if e['p_one_sided'] <= ALPHA else 'NOT DETECTED'
    log(f"SW {e['SW']} of {e['n_eligible']} (share {e['share']:.3f}; null {e['null_share']:.3f}); excess "
        f"{e['excess_points']:+.2f} points; z {e['z']:+.2f}; p (one-sided) {e['p_one_sided']:.4f} -> {res['call']}")
    atomic(OUT / f'{stem}.json', res)
    log(f"direction (descriptive): {e['dir']}")
    log(f"omnibus X x S(N+1) (descriptive; palettes inflate it): {e['omni']}")
    Ai = LN.arrays(LN.body_pairs(zl, 'B', interior_only=True))
    res['interior811'] = LN.evaluate(Ai, rng, R=R_DESC, descriptive=False)
    log(f"PHASE_811 interior pairs (descriptive): {res['interior811']}")
    Ah = LN.arrays(LN.body_pairs(h, 'B'))
    res['H'] = LN.evaluate(Ah, rng, R=R_DESC, descriptive=False)
    log(f"H transcription (descriptive): {res['H']}")
    q = np.array([s == 'q' for s in A['S_lab']])
    chsh = np.array([s in ('ch', 'sh') for s in A['S1_lab']])
    cell = q & chsh
    res['q_to_chsh_cell'] = {'pairs': int(cell.sum()), 'X_q': int((cell & (A['X'] == 0)).sum()),
                             'X_c': int((cell & (A['X'] == 1)).sum()), 'X_none': int((cell & (A['X'] < 0)).sum()),
                             'lines_starting_q_with_X_q': int((q & (A['X'] == 0)).sum()),
                             'lines_starting_q_with_X_c': int((q & (A['X'] == 1)).sum())}
    log(f"q -> ch/sh start cell split by X (descriptive): {res['q_to_chsh_cell']}")
    two = A['nlane'] >= 2
    ef = (A['Y'] >= 0) & two
    nl = int(((A['X'] != A['Y']) & ef).sum())
    nf = int(((A['X1st'] != A['Y']) & ef).sum())
    res['within_line_control'] = {'pairs': int(ef.sum()), 'switch_vs_last': nl, 'switch_vs_first': nf,
                                  'difference': nl - nf}
    log(f"within-line control (lines with >= 2 lane words after word 1; descriptive): {res['within_line_control']}")
    Lb = np.digitize(A['L'], [7, 9, 11])
    Al = dict(A)
    Al['stratum'] = np.unique(A['stratum'] * 4 + Lb, return_inverse=True)[1]
    res['length_strata'] = LN.evaluate(Al, rng, R=R_DESC, descriptive=False)
    log(f"strata with line-length bins (descriptive): {res['length_strata']}")
    res['yardstick'] = LN.within_line_switch(zl, 'B', rng)
    log(f"within-line yardstick (descriptive): {res['yardstick']}")
    res['runtime_s'] = time.time() - t0
    atomic(OUT / f'{stem}.json', res)
    log(f"runtime {res['runtime_s']:.0f} s")


if __name__ == '__main__':
    main()
