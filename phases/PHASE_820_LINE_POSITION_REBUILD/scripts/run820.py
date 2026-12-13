#!/usr/bin/env python3
"""PHASE_820 v3 locked run (PRE_REGISTRATION.md): PHASE_819's locked arm A with GER-BR1500's detected line-end word
breaks repaired in place, scored once.

Only the data directory differs from PHASE_819's arm A (common820.use_data); every function is pos819's own.
1. Fidelity first (totals only, KMAX 4) on the seven unchanged corpora and the three R3 sets; if it fails, arm A is not
   scored.
2. PRIMARY: D_rot (line context, R 10) for all eight corpora from data/ (GER-BR1500 repaired in place: '='-marked and
   lexically detected unmarked breaks; 765 lines changed).
3. Reference: D_rot of the unrepaired GER-BR1500 (data_ref/: PHASE_810's file; same name, so the same seeds and draws).
4. Reproduction check: the seven unchanged corpora and the reference must reproduce PHASE_819's run819.json to 1e-9.
   If not, the call is reported as DESCRIPTIVE.
5. call_a on the primary and the consequence from PHASE_819's 3x2 table. Attribution (descriptive): repaired minus
   unrepaired D_rot as a point value, the paired-draw spread, the refit component (a mirror of the fits, restricted to
   test units with no changed test line) and the (K, beta, KMAX) selection record. JSON written after the call.
6. Descriptives: the marked-only repair (v2) and the re-drawn rebuild (v1; not attributable) with their pairs with
   Voynich; stream-context D_rot (pos819.STREAM_DESC, primary data); the like-for-like run; line lengths.
Lock checks: tag phase820-lock; results/input_checksums820.json unchanged (files, environment line, pos819 = its
  phase819-lock checksum) and equal to its copy at the tag; results/cal820.json non-smoke with every gate passed.
  --write-checksums writes the checksum file. The run refuses to start if run820.json or run820_log.txt exists.
Any non-empty PHASE820_SMOKE (any value, "0" included; harmless, separate files): letter-shuffled quarter corpora
  (primary, reference and re-drawn alike), R = PHASE820_SMOKE_R (default 2); fidelity and the reproduction check are
  skipped (not applicable to shuffled data). Writes run820_smoke.json / _log.txt.
CPU only, Idle priority, single process. Arm B is not run.
"""
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
PHD = HERE.parent
ROOT = PHD.parents[1]
OUT = PHD / 'results'
import common820 as C  # noqa: E402

A = C.A
LOCK_TAG = 'phase820-lock'
CHECKSUMS = OUT / 'input_checksums820.json'
CAL = OUT / 'cal820.json'
SMOKE = bool(os.environ.get('PHASE820_SMOKE'))
SMOKE_R = int(os.environ.get('PHASE820_SMOKE_R', '2'))
SMOKE_SEED = 820_900


def git(*a):
    try:
        return subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    except Exception:
        return None


def inputs():
    import build_corpora810 as B810
    fs = sorted(HERE.glob('*.py')) + [PHD / 'PRE_REGISTRATION.md', CAL, C.REPORT, C.REPAIR, C.MANIFEST, C.PRECISION,
                                      C.POS819, C.CHECKSUMS819,
                                      C.RUN819, A.ENT810_JSON, A.R3_JSON, A.ENT810_PY, A.BUILD810_PY, A.DIAG810_PY,
                                      A.POSTHOC810_PY, C.DATA_REF / f'{C.CHANGED}.json',
                                      C.DATA_MARKED / f'{C.CHANGED}.json',
                                      C.DATA_REDRAWN / f'{C.CHANGED}.json', C.DATA_REDRAWN / 'build_report.json',
                                      C.P810 / 'data' / f'{C.CHANGED}.json', C.P810 / 'data' / 'build_report.json']
    fs += [C.DATA820 / f'{n}.json' for n in A.ALL_A] + list(B810.RAW_SOURCES.values())
    p691 = ROOT / 'phases' / 'PHASE_691_VOYNICH_CHARLM' / 'data'
    fs += [p691 / f'corpus_{s}.jsonl' for s in ('train', 'val', 'test')]
    fs += [p691 / d / f'corpus_{s}.jsonl' for d in ('lang_latin', 'lang_english') for s in ('train', 'val', 'test')]
    fs += [Path(m.__file__).resolve() for m in list(sys.modules.values())
           if getattr(m, '__file__', None) and 'phases' in str(Path(m.__file__).resolve())]
    return sorted({Path(f).resolve() for f in fs})


def checksums():
    A._p691_modules()
    out = {C.rel(p): (hashlib.sha256(Path(p).read_bytes()).hexdigest() if Path(p).exists() else None) for p in inputs()}
    out['_environment'] = C.env_fingerprint()
    out['_pos819_matches_phase819_lock'] = str(C.pos819_matches_lock())
    return out


def atomic(path, obj):
    tmp = path.with_name(path.name + '.tmp')
    tmp.write_text(json.dumps(obj, indent=1, default=float), encoding='utf-8')
    os.replace(tmp, path)


def main():
    C.use_data(C.DATA820)
    if '--write-checksums' in sys.argv:
        cs = checksums()
        missing = sorted(k for k, v in cs.items() if v is None)
        if missing or cs['_pos819_matches_phase819_lock'] != 'True':
            raise SystemExit(f'inputs missing or pos819.py changed since phase819-lock; not written: {missing}')
        CHECKSUMS.write_text(json.dumps(cs, indent=1), encoding='utf-8')
        print(f'wrote {CHECKSUMS}')
        return
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    OUT.mkdir(parents=True, exist_ok=True)
    stem = 'run820' + ('_smoke' if SMOKE else '')
    if not SMOKE and ((OUT / f'{stem}.json').exists() or (OUT / f'{stem}_log.txt').exists()):
        raise SystemExit('the locked run exists: it is run once')
    A.check_data()
    cur = checksums()
    prov = {'git_head': git('rev-parse', 'HEAD'), 'lock_tag': git('rev-parse', f'{LOCK_TAG}^{{commit}}'),
            'python': sys.executable, 'data_dir': C.rel(A.DATA810), 'checksums': cur}
    cal = None
    if not SMOKE:
        locked = json.loads(CHECKSUMS.read_text(encoding='utf-8')) if CHECKSUMS.exists() else None
        if not prov['lock_tag'] or locked is None:
            raise SystemExit('the lock tag or the checksum file is missing')
        changed = sorted(k for k in set(cur) | set(locked) if cur.get(k) != locked.get(k))
        if changed:
            raise SystemExit(f'inputs differ from the lock checksums: {changed}')
        tagged = git('show', f'{LOCK_TAG}:{C.rel(CHECKSUMS)}')
        if tagged is None or json.loads(tagged) != locked:
            raise SystemExit('the checksum file differs from the one at the lock tag')
        cal = json.loads(CAL.read_text(encoding='utf-8'))
        failed = [k for k, g in cal.get('gates', {}).items() if not g.get('passes')]
        if cal.get('smoke') or not cal.get('all_passed') or failed:
            raise SystemExit(f'cal820.json is a smoke file or a gate did not pass: {failed}')
    fh = open(OUT / f'{stem}_log.txt', 'w', encoding='utf-8')

    def log(s):
        print(s, flush=True)
        fh.write(s + '\n')
        fh.flush()
    t0 = time.time()
    partial = OUT / f'{stem}.partial.json'
    R = SMOKE_R if SMOKE else A.R_ROT
    tf = A.smoke_transform(SMOKE_SEED) if SMOKE else None
    repair = json.loads(C.REPAIR.read_text(encoding='utf-8'))[C.CHANGED]['record']
    res = {'smoke': SMOKE, 'provenance': prov, 'inplace_repair': repair,
           'settings': {'R_rot': R, 'nboot_A': A.NBOOT_A, 'kmax_rule': [A.KMAX_START, A.KMAX_STEP, A.KMAX_LIMIT],
                        'smoke_seed': SMOKE_SEED if SMOKE else None},
           'gates_from_cal820': {k: g['passes'] for k, g in cal['gates'].items()} if cal else None}
    log(('SMOKE: letter-shuffled quarter corpora only' if SMOKE else 'PHASE_820 locked run')
        + f"  (git {prov['git_head']}, lock {prov['lock_tag']}; primary data {prov['data_dir']})")

    def prep(lines, name):
        return tf(lines, name) if SMOKE else lines

    if SMOKE:
        fid = {'all_ok': None, 'note': 'smoke: not applicable to shuffled corpora'}
    else:
        r810, r3 = A.fidelity_810(C.UNCHANGED), A.fidelity_r3()
        fid = {'vs_entropy810': r810, 'vs_R3': r3, 'all_ok': all(r['ok'] for r in {**r810, **r3}.values())}
    res['fidelity'] = fid
    log(f"fidelity (totals only, KMAX 4, unchanged corpora and R3): {fid['all_ok']}")
    atomic(partial, res)
    if fid['all_ok'] is False:
        res['call'] = {'call': None, 'status': 'NOT SCORED (fidelity check failed in the locked run)'}
        atomic(OUT / f'{stem}.json', res)
        log('arm A not scored: fidelity failed')
        return
    log(f'PRIMARY: D_rot, line context, R {R} (GER-BR1500 repaired in place)')
    resA, boots = {}, {}
    for name in A.ALL_A:
        s, b = A.d_rot(name, prep(A.load_lines(name), name), 'line', R)
        resA[name], boots[name] = s, b
        log(f"  {name:<11s} ({s['unit_type']}) D_rot {s['D_rot']:+.4f} [{s['D_rot_ci'][0]:+.4f}, {s['D_rot_ci'][1]:+.4f}]"
            f"  U_pool {s['U_pool']:+.4f}  k {s['K']} (KMAX {s['kmax']}{', ceiling' if s['kmax_ceiling_binds'] else ''})")
        res['armA_line'] = resA
        atomic(partial, res)
    log('reference: unrepaired GER-BR1500 (PHASE_810 lines, same exclusions, same seeds)')
    ref_s, ref_b = A.d_rot(C.CHANGED, prep(C.load_from(C.DATA_REF, C.CHANGED), C.CHANGED), 'line', R)
    res['reference_GER'] = ref_s
    log(f"  reference D_rot {ref_s['D_rot']:+.4f} [{ref_s['D_rot_ci'][0]:+.4f}, {ref_s['D_rot_ci'][1]:+.4f}]")
    atomic(partial, res)
    no_excl = not repair['emptied_lines']
    rep = None if SMOKE else C.reproduction(resA, ref_s if no_excl else None)
    res['reproduction_vs_819'] = rep or {'all_ok': None, 'note': 'smoke: not applicable'}
    log(f"reproduction of PHASE_819 (unchanged corpora{' and the reference' if no_excl else ''}): "
        f"{res['reproduction_vs_819']['all_ok']}")
    ca = A.call_a(resA, boots)
    ca['status'] = 'CALL' if (SMOKE or rep['all_ok']) else 'DESCRIPTIVE (reproduction of PHASE_819 failed)'
    ca['consequence'] = C.consequence(ca['call'], ca['raw_U_holds'])
    res['call'] = ca
    log('attribution: refit component (mirror of the fits; test units with no changed test line)')
    keep_units = set()
    mir = {}
    for lab, lines in (('repaired', prep(A.load_lines(C.CHANGED), C.CHANGED)),
                       ('reference', prep(C.load_from(C.DATA_REF, C.CHANGED), C.CHANGED))):
        uu, S0, Sr = C.unit_pipeline(C.CHANGED, lines, R)
        changed_units = set(repair['test_units_with_changes'])
        keep_units = {u for u in uu if u not in changed_units}
        mir[lab] = {'full': C.d_rot_on(uu, S0, Sr, set(uu)), 'unchanged_units': C.d_rot_on(uu, S0, Sr, keep_units)}
    mirror_ok = (abs(mir['repaired']['full'] - resA[C.CHANGED]['D_rot']) <= C.MIRROR_TOL and
                 abs(mir['reference']['full'] - ref_s['D_rot']) <= C.MIRROR_TOL)
    refit = (mir['repaired']['unchanged_units'] - mir['reference']['unchanged_units']
             if mir['repaired']['unchanged_units'] is not None else None)
    att = C.attribution(resA[C.CHANGED], ref_s, boots[C.CHANGED], ref_b,
                        {'refit_component': refit, 'refit_units': sorted(keep_units), 'mirror': mir,
                         'mirror_reproduces_d_rot': bool(mirror_ok)})
    res['attribution'] = att
    log(f"CALL: {ca['call']} [{ca['status']}]  Voynich D_rot {ca['voynich_D_rot']:+.4f}; NL max {ca['nl_max_D_rot']:+.4f} "
        f"({ca['nl_max_corpus']}); pairs not separated: {ca['pairs_not_separated']}; VOY-ALL__B agrees: "
        f"{ca['voynich_B_direction_agrees']}; raw U holds: {ca['raw_U_holds']}")
    p = ca['pairs_D_rot'][C.CHANGED]
    log(f"  Voynich - {C.CHANGED} (in place) D_rot {p['diff']:+.4f} [{p['ci'][0]:+.4f}, {p['ci'][1]:+.4f}]")
    log(f"  attribution (repaired - unrepaired GER-BR1500): delta D_rot {att['delta_D_rot']:+.4f} (paired-draw spread "
        f"{att['paired_draw_spread_95'][0]:+.4f}, {att['paired_draw_spread_95'][1]:+.4f}); refit component "
        f"{att['refit_component']} on {len(att['refit_units'])} units; selection changed: "
        f"{att['selection']['selection_changed']} (fits {att['selection']['fits_differing']}); mirror ok "
        f"{att['mirror_reproduces_d_rot']}")
    log(f"  consequence (PHASE_819 3x2 table): {ca['consequence']}")
    atomic(OUT / f'{stem}.json', res)
    atomic(partial, res)
    log('descriptive: marked-only in-place repair of GER-BR1500 (v2; 23 lines)')
    mk_s, mk_b = A.d_rot(C.CHANGED, prep(C.load_from(C.DATA_MARKED, C.CHANGED), C.CHANGED), 'line', R)
    res['marked_only_GER'] = {**mk_s, 'delta_vs_reference': mk_s['D_rot'] - ref_s['D_rot'],
                              'selection_vs_reference': C.selection(mk_s, ref_s),
                              'pair_with_voynich': A.pair(resA[A.VOY]['D_rot'], mk_s['D_rot'], boots[A.VOY]['D'], mk_b['D'])}
    log(f"  marked-only D_rot {mk_s['D_rot']:+.4f} (delta vs reference {res['marked_only_GER']['delta_vs_reference']:+.4f})")
    atomic(partial, res)
    log('descriptive: re-drawn rebuild of GER-BR1500 (re-drawn split; not attributable)')
    rd_s, rd_b = A.d_rot(C.CHANGED, prep(C.load_from(C.DATA_REDRAWN, C.CHANGED), C.CHANGED), 'line', R)
    res['redrawn_GER'] = {**rd_s, 'label': 're-drawn, not attributable',
                          'pair_with_voynich': A.pair(resA[A.VOY]['D_rot'], rd_s['D_rot'], boots[A.VOY]['D'], rd_b['D'])}
    pr = res['redrawn_GER']['pair_with_voynich']
    log(f"  re-drawn GER-BR1500 D_rot {rd_s['D_rot']:+.4f} [{rd_s['D_rot_ci'][0]:+.4f}, {rd_s['D_rot_ci'][1]:+.4f}]; "
        f"Voynich - re-drawn {pr['diff']:+.4f} [{pr['ci'][0]:+.4f}, {pr['ci'][1]:+.4f}]")
    atomic(partial, res)
    log('descriptive: stream context (primary data)')
    resS = {}
    for name in A.STREAM_DESC:
        s, _ = A.d_rot(name, prep(A.load_lines(name), name), 'stream', R)
        resS[name] = s
        log(f"  {name:<11s} stream D_rot {s['D_rot']:+.4f} [{s['D_rot_ci'][0]:+.4f}, {s['D_rot_ci'][1]:+.4f}]")
        res['armA_stream'] = resS
        atomic(partial, res)
    lfl = A.like_for_like(transform=(lambda ls, n: tf(ls, n, subset=False)) if SMOKE else None)
    res['like_for_like'] = lfl
    log(f"like-for-like: {lfl['status']}")
    res['line_lengths'] = {n: {'test': A.line_lengths(A.load_lines(n), ('test',)),
                               'all': A.line_lengths(A.load_lines(n), ('train', 'val', 'test'))} for n in A.ALL_A}
    res['runtime_s'] = time.time() - t0
    res['memory'] = C.mem_snapshot()
    atomic(OUT / f'{stem}.json', res)
    if partial.exists():
        partial.unlink()
    log(f"runtime {res['runtime_s']:.0f} s; memory {res['memory']}")


if __name__ == '__main__':
    main()
