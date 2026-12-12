#!/usr/bin/env python3
"""PHASE_815 locked run (v2): a decipherable verbose cipher with scribal conventions, against Currier B.

Steps (PRE_REGISTRATION section 5):
  1. provenance (a missing checksum file stops the locked run); skeleton asserted against PHASE_813's record; fitted
     strengths and verification read from results/fit815.json; only variants whose fit verification passed are run;
  2. Currier B: PHASE_757's panel (D2-D6, descriptives), PHASE_811's line-start statistics (lsq813.measure, N, 500
     draws), PHASE_814's KOFF (X, 1,000 draws);
  3. VARIANTS x R members: encode (H-F-matched noise on every member; 3% space removal in the SR3 variants), the same
     statistics; decipherability (any parse) on every chunk of the first CHECK members;
  4. BASE pipeline check; per variant: placements, the reading hierarchy, PHASE_757/778's exclusion rule (for
     comparison), a size check (members as pseudo-B) and the outside thresholds.
Modes: default = locked run. PHASE815_SMOKE=1: scrambled smoke (tokens shuffled within lines and lines within
paragraphs before measurement; the vocabulary statistics of model members masked), 12 members per variant, seed base
8150, outputs in results/audit. --write-checksums writes the lock checksums. No other argument is read.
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
import lsq815 as L  # noqa: E402

PHD = HERE.parent
ROOT = L.ROOT
SMOKE = os.environ.get('PHASE815_SMOKE') == '1'
OUT = PHD / 'results' / ('audit' if SMOKE else '')
STEM = 'smoke_run815' if SMOKE else 'run815'
CHECKSUMS = PHD / 'results' / 'input_checksums815.json'
FIT = PHD / 'results' / 'fit815.json'
LOCK_TAG = 'phase815-lock'
SEED = 8150 if SMOKE else 815
R = 12 if SMOKE else 1000
CHECK = 3 if SMOKE else 20
RECOVERY_MIN = 0.999
NNULL_LS, NPERM_K = 500, 1000
WORKERS = 4
SR_RATE = 0.03
Z_STAR = 3.09
SIZE_N = 50
PLAINTEXTS = ('P-REC', 'P-PHA', 'P-ITA', 'P-NH')
VOCAB = ('types', 'hapax_type_fraction')
GUARDS = ('KOFF', 'G2L2_FK', 'X_ROW_S_FK')
BASE_TOL = {'D2': (0.002, 0.015), 'D3': (-1.3, -0.4), 'D4': (0.3, 2.5), 'D5': (0.03, 0.15), 'D6': (-0.01, 0.02)}
# D4 (confirmation pass S4): PHASE_757's GV1/P-REC member medians 0.92-1.79 over its 8 layouts (stream, noised: 1.00),
# widened as the others for noise and independent draws.
ALL_STATS = ('D2', 'D3', 'D4', 'D5', 'D6', 'types', 'hapax_type_fraction', 'zipf_slope', 'mean_token_length',
             'max_identical_run', 'top_token_share', 'G2_FK', 'ASYM_FK', 'G2L2_FK', 'X_ROW_S_FK', 'ASYM_TRIM_FK',
             'SAME_RATIO', 'G2_FK_pp', 'KOFF', 'K1OFF')
_G = {}


def variants():
    fit = json.loads(FIT.read_text(encoding='utf-8'))['fits']
    out = [{'name': 'BASE/P-REC', 'family': 'BASE', 'plaintext': 'P-REC', 'lam': (0.0, 0.0, 0.0, 0.0), 'nu': 0.0,
            'null_kind': 'TOP1', 'sr': 0.0, 'fit': None}]
    plan = [('A', pt, 0.0) for pt in PLAINTEXTS] + [('A', 'P-REC', SR_RATE)]
    for fam in ('B1', 'B3'):
        plan += [(fam, 'P-REC', 0.0), (fam, 'P-NH', 0.0), (fam, 'P-REC', SR_RATE)]
    for fam, pt, sr in plan:
        f = fit[f'{fam}/{pt}']
        k = f['final']
        out.append({'name': f'{fam}/{pt}' + ('/SR3' if sr else ''), 'family': fam, 'plaintext': pt,
                    'lam': (k['lJ'], k['lZ'], k['lL'], k['lD']), 'nu': k['nu'],
                    'null_kind': {'A': 'TOP1', 'B1': 'TOP1', 'B3': 'TOP3'}[fam], 'sr': sr,
                    'fit': {'verification_pass': f['verification_pass'], 'same_ratio_reached': f['same_ratio_reached'],
                            'edge': f['edge']}})
    return out


def git(*a):
    try:
        return subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    except Exception:
        return None


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def input_files():
    ph = L.PH
    p778 = ph / 'PHASE_778_GRILLE_RIVAL_PANEL' / 'scripts'
    if str(p778) not in sys.path:
        sys.path.insert(0, str(p778))
    import grille778  # noqa: F401  (the skeleton's lazily imported module)
    fs = sorted((PHD / 'scripts').glob('*.py')) + sorted((PHD / 'scripts' / 'audit').glob('*.py'))
    fs += [Path(m.__file__).resolve() for m in list(sys.modules.values())
           if getattr(m, '__file__', None) and str(Path(m.__file__).resolve()).startswith(str(ph.resolve()))]
    nd = L.H.NAIBBE_DIR
    fs += [nd / 'naibbe.py', nd / 'decrypt_naibbe.py', nd / 'references' / 'naibbe_tables.csv',
           nd / 'input' / 'examples' / 'nathist_book16.txt',
           ROOT / 'sources' / 'codicillus' / 'codicillus_complete_latin.txt',
           ROOT / 'sources' / 'italian_german' / 'dante_inferno.txt',
           ROOT / 'sources' / 'antidotarium_nicolai' / 'antidotarium_nicolai_latin_plain.txt',
           ph / 'PHASE_757_NAIBBE_RIVAL_PANEL' / 'results' / 'noise_model.json',
           FIT, ph / 'PHASE_813_ALIGNED_COPY_LINE_STARTS' / 'results' / 'run813.json',
           ROOT / 'scripts' / 'voynich.py', PHD / 'PRE_REGISTRATION.md',
           ROOT / 'data' / 'transcriptions' / 'interlinear_full_words.txt']   # confirmation pass S3
    return sorted(set(Path(f).resolve() for f in fs))


def provenance():
    cur = {str(p.relative_to(ROOT)).replace('\\', '/'): sha(p) for p in input_files()}
    locked = json.loads(CHECKSUMS.read_text(encoding='utf-8')) if CHECKSUMS.exists() else None
    changed = sorted(k for k in set(cur) | set(locked) if cur.get(k) != locked.get(k)) if locked is not None else None
    rel = CHECKSUMS.relative_to(ROOT).as_posix()
    tagged = git('show', f'{LOCK_TAG}:{rel}')   # confirmation pass N5: the checksum file must be the tagged one
    return {'git_head': git('rev-parse', 'HEAD'), 'lock_tag': git('rev-parse', f'{LOCK_TAG}^{{commit}}'),
            'lock_tag_name': LOCK_TAG, 'checksums': cur, 'checksum_file_present': locked is not None,
            'checksum_file_matches_tag': tagged is not None and locked is not None and json.loads(tagged) == locked,
            'changed_since_lock_checksums': changed, 'allow_unlocked': bool(os.environ.get('ALLOW_UNLOCKED')),
            'python': sys.version.split()[0], 'numpy': np.__version__}


def scramble(sk, lines, rng):
    """Smoke only: tokens shuffled within each line, lines shuffled within each paragraph, the stream re-poured into
    the skeleton's slots."""
    out = []
    for ws in lines:
        idx = [i for i, w in enumerate(ws) if w is not None]
        perm = rng.permutation(len(idx))
        new = list(ws)
        for i, j in zip(idx, perm):
            new[i] = ws[idx[j]]
        out.append(new)
    order, cur = [], []
    for li in range(len(out)):
        if li == 0 or sk['par_initial'][li] or sk['folio'][li] != sk['folio'][li - 1]:
            if cur:
                order += [cur[i] for i in rng.permutation(len(cur))]
            cur = []
        cur.append(li)
    order += [cur[i] for i in rng.permutation(len(cur))]
    toks = [w for li in order for w in out[li] if w is not None]
    it = iter(toks)
    return [[None if w is None else next(it) for w in ws] for ws in sk['lines']]


def measure_all(lines, rng):
    sk = _G['sk']
    pan = L.PS.all_stats(lines, sk['folio'], rng)
    paras = L.S.paragraphs(sk, lines, _G['merged'])
    ls = L.T.measure(paras, rng, NNULL_LS, b4=False)
    kk = L.K.measure(paras, rng, NPERM_K)
    out = {k: pan[k] for k in ('D2', 'D3', 'D4', 'D5', 'D6')}
    out.update({k: pan['desc'][k] for k in ('types', 'hapax_type_fraction', 'zipf_slope', 'mean_token_length',
                                             'max_identical_run')})
    toks = [w for ws in lines for w in ws if w is not None]
    out['top_token_share'] = max(np.unique(np.array(toks, dtype=object).astype(str), return_counts=True)[1]) / len(toks)
    for k in ('G2_FK', 'ASYM_FK', 'G2L2_FK', 'X_ROW_S_FK', 'ASYM_TRIM_FK'):
        out[k] = ls[k]['z']
    out['G2_FK_pp'] = ls['G2_FK'].get('excess_per_pair', float('nan'))
    out['SAME_RATIO'] = ls['meta']['SAME_RATIO']
    out['KOFF'] = kk['KOFF']['excess']
    out['K1OFF'] = kk['K1OFF']['excess']
    return out


def init():
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    cip = L.Cipher()
    sk = L.S.skeleton()
    _G.update(cip=cip, sk=sk, merged=L.S.merged_flags(sk), sl=L.slots(sk), conv=L.Conventions(L.b_tables(sk)),
              pt={p: L.H.plaintext(p, cip.m)[0] for p in PLAINTEXTS}, noise=L.H.noise_model(), dec=L.load_decrypter(),
              variants=[v for v in variants() if v['family'] == 'BASE' or v['fit']['verification_pass']])


def one(task):
    vi, m = task
    v = _G['variants'][vi]
    t0 = time.time()
    try:
        enc = L.Encoder(_G['cip'], _G['conv'], v['lam'], v['nu'], v['null_kind'])
        lines, chunks, kind, under = L.encode(enc, _G['sk'], _G['sl'], _G['pt'][v['plaintext']],
                                              np.random.default_rng([SEED, vi, m]), sr=v['sr'])
        rec_any = rec_first = None
        if m < CHECK:
            rec_any = L.recovery_any(_G['dec'], under, chunks)
            rec_first = L.recovery(_G['dec'], _G['cip'], [under[:3000]], chunks[:3000])
        lines = L.H.apply_noise(lines, _G['noise'], np.random.default_rng([SEED, vi, m, 1]))
        if SMOKE:
            lines = L_scramble(lines, vi, m)
        st = measure_all(lines, np.random.default_rng([SEED, vi, m, 3]))
        if SMOKE:                                   # design audit D1: scrambling keeps the vocabulary
            for k in VOCAB + ('top_token_share', 'zipf_slope', 'mean_token_length'):
                st[k] = float('nan')
        row = {'v': vi, 'm': m, 'status': 'ok', 'recovery_any': rec_any, 'recovery_first': rec_first,
               'nulls': kind.count('N'), 'joined': kind.count('CC'), **st}
    except Exception as ex:
        row = {'v': vi, 'm': m, 'status': f'error: {ex!r}'}
    row['sec'] = time.time() - t0
    return row


def L_scramble(lines, vi, m):
    return scramble(_G['sk'], lines, np.random.default_rng([SEED, vi, m, 2]))


def label(pl):
    if pl.get('R', 0) == 0:
        return 'UNRESOLVED'
    if pl['outside']:
        return f'OUTSIDE ({pl["side"]})'
    return 'IN BAND' if pl['in_band'] else ('TAIL (B high)' if pl['B'] > pl['q95'] else 'TAIL (B low)')


def roles(v):
    fam = v['family']
    fitted = ['D2', 'D6', 'G2_FK'] + (['SAME_RATIO'] if v['fit'] and v['fit']['same_ratio_reached'] else []) + \
        (['D3'] if fam in ('B1', 'B3') else [])
    built_not_fitted = ['ASYM_FK'] + ([] if v['fit'] and v['fit']['same_ratio_reached'] else ['SAME_RATIO'])
    disc = (['D3'] if fam in ('A', 'BASE') else []) + ['D4', 'D5'] + list(VOCAB)
    return fitted, built_not_fitted, disc, list(GUARDS)


def rule_757(b, vals, counted):
    """PHASE_757/778's locked exclusion rule, for comparison: outside = beyond the members' [min, max] and |z| > z*; a
    variant excludes if two or more counted discriminators are outside and one of them is D3 or D4."""
    out = []
    for s in counted:
        x = np.array(vals[s], dtype=float)
        x = x[np.isfinite(x)]
        if len(x) < 2:
            continue
        z = (b[s] - x.mean()) / x.std() if x.std() > 0 else float('nan')
        if (b[s] < x.min() or b[s] > x.max()) and abs(z) > Z_STAR:
            out.append(s)
    return {'counted': counted, 'outside': out, 'excludes': len(out) >= 2 and any(s in ('D3', 'D4') for s in out)}


def main():
    if '--write-checksums' in sys.argv:
        cs = {str(p.relative_to(ROOT)).replace('\\', '/'): sha(p) for p in input_files()}
        CHECKSUMS.write_text(json.dumps(cs, indent=1), encoding='utf-8')
        print(f'wrote {CHECKSUMS} ({len(cs)} files)')
        return
    if len(sys.argv) > 1:
        raise SystemExit(f'unknown arguments {sys.argv[1:]}: run815.py takes no argument except --write-checksums')
    OUT.mkdir(parents=True, exist_ok=True)
    fh = open(OUT / f'{STEM}_log.txt', 'w', encoding='utf-8')

    def log(msg):
        print(msg, flush=True)
        fh.write(msg + '\n')
        fh.flush()
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    t0 = time.time()
    res = {'R': R, 'seed': SEED, 'smoke': SMOKE, 'provenance': provenance()}
    pv = res['provenance']
    if not SMOKE and not os.environ.get('ALLOW_UNLOCKED'):
        if not pv['lock_tag']:
            raise SystemExit(f'tag {LOCK_TAG} not found: the locked run needs the lock')
        if not pv['checksum_file_present']:
            raise SystemExit('the lock checksum file is missing: the locked run needs it (design audit D12)')
        if pv['changed_since_lock_checksums']:
            raise SystemExit(f'input files differ from the lock checksums: {pv["changed_since_lock_checksums"]}')
        if not pv['checksum_file_matches_tag']:
            raise SystemExit('the checksum file differs from the one at the lock tag (confirmation pass N5)')
    init()
    sk = _G['sk']
    r13 = json.loads((L.PH / 'PHASE_813_ALIGNED_COPY_LINE_STARTS' / 'results' / 'run813.json').read_text(encoding='utf-8'))
    assert L.T.skeleton_sha256(sk) == r13['skeleton_sha256'], 'skeleton differs from PHASE_813 record'
    allv = variants()
    V = _G['variants']
    res['variants_planned'] = allv
    res['not_run_fit_not_reached'] = [v['name'] for v in allv if v['family'] != 'BASE' and not v['fit']['verification_pass']]
    res['variants'] = V
    log('variants run: ' + '; '.join(f'{v["name"]} lam {v["lam"]} nu {v["nu"]} nulls {v["null_kind"]} sr {v["sr"]}'
                                      for v in V))
    if res['not_run_fit_not_reached']:
        log(f'not run (FIT NOT REACHED before the lock): {res["not_run_fit_not_reached"]}')

    lines_b = sk['lines']
    if SMOKE:
        lines_b = scramble(sk, lines_b, np.random.default_rng([SEED, 98]))
    bst = measure_all(lines_b, np.random.default_rng([SEED, 99]))
    res['B'] = bst
    log(f'B{" (SCRAMBLED)" if SMOKE else ""}: ' + ', '.join(f'{k} {v:.4f}' if isinstance(v, float) else f'{k} {v}'
                                                         for k, v in bst.items()))
    (OUT / f'{STEM}.json').write_text(json.dumps(res, indent=1, default=float), encoding='utf-8')

    tasks = [(vi, m) for vi in range(len(V)) for m in range(R)]
    rows = []
    with mp.Pool(WORKERS, initializer=init, maxtasksperchild=100) as pool:
        for r in pool.imap_unordered(one, tasks, chunksize=2):
            rows.append(r)
            if len(rows) % 500 == 0:
                log(f'  {len(rows)} of {len(tasks)} ({time.time() - t0:.0f} s)')
    rows.sort(key=lambda r: (r['v'], r['m']))
    (OUT / f'{STEM}_members.json').write_text(json.dumps(rows, default=float), encoding='utf-8')

    # BASE pipeline check (design audit D13): no reading
    base_rows = [r for r in rows if r['v'] == 0 and r['status'] == 'ok']
    base_ok = {s: (lo <= float(np.nanmedian([r[s] for r in base_rows])) <= hi) for s, (lo, hi) in BASE_TOL.items()} \
        if base_rows else {}
    pipeline_pass = bool(base_ok) and all(base_ok.values())
    res['BASE_pipeline'] = {'tolerances': BASE_TOL, 'medians': {s: float(np.nanmedian([r[s] for r in base_rows]))
                                                                for s in BASE_TOL} if base_rows else None,
                            'pass': pipeline_pass}
    log(f'BASE pipeline check: {"PASS" if pipeline_pass else "FAIL"} {res["BASE_pipeline"]["medians"]}')

    res['readings'] = {}
    for vi, v in enumerate(V):
        mine = [r for r in rows if r['v'] == vi]
        ok = [r for r in mine if r['status'] == 'ok']
        n_bad = len(mine) - len(ok)
        vals = {s: [r[s] for r in ok] for s in ALL_STATS}
        pls = {s: L.S.place(bst[s], vals[s]) for s in ALL_STATS}
        labs = {s: label(pls[s]) for s in ALL_STATS}
        recs = [r['recovery_any'] for r in ok if r.get('recovery_any') is not None]
        recf = [r['recovery_first'] for r in ok if r.get('recovery_first') is not None]
        decipherable = bool(recs) and min(recs) >= RECOVERY_MIN
        info = {'variant': v, 'n_total': len(mine), 'n_bad': n_bad, 'decipherable': decipherable,
                'recovery_any_min': min(recs) if recs else None, 'recovery_first_min': min(recf) if recf else None,
                'labels': labs, 'placements': pls,
                'outside_thresholds': {s: [float(np.nanquantile(vals[s], 0.004)), float(np.nanquantile(vals[s], 0.996))]
                                       for s in ALL_STATS if np.isfinite(np.array(vals[s], dtype=float)).any()},
                'nulls_median': float(np.median([r['nulls'] for r in ok])) if ok else None,
                'joined_median': float(np.median([r['joined'] for r in ok])) if ok else None}
        if v['family'] == 'BASE':
            info['reading'] = 'BASE: pipeline check only, no reading'
            res['readings'][v['name']] = info
            log(f'== {v["name"]}: {info["reading"]} | recovery any-parse min {info["recovery_any_min"]}')
            continue
        fitted, bnf, disc, guards = roles(v)
        fit_miss = [s for s in fitted if pls[s].get('outside')]
        out_disc = [s for s in disc if pls[s].get('outside')]
        out_guard = [s for s in guards if pls[s].get('outside')]
        if not pipeline_pass:
            reading = 'UNRESOLVED (pipeline)'
        elif n_bad / max(len(mine), 1) > 0.05:
            reading = 'UNRESOLVED'
        elif not decipherable:
            reading = 'NOT DECIPHERABLE'
        elif fit_miss:
            reading = 'FIT NOT REACHED on ' + ', '.join(fit_miss)
        elif out_disc or out_guard:
            parts = [s + (' (anticipated)' if (s == 'D3' and v['family'] == 'A') else '') for s in out_disc]
            parts += [s + ' (guard: overshoot)' for s in out_guard]
            reading = 'NOT REPRODUCED on ' + ', '.join(parts)
        else:
            reading = 'NOT SEPARATED on ' + ', '.join(disc) + '; guards (' + ', '.join(guards) + ') at the floor'
        info.update({'reading': reading, 'fitted_targets': fitted, 'built_in_not_fitted': bnf, 'discriminating': disc,
                     'guards': guards, 'fit_missed': fit_miss, 'outside_discriminating': out_disc,
                     'outside_guards': out_guard,
                     'built_in_not_reached': [s for s in bnf if pls[s].get('outside')],
                     'rule_757_778': rule_757(bst, vals, (['D3'] if v['family'] == 'A' else []) + ['D4', 'D5'])})
        # size check (design audit D8): members 0..SIZE_N-1 as pseudo-B against the other members
        nr = 0
        for k in range(min(SIZE_N, len(ok))):
            pb = ok[k]
            others = ok[:k] + ok[k + 1:]
            if any(L.S.place(pb[s], [o[s] for o in others]).get('outside') for s in disc + guards):
                nr += 1
        info['size_check'] = {'pseudo_B': min(SIZE_N, len(ok)), 'not_reproduced_share': nr / max(min(SIZE_N, len(ok)), 1)}
        res['readings'][v['name']] = info
        log(f'== {v["name"]} (lam {v["lam"]}, nu {v["nu"]}, nulls {v["null_kind"]}, sr {v["sr"]}): {reading}')
        log(f'   n {len(mine)}, bad {n_bad}; recovery any-parse min {info["recovery_any_min"]}, first-parse min '
            f'{info["recovery_first_min"]}; size check {info["size_check"]["not_reproduced_share"]:.2f}; '
            f'757/778 rule {info["rule_757_778"]}; built in, not reached: {info["built_in_not_reached"]}')
        for grp, names in (('fitted', fitted), ('built-in, not fitted', bnf), ('discriminating', disc),
                           ('guard', guards), ('descriptive', ['zipf_slope', 'mean_token_length', 'max_identical_run',
                                                               'top_token_share', 'ASYM_TRIM_FK', 'G2_FK_pp', 'K1OFF'])):
            for s in names:
                y = pls[s]
                if y.get('R'):
                    log(f'   {s:20s} [{grp:20s}] B {y["B"]:+.4f} | members median {y["median"]:+.4f} [q05 {y["q05"]:+.4f}, '
                        f'q95 {y["q95"]:+.4f}] | n>=B {y["n_ge_B"]}, n<=B {y["n_le_B"]}, p2 {y["p_two_sided"]:.4f} -> {labs[s]}')
    log(f'runtime {time.time() - t0:.0f} s')
    (OUT / f'{STEM}.json').write_text(json.dumps(res, indent=1, default=float), encoding='utf-8')
    fh.close()


if __name__ == '__main__':
    main()
