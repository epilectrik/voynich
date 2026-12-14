"""PHASE_822 locked run (PRE_REGISTRATION v2, section 8): B (ZL) placed once, then descriptives that cannot change the
call.

Decisive invocation (default). Guard [D10]: tag phase822-lock; results/cal822.json a non-smoke calibration with every
gate passed and committed at the lock; no run output (run once); ZL_official.txt, the B loaders, both build reports and
every built JSON match their frozen hashes; scripts, cal822.json, its replicate log and freeze822_hashes.json unchanged
since the lock; no untracked file in scripts/; PYTHONHASHSEED=0; exposure guard (no B statistic before the lock).
Then: NL fidelity (every panel text and every S sensitivity text recomputed with the calibration seeds must reproduce the
calibration summaries exactly); B via PHASE_821's units821.build_b (alternative-reading edge rule, core782.load_b) and
retain, asserting 1,235 lines and 11,796 analysable tokens; placement with the selected rule per class, the S agreement
and the P5 subset rule (g822.place); written to results/run822_decisive.json (B replicates: run822_B_reps.jsonl).
--desc: the section 8 descriptives, a second invocation that reads the decisive file and never recomputes B's decisive
summary.
--smoke: guard skipped; synthetic panel and synthetic B (real B is never loaded), the smoke calibration's settings;
writes *_smoke files.
Usage: PYTHONHASHSEED=0 python run822.py [--smoke] [--desc] [--workers 4]
"""
from __future__ import annotations

import gzip
import importlib.util
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

if sys.flags.hash_randomization and __name__ == '__main__':
    sys.exit('refused: run with PYTHONHASHSEED=0')

HERE = Path(__file__).resolve().parent
PH = HERE.parent
RES = PH / 'results'
ROOT = PH.parents[1]
P821 = ROOT / 'phases/PHASE_821_NL_EXCLUSION_BASIS'


def _imp(name, path):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


G = _imp('g822', HERE / 'g822.py')
CAL = _imp('cal822', HERE / 'cal822.py')


def p821(name):
    """PHASE_821 modules by path (units821: the B loader; g821, run821: descriptives). Loaded only when needed."""
    return _imp(name, P821 / 'scripts' / f'{name}.py')


R_DESC = 200
R_DESC_SMOKE = 10
B_LINES, B_TOKENS, B_TOKENS_ALL = 1235, 11770, 11796      # readable (analysable) and all tokens [v2.1 A6]
ARM_DESC = {'B_H': 101, 'B_agree': 102, 'B_section': 103, 'A': 104, 'nsplit': 500}
DECISIVE_OUT = ('run822_decisive.json', 'run822_B_reps.jsonl')    # B-touching outputs only (confirmation B1)
DESC_OUT = ('run822_desc.json', 'run822_desc_log.txt')
log = CAL.log


# ------------------------------------------------------------------------------------------------ guards [D10]
def exposure_guard(outputs):
    """No B statistic before the lock: phase822-lock exists and holds the non-smoke calibration, no run822 output is in
    the lock commit, and none of `outputs` exists yet."""
    if CAL.git('rev-parse', '-q', '--verify', 'refs/tags/phase822-lock').returncode != 0:
        sys.exit('refused: tag phase822-lock not found')
    if CAL.git('cat-file', '-e', f'phase822-lock:{CAL.rel(RES / "cal822.json")}').returncode != 0:
        sys.exit('refused: cal822.json is not committed at phase822-lock')
    tree = CAL.git('ls-tree', '-r', '--name-only', 'phase822-lock', '--', CAL.rel(RES)).stdout.split()
    if any(Path(x).name.startswith('run822_') and '_smoke' not in x for x in tree):
        sys.exit('refused: run822 outputs are in the lock commit')
    for f in outputs:
        if (RES / f).exists():
            sys.exit(f'refused: results/{f} exists (B is placed once)')


def lock_guard_extra():
    """Confirmation S6: PRE_REGISTRATION.md unchanged since phase822-freeze, and phase822-freeze an ancestor of
    phase822-lock."""
    if CAL.git('rev-parse', '-q', '--verify', 'refs/tags/phase822-freeze').returncode != 0:
        sys.exit('refused: tag phase822-freeze not found')
    if CAL.git('merge-base', '--is-ancestor', 'phase822-freeze', 'phase822-lock').returncode != 0:
        sys.exit('refused: phase822-freeze is not an ancestor of phase822-lock')
    if CAL.git('diff', '--quiet', 'phase822-freeze', '--', CAL.rel(PH / 'PRE_REGISTRATION.md')).returncode != 0:
        sys.exit('refused: PRE_REGISTRATION.md changed since phase822-freeze')


def env_check(cal):
    """Confirmation B1: the fidelity check is bit-exact, so the interpreter and libraries must match the calibration's."""
    import scipy
    now = {'python': sys.version, 'numpy': np.__version__, 'scipy': scipy.__version__}
    if cal.get('env') != now:
        sys.exit(f'refused: environment differs from the calibration; restore {cal.get("env")} (now {now})')


def guard():
    exposure_guard(DECISIVE_OUT)
    calp = RES / 'cal822.json'
    if not calp.exists():
        sys.exit('refused: results/cal822.json missing')
    cal = json.loads(calp.read_text(encoding='utf-8'))
    if cal.get('smoke') or not cal.get('all_gates_pass'):
        sys.exit('refused: the calibration is a smoke or a gate failed')
    locked = [CAL.rel(HERE), CAL.rel(calp), CAL.rel(RES / 'cal822_reps.jsonl.gz'), CAL.rel(RES / 'freeze822_hashes.json')]
    for p in locked[1:]:
        if CAL.git('cat-file', '-e', f'phase822-lock:{p}').returncode != 0:
            sys.exit(f'refused: {p} is not committed at phase822-lock')
    if CAL.git('diff', '--quiet', 'phase822-lock', '--', *locked).returncode != 0:
        sys.exit('refused: scripts, cal822.json, its replicate log or freeze822_hashes.json changed since phase822-lock')
    lock_guard_extra()
    st = CAL.git('status', '--porcelain', '--untracked-files=all', '--', CAL.rel(HERE))
    if st.returncode != 0 or st.stdout.strip():
        sys.exit('refused: untracked or modified files in scripts/:\n' + st.stdout)
    CAL.check_hashes()
    return cal


def load_b_guarded():
    """Section 3: B through units821.build_b (core782.load_b) only, after the guard; asserts the section 3 counts."""
    exposure_guard(('run822_decisive.json', 'run822_B_reps.jsonl'))
    pages, counts = G.retain(p821('units821').build_b())
    if (counts.get('retained') != B_LINES or counts.get('tokens') != B_TOKENS
            or counts.get('tokens_all') != B_TOKENS_ALL):
        sys.exit(f'refused: B retains {counts.get("retained")} lines, {counts.get("tokens")} analysable tokens and '
                 f'{counts.get("tokens_all")} tokens in all, not {B_LINES}, {B_TOKENS} and {B_TOKENS_ALL} (section 3)')
    return pages, counts


# ------------------------------------------------------------------------------------------------ helpers
def run_summ(jobs, reg, workers, keys, worker=None):
    res = CAL.run_jobs(jobs, reg, workers, worker=worker)
    return res, {k: CAL.recs_of(res, jobs, k) for k in keys}


def lab_summary(dec):
    return {'overall': dec['overall'], 'overall_display': dec['overall_display'], 'classes': dec['classes'],
            'callable': dec['callable']}


def with_s(texts, sens_by_id):
    return [sens_by_id.get(t['text_id'], t) if t['cls'] == 'S' else t for t in texts]


def _desc_worker(job):
    """cal822's worker, plus PHASE_821's G_edge replicates (kind 'g821', g821.replicate with its default settings)."""
    if job['kind'] != 'g821':
        return CAL._worker(job)
    t0 = time.perf_counter()
    g821 = p821('g821')
    pages = CAL._REG[job['pages']]
    recs = [g821.replicate(pages, job['N'], np.random.default_rng(np.random.SeedSequence([job['idx'], r, job['arm']])))
            for r in range(job['r0'], job['r0'] + job['R'])]
    return job['id'], {'recs': recs, 'secs': time.perf_counter() - t0, 'n_reps': job['R']}


def add_g821(jobs, key, pages, N, idx, R, arm, chunk):
    CAL.add_run(jobs, key, pages, N, idx, R, arm, chunk)
    for j in jobs:
        if j['key'] == list(key):
            j['kind'] = 'g821'


# ------------------------------------------------------------------------------------------------ decisive
def decisive(smoke=False, workers=4):
    tag = '_smoke' if smoke else ''
    CAL.set_idle()
    if smoke:
        calp = RES / 'cal822_smoke.json'
        if not calp.exists():
            sys.exit('run cal822.py --smoke first')
        cal = json.loads(calp.read_text(encoding='utf-8'))
    else:
        cal = guard()
        env_check(cal)
    CAL.LOG = open(RES / f'run822{tag}_log.txt', 'a', encoding='utf-8')     # a re-run before B appends (B1)
    log('(re)start of the decisive invocation')
    T0 = time.time()
    panel, N = CAL.load_panel(smoke)
    if [t['text_id'] for t in panel] != cal['panel'] or N != cal['N']:
        sys.exit('refused: panel or N differs from the calibration')
    Rm, Rs = cal['R']['main'], cal['R']['sens']
    chunk = CAL.CHUNK_SMOKE if smoke else CAL.CHUNK_REAL
    reg, jobs = {}, []
    for t in panel:
        reg[f'main:{t["text_id"]}'] = t['pages']
        CAL.add_run(jobs, ('main', t['text_id']), f'main:{t["text_id"]}', N, t['index'], Rm, CAL.ARM['main'], chunk)
        if t['cls'] == 'S':
            reg[f'sens:{t["text_id"]}'] = G.retain(CAL.s_split_variant(t['built']))[0]
            CAL.add_run(jobs, ('sens', t['text_id']), f'sens:{t["text_id"]}', N, t['index'], Rs, CAL.ARM['sens'], chunk)
    log(f'NL fidelity: recomputing {len(panel)} texts and {sum(t["cls"] == "S" for t in panel)} S sensitivity texts')
    res = CAL.run_jobs(jobs, reg, workers)
    out = {'smoke': smoke, 'N': N, 'R': Rm, 'R_sens': Rs}
    summ_main, summ_sens, bad = {}, {}, []
    for t in panel:
        tid = t['text_id']
        summ_main[tid] = CAL.summ(CAL.recs_of(res, jobs, ('main', tid)))
        pairs = [(summ_main[tid], cal['texts'][tid], tid)]
        if t['cls'] == 'S':
            summ_sens[tid] = CAL.summ(CAL.recs_of(res, jobs, ('sens', tid)))
            pairs.append((summ_sens[tid], cal['texts_s_sens'][tid], tid + ' (S sensitivity)'))
        for s, c, name in pairs:
            if not all(abs(s[k][f] - c[k][f]) < 1e-12 for k in CAL.SUMM_KEYS for f in ('median', 'var', 'lo', 'hi')):
                bad.append(name)
    out['fidelity_ok'] = not bad
    out['fidelity_failures'] = bad
    log(f'NL fidelity {out["fidelity_ok"]}' + (f': {bad}' if bad else ''))
    if bad:
        (RES / f'run822{tag}_fidelity_failure.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
        sys.exit('fidelity failed: NL summaries differ from the calibration (B was not loaded)')
    texts = [CAL.panel_entry(t, summ_main[t['text_id']]) for t in panel]
    sens_by_id = {t['text_id']: CAL.panel_entry(t, summ_sens[t['text_id']]) for t in panel if t['cls'] == 'S'}
    texts_sens = with_s(texts, sens_by_id)

    if smoke:
        bpages, bcounts = G.retain(CAL.synthetic_b())
        out['B_source'] = 'SYNTHETIC (smoke): cal822.synthetic_b(); real B never loaded'
    else:
        bpages, bcounts = load_b_guarded()
        out['B_source'] = 'ZL_official.txt via PHASE_821 units821.build_b (core782.load_b), retained (section 3)'
    out['B_counts'] = bcounts
    bjobs = []
    CAL.add_run(bjobs, ('B',), 'B', N, 0, Rm, CAL.ARM['main'], chunk)
    bres = CAL.run_jobs(bjobs, {'B': bpages}, workers)
    brecs = CAL.recs_of(bres, bjobs, ('B',))
    with open(RES / f'run822{tag}_B_reps.jsonl', 'w', encoding='utf-8') as f:
        for i, r in enumerate(brecs):
            f.write(json.dumps({'r': i, **r}) + '\n')
    bsum = CAL.summ(brecs)
    selection = {c: {'rule': v['selected'], 'low_power': v['low_power']} for c, v in cal['rule_selection'].items()}
    dec = G.place(bsum, texts, texts_sens, selection)
    out.update({'B': bsum, 'B_diag': CAL.diag(brecs), 'selection': selection, 'labels': lab_summary(dec),
                'decision': dec, 'panel': texts, 'panel_s_sens': list(sens_by_id.values())})
    s = bsum['G']
    log(f"B G_EB {s['median']:+.4f} [{s['lo']:+.4f}, {s['hi']:+.4f}]  Gn {bsum['Gn']['median']:+.4f}  "
        f"hit3 {out['B_diag']['share_hit_upper3_any']:.3f}")
    log(f"LABEL {dec['overall_display']}  classes {dec['classes']}  selection {selection}")
    log(f"REGISTRY VIEW {dec['registry']['overall']}  classes {dec['registry']['classes']}  "
        f"C132 coverage {dec['registry']['c132_coverage_classes']}")
    out['runtime_s'] = time.time() - T0
    (RES / f'run822{tag}_decisive.json').write_text(json.dumps(out, indent=1, default=str), encoding='utf-8')
    log(f"decisive part written; runtime {out['runtime_s']:.0f} s")
    CAL.LOG.close(); CAL.LOG = None


# ------------------------------------------------------------------------------------------------ descriptives
def per_text_stats(recs, summ_g):
    n = [r['n_tokens'] for r in recs]
    return {'types_per_N': float(np.median([r['n_types'] for r in recs])),
            'tokens_median': float(np.median(n)),
            'window_tokens_median': float(np.median([r['win_tokens'] for r in recs])),
            'window_types_median': float(np.median([r['win_types'] for r in recs])),
            'hapax_share_of_types': float(np.median([r['win_hapax'] / r['win_types'] for r in recs])),
            'hapax_share_of_tokens': float(np.median([r['win_hapax'] / r['win_tokens'] for r in recs])),
            'hapax_share_of_types_in_sample_with_duplication': float(np.median([r['n_hapax'] / r['n_types'] for r in recs])),
            'mean_L': float(np.median([r['mean_L'] for r in recs])),
            'mean_readable_per_line': float(np.median([r['mean_nread'] for r in recs])),
            'interval_width_G': summ_g['hi'] - summ_g['lo'],
            'distinct_units_median': float(np.median([r['distinct_units'] for r in recs])),
            'units_in_window_median': float(np.median([r['n_units'] for r in recs]))}


def descriptives(smoke=False, workers=4):
    tag = '_smoke' if smoke else ''
    CAL.set_idle()
    dpath = RES / f'run822{tag}_decisive.json'
    if not dpath.exists():
        sys.exit('refused: decisive file missing')
    D = json.loads(dpath.read_text(encoding='utf-8'))
    if not smoke:
        if D.get('smoke') or not D.get('fidelity_ok') or 'B' not in D:
            sys.exit('refused: the decisive file is a smoke, failed fidelity, or holds no placement')
        for f in DESC_OUT:
            if (RES / f).exists():
                sys.exit(f'refused: results/{f} exists')
        if CAL.git('rev-parse', '-q', '--verify', 'refs/tags/phase822-lock').returncode != 0:
            sys.exit('refused: tag phase822-lock not found')
        locked = [CAL.rel(HERE), CAL.rel(RES / 'cal822.json'), CAL.rel(RES / 'cal822_reps.jsonl.gz'),
                  CAL.rel(RES / 'freeze822_hashes.json')]
        if CAL.git('diff', '--quiet', 'phase822-lock', '--', *locked).returncode != 0:
            sys.exit('refused: scripts, cal822.json, its replicate log or freeze822_hashes.json changed since '
                     'phase822-lock (S6)')
        lock_guard_extra()
        CAL.check_hashes()
    cal = json.loads((RES / f'cal822{tag}.json').read_text(encoding='utf-8'))
    CAL.LOG = open(RES / f'run822{tag}_desc_log.txt', 'w', encoding='utf-8')
    T0 = time.time()
    panel, N = CAL.load_panel(smoke)
    byid = {t['text_id']: t for t in panel}
    Rm = D['R']
    Rd = R_DESC_SMOKE if smoke else R_DESC
    chunk = CAL.CHUNK_SMOKE if smoke else CAL.CHUNK_REAL
    bsum, texts, selection = D['B'], D['panel'], D['selection']
    sens_by_id = {t['text_id']: t for t in D['panel_s_sens']}
    texts_sens = with_s(texts, sens_by_id)
    with open(RES / f'run822{tag}_B_reps.jsonl', encoding='utf-8') as f:
        brecs = [json.loads(x) for x in f]
    R821 = p821('run821')
    if smoke:
        bpages = G.retain(CAL.synthetic_b())[0]
    else:
        bpages = G.retain(p821('units821').build_b())[0]
    vds = 'mvn_vds' if not smoke else next(t['text_id'] for t in panel if t['cls'] == 'L' and t['lang'] == 'nl')
    desc = {'R_desc': Rd, 'R_main': Rm, 'smoke': smoke}

    # components; labels under every menu rule; s_hat and boundary shares
    desc['components'] = {'B': {k: bsum[k] for k in ('e_init', 'e_fin', 'en_init', 'en_fin')},
                          'panel': {t['text_id']: {k: t[k]['median'] for k in ('e_init', 'e_fin')} for t in texts}}
    cc = [c for c, v in cal['rule_selection'].items() if v['count_callable']]
    desc['labels_by_rule'] = {r: lab_summary(G.place(bsum, texts, texts_sens,
                                                     {c: {'rule': r, 'low_power': False} for c in cc}))
                              for r in G.RULES}
    desc['s_hat_and_boundary'] = {'B': D['B_diag'], 'panel': {tid: v['diag'] for tid, v in cal['texts'].items()},
                                  'panel_s_sens': {tid: v['diag'] for tid, v in cal['texts_s_sens'].items()}}

    reg = {'B': bpages}
    jobs, keys = [], []

    def add(key, pages_ref, pages, idx, R, arm, **kw):
        reg[pages_ref] = pages
        CAL.add_run(jobs, key, pages_ref, N, idx, R, arm, chunk, **kw)
        keys.append(key)

    for t in panel:                                            # case-folded, fillers-dropped panel
        add(('fold', t['text_id']), f'fold:{t["text_id"]}',
            G.retain(CAL.variant(t['built'], fold=True, drop_fillers=True))[0], t['index'], Rd, CAL.ARM['main'])
    for t in panel:                                            # split-boundary variant for class N [D15]
        if t['cls'] == 'N':
            add(('nsplit', t['text_id']), f'nsplit:{t["text_id"]}', G.retain(R821.nl_split_variant(t['built']))[0],
                t['index'], Rm, ARM_DESC['nsplit'])
    if smoke:                                                  # alternates (Penn 909, Bodmer 168) [D15]
        alts = [{'text_id': a, 'lang': lang, 'cls': 'L', 'p5_lt8': False, 'built': b}
                for a, lang, b in CAL.synthetic_alternates()]
    else:
        rep = json.loads((P821 / 'results/build821_report.json').read_text(encoding='utf-8'))
        alts = [{'text_id': m['text_id'], 'lang': m['language'], 'cls': m['class'],
                 'p5_lt8': not m['p5']['phrase_repeating'],
                 'built': json.loads((P821 / 'data/built' / f"{m['text_id']}.json").read_text(encoding='utf-8'))}
                for m in rep['texts'] if m['status'] == 'decisive' and m['text_id'] not in rep['decisive_final']]
    for k, a in enumerate(alts, start=1):
        a['index'] = 800 + k
        add(('alt', a['text_id']), f'alt:{a["text_id"]}', G.retain(a['built'])[0], a['index'], Rm, CAL.ARM['main'])
    for t in panel:                                            # G_EB on types with count >= 2 [D8]
        add(('mc2', t['text_id']), f'main:{t["text_id"]}', t['pages'], t['index'], Rd, CAL.ARM['main'], min_count=2)
    add(('mc2', 'B'), 'B', bpages, 0, Rd, CAL.ARM['main'], min_count=2)
    Rg = 10 if smoke else Rm                                   # B on PHASE_821's G_edge
    add_g821(jobs, ('g821', 'B'), 'B', N, 0, Rg, 0, chunk)
    keys.append(('g821', 'B'))
    bvar = {}
    if not smoke:                                              # B variants (real B only)
        bz = p821('units821').build_b()
        bh = R821.b_h_track()
        hp, hc = G.retain(bh)
        bvar['B_H'] = {'counts': hc}
        add(('bvar', 'B_H'), 'bvar:B_H', hp, 0, Rd, ARM_DESC['B_H'])
        ag, kept, dropped = R821.b_agreeing_edges(bz, bh)
        ap, acn = G.retain(ag)
        bvar['B_ZL_agreeing_edges'] = {'kept': kept, 'dropped': dropped, 'counts': acn}
        add(('bvar', 'B_ZL_agreeing_edges'), 'bvar:agree', ap, 0, Rd, ARM_DESC['B_agree'])
        for sec, tx in R821.b_by_section(bz).items():
            sp, scn = G.retain(tx)
            n = G.n_tokens(sp)
            bvar[f'B_section_{sec}'] = {'tokens': n, 'counts': scn}
            if n >= 500:
                reg[f'bvar:sec:{sec}'] = sp
                CAL.add_run(jobs, ('bvar', f'B_section_{sec}'), f'bvar:sec:{sec}', min(N, (n // 100) * 100), 0, Rd,
                            ARM_DESC['B_section'], chunk)
                keys.append(('bvar', f'B_section_{sec}'))
            else:
                bvar[f'B_section_{sec}']['note'] = 'fewer than 500 analysable tokens'
        apg, acn2 = G.retain(R821.currier_a())
        na = G.n_tokens(apg)
        bvar['Currier_A'] = {'tokens': na, 'counts': acn2}
        reg['bvar:A'] = apg
        CAL.add_run(jobs, ('bvar', 'Currier_A'), 'bvar:A', min(N, (na // 100) * 100), 0, Rd, ARM_DESC['A'], chunk)
        keys.append(('bvar', 'Currier_A'))
    log(f'descriptive tasks: {len(jobs)}')
    res = CAL.run_jobs(jobs, reg, workers, worker=_desc_worker)
    rec = {k: CAL.recs_of(res, jobs, k) for k in keys}

    # labels: folded panel (main panel only; S agreement not applied), N split, alternates admitted, Vanden Stock removed
    fold = [CAL.panel_entry(byid[t['text_id']], CAL.summ(rec[('fold', t['text_id'])])) for t in texts]
    bs_fold = CAL.summ(brecs[:Rd])           # B has no case or fillers: its first Rd decisive replicates (same seeds)
    desc['labels_folded_fillers_dropped'] = {**lab_summary(G.place(bs_fold, fold, None, selection)),
                                             'note': 'R_desc for B and panel; S agreement not applied',
                                             'G_median': {t['text_id']: t['G']['median'] for t in fold}}
    nsp = {tid: CAL.panel_entry(byid[tid], CAL.summ(rec[('nsplit', tid)])) for (k, tid) in keys if k == 'nsplit'}
    tn = [nsp.get(t['text_id'], t) for t in texts]
    tsn = [nsp.get(t['text_id'], t) for t in texts_sens]
    desc['N_split_boundary_variant'] = {**lab_summary(G.place(bsum, tn, tsn, selection)),
                                        'G_median': {tid: v['G']['median'] for tid, v in nsp.items()},
                                        'G_median_main': {tid: next(t['G']['median'] for t in texts
                                                                    if t['text_id'] == tid) for tid in nsp}}
    alt_e = [CAL.panel_entry(a, CAL.summ(rec[('alt', a['text_id'])])) for a in alts]
    desc['labels_alternates_admitted'] = {'admitted': [a['text_id'] for a in alts],
                                          **lab_summary(G.place(bsum, texts + alt_e, texts_sens + alt_e, selection)),
                                          'G_median': {a['text_id']: a['G']['median'] for a in alt_e}}
    desc['labels_vds_removed'] = {'removed': vds, **lab_summary(G.place(
        bsum, [t for t in texts if t['text_id'] != vds], [t for t in texts_sens if t['text_id'] != vds], selection))}

    # D8 decomposition: count >= 2 against all types, on the same first R_desc replicates
    with gzip.open(RES / f'cal822{tag}_reps.jsonl.gz', 'rt', encoding='utf-8') as f:
        main_recs = {}
        for line in f:
            d = json.loads(line)
            if d['task'][0] == 'main':
                main_recs.setdefault(d['task'][1], []).append(d)
    for v in main_recs.values():
        v.sort(key=lambda d: d['r'])
    dec8 = {'B': {'count_ge_2': G.summarise(rec[('mc2', 'B')], 'G')['median'],
                  'all_types': G.summarise(brecs[:Rd], 'G')['median']}}
    for t in texts:
        dec8[t['text_id']] = {'count_ge_2': G.summarise(rec[('mc2', t['text_id'])], 'G')['median'],
                              'all_types': G.summarise(main_recs[t['text_id']][:Rd], 'G')['median']}
    desc['D8_count_ge_2_vs_all_types'] = dec8

    # per text: types per N, hapax share, mean L, interval width, distinct units [D15]; B against the panel's
    # relation between G_EB and type-token ratio and mean L [D8]
    pts = {t['text_id']: per_text_stats(main_recs[t['text_id']], t['G']) for t in texts}
    pts['B'] = per_text_stats(brecs, bsum['G'])
    desc['per_text'] = pts
    ids = [t['text_id'] for t in texts]
    X = np.array([[1.0, pts[i]['types_per_N'] / pts[i]['tokens_median'], pts[i]['mean_L']] for i in ids])
    y = np.array([t['G']['median'] for t in texts])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    sd = float(np.sqrt(np.sum(resid ** 2) / max(len(y) - 3, 1)))
    xb = np.array([1.0, pts['B']['types_per_N'] / pts['B']['tokens_median'], pts['B']['mean_L']])
    rb = float(bsum['G']['median'] - xb @ beta)
    desc['B_vs_panel_relation'] = {'model': 'G_EB median ~ 1 + type-token ratio + mean L (OLS over the panel)',
                                   'coef': [float(b) for b in beta], 'B_predicted': float(xb @ beta),
                                   'B_observed': bsum['G']['median'], 'B_residual': rb, 'panel_residual_sd': sd,
                                   'B_residual_z': rb / sd if sd > 0 else None,
                                   'B_residual_rank_from_top': int(1 + np.sum(resid > rb)), 'n_panel': len(y)}

    # B on PHASE_821's G_edge, judged against PHASE_821's calibration panel with its own rules
    c821 = json.loads((P821 / f'results/cal821{tag}.json').read_text(encoding='utf-8'))
    p821_panel = [{'text_id': tid, 'cls': v['cls'], 'lang': v['lang'], 'G': v['G'], 'Gn': v['Gn']}
                  for tid, v in c821['texts'].items()]
    g821 = p821('g821')
    gsum = {k: g821.summarise(rec[('g821', 'B')], k) for k in ('G', 'Gn', 'e_init', 'e_fin')}
    meds821 = sorted((t['G']['median'] for t in p821_panel), reverse=True)
    desc['B_on_G_edge_821'] = {'status': 'uncalibrated: PHASE_821 code check C3 failed; no labels (confirmation S8)',
                               'R': Rg, 'B': gsum,
                               'B_rank_from_top_among_821_medians': int(1 + sum(m > gsum['G']['median'] for m in meds821)),
                               'n_821_panel': len(meds821),
                               'panel_G_median': {t['text_id']: t['G']['median'] for t in p821_panel}}

    # B variants (real B only) on G_EB, placed descriptively against the decisive panel
    for k in [k for k in keys if k[0] == 'bvar']:
        s = CAL.summ(rec[k])
        bvar[k[1]].update({'G': s['G'], 'Gn': s['Gn'], 'labels': lab_summary(G.place(s, texts, texts_sens, selection))})
    desc['B_variants'] = bvar if not smoke else 'real B only (not run in the smoke)'

    # in-period ordering (14th-15th c.)
    desc['in_period_order'] = sorted([(t['text_id'], t['G']['median']) for t in texts if byid[t['text_id']]['in_period']]
                                     + [('B', bsum['G']['median'])], key=lambda x: -x[1])
    desc['P5'] = {t['text_id']: ('P5 < 8' if t['p5_lt8'] else 'phrase-repeating') for t in texts}
    desc['runtime_s'] = time.time() - T0
    (RES / f'run822{tag}_desc.json').write_text(json.dumps(desc, indent=1, default=str), encoding='utf-8')
    log(f"descriptives done; runtime {desc['runtime_s']:.0f} s")
    CAL.LOG.close(); CAL.LOG = None


if __name__ == '__main__':
    w = 4
    if '--workers' in sys.argv:
        w = int(sys.argv[sys.argv.index('--workers') + 1])
    if '--desc' in sys.argv:
        descriptives('--smoke' in sys.argv, w)
    else:
        decisive('--smoke' in sys.argv, w)
