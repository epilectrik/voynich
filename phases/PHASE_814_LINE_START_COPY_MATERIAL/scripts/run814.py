#!/usr/bin/env python3
"""PHASE_814 locked run (v2): B's interior start pairs against a no-copy and a copy-made version of B's own link.

Steps (PRE_REGISTRATION section 5):
  1. provenance; the skeleton and the five PHASE_813 generated files are checked against run813.json;
  2. design inputs from the authors' copier (PHASE_813 timing members 5000-5039 of ts_align100): the copy-kin targets
     and the copy count (changed-glyph aligned copies per member on scored interior lag-1 pairs); COPY_RATE = count /
     B's scored interior lag-1 pairs with different first glyphs;
  3. Currier B: KOFF, K1OFF, KALL, K1DIAG under X (NPERM draws: placement reference; NREF draws: record and B's own
     test) and the last-word guard KOFF_WL;
  4. plants NOCOPY, COPY_C (primary), GLYPH, COPY_CELLRATE, COPY_C_START (secondary), R = 1,000 each;
  5. PHASE_813's generator members, 5 ensembles x 1,000, read from disk (secondary);
  6. placements of B's excess, labels, the main reading, the concordance and sensitivity notes;
  7. descriptive, post hoc: the cell-pattern comparison from PHASE_813's committed tables (Q2).
Modes: default = locked run (needs the tag LOCK_TAG and unchanged input checksums). PHASE814_SMOKE=1 = scrambled smoke:
B, every plant and every member have their first and last words exchanged once under X before measurement (every
scored position), 12 per reference, seeds disjoint from the run's (base 8140), outputs in results/audit.
--write-checksums writes results/input_checksums814.json (lock step). No other argument is read.
"""
import hashlib
import json
import multiprocessing as mp
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lsq814 as L  # noqa: E402

PHD = HERE.parent
ROOT = L.ROOT
SMOKE = os.environ.get('PHASE814_SMOKE') == '1'
OUT = PHD / 'results' / ('audit' if SMOKE else '')
STEM = 'smoke_run814' if SMOKE else 'run814'
CHECKSUMS = PHD / 'results' / 'input_checksums814.json'
LOCK_TAG = 'phase814-lock'
SEED = 8140 if SMOKE else 814                     # the smoke never uses the run's seeds (design audit D2)
R = 12 if SMOKE else 1000
NPERM, NREF = L.NPERM, L.NREF
WORKERS = 4
ALPHA = 0.01
GUARD_ALPHA = 0.05
MAX_BAD = 0.05
PRIMARY = ('NOCOPY', 'COPY_C')
SCORED_POSITIONS = (0, -1)                        # first words (the test) and last words (the guard)
_G = {}


def git(*a):
    try:
        return subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    except Exception:
        return None


def input_files():
    ph = L.PH
    for p in (ph / 'PHASE_757_NAIBBE_RIVAL_PANEL' / 'scripts', ph / 'PHASE_778_GRILLE_RIVAL_PANEL' / 'scripts'):
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))
    import grille778  # noqa: F401  (ctl786.skeleton imports it lazily; import it here so it and its imports are hashed)
    fs = sorted((PHD / 'scripts').glob('*.py')) + sorted((PHD / 'scripts' / 'audit').glob('*.py'))
    fs += [Path(m.__file__).resolve() for m in list(sys.modules.values())          # every imported phase module
           if getattr(m, '__file__', None) and str(Path(m.__file__).resolve()).startswith(str(ph.resolve()))]
    fs += [L.RUN813, ph / 'PHASE_813_ALIGNED_COPY_LINE_STARTS' / 'results' / 'run813_members.json',
           L.GEN813 / 'timing_run813_ts_align100.jsonl',                    # design inputs (audit D12)
           ROOT / 'scripts' / 'voynich.py', PHD / 'PRE_REGISTRATION.md']
    return sorted(set(Path(f).resolve() for f in fs))


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def provenance():
    cur = {str(p.relative_to(ROOT)).replace('\\', '/'): sha(p) for p in input_files()}
    locked = json.loads(CHECKSUMS.read_text(encoding='utf-8')) if CHECKSUMS.exists() else {}
    changed = sorted(k for k in set(cur) | set(locked) if cur.get(k) != locked.get(k)) if locked else None
    return {'git_head': git('rev-parse', 'HEAD'), 'lock_tag': git('rev-parse', f'{LOCK_TAG}^{{commit}}'),
            'lock_tag_name': LOCK_TAG, 'checksums': cur, 'changed_since_lock_checksums': changed,
            'allow_unlocked': bool(os.environ.get('ALLOW_UNLOCKED'))}


# ------------------------------------------------------------------ workers
def init(targets, copy_rate):
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    sk = L.S.skeleton()
    merged = L.S.merged_flags(sk)
    pB = L.S.paragraphs(sk, sk['lines'], merged)
    _G.update(sk=sk, merged=merged, pB=pB, lex=L.lexicon(pB), rates=L.link_rates(L.b_cells()), targets=targets,
              copy_rate=copy_rate)


def _row(r):
    return {s: {x: r[s][x] for x in ('obs', 'null_mean', 'null_sd', 'z', 'excess', 'p_two_sided')} for s in L.STATS}


def one(task):
    t0 = time.time()
    kind, i, m, ref = task
    name = L.PLANTS[i] if kind == 'plant' else L.ENSEMBLES[i]
    try:
        if kind == 'plant':
            st = {}
            paras, nc = L.make_plant(_G['pB'], L.PLANT_SPECS[name], np.random.default_rng([SEED, 10 + i, m]),
                                     _G['lex'], _G['rates'], _G['targets'], _G['copy_rate'], stats=st)
            if SMOKE:
                paras = L.exchange_once(paras, np.random.default_rng([SEED, 70 + i, m]), SCORED_POSITIONS)
            r = L.measure(paras, np.random.default_rng([SEED, 20 + i, m]), NPERM)
            row = {'ref': name, 'm': m, 'copies': nc,
                   'copy_kin_mean': float(np.mean(st['copy_kin'])) if st.get('copy_kin') else float('nan')}
        else:
            gen = L.read_member_at(*ref)
            paras = L.member_paragraphs(_G['sk'], _G['merged'], gen)
            ck, cn = L.aligned_copy_kin(_G['sk'], _G['merged'], gen)
            if SMOKE:
                paras = L.exchange_once(paras, np.random.default_rng([SEED, 80 + i, m]), SCORED_POSITIONS)
            r = L.measure(paras, np.random.default_rng([SEED, 30 + i, m]), NPERM)
            row = {'ref': name, 'm': m, 'seed': gen['seed'], 'aligned_copy_kin': ck, 'aligned_copies': cn}
        row.update(_row(r))
        row['meta'] = r['meta']
        row['status'] = 'ok' if np.isfinite(r['KOFF']['excess']) else 'no pairs'
    except Exception as ex:                      # a failing member is counted, never silently dropped
        row = {'ref': name, 'm': m, 'status': f'error: {ex!r}'}
    row['sec'] = time.time() - t0
    return row


# ------------------------------------------------------------------ labels and readings
def label1(pl, n_bad, n_total):
    """Single-statistic label (PHASE_812's placement terms): NOT REPRODUCED (outside), REPRODUCED (in band), TAIL."""
    if n_total == 0 or n_bad / n_total > MAX_BAD or pl.get('R', 0) == 0:
        return 'UNRESOLVED', ''
    if pl['outside']:
        return 'NOT REPRODUCED', pl['side']
    if pl['in_band']:
        return 'REPRODUCED', ''
    return 'TAIL', 'B high' if pl['B'] > pl['q95'] else 'B low'


def main_reading(cl, nl):
    """PRE_REGISTRATION section 5.3 (v2): from B's KOFF labels against COPY_C (cl) and NOCOPY (nl)."""
    if 'UNRESOLVED' in (cl[0], nl[0]):
        return 'UNRESOLVED'
    if nl == ('NOT REPRODUCED', 'B below'):
        return 'UNLIKE'
    if cl == ('NOT REPRODUCED', 'B above'):
        return 'ABOVE COPY'
    c_below = cl == ('NOT REPRODUCED', 'B below')
    n_above = nl == ('NOT REPRODUCED', 'B above')
    if c_below and n_above:
        return 'BETWEEN'
    if c_below:
        return 'GLYPH-LEVEL (B in the no-copy upper tail)' if nl == ('TAIL', 'B high') else 'GLYPH-LEVEL'
    if n_above:
        return 'COPY-LEVEL (B in the copy lower tail)' if cl == ('TAIL', 'B low') else 'COPY-LEVEL'
    return 'NOT SEPARATED'


def q2_cells():
    """Descriptive, post hoc, seen before the lock (PHASE_813's committed tables): each member's off-diagonal FK
    cell-excess vector against the mean of the other members (leave-one-out), and B's against the mean of all;
    Pearson correlation. B's vector is noise-dominated (positive part 81.4 against 59.6 +- 5.3 under PHASE_813's null)
    and members have 176-276 off-diagonal pairs against B's 448 (design audit D11)."""
    r13 = json.loads(L.RUN813.read_text(encoding='utf-8'))
    rows = json.loads((L.RUN813.parent / 'run813_members.json').read_text(encoding='utf-8'))
    b = np.array(r13['B']['cell_excess'], dtype=float)
    off = ~np.eye(b.shape[0], dtype=bool)
    out = {}
    for e, name in enumerate(L.ENSEMBLES):
        X = np.array([np.array(r['cell_excess'], dtype=float)[off] for r in rows if r['e'] == e and 'cell_excess' in r])
        tot = X.sum(0)
        loo = [float(np.corrcoef(x, (tot - x) / (len(X) - 1))[0, 1]) for x in X]
        rb = float(np.corrcoef(b[off], tot / len(X))[0, 1])
        pl = L.S.place(rb, loo)
        out[name] = {'B_r': rb, 'members_r_median': pl['median'], 'members_r_q05': pl['q05'],
                     'members_r_q95': pl['q95'], 'n_le_B': pl['n_le_B'], 'R': pl['R']}
    return out


def main():
    if '--write-checksums' in sys.argv:
        cs = {str(p.relative_to(ROOT)).replace('\\', '/'): sha(p) for p in input_files()}
        CHECKSUMS.write_text(json.dumps(cs, indent=1), encoding='utf-8')
        print(f'wrote {CHECKSUMS} ({len(cs)} files)')
        return
    if len(sys.argv) > 1:
        raise SystemExit(f'unknown arguments {sys.argv[1:]}: run814.py takes no argument except --write-checksums')
    OUT.mkdir(parents=True, exist_ok=True)
    fh = open(OUT / f'{STEM}_log.txt', 'w', encoding='utf-8')

    def log(msg):
        print(msg, flush=True)
        fh.write(msg + '\n')
        fh.flush()
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    t0 = time.time()
    res = {'R': R, 'nperm': NPERM, 'nref': NREF, 'seed': SEED, 'smoke': SMOKE, 'provenance': provenance()}
    pv = res['provenance']
    if not SMOKE and not os.environ.get('ALLOW_UNLOCKED'):
        if not pv['lock_tag']:
            raise SystemExit(f'tag {LOCK_TAG} not found: the locked run needs the lock')
        if pv['changed_since_lock_checksums']:
            raise SystemExit(f'input files differ from the lock checksums: {pv["changed_since_lock_checksums"]}')

    # 1. skeleton and PHASE_813's generated members, as recorded
    r13 = json.loads(L.RUN813.read_text(encoding='utf-8'))
    sk = L.S.skeleton()
    merged = L.S.merged_flags(sk)
    assert L.T.skeleton_sha256(sk) == r13['skeleton_sha256'], 'skeleton differs from PHASE_813 record'
    paths, index = {}, {}
    for e, name in enumerate(L.ENSEMBLES):
        p = ROOT / r13['generated'][name]['file']
        assert sha(p) == r13['generated'][name]['sha256'], f'{name}: generated file differs from PHASE_813 record'
        paths[name] = p
        index[name] = L.index_members(p)[:R]
        assert [x['sha'] for x in index[name]] == r13['generated'][name]['member_sha256'][:R], name
    res['generated'] = {n: {'file': r13['generated'][n]['file'], 'sha256': r13['generated'][n]['sha256']}
                        for n in L.ENSEMBLES}
    res['skeleton_sha256'] = r13['skeleton_sha256']
    log(f'skeleton and PHASE_813 generated files verified against run813.json ({time.time() - t0:.0f} s)')

    # 2. design inputs from the authors' copier
    targets = L.author_kin_targets(sk, merged)
    count, copier_off, nmem = L.copier_copy_count(sk, merged)
    pB = L.S.paragraphs(sk, sk['lines'], merged)
    b_off = int(sum(len(b['pairs'][(1, 'off')][0]) for b in L.blocks(pB)))
    copy_rate = count / b_off
    tl = L.GEN813 / 'timing_run813_ts_align100.jsonl'
    res['design_inputs'] = {
        'targets': {'n': int(len(targets)), 'mean': float(targets.mean()), 'median': float(np.median(targets)),
                    'q10': float(np.quantile(targets, 0.1)), 'q90': float(np.quantile(targets, 0.9))},
        'copier_copies_per_member': count, 'copier_scored_off_pairs_per_member': copier_off, 'copier_members': nmem,
        'B_scored_lag1_off_pairs': b_off, 'COPY_RATE': copy_rate,
        'file': str(tl.relative_to(ROOT)).replace('\\', '/'), 'sha256': sha(tl)}
    log(f'design inputs: targets n {len(targets)} (mean {targets.mean():.3f}); copier copies per member {count:.2f} '
        f'over {nmem} members; B pairs {b_off}; COPY_RATE {copy_rate:.5f}')

    # 3. Currier B
    if SMOKE:
        pB = L.exchange_once(pB, np.random.default_rng([SEED, 98]), SCORED_POSITIONS)
    bref = L.measure(pB, np.random.default_rng([SEED, 99, 0]), NPERM, guard=True)
    brec = L.measure(pB, np.random.default_rng([SEED, 99, 1]), NREF, guard=True)
    res['B'] = {'placement_reference': bref, 'record': brec}
    log(f'B{" (SCRAMBLED at every scored position)" if SMOKE else ""}: pairs lag-1 off {bref["meta"]["pairs_lag1_off"]}, '
        f'lag-2 off {bref["meta"]["pairs_lag2_off"]}; scoreable lines {bref["meta"]["scoreable_lines"]}, '
        f'exchangeable {bref["meta"]["exchangeable_lines"]}')
    for s in L.STATS + ('KOFF_WL',):
        x = brec[s]
        log(f'   B {s:7s} obs {x["obs"]:.4f} null {x["null_mean"]:.4f} +- {x["null_sd"]:.4f} excess {x["excess"]:+.4f}'
            f' z {x["z"]:+.2f} p2 {x["p_two_sided"]:.4f}')
    (OUT / f'{STEM}.json').write_text(json.dumps(res, indent=1), encoding='utf-8')

    # 4-5. plants and members
    tasks = [('plant', k, m, None) for k in range(len(L.PLANTS)) for m in range(R)]
    tasks += [('member', e, m, (str(paths[n]), index[n][m]['offset'])) for e, n in enumerate(L.ENSEMBLES)
              for m in range(R)]
    rows = []
    with mp.Pool(WORKERS, initializer=init, initargs=(targets, copy_rate), maxtasksperchild=200) as pool:
        for r in pool.imap_unordered(one, tasks, chunksize=4):
            rows.append(r)
            if len(rows) % 500 == 0:
                log(f'  {len(rows)} of {len(tasks)} ({time.time() - t0:.0f} s)')
    rows.sort(key=lambda r: (r['ref'], r['m']))
    (OUT / f'{STEM}_members.json').write_text(json.dumps(rows), encoding='utf-8')

    # 6. placements, labels, reading
    refs = list(L.PLANTS) + list(L.ENSEMBLES)
    res['references'] = {}
    lab, lab_k1 = {}, {}
    for name in refs:
        mine = [r for r in rows if r['ref'] == name]
        ok = [r for r in mine if r['status'] == 'ok']
        pl = {s: L.S.place(bref[s]['excess'], [r[s]['excess'] for r in ok]) for s in L.STATS}
        lab[name] = label1(pl['KOFF'], len(mine) - len(ok), len(mine))
        lab_k1[name] = label1(pl['K1OFF'], len(mine) - len(ok), len(mine))
        info = {'role': 'primary' if name in PRIMARY else 'secondary', 'n_total': len(mine), 'n_bad': len(mine) - len(ok),
                'label_KOFF': list(lab[name]), 'label_K1OFF': list(lab_k1[name]), 'placement': pl,
                'z_median': {s: float(np.nanmedian([r[s]['z'] for r in ok])) for s in L.STATS} if ok else None,
                'pairs_lag1_off_range': [min(r['meta']['pairs_lag1_off'] for r in ok),
                                         max(r['meta']['pairs_lag1_off'] for r in ok)] if ok else None}
        if name in L.PLANTS:
            info['copies_median'] = float(np.median([r['copies'] for r in ok])) if ok else None
            ckp = [r['copy_kin_mean'] for r in ok if np.isfinite(r.get('copy_kin_mean', float('nan')))]
            info['copy_kin_mean'] = float(np.mean(ckp)) if ckp else None
        else:
            ck = [r['aligned_copy_kin'] for r in ok if np.isfinite(r['aligned_copy_kin'])]
            info['aligned_copy_kin_mean'] = float(np.mean(ck)) if ck else None
            info['aligned_copies_median'] = float(np.median([r['aligned_copies'] for r in ok])) if ok else None
        res['references'][name] = info
        log(f'== {name} ({info["role"]}): LABEL (KOFF) {lab[name][0]} {lab[name][1]} | K1OFF {lab_k1[name][0]} '
            f'{lab_k1[name][1]} | n {len(mine)}, bad {len(mine) - len(ok)}'
            + (f', copies median {info["copies_median"]:.0f}' if name in L.PLANTS and ok else '')
            + (f', realised copy kin {info["copy_kin_mean"]:.3f}' if name in L.PLANTS and info.get('copy_kin_mean') else ''))
        for s in L.STATS:
            y = pl[s]
            if y.get('R'):
                log(f'   {s:6s} excess: B {y["B"]:+.4f} | members median {y["median"]:+.4f} [q05 {y["q05"]:+.4f}, '
                    f'q95 {y["q95"]:+.4f}] range [{y["min"]:+.4f}, {y["max"]:+.4f}] | n>=B {y["n_ge_B"]}, '
                    f'n<=B {y["n_le_B"]}, p2 {y["p_two_sided"]:.4f}')
    b_det, guard = brec['KOFF'], brec['KOFF_WL']
    same_dir = bool(np.sign(guard['excess']) == np.sign(b_det['excess']))
    g_fires = bool(same_dir and guard['p_two_sided'] <= GUARD_ALPHA)
    res['B_test'] = {'KOFF_p2': b_det['p_two_sided'], 'KOFF_z': b_det['z'], 'KOFF_excess': b_det['excess'],
                     'call': ('ALIKE' if b_det['excess'] > 0 else 'UNLIKE') if b_det['p_two_sided'] <= ALPHA else 'NOT DETECTED',
                     'guard_KOFF_WL_p2': guard['p_two_sided'], 'guard_KOFF_WL_z': guard['z'],
                     'guard_same_direction': same_dir, 'guard_fires': g_fires}
    reading = main_reading(lab['COPY_C'], lab['NOCOPY'])
    reading_start = main_reading(lab['COPY_C_START'], lab['NOCOPY'])        # lexicon sensitivity (audit D8)
    reading_k1 = main_reading(lab_k1['COPY_C'], lab_k1['NOCOPY'])          # K1OFF concordance (audit D9)
    qualifiable = reading.split(' (')[0] in ('COPY-LEVEL', 'BETWEEN', 'ABOVE COPY')
    res['main_reading'] = {
        'reading': reading, 'guard_fires': g_fires, 'guard_qualifies': bool(g_fires and qualifiable),
        'drift_clause': qualifiable,
        'lexicon_sensitivity': {'reading_with_COPY_C_START': reading_start, 'changes': reading_start != reading},
        'K1OFF_concordance': {'reading_on_K1OFF': reading_k1, 'concordant': reading_k1 == reading},
        'labels_KOFF': {k: list(v) for k, v in lab.items()}, 'labels_K1OFF': {k: list(v) for k, v in lab_k1.items()}}
    log(f'B own test (KOFF, X, {NREF} draws): {res["B_test"]["call"]} (excess {b_det["excess"]:+.4f}, z {b_det["z"]:+.2f}, '
        f'p2 {b_det["p_two_sided"]:.4f}); guard KOFF_WL z {guard["z"]:+.2f}, p2 {guard["p_two_sided"]:.4f}, fires {g_fires}')
    log(f'MAIN READING (section 7): {reading}'
        + (' -- qualified by the guard: not separated from adjacent-line likeness' if res['main_reading']['guard_qualifies'] else '')
        + ('; first-word drift along the paragraph is not excluded' if qualifiable else ''))
    log(f'   lexicon sensitivity (COPY_C_START): {reading_start}{" -- CHANGES the reading" if reading_start != reading else ""}; '
        f'K1OFF: {reading_k1}{" (concordant)" if reading_k1 == reading else " (not concordant)"}')

    # 7. Q2 descriptive
    try:
        res['Q2_cells_descriptive'] = q2_cells()
        for n, v in res['Q2_cells_descriptive'].items():
            log(f'   Q2 (descriptive, post hoc, seen before the lock) {n}: B r {v["B_r"]:+.3f} | members LOO r median '
                f'{v["members_r_median"]:+.3f} [q05 {v["members_r_q05"]:+.3f}, q95 {v["members_r_q95"]:+.3f}], '
                f'members at or below B {v["n_le_B"]} of {v["R"]}')
    except Exception as ex:
        res['Q2_cells_descriptive'] = {'error': repr(ex)}
    log(f'runtime {time.time() - t0:.0f} s')
    (OUT / f'{STEM}.json').write_text(json.dumps(res, indent=1), encoding='utf-8')
    fh.close()


if __name__ == '__main__':
    main()
