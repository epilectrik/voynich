#!/usr/bin/env python3
"""PHASE_783 run script (v2).

  python run783.py --checksums   write results/input_checksums.json (before the lock commit)
  python run783.py --dry         planted and structured-null sets through every path (no real label is compared)
  python run783.py               the one locked run: verifies the lock tag, the checksums and a clean script tree

Nothing happens on import.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PHASE = HERE.parent
sys.path.insert(0, str(HERE))
import dia783 as d  # noqa: E402

TAG = 'phase783-lock'
SEED = 7832
LOCKED = ['PRE_REGISTRATION.md', 'scripts/dia783.py', 'scripts/cal783.py', 'scripts/run783.py',
          'results/cal783.json', 'scripts/cal783_ext.py', 'results/cal783_ext.json', 'results/cal783_log.txt']


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def checksums():
    return {'ZL_official.txt': sha(d.ZL), **{f: sha(PHASE / f) for f in LOCKED}}


def git(*args):
    return subprocess.run(['git', *args], cwd=d.ROOT, capture_output=True, text=True).stdout.strip()


def verify_lock(log):
    rel = PHASE.relative_to(d.ROOT).as_posix()
    assert git('tag', '-l', TAG) == TAG, f'tag {TAG} missing'
    for f in LOCKED + ['results/input_checksums.json']:
        assert git('ls-tree', TAG, f'{rel}/{f}'), f'{f} not in {TAG}'
        assert git('diff', '--stat', TAG, '--', f'{rel}/{f}') == '', f'{f} differs from {TAG}'
    untracked = git('ls-files', '--others', '--exclude-standard', f'{rel}/scripts')
    assert untracked == '', f'untracked scripts: {untracked}'
    want = json.loads((PHASE / 'results/input_checksums.json').read_text())
    have = checksums()
    for k, v in want.items():
        assert have[k] == v, f'checksum mismatch: {k}'
    log(f'lock verified: tag {TAG} = {git("rev-parse", TAG)}')


def analyse(families, rng, log):
    res, verdicts = {}, {}
    for fam, sets in families.items():
        r = d.family_test(sets, rng, want_detail=True)
        v, guarded, fired = d.verdict(r)
        if fam == 'K8' and v == d.NOTDET:
            v = 'NOT DETECTED (unpowered)'
        res[fam], verdicts[fam] = r, {'verdict': v, 'guarded': guarded, 'fired': fired}
        log(f'{fam}: minP {r["minP"]:.5f} (guard {r["minP_guard"]:.5f})  Fisher {r["Fisher"]:.5f} '
            f'(guard {r["Fisher_guard"]:.5f})  best pair {r["best_pair"]} p {r["best_pair_p"]:.5f}')
        for p in r['pairs']:
            log(f'   {"" if p["confirmatory"] else "[same page, descriptive] "}{p["pair"][0]} + {p["pair"][1]}: '
                f'T {p["T"]:.2f} (null mean {p["null_mean_T"]:.2f}, q99 {p["null_q99_T"]:.2f}) p {p["p_T"]:.5f}; '
                f'To {p["To"]:.2f} p {p["p_To"]:.5f}; {p["alignment"]["kind"]} {p["alignment"]["shift"]}; '
                f'identical {p["n_identical"]}, one-off {p["n_one_off"]}; order-free {p["unordered_max_score"]:.2f}')
        log(f'{fam} VERDICT: {v}  fired {fired}  guarded {guarded}')
    desc = {}
    for nm in ('N0', 'N2'):
        desc[nm] = {fam: d.family_test(sets, rng, norm=d.NORMS[nm]) for fam, sets in families.items()}
        for fam, r in desc[nm].items():
            log(f'descriptive {nm} {fam}: minP {r["minP"]:.5f}  Fisher {r["Fisher"]:.5f}')
    return {'verdicts': verdicts, 'families': res, 'descriptive': desc}


def main():
    dry = '--dry' in sys.argv
    if '--checksums' in sys.argv:
        (PHASE / 'results/input_checksums.json').write_text(json.dumps(checksums(), indent=1))
        print('checksums written')
        return
    out = PHASE / ('results/dryrun' if dry else 'results')
    out.mkdir(parents=True, exist_ok=True)
    lines = []

    def log(s):
        print(s, flush=True)
        lines.append(s)
        (out / 'run_log.txt').write_text('\n'.join(lines) + '\n')

    t0 = time.time()
    rng = np.random.default_rng(SEED + (2 if dry else 0))
    real = {fam: d.load_family(fam) for fam in d.FAMILIES}
    if dry:
        pool = d.zodiac_pool()
        name_pool = sorted({w for w in pool if len(d.units(w)) >= 4})
        sizes = {fam: {n: [len(it) for it in items] for n, items in real[fam].items()} for fam in real}
        result = {'dry': True, 'cases': {}}
        for label, m12, m8, kw in (('plant', 'pair', 'all', {'phi': 0.67, 'lam': 1.0}), ('periodic', 'periodic',
                                   'periodic', {}), ('start', 'start', 'start', {}),
                                   ('drift_B', 'drift', 'drift', {'texts': d.b_paragraph_text()})):
            log(f'DRY RUN case {label}: synthetic sets, real item sizes only. No real label is compared.')
            fams = {'K12': d.simulate(sizes['K12'], pool, name_pool, rng, m12, **kw)[0],
                    'K8': d.simulate(sizes['K8'], pool, name_pool, rng, m8, **kw)[0]}
            result['cases'][label] = analyse(fams, rng, log)
    else:
        verify_lock(log)
        result = analyse(real, rng, log)
        result['dry'] = False
    result.update({'seed': SEED, 'R': d.R_REF, 'J': d.J_REF, 'runtime_s': time.time() - t0})
    (out / 'phase783_results.json').write_text(json.dumps(result, indent=1))
    log(f'done [{time.time() - t0:.0f}s]')


if __name__ == '__main__':
    main()
