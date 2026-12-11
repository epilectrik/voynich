#!/usr/bin/env python3
"""PHASE_812 locked run (PRE_REGISTRATION.md section 5). Run once, after the tag phase812-lock.

For each ensemble: R members generated on Currier B's H-track skeleton, each measured under PHASE_811's null N (and
N_B4) with NNULL draws, in two codings (FK primary, R15 record). Currier B on the same skeleton is measured with the
same NNULL (the placement reference) and with NREF draws (record). Labels, qualifiers and the pipeline check are
computed by lsq812.ensemble_label; everything is written to results/.

Smoke mode (environment PHASE812_SMOKE=1; audit D9): SMOKE_R members per ensemble, every member SCRAMBLED (line order
shuffled inside each paragraph) before measurement, every task run twice to check that a seed gives the same member
in different workers; output to results/audit/smoke_run812*. No real member statistic is produced in smoke mode.
Nothing runs at import.
"""
import hashlib
import json
import os
import subprocess
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lsq812 as S  # noqa: E402

PHD = S.HERE.parent
SEED = 812
R = 1000
NNULL = 500
NREF = 5000
WORKERS = 6
SMOKE = os.environ.get('PHASE812_SMOKE') == '1'
SMOKE_R = 12
OUT = PHD / 'results' / ('audit' if SMOKE else '')
STEM = 'smoke_run812' if SMOKE else 'run812'
CHECKSUMS = PHD / 'results' / 'input_checksums812.json'
_G = {}


def input_files():
    """Every file the run reads code or parameters from (audit D8)."""
    P = S.PH
    fs = [S.HERE / 'lsq812.py', Path(__file__).resolve(), S.ROOT / 'scripts' / 'voynich.py', S.L6.HFILE]
    for d in (P / 'PHASE_811_LINE_START_SEQUENCE' / 'scripts', P / 'PHASE_786_LINE_START_AVOIDANCE' / 'scripts',
              P / 'PHASE_788_LINE_START_POSITION' / 'scripts', P / 'PHASE_757_NAIBBE_RIVAL_PANEL' / 'scripts',
              P / 'PHASE_778_GRILLE_RIVAL_PANEL' / 'scripts', P / 'PHASE_779_MINIMAL_DEVICE' / 'scripts'):
        fs += sorted(d.glob('*.py'))
    fs += [P / 'PHASE_778_GRILLE_RIVAL_PANEL' / 'results' / 'fit778.json',
           P / 'PHASE_778_GRILLE_RIVAL_PANEL' / 'results' / 'variant_bands778.json',
           P / 'PHASE_779_MINIMAL_DEVICE' / 'results' / 'fidelity779.json',
           P / 'SELF_CITATION_HEAD_TO_HEAD' / 'results' / 'p1_generator_fit.json',
           S.ROOT / 'external' / 'naibbe-cipher' / 'naibbe.py', S.ROOT / 'external' / 'naibbe-cipher' / 'naibbe_v2.py',
           S.ROOT / 'external' / 'naibbe-cipher' / 'references' / 'naibbe_tables.csv',
           S.ROOT / 'sources' / 'codicillus' / 'codicillus_complete_latin.txt']
    return [f.resolve() for f in fs]


def checksums():
    return {str(f.relative_to(S.ROOT.resolve())).replace('\\', '/'): hashlib.sha256(f.read_bytes()).hexdigest()
            for f in input_files()}


def provenance():
    git = lambda *a: subprocess.run(['git', *a], cwd=S.HERE, capture_output=True, text=True).stdout.strip()  # noqa: E731
    cs = checksums()
    locked = json.loads(CHECKSUMS.read_text(encoding='utf-8')) if CHECKSUMS.exists() else {}
    changed = sorted(k for k in set(cs) | set(locked) if cs.get(k) != locked.get(k))
    return {'git_head': git('rev-parse', 'HEAD'), 'lock_tag': git('rev-parse', 'phase812-lock^{commit}'),
            'root_resolved': str(S.ROOT.resolve()), 'checksums': cs, 'changed_since_lock_checksums': changed}


def _init(sk, merged):
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    _G['sk'], _G['merged'] = sk, merged


def gen_seed(e, m):
    return 812_000_000 + 10_000 * e + m


def one(task):
    e, m, rep = task
    name = S.ENSEMBLES[e]
    t0 = time.time()
    row = {'e': e, 'm': m, 'rep': rep, 'pid': os.getpid()}
    try:
        lines = S.raw_member(_G['sk'], name, gen_seed(e, m))
        row['hash'] = S.lines_hash(lines)
        ps = S.paragraphs(_G['sk'], lines, _G['merged'])
        if SMOKE:
            ps = S.K.scramble(ps, np.random.default_rng([SEED, e, m, 7]))
        r, status = S.measure_retry(ps, [SEED, e, m], NNULL)
    except Exception as err:                        # recorded, counted against the ensemble (audit D9)
        row.update({'status': f'error: {type(err).__name__}: {err}', 'sec': time.time() - t0})
        return row
    row['status'] = status
    if r is not None:
        row['z'] = {k: r[k]['z'] for k in S.STATS if k in r}
        row['z'].update({f'{k}_EX': r[k]['excess'] for k in ('G2_FK', 'ASYM_FK', 'G2_R15', 'ASYM_R15')})   # guard
        row['excess'] = {k: r[k]['excess'] for k in ('G2_FK', 'ASYM_FK', 'G2_R15', 'ASYM_R15')}
        row['meta'] = {k: v for k, v in r['meta'].items() if k != 'labels_FK'}
        row['labels_FK'] = r['meta']['labels_FK']
        if 'B4_skipped' in r:
            row['B4_skipped'] = r['B4_skipped']
    row['sec'] = time.time() - t0
    return row


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    fh = open(OUT / f'{STEM}_log.txt', 'w', encoding='utf-8')

    def log(msg):
        print(msg, flush=True)
        fh.write(msg + '\n')
        fh.flush()
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    nm = SMOKE_R if SMOKE else R
    res = {'R': nm, 'nnull': NNULL, 'nref': NREF, 'seed': SEED, 'smoke': SMOKE, 'provenance': provenance()}
    pv = res['provenance']
    if not SMOKE and not os.environ.get('ALLOW_UNLOCKED'):
        if not pv['lock_tag']:
            raise SystemExit('tag phase812-lock not found: the locked run needs the lock')
        if pv['changed_since_lock_checksums']:
            raise SystemExit(f'input files differ from the lock checksums: {pv["changed_since_lock_checksums"]}')
    t0 = time.time()
    sk = S.skeleton()
    merged = S.merged_flags(sk)
    pB = S.paragraphs(sk, sk['lines'], merged)
    bref = S.measure(pB, np.random.default_rng([SEED, 99, 0]), NNULL)
    res['B'] = {'placement_reference_nnull': bref}
    if not SMOKE:
        res['B']['record_nref'] = S.measure(pB, np.random.default_rng([SEED, 99, 1]), NREF)
    log(f'B (H skeleton): interiors {bref["meta"]["interiors"]}, pairs {bref["meta"]["pairs"]}, K FK {bref["meta"]["K_FK"]}'
        f', K R15 {bref["meta"]["K_R15"]}' + ('' if SMOKE else
        f'; reference z G2 {bref["G2_FK"]["z"]:+.2f}, ASYM {bref["ASYM_FK"]["z"]:+.2f}'))
    (OUT / f'{STEM}.json').write_text(json.dumps(res, indent=1), encoding='utf-8')
    reps = (0, 1) if SMOKE else (0,)
    tasks = [(e, m, rep) for rep in reps for e in range(len(S.ENSEMBLES)) for m in range(nm)]
    rows = []
    with Pool(WORKERS, initializer=_init, initargs=(sk, merged)) as pool:
        for r in pool.imap_unordered(one, tasks, chunksize=5):
            rows.append(r)
            if len(rows) % 500 == 0:
                log(f'  {len(rows)} of {len(tasks)} members ({time.time() - t0:.0f} s)')
                (OUT / f'{STEM}_members.json').write_text(json.dumps(rows), encoding='utf-8')
    (OUT / f'{STEM}_members.json').write_text(json.dumps(rows), encoding='utf-8')
    if SMOKE:
        h = {}
        for r in rows:
            h.setdefault((r['e'], r['m']), []).append((r.get('hash'), r['pid']))
        same = sum(len({x[0] for x in v}) == 1 for v in h.values())
        cross = sum(len({x[1] for x in v}) > 1 for v in h.values())
        log(f'determinism: {same} of {len(h)} (ensemble, member) pairs give the same member twice; {cross} pairs ran '
            f'in two different workers')
    res['ensembles'] = {}
    for e, name in enumerate(S.ENSEMBLES):
        mine = [r for r in rows if r['e'] == e and r['rep'] == 0]
        zrows = [r.get('z') for r in mine]
        lab = S.ensemble_label(bref, zrows, nm)
        st = {}
        for r in mine:
            k = r['status'].split(':')[0]
            st[k] = st.get(k, 0) + 1
        ok = [r for r in mine if r.get('z')]
        med = {k: float(np.median([r['z'][k] for r in ok])) if ok else float('nan') for k in ('G2_FK', 'ASYM_FK')}
        pipeline = (name in S.NULL_LIKE and any(abs(v) > 2 for v in med.values()))
        info = {'description': S.LABEL[name], **lab, 'status_counts': st,
                'pipeline_check': ('NOT NULL-LIKE: member median |z| > 2, contrary to the mechanics (section 5)'
                                   if pipeline else ('pass' if name in S.NULL_LIKE else 'not a null-like ensemble')),
                'B4_skipped': sum('B4_skipped' in r for r in mine),
                'SAME_RATIO': S.place(bref['meta']['SAME_RATIO'], [r['meta']['SAME_RATIO'] for r in ok]),
                'K_R15_range': [min(r['meta']['K_R15'] for r in ok), max(r['meta']['K_R15'] for r in ok)] if ok else None,
                'pairs_range': [min(r['meta']['pairs'] for r in ok), max(r['meta']['pairs'] for r in ok)] if ok else None,
                'unreadable_starts': sorted({r['meta']['unreadable_starts'] for r in ok}),
                'excess_median': {k: float(np.median([r['excess'][k] for r in ok])) if ok else None
                                  for k in ('G2_FK', 'ASYM_FK', 'G2_R15', 'ASYM_R15')},
                'sec_median': float(np.median([r['sec'] for r in mine])) if mine else None}
        res['ensembles'][name] = info
        log(f'== {name} [{S.LABEL[name]}]')
        if SMOKE:
            log(f'   SCRAMBLED members: status {st}; median z G2 {med["G2_FK"]:+.2f}, ASYM {med["ASYM_FK"]:+.2f}; '
                f'K R15 {info["K_R15_range"]}; pairs {info["pairs_range"]}; unreadable {info["unreadable_starts"]}; '
                f'{info["sec_median"]:.1f} s per member')
            continue
        log(f'   LABEL {lab["label"]} {lab["direction"]}  | FK {lab["FK"]}, R15 {lab["R15"]}; status {st}; '
            f'pipeline check: {info["pipeline_check"]}; N_B4 skipped {info["B4_skipped"]}')
        for k in S.STATS:
            p = lab['placement'].get(k)
            if not p or not p.get('R'):
                continue
            log(f'   {k:<11s} B z {p["B"]:+6.2f} | members median {p["median"]:+6.2f} [q05 {p["q05"]:+6.2f}, q95 '
                f'{p["q95"]:+6.2f}] range [{p["min"]:+6.2f}, {p["max"]:+6.2f}] | n>=B {p["n_ge_B"]:4d}, n<=B '
                f'{p["n_le_B"]:4d}, p2 {p["p_two_sided"]:.4f}')
        log(f'   qualifiers (read only for REPRODUCED or TAIL): {lab["qualifiers"]}')
        s = info['SAME_RATIO']
        log(f'   SAME_RATIO B {s["B"]:.3f} | members median {s["median"]:.3f} [{s["min"]:.3f}, {s["max"]:.3f}], '
            f'n<=B {s["n_le_B"]}; excess medians {info["excess_median"]}')
        (OUT / f'{STEM}.json').write_text(json.dumps(res, indent=1), encoding='utf-8')
    (OUT / f'{STEM}.json').write_text(json.dumps(res, indent=1), encoding='utf-8')
    log(f'runtime {time.time() - t0:.0f} s')
    fh.close()


if __name__ == '__main__':
    main()
