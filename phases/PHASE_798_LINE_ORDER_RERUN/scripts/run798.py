# -*- coding: utf-8 -*-
"""PHASE_798 v2: re-run registered scripts with line order corrected (zero-padded line ids), same code, same data.

Arms (each in a detached git worktree at the script's commit; transcript is the same blob at every commit):
  A  transcript as is (registered order); must reproduce the registered values.
  C  every line_number prefixed with '0' ('1'->'01', '10'->'010', '9a'->'09a'): text order UNCHANGED, every id string
     changed. A-vs-C differences expose padding side effects (string comparisons, hashing); fields that differ are
     NOT EVALUABLE in arm B. Run before the lock.
  B  line_number zero-padded to two digits ('1'->'01', '9a'->'09a'): text order == (number, letter) order. Run after
     the lock.

Usage:
  python run798.py --check             padding checks (B and C), target list
  python run798.py --dry STEM          one target, arm A only, into results/dryrun/
  python run798.py --pre               arms A and C for every target, into results/runs/ (before the lock)
  python run798.py --locked            arm B for every target, into results/runs/ (after the lock)

Mechanics: sitecustomize seeds random / legacy numpy.random to 0 and logs every opened file (audit hook) to the
arm's openlog; PYTHONHASHSEED=0; Idle priority; sequential; waits while free memory < 4.6 GB. Chained producers
(C1400's P510 labels) run before the target in the same arm and worktree with no reset in between. Output capture:
every file whose mtime is after the post-prepare timestamp. Arms B and C use the cwd under which arm A succeeded.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import time
from collections import defaultdict
from pathlib import Path

import psutil

ROOT = Path(__file__).resolve().parents[3]
PH = Path(__file__).resolve().parents[1]
WT_BASE = Path(os.environ.get('WT798', str(Path(os.environ.get('TEMP', 'C:/Temp')) / 'wt798')))
DATA = 'data/transcriptions/interlinear_full_words.txt'
OLD_ROOT = 'C:/git/voynich'
TIMEOUT_S = 3600
MIN_FREE_MB = 4600

P510 = 'phases/PARAGRAPH_PROGRAM_TYPING/scripts/paragraph_program_typing.py'
TARGETS = [  # (rows, script, commit)
    (['C963'], 'phases/LINE_CONTROL_BLOCK_GRAMMAR/scripts/08_paragraph_line_progression.py', '58a13b4c'),
    (['C963'], 'phases/PARAGRAPH_STATE_COLLAPSE/scripts/01_vocabulary_entropy_collapse.py', '2600640b'),
    (['C963'], 'phases/PARAGRAPH_STATE_COLLAPSE/scripts/03_suffix_entropy_collapse.py', '2600640b'),
    (['C1393'], 'phases/GLOSS_PREDICTION_TESTS/scripts/terminal_head_carryover.py', '0b87a4ed'),
    (['C1396'], 'phases/PREP_PREFIX_PROFILING/scripts/prep_prefix_profiling.py', '8d6fff2c'),
    (['C1375'], 'phases/HEBREW_CIPHER_CROSS_VALIDATION/scripts/hebrew_cipher_cross_validation.py', 'e7675910'),
    (['C1031'], 'phases/FL_CROSS_LINE_CONTINUITY/scripts/fl_cross_line.py', '47b1a719'),
    (['C1206'], 'phases/I_ATOM_CHARACTERIZATION/scripts/i_atom_test.py', '7632de67'),
    (['C1342', 'C1343', 'C1344', 'C1345', 'C1346'], 'phases/SUFFIX_MODE_CONTEXT/scripts/suffix_mode_context.py',
     '21d488dc'),
    (['C1338', 'C1339', 'C1340', 'C1341'], 'phases/SUFFIX_MODE_ASSIGNMENT/scripts/suffix_mode_assignment.py',
     '21d488dc'),
    (['C1402', 'C1403'], 'phases/STATE_C_CONVERGENCE_REVISIT/scripts/state_c_revisit.py', '11a2a3e0'),
    (['C1212'], 'phases/CROSS_TOKEN_CHAINING/scripts/chaining_test.py', '4ee639d5'),
    (['C1120', 'C1121'], 'phases/LIFECYCLE_DOMAIN_TEST/scripts/lifecycle_domain_test.py', 'fe940d58'),
    (['C1398'], P510, '402c5df9'),
    (['C1200'], 'phases/ATOM_EXTENSIBILITY/scripts/order_carryover_test.py', '6c7f043b'),
    (['C690', 'C691'], 'phases/A_RECORD_B_FILTERING/scripts/instance_trace_analysis.py', 'd51d6942'),
    (['C1400'], 'phases/PARAGRAPH_STATE_DEPENDENT_ORDERING/scripts/state_dependent_ordering.py', '639a025f'),
    (['C1400'], 'phases/PARAGRAPH_STATE_DEPENDENT_ORDERING/scripts/thermal_disambiguation.py', '639a025f'),
    (['C894'], 'phases/BRUNSCHWIG_CLOSED_LOOP_DIMENSIONS/scripts/c894_reverification.py', '76eaf155'),
    (['C833'], 'phases/A_RECORD_B_ROUTING_TOPOLOGY/scripts/t13_ri_position.py', 'd51d6942'),
    (['C1387'], 'phases/R_ATOM_SEMANTIC_DEEP_DIVE/scripts/p_r10_cycling_correlation.py', '0b87a4ed'),
]
CHAIN = {  # target -> producers run first, same arm, same worktree, no reset in between (audit edit 1)
    'phases/PARAGRAPH_STATE_DEPENDENT_ORDERING/scripts/state_dependent_ordering.py': [P510],
    'phases/PARAGRAPH_STATE_DEPENDENT_ORDERING/scripts/thermal_disambiguation.py': [P510],
}
SITE = r'''
import random, sys, os, atexit
random.seed(0)
try:
    import numpy as _np
    _np.random.seed(0)
except Exception:
    pass
_P, _busy = [], [False]
def _h(ev, a):
    if ev == 'open' and not _busy[0] and a and isinstance(a[0], (str, bytes, os.PathLike)):
        try:
            _P.append(os.path.abspath(os.fsdecode(a[0])))
        except Exception:
            pass
sys.addaudithook(_h)
@atexit.register
def _dump():
    _busy[0] = True
    p = os.environ.get('OPENLOG798')
    if p:
        with open(p, 'a', encoding='utf-8') as fh:
            fh.write('\n'.join(sorted(set(_P))) + '\n')
'''


# ------------------------------------------------------------------------------------------------ id transforms
def transform_bytes(raw, arm):
    lines = raw.split(b'\n')
    cols = lines[0].rstrip(b'\r').split(b'\t')
    idx = cols.index(b'"line_number"')
    if arm == 'A':
        return raw, idx
    out = [lines[0]]
    for ln in lines[1:]:
        cr = ln.endswith(b'\r')
        body = ln[:-1] if cr else ln
        if body:
            f = body.split(b'\t')
            m = re.match(rb'^"(\d+)([A-Za-z]*)"$', f[idx])
            if m:
                if arm == 'B':
                    f[idx] = b'"%02d%s"' % (int(m.group(1)), m.group(2))
                else:  # C: prefix '0', order unchanged
                    f[idx] = b'"0%s%s"' % (m.group(1), m.group(2))
            body = b'\t'.join(f)
        out.append(body + (b'\r' if cr else b''))
    return b'\n'.join(out), idx


def numeric_key(s):
    m = re.match(r'^(\d+)([A-Za-z]*)$', s)
    return (int(m.group(1)), m.group(2)) if m else (10 ** 6, s)


def check_transform(raw, new, idx, arm):
    a, b = raw.split(b'\n'), new.split(b'\n')
    assert len(a) == len(b), 'line count changed'
    fol = a[0].rstrip(b'\r').split(b'\t').index(b'"folio"')
    changed_other, per_folio = 0, defaultdict(set)
    for x, y in zip(a[1:], b[1:]):
        if not x.strip():
            continue
        fx, fy = x.rstrip(b'\r').split(b'\t'), y.rstrip(b'\r').split(b'\t')
        changed_other += sum(1 for j, (u, v) in enumerate(zip(fx, fy)) if j != idx and u != v)
        per_folio[fx[fol]].add((fx[idx].strip(b'"').decode(), fy[idx].strip(b'"').decode()))
    want_numeric = arm == 'B'
    bad = 0
    for pairs in per_folio.values():
        back = dict((n, o) for o, n in pairs)
        new_text_order = [back[n] for n in sorted(back)]
        target = sorted((o for o, _ in pairs), key=numeric_key) if want_numeric else sorted(o for o, _ in pairs)
        bad += new_text_order != target
    return {'arm': arm, 'changed_other_fields': changed_other, 'folios': len(per_folio),
            'folios_failing_order_target': bad}


# ------------------------------------------------------------------------------------------------ worktrees
def git(*args, cwd=ROOT):
    return subprocess.run(['git', *args], cwd=str(cwd), capture_output=True, text=True)


def make_wt(commit):
    p = WT_BASE / commit
    if p.exists():
        git('worktree', 'remove', '--force', str(p))
        shutil.rmtree(p, ignore_errors=True)
    WT_BASE.mkdir(parents=True, exist_ok=True)
    r = git('worktree', 'add', '--detach', str(p), commit)
    assert r.returncode == 0, r.stderr
    return p


def drop_wt(p):
    git('worktree', 'remove', '--force', str(p))
    shutil.rmtree(p, ignore_errors=True)
    git('worktree', 'prune')


def prepare(wt, scripts, data_bytes):
    git('checkout', '--', '.', cwd=wt)
    git('clean', '-fdx', '-e', '_site798', cwd=wt)
    site = wt / '_site798'
    site.mkdir(exist_ok=True)
    (site / 'sitecustomize.py').write_text(SITE, encoding='utf-8')
    (wt / DATA).write_bytes(data_bytes)
    patched = []
    for s in scripts:
        sp = wt / s
        src = sp.read_text(encoding='utf-8', errors='replace')
        if OLD_ROOT in src:
            sp.write_text(src.replace(OLD_ROOT, wt.as_posix()), encoding='utf-8')
            patched.append(s)
    return patched


def wait_memory():
    while psutil.virtual_memory().available // 2 ** 20 < MIN_FREE_MB:
        time.sleep(30)


def run_one(wt, script, cwd, env, outdir, tag):
    wait_memory()
    t0 = time.time()
    with open(outdir / f'{tag}_stdout.txt', 'w', encoding='utf-8') as fo, \
            open(outdir / f'{tag}_stderr.txt', 'w', encoding='utf-8') as fe:
        p = subprocess.Popen([sys.executable, str(wt / script)], cwd=str(cwd), env=env, stdout=fo, stderr=fe)
        try:
            psutil.Process(p.pid).nice(psutil.IDLE_PRIORITY_CLASS)
        except Exception:
            pass
        try:
            rc = p.wait(timeout=TIMEOUT_S)
        except subprocess.TimeoutExpired:
            p.kill()
            rc = 'timeout'
    return rc, round(time.time() - t0, 1)


def run_arm(wt, target, arm, data_bytes, outdir, cwd_choice=None):
    script = target['script']
    producers = CHAIN.get(script, [])
    res = {'arm': arm, 'producers': [], 'attempts': []}
    cwds = [cwd_choice] if cwd_choice is not None else ['.', str(Path(script).parent)]
    for cwd_rel in cwds:
        patched = prepare(wt, producers + [script], data_bytes)
        openlog = outdir / f'arm{arm}_openlog.txt'
        openlog.unlink(missing_ok=True)
        env = dict(os.environ, PYTHONHASHSEED='0', PYTHONIOENCODING='utf-8', MPLBACKEND='Agg',
                   OPENLOG798=str(openlog), PYTHONPATH=os.pathsep.join([str(wt / '_site798'), str(wt)]))
        time.sleep(2)
        t_start = time.time() - 1
        cwd = wt if cwd_rel == '.' else wt / cwd_rel
        ok = True
        res['producers'] = []
        for k, prod in enumerate(producers):
            rc, sec = run_one(wt, prod, cwd if cwd_rel == '.' else (wt / prod).parent, env, outdir,
                              f'arm{arm}_producer{k}')
            res['producers'].append({'script': prod, 'rc': rc, 'seconds': sec})
            ok = ok and rc == 0
        rc, sec = run_one(wt, script, cwd, env, outdir, f'arm{arm}') if ok else ('producer_failed', 0)
        res['attempts'].append({'cwd': cwd_rel, 'rc': rc, 'seconds': sec, 'patched_abs_path': patched})
        if rc == 0:
            break
    res['rc'] = res['attempts'][-1]['rc']
    res['cwd'] = res['attempts'][-1]['cwd']
    # outputs written during this arm (mtime after the post-prepare timestamp)
    changed = {ln[3:].strip().strip('"') for ln in
               git('status', '--porcelain', '--untracked-files=all', '--ignored', cwd=wt).stdout.split('\n') if ln.strip()}
    files, identical = [], []
    for dirpath, dirnames, filenames in os.walk(wt):
        dirnames[:] = [d for d in dirnames if d not in ('.git', '_site798', '__pycache__')]
        for fn in filenames:
            src = Path(dirpath) / fn
            try:
                if src.stat().st_mtime < t_start:
                    continue
            except OSError:
                continue
            rel = src.relative_to(wt).as_posix()
            if rel == DATA or rel.endswith('.pyc') or rel in producers + [script]:
                continue
            dst = outdir / f'arm{arm}' / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            files.append(rel)
            if rel not in changed:
                identical.append(rel)
    res['outputs'] = files
    res['outputs_identical_to_committed'] = identical
    # open-file gate (audit edit 3)
    opened = openlog.read_text(encoding='utf-8').split('\n') if openlog.exists() else None
    if opened is None:
        res['openlog'] = 'MISSING'
    else:
        res['openlog'] = gate(opened, wt)
    res['valid'] = (res['rc'] == 0 and isinstance(res['openlog'], dict)
                    and res['openlog']['transcript_is_worktree_copy']
                    and not res['openlog']['opened_outside_worktree_in_repo'])
    return res


def gate(opened, wt):
    """Open-file gate. Paths are compared after os.path.realpath on both sides (8.3 short names expanded)."""
    rp = lambda s: os.path.realpath(s).lower().replace('\\', '/')
    opened = [rp(o) for o in opened if o.strip()]
    wtp = rp(str(wt))
    rootp, oldp = rp(str(ROOT)), rp(OLD_ROOT)
    transcript_opens = [o for o in opened if o.endswith('interlinear_full_words.txt')]
    outside = [o for o in opened if (o.startswith(rootp + '/') or o.startswith(oldp + '/'))
               and not o.startswith(wtp + '/')]
    inputs = sorted({o for o in opened if o.startswith(wtp + '/') and '_site798' not in o
                     and '__pycache__' not in o and not o.endswith('.py')})
    return {'transcript_opens': transcript_opens,
            'transcript_is_worktree_copy': bool(transcript_opens) and all(t.startswith(wtp + '/')
                                                                          for t in transcript_opens),
            'opened_outside_worktree_in_repo': outside, 'worktree_inputs': inputs}


def regate(log_path):
    """Recompute the open-file gate for logged arms from their openlogs (used after the v2 gate fix)."""
    log = json.load(open(log_path))
    for e in log:
        outdir = Path(log_path).parent / f"{Path(e['script']).stem}__{e['commit']}"
        wt = WT_BASE / e['commit']
        for a in e['arms']:
            ol = outdir / f"arm{a['arm']}_openlog.txt"
            if ol.exists():
                a['openlog'] = gate(ol.read_text(encoding='utf-8').split('\n'), wt)
                a['valid'] = (a['rc'] == 0 and a['openlog']['transcript_is_worktree_copy']
                              and not a['openlog']['opened_outside_worktree_in_repo'])
    Path(log_path).write_text(json.dumps(log, indent=1), encoding='utf-8')
    return log


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else '--check'
    raw = (ROOT / DATA).read_bytes()
    data = {}
    checks = []
    for arm in ('A', 'B', 'C'):
        b, idx = transform_bytes(raw, arm)
        data[arm] = b
        if arm != 'A':
            chk = check_transform(raw, b, idx, arm)
            checks.append(chk)
            assert chk['changed_other_fields'] == 0 and chk['folios_failing_order_target'] == 0, chk
    print('transform checks', checks, flush=True)
    targets = [{'rows': r, 'script': s, 'commit': c} for r, s, c in TARGETS]
    for t in targets:
        assert git('cat-file', '-e', f"{t['commit']}:{t['script']}").returncode == 0, t
        for prod in CHAIN.get(t['script'], []):
            assert git('cat-file', '-e', f"{t['commit']}:{prod}").returncode == 0, (t, prod)
    if mode == '--check':
        (PH / 'results').mkdir(parents=True, exist_ok=True)
        (PH / 'results' / 'check798.json').write_text(json.dumps({'transform': checks, 'targets': targets}, indent=1),
                                                       encoding='utf-8')
        print(len(targets), 'targets ok', flush=True)
        return
    if mode == '--regate':
        log = regate(PH / 'results' / 'runs' / 'run798_log.json')
        for e in log:
            print(e['rows'], Path(e['script']).name, [(a['arm'], a.get('valid')) for a in e['arms']], flush=True)
        return
    if mode == '--dry':
        targets = [t for t in targets if Path(t['script']).stem == sys.argv[2]]
        base, arms = PH / 'results' / 'dryrun', ('A',)
    elif mode == '--pre':
        base, arms = PH / 'results' / 'runs', ('A', 'C')
    elif mode == '--locked':
        base, arms = PH / 'results' / 'runs', ('B',)
    else:
        raise SystemExit('unknown mode')
    base.mkdir(parents=True, exist_ok=True)
    logp = base / 'run798_log.json'
    log = json.load(open(logp)) if logp.exists() and mode == '--locked' else []
    prior = {(e['script'], e['commit']): e for e in log}
    by_commit = defaultdict(list)
    for t in targets:
        by_commit[t['commit']].append(t)
    for commit, ts in by_commit.items():
        wt = make_wt(commit)
        try:
            for t in ts:
                outdir = base / f"{Path(t['script']).stem}__{commit}"
                outdir.mkdir(parents=True, exist_ok=True)
                entry = prior.get((t['script'], commit)) or {'rows': t['rows'], 'script': t['script'],
                                                              'commit': commit, 'arms': []}
                cwd_a = next((a['cwd'] for a in entry['arms'] if a['arm'] == 'A' and a['rc'] == 0), None)
                for arm in arms:
                    if arm != 'A' and cwd_a is None:
                        entry['arms'].append({'arm': arm, 'rc': 'not_run_arm_A_failed', 'valid': False})
                        continue
                    r = run_arm(wt, t, arm, data[arm], outdir, cwd_choice=None if arm == 'A' else cwd_a)
                    if arm == 'A' and r['rc'] == 0:
                        cwd_a = r['cwd']
                    entry['arms'] = [a for a in entry['arms'] if a['arm'] != arm] + [r]
                    print(t['rows'], Path(t['script']).name, commit, 'arm', arm, 'rc', r['rc'], 'valid', r['valid'],
                          r['attempts'], len(r['outputs']), 'outputs', flush=True)
                if (t['script'], commit) not in prior:
                    log.append(entry)
                    prior[(t['script'], commit)] = entry
                logp.write_text(json.dumps(log, indent=1), encoding='utf-8')
        finally:
            drop_wt(wt)
    print('done', flush=True)


if __name__ == '__main__':
    main()
