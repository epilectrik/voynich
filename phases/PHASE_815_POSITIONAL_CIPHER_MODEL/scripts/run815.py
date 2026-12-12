#!/usr/bin/env python3
"""PHASE_815 locked run: decipherable verbose homophonic cipher with scribal conventions, against Currier B.

Steps (PRE_REGISTRATION section 5):
  1. provenance; skeleton asserted against PHASE_813's record; fitted strengths read from results/fit815.json;
  2. Currier B: PHASE_757's panel (D2-D6, descriptives), PHASE_811's line-start statistics (lsq813.measure, N, 500
     draws), PHASE_814's KOFF (X, 1,000 draws);
  3. VARIANTS x R members: encode, (noise), the same statistics; decipherability on the first CHECK members;
  4. placements of B on every held-out statistic; labels; per-variant reading.
Modes: default = locked run (tag LOCK_TAG, unchanged checksums). PHASE815_SMOKE=1: scrambled smoke (every model member
and B have their tokens shuffled within lines and their lines shuffled within paragraphs before measurement), 12
members per variant, seed base 8150, outputs in results/audit. --write-checksums writes the lock checksums. No other
argument is read.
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
CHECK = 3 if SMOKE else 20                     # members per variant whose decipherability is measured
RECOVERY_MIN = 0.99
NNULL_LS, NPERM_K = 500, 1000
WORKERS = 4
PLAINTEXTS = ('P-REC', 'P-PHA', 'P-ITA', 'P-NH')
HELD_OUT_A = ('D3', 'D4', 'D5', 'G2L2_FK', 'X_ROW_S_FK', 'KOFF', 'types', 'hapax_type_fraction')
HELD_OUT_B = tuple(s for s in HELD_OUT_A if s != 'D3')
BUILT_IN = ('D2', 'D6', 'G2_FK', 'ASYM_FK', 'SAME_RATIO')
DESCRIPTIVE = ('zipf_slope', 'mean_token_length', 'max_identical_run', 'K1OFF', 'ASYM_TRIM_FK', 'D3')
_G = {}


def variants():
    fit = json.loads(FIT.read_text(encoding='utf-8'))['fits']
    out = [{'name': 'BASE/P-REC', 'family': 'BASE', 'plaintext': 'P-REC', 'noise': False, 'lam': (0.0, 0.0, 0.0),
            'nu': 0.0}]
    for fam in ('A', 'B'):
        for pt in PLAINTEXTS:
            f = fit[f'{fam}/{pt}']['final']
            v = {'family': fam, 'plaintext': pt, 'lam': (f['lJ'], f['lZ'], f['lL']), 'nu': f['nu']}
            out.append({**v, 'name': f'{fam}/{pt}', 'noise': False})
            if pt == 'P-REC':
                out.append({**v, 'name': f'{fam}/{pt}/noise', 'noise': True})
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
    for p in (ph / 'PHASE_778_GRILLE_RIVAL_PANEL' / 'scripts',):
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))
    import grille778  # noqa: F401  (the skeleton's lazily imported module)
    fs = sorted((PHD / 'scripts').glob('*.py')) + sorted((PHD / 'scripts' / 'audit').glob('*.py'))
    fs += [Path(m.__file__).resolve() for m in list(sys.modules.values())
           if getattr(m, '__file__', None) and str(Path(m.__file__).resolve()).startswith(str(ph.resolve()))]
    nd = L.H.NAIBBE_DIR
    fs += [nd / 'naibbe.py', nd / 'decrypt_naibbe.py', nd / 'references' / 'naibbe_tables.csv', FIT,
           ph / 'PHASE_813_ALIGNED_COPY_LINE_STARTS' / 'results' / 'run813.json',
           ROOT / 'scripts' / 'voynich.py', PHD / 'PRE_REGISTRATION.md']
    return sorted(set(Path(f).resolve() for f in fs))


def provenance():
    cur = {str(p.relative_to(ROOT)).replace('\\', '/'): sha(p) for p in input_files()}
    locked = json.loads(CHECKSUMS.read_text(encoding='utf-8')) if CHECKSUMS.exists() else {}
    changed = sorted(k for k in set(cur) | set(locked) if cur.get(k) != locked.get(k)) if locked else None
    return {'git_head': git('rev-parse', 'HEAD'), 'lock_tag': git('rev-parse', f'{LOCK_TAG}^{{commit}}'),
            'lock_tag_name': LOCK_TAG, 'checksums': cur, 'changed_since_lock_checksums': changed,
            'allow_unlocked': bool(os.environ.get('ALLOW_UNLOCKED'))}


def scramble(sk, lines, rng):
    """Smoke only: tokens shuffled within each line (blockers fixed), lines shuffled within each paragraph."""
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
    # keep each line's own length: reorder only lines of equal certain-slot pattern is not possible in general, so the
    # smoke re-pours the scrambled token stream into the skeleton's slots
    toks = [w for li in order for w in out[li] if w is not None]
    it = iter(toks)
    return [[None if w is None else next(it) for w in ws] for ws in sk['lines']]


def measure_all(lines, rng):
    sk = _G['sk']
    pan = L.PS.all_stats(lines, sk['folio'], rng)
    paras = L.S.paragraphs(sk, lines, _G['merged'])
    ls = L.T.measure(paras, rng, NNULL_LS, b4=False)
    kk = L.K.measure(paras, rng, NPERM_K)
    out = {'D2': pan['D2'], 'D3': pan['D3'], 'D4': pan['D4'], 'D5': pan['D5'], 'D6': pan['D6']}
    out.update({k: pan['desc'][k] for k in ('types', 'hapax_type_fraction', 'zipf_slope', 'mean_token_length',
                                             'max_identical_run')})
    for k in ('G2_FK', 'ASYM_FK', 'G2L2_FK', 'X_ROW_S_FK', 'ASYM_TRIM_FK'):
        out[k] = ls[k]['z']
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
              variants=variants())


def one(task):
    vi, m = task
    v = _G['variants'][vi]
    t0 = time.time()
    try:
        enc = L.Encoder(_G['cip'], _G['conv'], v['lam'], v['nu'])
        rng = np.random.default_rng([SEED, vi, m])
        lines, chunks, kind = L.encode(enc, _G['sk'], _G['sl'], _G['pt'][v['plaintext']], rng)
        rec = None
        if m < CHECK:
            n = sum(1 for k in kind[:4000] if k == 'C')
            flat = [w for ws in lines for w in ws if w is not None][:4000]
            part = [[w for w in flat]]
            rec = L.recovery(_G['dec'], _G['cip'], part, chunks[:n])
        if v['noise']:
            lines = L.H.apply_noise(lines, _G['noise'], np.random.default_rng([SEED, vi, m, 1]))
        if SMOKE:
            lines = scramble(_G['sk'], lines, np.random.default_rng([SEED, vi, m, 2]))
        st = measure_all(lines, np.random.default_rng([SEED, vi, m, 3]))
        row = {'v': vi, 'm': m, 'status': 'ok', 'recovery': rec, 'nulls': kind.count('N'), **st}
    except Exception as ex:
        row = {'v': vi, 'm': m, 'status': f'error: {ex!r}'}
    row['sec'] = time.time() - t0
    return row


def label(pl):
    if pl.get('R', 0) == 0:
        return 'UNRESOLVED'
    if pl['outside']:
        return f'OUTSIDE ({pl["side"]})'
    return 'IN BAND' if pl['in_band'] else ('TAIL (B high)' if pl['B'] > pl['q95'] else 'TAIL (B low)')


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
        if pv['changed_since_lock_checksums']:
            raise SystemExit(f'input files differ from the lock checksums: {pv["changed_since_lock_checksums"]}')
    init()
    sk = _G['sk']
    r13 = json.loads((L.PH / 'PHASE_813_ALIGNED_COPY_LINE_STARTS' / 'results' / 'run813.json').read_text(encoding='utf-8'))
    assert L.T.skeleton_sha256(sk) == r13['skeleton_sha256'], 'skeleton differs from PHASE_813 record'
    V = _G['variants']
    res['variants'] = V
    log('variants: ' + '; '.join(f'{v["name"]} lam {v["lam"]} nu {v["nu"]}' for v in V))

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

    res['readings'] = {}
    for vi, v in enumerate(V):
        mine = [r for r in rows if r['v'] == vi]
        ok = [r for r in mine if r['status'] == 'ok']
        recs = [r['recovery'] for r in ok if r.get('recovery') is not None]
        decipherable = bool(recs) and min(recs) >= RECOVERY_MIN
        held = HELD_OUT_B if v['family'] == 'B' else HELD_OUT_A
        pls = {s: L.S.place(bst[s], [r[s] for r in ok]) for s in set(held) | set(BUILT_IN) | set(DESCRIPTIVE)}
        labs = {s: label(pls[s]) for s in pls}
        outside = [s for s in held if pls[s].get('outside')]
        n_bad = len(mine) - len(ok)
        if n_bad / max(len(mine), 1) > 0.05:
            reading = 'UNRESOLVED'
        elif not decipherable:
            reading = 'NOT DECIPHERABLE'
        elif outside:
            reading = 'NOT REPRODUCED on ' + ', '.join(outside)
        else:
            reading = 'NOT SEPARATED on every held-out statistic'
        res['readings'][v['name']] = {'variant': v, 'n_total': len(mine), 'n_bad': n_bad, 'decipherable': decipherable,
                                      'recovery_min': min(recs) if recs else None, 'held_out': list(held),
                                      'outside': outside, 'reading': reading, 'labels': labs, 'placements': pls,
                                      'nulls_median': float(np.median([r['nulls'] for r in ok])) if ok else None}
        log(f'== {v["name"]} (lam {v["lam"]}, nu {v["nu"]}): {reading} | n {len(mine)}, bad {n_bad}, recovery min '
            f'{min(recs) if recs else float("nan"):.4f}')
        for s in list(held) + list(BUILT_IN) + [d for d in DESCRIPTIVE if d not in held]:
            y = pls[s]
            if y.get('R'):
                role = 'held-out' if s in held else ('built-in' if s in BUILT_IN else 'descriptive')
                log(f'   {s:20s} [{role:11s}] B {y["B"]:+.4f} | members median {y["median"]:+.4f} [q05 {y["q05"]:+.4f}, '
                    f'q95 {y["q95"]:+.4f}] | n>=B {y["n_ge_B"]}, n<=B {y["n_le_B"]}, p2 {y["p_two_sided"]:.4f} -> {labs[s]}')
    log(f'runtime {time.time() - t0:.0f} s')
    (OUT / f'{STEM}.json').write_text(json.dumps(res, indent=1, default=float), encoding='utf-8')
    fh.close()


if __name__ == '__main__':
    main()
