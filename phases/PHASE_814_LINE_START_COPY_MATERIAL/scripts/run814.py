#!/usr/bin/env python3
"""PHASE_814 locked run: B's line-start pairs against copy-made and glyph-level links of B's own strength.

Steps (PRE_REGISTRATION section 5):
  1. provenance; the five PHASE_813 generated files are checked against the SHA-256 recorded in run813.json;
  2. the authors' copy-kin targets (PHASE_813 timing members 5000-5039, ts_align100);
  3. Currier B: KOFF, K1OFF, KALL, K1DIAG under X (NPERM draws, the placement reference; NREF draws, the record and
     B's own test) and the third-word guard KOFF_W3;
  4. plants GLYPH, COPY_L, COPY_LT, R = 1,000 each (B-derived; B's glyph sequence kept);
  5. PHASE_813's generator members, 5 ensembles x 1,000, read from disk (never scored on these statistics before);
  6. placements of B's KOFF excess against each reference; labels; the main reading; the implication flags;
  7. descriptive: the cell-pattern comparison from PHASE_813's committed member tables (Q2, post hoc).
Modes: default = locked run (needs the tag LOCK_TAG and unchanged input checksums); PHASE814_SMOKE=1 = scrambled smoke
(B replaced by one X draw of itself; members' first words exchanged once under X; 12 per reference; results/audit).
--write-checksums writes results/input_checksums814.json (lock step).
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
SEED = 814
R = 12 if SMOKE else 1000
NPERM, NREF = L.NPERM, L.NREF
WORKERS = 4
ALPHA = 0.01
GUARD_ALPHA = 0.05
MAX_BAD = 0.05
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
    fs += [ph / 'PHASE_813_ALIGNED_COPY_LINE_STARTS' / 'scripts' / n for n in ('lsq813.py', 'exact813.py')]
    fs += [ph / 'PHASE_812_LINE_START_GENERATORS' / 'scripts' / 'lsq812.py',
           ph / 'PHASE_811_LINE_START_SEQUENCE' / 'scripts' / 'lsq811.py',
           ph / 'PHASE_787_LINE_START_MECHANISM' / 'scripts' / 'ls787.py']
    fs += [Path(m.__file__).resolve() for m in list(sys.modules.values())          # every imported phase module
           if getattr(m, '__file__', None) and str(Path(m.__file__).resolve()).startswith(str(ph.resolve()))]
    fs += [L.RUN813, ph / 'PHASE_813_ALIGNED_COPY_LINE_STARTS' / 'results' / 'run813_members.json',
           ROOT / 'scripts' / 'voynich.py', PHD / 'PRE_REGISTRATION.md']
    return sorted(set(fs))


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def provenance():
    cur = {str(p.relative_to(ROOT)).replace('\\', '/'): sha(p) for p in input_files()}
    locked = json.loads(CHECKSUMS.read_text(encoding='utf-8')) if CHECKSUMS.exists() else {}
    changed = sorted(k for k in set(cur) | set(locked) if cur.get(k) != locked.get(k)) if locked else None
    return {'git_head': git('rev-parse', 'HEAD'), 'lock_tag': git('rev-parse', f'{LOCK_TAG}^{{commit}}'),
            'lock_tag_name': LOCK_TAG, 'checksums': cur, 'changed_since_lock_checksums': changed,
            'allow_unlocked': bool(os.environ.get('ALLOW_UNLOCKED'))}


# ------------------------------------------------------------------ scrambling (smoke only)
def exchange_once(paras, rng):
    """One X draw: scoreable body first words exchanged among lines sharing their first glyph."""
    paras = [{**p, 'lines': [list(ws) for ws in p['lines']]} for p in paras]
    for sp in L.scored_paragraphs(paras):
        body = sp['body']
        cls = {}
        for i, ws in enumerate(body):
            if ws and L.scoreable(ws[0]):
                cls.setdefault(L.u1(ws[0]), []).append(i)
        for idx in cls.values():
            ws = [body[i][0] for i in idx]
            for i, j in zip(idx, rng.permutation(len(idx))):
                body[i][0] = ws[j]
    return paras


# ------------------------------------------------------------------ workers
def init(targets):
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    sk = L.S.skeleton()
    merged = L.S.merged_flags(sk)
    pB = L.S.paragraphs(sk, sk['lines'], merged)
    _G.update(sk=sk, merged=merged, pB=pB, lex=L.lexicon(pB), rates=L.link_rates(L.b_cells()), targets=targets)


def _row(r):
    return {s: {x: r[s][x] for x in ('obs', 'null_mean', 'null_sd', 'z', 'excess', 'p_two_sided')} for s in L.STATS}


def one(task):
    t0 = time.time()
    kind, i, m, ref = task
    try:
        if kind == 'plant':
            name = L.PLANTS[i]
            paras, nc = L.plant(_G['pB'], name, np.random.default_rng([SEED, 10 + i, m]), _G['lex'], _G['rates'],
                                _G['targets'])
            if SMOKE:
                paras = exchange_once(paras, np.random.default_rng([SEED, 70 + i, m]))
            r = L.measure(paras, np.random.default_rng([SEED, 20 + i, m]), NPERM)
            row = {'ref': name, 'm': m, 'copies': nc}
        else:
            name = L.ENSEMBLES[i]
            gen = L.read_member_at(*ref)
            paras = L.member_paragraphs(_G['sk'], _G['merged'], gen)
            ck, cn = L.aligned_copy_kin(_G['sk'], _G['merged'], gen)
            if SMOKE:
                paras = exchange_once(paras, np.random.default_rng([SEED, 80 + i, m]))
            r = L.measure(paras, np.random.default_rng([SEED, 30 + i, m]), NPERM)
            row = {'ref': name, 'm': m, 'seed': gen['seed'], 'aligned_copy_kin': ck, 'aligned_copies': cn}
        row.update(_row(r))
        row['meta'] = r['meta']
        row['status'] = 'ok' if np.isfinite(r['KOFF']['excess']) else 'no pairs'
    except Exception as ex:                      # a failing member is counted, never silently dropped
        row = {'ref': L.PLANTS[i] if kind == 'plant' else L.ENSEMBLES[i], 'm': m, 'status': f'error: {ex!r}'}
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


def main_reading(lab):
    """PRE_REGISTRATION section 7: from B's labels against COPY_LT and GLYPH on KOFF."""
    cl, gl = lab['COPY_LT'], lab['GLYPH']
    if 'UNRESOLVED' in (cl[0], gl[0]):
        return 'UNRESOLVED'
    if gl == ('NOT REPRODUCED', 'B below'):
        return 'UNLIKE'
    if cl == ('NOT REPRODUCED', 'B above'):
        return 'ABOVE COPY'
    c_out_below = cl == ('NOT REPRODUCED', 'B below')
    g_out_above = gl == ('NOT REPRODUCED', 'B above')
    if c_out_below and g_out_above:
        return 'BETWEEN'
    if c_out_below:
        return 'GLYPH-LEVEL'
    if g_out_above:
        return 'COPY-LEVEL'
    return 'NOT SEPARATED'


def q2_cells():
    """Descriptive (post hoc; PHASE_813's committed tables): each member's off-diagonal FK cell-excess vector against
    the mean of the other members (leave-one-out), and B's against the mean of all; Pearson correlation."""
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

    # 1. PHASE_813's generated members: files as recorded
    r13 = json.loads(L.RUN813.read_text(encoding='utf-8'))
    paths, index = {}, {}
    for e, name in enumerate(L.ENSEMBLES):
        p = ROOT / r13['generated'][name]['file']
        h = sha(p)
        assert h == r13['generated'][name]['sha256'], f'{name}: generated file differs from PHASE_813 record'
        paths[name] = p
        index[name] = L.index_members(p)[:R]
        assert [x['sha'] for x in index[name]] == r13['generated'][name]['member_sha256'][:R], name
    res['generated'] = {n: {'file': r13['generated'][n]['file'], 'sha256': r13['generated'][n]['sha256']}
                        for n in L.ENSEMBLES}
    log(f'PHASE_813 generated files verified against run813.json ({time.time() - t0:.0f} s)')

    # 2. targets
    sk = L.S.skeleton()
    merged = L.S.merged_flags(sk)
    targets = L.author_kin_targets(sk, merged)
    tl = L.GEN813 / 'timing_run813_ts_align100.jsonl'
    res['targets'] = {'n': int(len(targets)), 'mean': float(targets.mean()), 'median': float(np.median(targets)),
                      'q10': float(np.quantile(targets, 0.1)), 'q90': float(np.quantile(targets, 0.9)),
                      'file': str(tl.relative_to(ROOT)).replace('\\', '/'), 'sha256': sha(tl)}
    log(f'authors\' copy-kin targets: n {len(targets)}, mean {targets.mean():.3f}, median {np.median(targets):.3f}')

    # 3. Currier B
    pB = L.S.paragraphs(sk, sk['lines'], merged)
    if SMOKE:
        pB = exchange_once(pB, np.random.default_rng([SEED, 98]))
    bref = L.measure(pB, np.random.default_rng([SEED, 99, 0]), NPERM, guard=True)
    brec = L.measure(pB, np.random.default_rng([SEED, 99, 1]), NREF, guard=True)
    res['B'] = {'placement_reference': bref, 'record': brec}
    log(f'B{" (SCRAMBLED: one X draw)" if SMOKE else ""}: pairs lag-1 off {bref["meta"]["pairs_lag1_off"]}, '
        f'lag-2 off {bref["meta"]["pairs_lag2_off"]}; scoreable lines {bref["meta"]["scoreable_lines"]}, '
        f'exchangeable {bref["meta"]["exchangeable_lines"]}')
    for s in L.STATS + ('KOFF_W3',):
        x = brec[s]
        log(f'   B {s:7s} obs {x["obs"]:.4f} null {x["null_mean"]:.4f} +- {x["null_sd"]:.4f} excess {x["excess"]:+.4f}'
            f' z {x["z"]:+.2f} p2 {x["p_two_sided"]:.4f}')
    (OUT / f'{STEM}.json').write_text(json.dumps(res, indent=1), encoding='utf-8')

    # 4-5. plants and members
    tasks = [('plant', k, m, None) for k in range(len(L.PLANTS)) for m in range(R)]
    tasks += [('member', e, m, (str(paths[n]), index[n][m]['offset'])) for e, n in enumerate(L.ENSEMBLES)
              for m in range(R)]
    rows = []
    with mp.Pool(WORKERS, initializer=init, initargs=(targets,), maxtasksperchild=200) as pool:
        for r in pool.imap_unordered(one, tasks, chunksize=4):
            rows.append(r)
            if len(rows) % 500 == 0:
                log(f'  {len(rows)} of {len(tasks)} ({time.time() - t0:.0f} s)')
    rows.sort(key=lambda r: (r['ref'], r['m']))
    (OUT / f'{STEM}_members.json').write_text(json.dumps(rows), encoding='utf-8')

    # 6. placements, labels, reading
    refs = list(L.PLANTS) + list(L.ENSEMBLES)
    res['references'] = {}
    lab = {}
    for name in refs:
        mine = [r for r in rows if r['ref'] == name]
        ok = [r for r in mine if r['status'] == 'ok']
        pl = {s: L.S.place(bref[s]['excess'], [r[s]['excess'] for r in ok]) for s in L.STATS}
        lab[name] = label1(pl['KOFF'], len(mine) - len(ok), len(mine))
        info = {'n_total': len(mine), 'n_bad': len(mine) - len(ok), 'label_KOFF': list(lab[name]), 'placement': pl,
                'z_median': {s: float(np.nanmedian([r[s]['z'] for r in ok])) for s in L.STATS} if ok else None,
                'pairs_lag1_off_range': [min(r['meta']['pairs_lag1_off'] for r in ok),
                                         max(r['meta']['pairs_lag1_off'] for r in ok)] if ok else None}
        if name in L.PLANTS:
            info['copies_median'] = float(np.median([r['copies'] for r in ok])) if ok else None
        else:
            ck = [r['aligned_copy_kin'] for r in ok if np.isfinite(r['aligned_copy_kin'])]
            info['aligned_copy_kin_mean'] = float(np.mean(ck)) if ck else None
            info['aligned_copies_median'] = float(np.median([r['aligned_copies'] for r in ok])) if ok else None
        res['references'][name] = info
        x = pl['KOFF']
        log(f'== {name}: LABEL (KOFF) {lab[name][0]} {lab[name][1]} | n {len(mine)}, bad {len(mine) - len(ok)}')
        for s in L.STATS:
            y = pl[s]
            if y.get('R'):
                log(f'   {s:6s} excess: B {y["B"]:+.4f} | members median {y["median"]:+.4f} [q05 {y["q05"]:+.4f}, '
                    f'q95 {y["q95"]:+.4f}] range [{y["min"]:+.4f}, {y["max"]:+.4f}] | n>=B {y["n_ge_B"]}, '
                    f'n<=B {y["n_le_B"]}, p2 {y["p_two_sided"]:.4f}')
    b_det = brec['KOFF']
    guard = brec['KOFF_W3']
    same_dir = np.sign(guard['excess']) == np.sign(b_det['excess'])
    res['B_test'] = {'KOFF_p2': b_det['p_two_sided'], 'KOFF_z': b_det['z'],
                     'call': ('ALIKE' if b_det['excess'] > 0 else 'UNLIKE') if b_det['p_two_sided'] <= ALPHA else 'NOT DETECTED',
                     'guard_KOFF_W3_p2': guard['p_two_sided'], 'guard_same_direction': bool(same_dir),
                     'guard_fires': bool(same_dir and guard['p_two_sided'] <= GUARD_ALPHA)}
    reading = main_reading(lab)
    g_fires = res['B_test']['guard_fires']
    res['main_reading'] = {'reading': reading, 'labels': {k: list(v) for k, v in lab.items()},
                           'guard_fires': g_fires,
                           'guard_qualifies': bool(g_fires and reading in ('COPY-LEVEL', 'BETWEEN', 'ABOVE COPY')),
                           'secondary': {k: list(lab[k]) for k in ('COPY_L', 'ts_align100', 'ts_page')}}
    log(f'B own test (KOFF, X, {NREF} draws): {res["B_test"]["call"]} (z {b_det["z"]:+.2f}, p2 {b_det["p_two_sided"]:.4f});'
        f' guard KOFF_W3 z {guard["z"]:+.2f}, p2 {guard["p_two_sided"]:.4f}, fires {g_fires}')
    log(f'MAIN READING (section 7): {reading}' + (' -- qualified by the guard: not separated from adjacent-line likeness'
                                                   if res['main_reading']['guard_qualifies'] else ''))

    # 7. Q2 descriptive
    try:
        res['Q2_cells_descriptive'] = q2_cells()
        for n, v in res['Q2_cells_descriptive'].items():
            log(f'   Q2 (descriptive, post hoc) {n}: B r {v["B_r"]:+.3f} | members LOO r median {v["members_r_median"]:+.3f}'
                f' [q05 {v["members_r_q05"]:+.3f}, q95 {v["members_r_q95"]:+.3f}], n<=B {v["n_le_B"]} of {v["R"]}')
    except Exception as ex:
        res['Q2_cells_descriptive'] = {'error': repr(ex)}
    log(f'runtime {time.time() - t0:.0f} s')
    (OUT / f'{STEM}.json').write_text(json.dumps(res, indent=1), encoding='utf-8')
    fh.close()


if __name__ == '__main__':
    main()
