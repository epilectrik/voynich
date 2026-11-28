#!/usr/bin/env python3
"""PHASE_785 run script.

  python run785.py --checksums   write results/input_checksums.json (before the lock commit)
  python run785.py               the one locked run: verifies the lock tag, the checksums and a clean script tree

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
import zl785 as z  # noqa: E402

TAG = 'phase785-lock'
SEED = 7852
LOCKED = ['PRE_REGISTRATION.md', 'scripts/zl785.py', 'scripts/cal785.py', 'scripts/run785.py',
          'results/cal785.json', 'results/cal785_log.txt']
BON, LIL, BIR = 'Bonatti_Augsburg_1491_Ratdolt', 'Lilly_London_1647', 'alBiruni_1029_Wright1934'
DESCRIPTIVE = {'masc_fem@Bonatti': ('masculine_feminine', BON), 'masc_fem@Lilly': ('masculine_feminine', LIL),
               'masc_fem@alBiruni': ('masculine_feminine', BIR), 'light_dark@Bonatti': ('light_dark_smoky_void', BON),
               'light_dark@Lilly': ('light_dark_smoky_void', LIL), 'faces@Lilly': ('faces_decans', LIL),
               'pitted@Alcabitius': ('pitted', z.ALC), 'azemena@Alcabitius': ('azemena', z.ALC),
               'fortune@Alcabitius': ('increasing_fortune', z.ALC)}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def checksums():
    return {'ZL_official.txt': sha(z.ZL), 'degree_tables.json': sha(z.TABLES),
            'dia783.py': sha(z.d783.__file__), **{f: sha(PHASE / f) for f in LOCKED}}


def git(*args):
    return subprocess.run(['git', *args], cwd=z.ROOT, capture_output=True, text=True).stdout.strip()


def verify_lock(log):
    rel = PHASE.relative_to(z.ROOT).as_posix()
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


def main():
    if '--checksums' in sys.argv:
        (PHASE / 'results').mkdir(exist_ok=True)
        (PHASE / 'results/input_checksums.json').write_text(json.dumps(checksums(), indent=1))
        print('checksums written')
        return
    out = PHASE / 'results'
    lines = []

    def log(s):
        print(s, flush=True)
        lines.append(s)
        (out / 'run_log.txt').write_text('\n'.join(lines) + '\n')

    t0 = time.time()
    verify_lock(log)
    rng = np.random.default_rng(SEED)
    slots = z.load_slots()
    forms = {i: s['form'] for i, s in enumerate(slots) if s['readable']}
    log(f'slots {len(slots)}, readable {len(forms)}')
    tables = z.load_tables()
    res = z.full_test(z.Design(slots, tables), forms, rng)
    log(f'OMNIBUS p {res["p_omnibus"]:.5f}   VERDICT: {res["verdict"]}   best test {res["best_test"]}')
    for t in res['tests']:
        log(f'   {t["table"]:11s} {t["type"]:6s} p {t["p"]:.5f}  z {t["z_best"]:+.2f}  D {t["D_best"]:+.4f} '
            f'(null mean {t["D_null_mean"]:+.4f})  convention {"/".join(t["best_convention"])}')
    if res['guard']:
        log('   guard (sign left out: omnibus p): ' + ', '.join(f'{s} {p:.4f}' for s, p in res['guard'].items()))
    result = {'confirmatory': res, 'descriptive': {}}

    # descriptive: other sources and the sparse tables, one table at a time
    for name, spec in DESCRIPTIVE.items():
        try:
            tab = z.load_tables({name: spec})
        except AssertionError:
            log(f'descriptive {name}: table has undetermined degrees in the ten signs; skipped')
            continue
        tests = [(name, 'cross')] if name.startswith('faces') else [(name, 'within'), (name, 'cross')]
        r = z.full_test(z.Design(slots, tab, tests), forms, rng, guard=False)
        result['descriptive'][name] = r
        log(f'descriptive {name}: ' + '  '.join(f'{t["type"]} p {t["p"]:.4f} (D {t["D_best"]:+.4f})'
                                                for t in r['tests']))
    # descriptive: N2 normalisation
    n1 = z.d783.n1
    z.d783.n1 = z.d783.n2
    try:
        r = z.full_test(z.Design(slots, tables), forms, rng, guard=False)
    finally:
        z.d783.n1 = n1
    result['descriptive']['N2'] = r
    log(f'descriptive N2: omnibus p {r["p_omnibus"]:.5f}; ' + ' '.join(f'{t["p"]:.3f}' for t in r['tests']))
    result.update({'seed': SEED, 'nperm': z.NPERM, 'runtime_s': time.time() - t0})
    (out / 'phase785_results.json').write_text(json.dumps(result, indent=1))
    log(f'done [{time.time() - t0:.0f}s]')


if __name__ == '__main__':
    main()
