#!/usr/bin/env python3
"""PHASE_813 locked run (PRE_REGISTRATION.md section 5). Run once, after the tag phase813-lock.

1. Generation: for each ensemble, R members from Timm & Schinner's code on Currier B's skeleton (one JVM per ensemble,
   idle priority, seeds lsq813.gen_seed), written to external/phase813_gen (gitignored); file and member hashes are
   recorded in results.
2. Measurement: each member under PHASE_811's null N and N_B4 (NNULL draws, exact813 hybrid sampler), FK primary and
   R15 record; Currier B with the same NNULL (placement reference) and NREF (record).
3. Labels: lsq812.ensemble_label, unchanged. Profile readings (section 5.3): B's placement on G2L2_FK, SAME_RATIO and
   X_ROW_S_FK for every ensemble. Descriptive: start-pair cell excess in B's FK labels.

Smoke mode (environment PHASE813_SMOKE=1): SMOKE_R members per ensemble, generated twice (the second time in reverse
seed order, in another JVM) to check that a seed gives the same member; every member SCRAMBLED (line order shuffled
inside each paragraph) before measurement and every measurement run twice in the pool; output to results/audit/
smoke_run813*. No real member statistic is produced in smoke mode.
Timing smoke (PHASE813_SMOKE=timing; design audit D13 d): TIMING_R UNSCRAMBLED members per ensemble (seeds of the run's
form but offset by TIMING_OFFSET, outside the run's range), measured at pool scale; only seconds, exact-branch use, DP
size, worker memory and realised source shares are written (results/audit/timing_run813*). No statistic is written or
printed. Nothing runs at import.
"""
import hashlib
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lsq813 as T  # noqa: E402

S, Q = T.S, T.Q
PHD = T.PHD
SEED = 813
R = 1000
NNULL = 500
NREF = 5000
WORKERS = 4                                   # audit D13 (b)
MODE = os.environ.get('PHASE813_SMOKE', '')
SMOKE = MODE == '1'
TIMING = MODE == 'timing'
SMOKE_R = 12
TIMING_R = 40
TIMING_OFFSET = 5000                          # timing members use member indices 5000..5039 (run: 0..999)
OUT = PHD / 'results' / ('audit' if (SMOKE or TIMING) else '')
STEM = 'smoke_run813' if SMOKE else 'timing_run813' if TIMING else 'run813'
CHECKSUMS = PHD / 'results' / 'input_checksums813.json'
LOCK_TAG = 'phase813-lock2'      # lock amendment 1 (PRE_REGISTRATION section 11): members streamed from file offsets
PROFILE = ('G2L2_FK', 'X_ROW_S_FK')
_G = {}


def input_files():
    """Every file the run reads code or parameters from."""
    P = T.PH
    fs = [T.HERE / 'lsq813.py', T.HERE / 'exact813.py', Path(__file__).resolve(), S.HERE / 'lsq812.py',
          S.ROOT / 'scripts' / 'voynich.py', S.L6.HFILE]
    for d in (P / 'PHASE_811_LINE_START_SEQUENCE' / 'scripts', P / 'PHASE_786_LINE_START_AVOIDANCE' / 'scripts',
              P / 'PHASE_788_LINE_START_POSITION' / 'scripts', P / 'PHASE_778_GRILLE_RIVAL_PANEL' / 'scripts'):
        fs += sorted(d.glob('*.py'))
    fs += T.java_sources()
    fs += [T.TS_DIR / 'executable' / 'conf.properties', T.JDK_BIN.parent / 'release']
    return [f.resolve() for f in fs]


def checksums():
    return {str(f.relative_to(S.ROOT.resolve())).replace('\\', '/'): hashlib.sha256(f.read_bytes()).hexdigest()
            for f in input_files()}


def provenance():
    git = lambda *a: subprocess.run(['git', *a], cwd=T.HERE, capture_output=True, text=True).stdout.strip()  # noqa: E731
    cs = checksums()
    locked = json.loads(CHECKSUMS.read_text(encoding='utf-8')) if CHECKSUMS.exists() else {}
    changed = sorted(k for k in set(cs) | set(locked) if cs.get(k) != locked.get(k))
    return {'git_head': git('rev-parse', 'HEAD'), 'lock_tag': git('rev-parse', f'{LOCK_TAG}^{{commit}}'), 'lock_tag_name': LOCK_TAG,
            'timm_selfcitation_commit': T._git_head(T.TS_DIR), 'root_resolved': str(S.ROOT.resolve()),
            'allow_unlocked': os.environ.get('ALLOW_UNLOCKED', ''),
            'checksums': cs, 'changed_since_lock_checksums': changed}


def _init(sk, merged, cells):
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    _G['sk'], _G['merged'], _G['cells'] = sk, merged, cells


def one(task):
    e, m, rep, ref = task
    gen = read_member_at(*ref) if isinstance(ref, tuple) else ref    # amendment 1: the worker reads its own member
    name = T.ENSEMBLES[e]
    t0 = time.time()
    row = {'e': e, 'm': m, 'rep': rep, 'pid': os.getpid(), 'seed': gen.get('seed')}
    try:
        if 'error' in gen:
            raise RuntimeError(f'generator: {gen["error"]}')
        lines = T.place_member(_G['sk'], gen['lines'], name)
        row['hash'] = S.lines_hash(lines)
        ps = S.paragraphs(_G['sk'], lines, _G['merged'])
        if SMOKE:
            ps = S.K.scramble(ps, np.random.default_rng([SEED, e, m, 7]))
        r = T.measure(ps, np.random.default_rng([SEED, e, m]), NNULL, cells=_G['cells'])
    except Exception as err:                        # recorded, counted against the ensemble (lsq812 skip rule)
        row.update({'status': f'error: {type(err).__name__}: {err}', 'sec': time.time() - t0})
        return row
    row['status'] = 'ok'
    try:                                            # descriptive only; never makes the member bad (E5)
        row['shares'] = T.source_shares(_G['sk'], gen, _G['merged'])
    except Exception as err:
        row['shares_error'] = f'{type(err).__name__}: {err}'
    if TIMING:                                      # no statistic leaves the worker in timing mode
        import psutil
        mi = psutil.Process().memory_info()
        row.update({'exact_paragraphs': r['meta']['exact_paragraphs'] + r['meta']['exact_paragraphs_B4'],
                    'max_dp_states': r['meta']['max_dp_states'], 'exact_sec': r['meta']['exact_sec'],
                    'peak_mb': getattr(mi, 'peak_wset', mi.rss) / 2 ** 20, 'sec': time.time() - t0})
        return row
    row['z'] = {k: r[k]['z'] for k in S.STATS if k in r}
    row['z'].update({f'{k}_EX': r[k]['excess'] for k in ('G2_FK', 'ASYM_FK', 'G2_R15', 'ASYM_R15')})   # guard
    row['excess'] = {k: r[k]['excess'] for k in ('G2_FK', 'ASYM_FK', 'G2_R15', 'ASYM_R15')}
    row['per_pair'] = {k: r[k]['excess_per_pair'] for k in T.PER_PAIR}
    row['meta'] = {k: v for k, v in r['meta'].items() if k != 'labels_FK'}
    row['labels_FK'] = r['meta']['labels_FK']
    row['cell_excess'] = (np.array(r['cells']['obs']) - np.array(r['cells']['null_mean'])).round(3).tolist()
    row['sec'] = time.time() - t0
    return row


def generate_all(sk, nm, suffix=''):
    """One JVM per ensemble, in parallel threads; -> {name: path}."""
    classes = T.build_java()
    T.GEN.mkdir(parents=True, exist_ok=True)

    def job(e):
        name = T.ENSEMBLES[e]
        seeds = [T.gen_seed(e, m + M0) for m in range(nm)]
        if suffix == '_rev':
            seeds = seeds[::-1]
        path = T.GEN / f'{STEM}_{name}{suffix}.jsonl'
        T.generate(name, seeds, path, classes, sk)
        return name, path
    with ThreadPoolExecutor(len(T.ENSEMBLES)) as ex:
        return dict(ex.map(job, range(len(T.ENSEMBLES))))


M0 = TIMING_OFFSET if TIMING else 0


def share_summary(ok):
    """Mean realised source shares over members, for all non-initial lines and for interior lines (E2)."""
    ok = [r for r in ok if 'shares' in r]
    if not ok:
        return None
    out = {}
    for pop, get in (('all', lambda r: r['shares']), ('interior', lambda r: r['shares']['interior'])):
        d = {k: float(np.mean([get(r)[k] for r in ok])) for k in ('A', 'I', 'F', 'calls_mean')}
        a = [get(r)['A_keeps_first_glyph'] for r in ok if np.isfinite(get(r)['A_keeps_first_glyph'])]
        d['A_keeps_first_glyph'] = float(np.mean(a)) if a else None
        out[pop] = d
    out['shares_errors'] = sum('shares_error' in r for r in ok)
    return out


def index_members(path):
    """Amendment 1: one pass over a generated JSONL file, keeping only each member's seed, byte offset, error flag and
    line hash. The main process never holds the members (attempt 1 held all 5,000, about 1 GB of JSON, and was stopped
    for low system memory before any member was measured)."""
    out = []
    with open(path, 'rb') as f:
        while True:
            off = f.tell()
            raw = f.readline()
            if not raw:
                break
            if not raw.strip():
                continue
            x = json.loads(raw.decode('utf-8'))
            out.append({'seed': x['seed'], 'offset': off, 'error': 'error' in x,
                        'sha': hashlib.sha256(raw.rstrip(b'\r\n')).hexdigest()})
            del x
    return out


def read_member_at(path, offset):
    with open(path, 'rb') as f:
        f.seek(offset)
        return json.loads(f.readline().decode('utf-8'))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    fh = open(OUT / f'{STEM}_log.txt', 'w', encoding='utf-8')

    def log(msg):
        print(msg, flush=True)
        fh.write(msg + '\n')
        fh.flush()
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    nm = SMOKE_R if SMOKE else TIMING_R if TIMING else R
    res = {'R': nm, 'nnull': NNULL, 'nref': NREF, 'seed': SEED, 'smoke': SMOKE, 'provenance': provenance()}
    pv = res['provenance']
    if not (SMOKE or TIMING) and not os.environ.get('ALLOW_UNLOCKED'):
        if not pv['lock_tag']:
            raise SystemExit(f'tag {LOCK_TAG} not found: the locked run needs the lock')
        if pv['changed_since_lock_checksums']:
            raise SystemExit(f'input files differ from the lock checksums: {pv["changed_since_lock_checksums"]}')
    t0 = time.time()
    sk = S.skeleton()
    merged = S.merged_flags(sk)
    res['skeleton_sha256'] = T.skeleton_sha256(sk)                                     # audit D14 (a)
    res['layout_sha256'] = hashlib.sha256(('\n'.join(T.layout_rows(sk)) + '\n').encode('utf-8')).hexdigest()

    # 1. generation
    paths = generate_all(sk, nm)
    res['generated'] = {n: {'file': str(p.relative_to(S.ROOT)).replace('\\', '/'), 'sha256': T.file_sha256(p)}
                        for n, p in paths.items()}
    index = {n: index_members(p) for n, p in paths.items()}
    for n, ms in index.items():
        assert [x['seed'] for x in ms] == [T.gen_seed(T.ENSEMBLES.index(n), m + M0) for m in range(nm)], n
        res['generated'][n]['errors'] = sum(x['error'] for x in ms)
        res['generated'][n]['member_sha256'] = [x['sha'] for x in ms]
    log(f'generated {nm} members x {len(T.ENSEMBLES)} ensembles ({time.time() - t0:.0f} s); generator errors '
        f'{ {n: v["errors"] for n, v in res["generated"].items()} }')
    if SMOKE:
        rev = generate_all(sk, nm, '_rev')
        same = {}
        for n in T.ENSEMBLES:
            a = {x['seed']: x['sha'] for x in index[n]}
            b = {x['seed']: x['sha'] for x in index_members(rev[n])}
            same[n] = sum(a[s] == b[s] for s in a)
        log(f'Java determinism (forward vs reverse seed order, separate JVMs): {same} of {nm} identical per ensemble')
        res['java_determinism'] = same

    if TIMING:
        return timing_report(res, sk, merged, paths, index, nm, log, fh, t0)

    # 2. Currier B reference
    pB = S.paragraphs(sk, sk['lines'], merged)
    cells = S.recode(S.build(pB)[0])['table_labels']                      # B's FK labels (10 glyphs + OTHER)
    bref = T.measure(pB, np.random.default_rng([SEED, 99, 0]), NNULL, cells=cells)
    res['B'] = {'placement_reference_nnull': bref}
    if not SMOKE:
        res['B']['record_nref'] = T.measure(pB, np.random.default_rng([SEED, 99, 1]), NREF, cells=cells)
    log(f'B (H skeleton): interiors {bref["meta"]["interiors"]}, pairs {bref["meta"]["pairs"]}, K FK {bref["meta"]["K_FK"]}'
        f', labels {cells}' + ('' if SMOKE else
        f'; reference z G2 {bref["G2_FK"]["z"]:+.2f}, ASYM {bref["ASYM_FK"]["z"]:+.2f}, G2L2 {bref["G2L2_FK"]["z"]:+.2f}'
        f', SAME_RATIO {bref["meta"]["SAME_RATIO"]:.3f}'))
    (OUT / f'{STEM}.json').write_text(json.dumps(res, indent=1), encoding='utf-8')

    # 3. measurement
    reps = (0, 1) if SMOKE else (0,)
    ntasks = len(reps) * len(T.ENSEMBLES) * nm
    tasks = ((e, m, rep, (str(paths[n]), index[n][m]['offset'])) for rep in reps for e, n in enumerate(T.ENSEMBLES)
             for m in range(nm))
    rows = []
    with Pool(WORKERS, initializer=_init, initargs=(sk, merged, cells), maxtasksperchild=50) as pool:   # E11 b
        for r in pool.imap_unordered(one, tasks, chunksize=2):
            rows.append(r)
            if len(rows) % 250 == 0:
                log(f'  {len(rows)} of {ntasks} members ({time.time() - t0:.0f} s)')
                (OUT / f'{STEM}_members.json').write_text(json.dumps(rows), encoding='utf-8')
    (OUT / f'{STEM}_members.json').write_text(json.dumps(rows), encoding='utf-8')
    if SMOKE:
        h = {}
        for r in rows:
            h.setdefault((r['e'], r['m']), []).append((json.dumps(r.get('z'), sort_keys=True), r['pid']))
        same = sum(len({x[0] for x in v}) == 1 for v in h.values())
        cross = sum(len({x[1] for x in v}) > 1 for v in h.values())
        log(f'measurement determinism: {same} of {len(h)} (ensemble, member) pairs give the same statistics twice; '
            f'{cross} pairs ran in two different workers')

    # 4. labels and readings
    bcell = np.array(bref['cells']['obs']) - np.array(bref['cells']['null_mean'])
    res['B']['cell_excess'] = bcell.round(3).tolist()
    res['ensembles'] = {}
    for e, name in enumerate(T.ENSEMBLES):
        mine = [r for r in rows if r['e'] == e and r['rep'] == 0]
        zrows = [r.get('z') for r in mine]
        lab = S.ensemble_label(bref, zrows, nm)
        st = {}
        for r in mine:
            k = r['status'].split(':')[0]
            st[k] = st.get(k, 0) + 1
        ok = [r for r in mine if r.get('z')]
        med = {k: float(np.median([r['z'][k] for r in ok])) if ok else float('nan') for k in ('G2_FK', 'ASYM_FK')}
        cm = np.mean([r['cell_excess'] for r in ok], axis=0) if ok else None
        pp = {k: S.place(bref[k]['excess_per_pair'], [r['per_pair'][k] for r in ok]) for k in T.PER_PAIR}
        per_pair_reading = T.per_pair_reading(lab, pp)
        shares = share_summary(ok)
        info = {'description': T.LABEL[name], **lab, 'status_counts': st, 'median_z': med,
                'per_pair': pp, 'per_pair_reading': per_pair_reading, 'source_shares': shares,
                'offdiag_pairs_FK_range': [min(r['meta']['offdiag_pairs_FK'] for r in ok),
                                           max(r['meta']['offdiag_pairs_FK'] for r in ok)] if ok else None,
                'SAME_RATIO': S.place(bref['meta']['SAME_RATIO'], [r['meta']['SAME_RATIO'] for r in ok]),
                'profile': {k: lab['placement'].get(k) for k in PROFILE},
                'K_R15_range': [min(r['meta']['K_R15'] for r in ok), max(r['meta']['K_R15'] for r in ok)] if ok else None,
                'pairs_range': [min(r['meta']['pairs'] for r in ok), max(r['meta']['pairs'] for r in ok)] if ok else None,
                'unreadable_starts': sorted({r['meta']['unreadable_starts'] for r in ok}),
                'exact_paragraphs_median': float(np.median([r['meta']['exact_paragraphs'] for r in ok])) if ok else None,
                'excess_median': {k: float(np.median([r['excess'][k] for r in ok])) if ok else None
                                  for k in ('G2_FK', 'ASYM_FK', 'G2_R15', 'ASYM_R15')},
                'cell_excess_mean': cm.round(3).tolist() if cm is not None else None,
                'sec_median': float(np.median([r['sec'] for r in mine])) if mine else None}
        res['ensembles'][name] = info
        log(f'== {name} [{T.LABEL[name]}]')
        if SMOKE:
            log(f'   SCRAMBLED members: status {st}; median z G2 {med["G2_FK"]:+.2f}, ASYM {med["ASYM_FK"]:+.2f}; '
                f'pairs {info["pairs_range"]}; unreadable {info["unreadable_starts"]}; exact-count paragraphs median '
                f'{info["exact_paragraphs_median"]}; {info["sec_median"]:.1f} s per member')
            continue
        log(f'   LABEL {lab["label"]} {lab["direction"]}  | FK {lab["FK"]}, R15 {lab["R15"]}; status {st}')
        for k in S.STATS:
            p = lab['placement'].get(k)
            if not p or not p.get('R'):
                continue
            log(f'   {k:<11s} B z {p["B"]:+6.2f} | members median {p["median"]:+6.2f} [q05 {p["q05"]:+6.2f}, q95 '
                f'{p["q95"]:+6.2f}] range [{p["min"]:+6.2f}, {p["max"]:+6.2f}] | n>=B {p["n_ge_B"]:4d}, n<=B '
                f'{p["n_le_B"]:4d}, p2 {p["p_two_sided"]:.4f}')
        log(f'   qualifiers (read only for REPRODUCED or TAIL): {lab["qualifiers"]}')
        log(f'   realised sources {shares}; off-diagonal FK pairs {info["offdiag_pairs_FK_range"]} (B '
            f'{bref["meta"]["offdiag_pairs_FK"]})')
        for k in T.PER_PAIR:
            p = pp[k]
            log(f'   PER-PAIR {k} excess: B {p["B"]:.3f} | members median {p["median"]:.3f} [q05 {p["q05"]:.3f}, q95 '
                f'{p["q95"]:.3f}], side {p["side"]}, p2 {p["p_two_sided"]:.4f}, in band {p["in_band"]}')
        log(f'   PER-PAIR READING (section 7): {per_pair_reading["text"]}')
        if lab['label'] == 'UNRESOLVED':                # audit D14 (d): no profile reading for UNRESOLVED
            log('   UNRESOLVED: profile readings not read')
            (OUT / f'{STEM}.json').write_text(json.dumps(res, indent=1), encoding='utf-8')
            continue
        s = info['SAME_RATIO']
        log(f'   PROFILE P2 (descriptive, foreseen) SAME_RATIO B {s["B"]:.3f} | members median {s["median"]:.3f} [q05 {s["q05"]:.3f}, q95 '
            f'{s["q95"]:.3f}] range [{s["min"]:.3f}, {s["max"]:.3f}], n<=B {s["n_le_B"]}, p2 {s["p_two_sided"]:.4f}')
        for k in PROFILE:
            p = info['profile'][k]
            if p and p.get('R'):
                log(f'   PROFILE {"P1" if k == "G2L2_FK" else "P3"} {k}: B {p["B"]:+.2f}, members median {p["median"]:+.2f} [q05 {p["q05"]:+.2f}, q95 '
                    f'{p["q95"]:+.2f}], side {p["side"]}, p2 {p["p_two_sided"]:.4f}, in band {p["in_band"]}')
        lbl = bref['cells']['labels']
        flat = sorted(((cm[i, j], lbl[i], lbl[j]) for i in range(len(lbl)) for j in range(len(lbl)) if i != j),
                      reverse=True)[:6]
        log('   cell excess, ensemble mean, top 6 off-diagonal: ' + '; '.join(f'{a}->{b} {v:+.2f}' for v, a, b in flat))
        log(f'   excess medians {info["excess_median"]}; exact-count paragraphs median {info["exact_paragraphs_median"]}')
        (OUT / f'{STEM}.json').write_text(json.dumps(res, indent=1), encoding='utf-8')
    if not SMOKE:                                   # section 7 implication, computed here (E4)
        ens = res['ensembles']
        trig = [n for n, v in ens.items() if v['per_pair_reading']['counts_as_tail']]
        unres = [n for n, v in ens.items() if v['label'] == 'UNRESOLVED']
        allsep = all(v['per_pair_reading']['separated'] for v in ens.values()) and not unres
        common = sorted(set.intersection(*[set(v['per_pair_reading']['separated_stats']) for v in ens.values()])) \
            if allsep else []
        res['implication'] = {'fires': bool(trig), 'ensembles_counting_as_tail': trig, 'unresolved': unres,
                              'all_b_above_sentence_allowed': allsep, 'per_pair_clause_statistics': common}
        log(f'SECTION 7 IMPLICATION: fires {bool(trig)} (ensembles counting as TAIL: {trig}); UNRESOLVED {unres}; '
            f'"all B above" sentence allowed {allsep}; per-pair clause statistics {common}')
    lbl = bref['cells']['labels']
    flat = sorted(((bcell[i, j], lbl[i], lbl[j]) for i in range(len(lbl)) for j in range(len(lbl)) if i != j),
                  reverse=True)[:6]
    log('B cell excess, top 6 off-diagonal: ' + '; '.join(f'{a}->{b} {v:+.2f}' for v, a, b in flat))
    (OUT / f'{STEM}.json').write_text(json.dumps(res, indent=1), encoding='utf-8')
    log(f'runtime {time.time() - t0:.0f} s')
    fh.close()


def timing_report(res, sk, merged, paths, index, nm, log, fh, t0):
    """Timing smoke (D13 d): unscrambled members at pool scale; writes timing, memory and source shares only."""
    tasks = [(e, m, 0, (str(paths[n]), index[n][m]['offset'])) for e, n in enumerate(T.ENSEMBLES) for m in range(nm)]
    cells = S.recode(S.build(S.paragraphs(sk, sk['lines'], merged))[0])['table_labels']
    rows = []
    with Pool(WORKERS, initializer=_init, initargs=(sk, merged, cells)) as pool:
        for r in pool.imap_unordered(one, tasks, chunksize=1):
            assert 'z' not in r and 'excess' not in r
            rows.append(r)
    (OUT / f'{STEM}_members.json').write_text(json.dumps(rows), encoding='utf-8')
    res['ensembles'] = {}
    for e, name in enumerate(T.ENSEMBLES):
        mine = [r for r in rows if r['e'] == e]
        ok = [r for r in mine if r['status'] == 'ok']
        info = {'n': len(mine), 'ok': len(ok),
                'sec': [float(np.median([r['sec'] for r in ok])), float(max(r['sec'] for r in ok))] if ok else None,
                'exact_paragraphs_mean': float(np.mean([r['exact_paragraphs'] for r in ok])) if ok else None,
                'max_dp_states': max(r['max_dp_states'] for r in ok) if ok else None,
                'exact_sec_max': float(max(r['exact_sec'] for r in ok)) if ok else None,
                'peak_mb_max': float(max(r['peak_mb'] for r in ok)) if ok else None,
                'source_shares': share_summary(ok)}
        res['ensembles'][name] = info
        log(f'== {name}: {info}')
    (OUT / f'{STEM}.json').write_text(json.dumps(res, indent=1), encoding='utf-8')
    log(f'runtime {time.time() - t0:.0f} s (timing only; no statistic computed is written)')
    fh.close()


if __name__ == '__main__':
    if '--write-checksums' in sys.argv:            # the lock step (E11 a): writes results/input_checksums813.json
        CHECKSUMS.write_text(json.dumps(checksums(), indent=1, sort_keys=True), encoding='utf-8')
        print(f'wrote {CHECKSUMS} ({len(checksums())} files)')
    else:
        main()
