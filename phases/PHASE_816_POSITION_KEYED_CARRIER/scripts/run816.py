#!/usr/bin/env python3
"""PHASE_816 locked run: Currier B scored once with position keys (PRE_REGISTRATION.md v1).

Reads the design thresholds (results/thresholds816.json) and the certification verdict (results/cert816_verdict.json);
both are checksummed at the lock. Scores B's skeleton (line_key lines, P placement, H track) with:
  primary   EF-P_K samples (R = 5000), arms KZ, KB, KBL: G (lag 1), p_G, lag profile, ordered index; the call per arm.
  locked descriptives
            arms KI, KIL (exact slots) under EF-P; every key under EF-K2-P (design consult A2); PHASE_775's plain EF
            arm (keys K0, KZ, KI, KIL; R = 500); transfer and profile shape (B3) per key (R = 2000).
Writes results/run816.json and results/run816_log.txt. --write-checksums writes the lock checksums. PHASE816_SMOKE=1
scores a within-folio token shuffle of B instead of B (pipeline check before the lock; no statistic of B).
No other argument is read.
"""
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
PHD = HERE.parent
PH = PHD.parent
ROOT = PH.parent
OUT = PHD / 'results'
STEM = 'run816'
LOCK_TAG = 'phase816-lock'
CHECKSUMS = OUT / 'input_checksums816.json'
SMOKE = bool(os.environ.get('PHASE816_SMOKE'))
R_B, R_PLAIN, R_DESC = 5000, 500, 2000
SEED = 816_816_816
ARMS = ('KZ', 'KB', 'KBL')
DESC = ('KI', 'KIL')


def git(*a):
    try:
        return subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    except Exception:
        return None


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def input_files():
    import gen816  # noqa: F401  (imports key816, key775, ef774, gen775, gen774, hr768, ...)
    fs = sorted(HERE.glob('*.py'))
    fs += [Path(m.__file__).resolve() for m in list(sys.modules.values())
           if getattr(m, '__file__', None) and str(Path(m.__file__).resolve()).startswith(str(PH.resolve()))]
    fs += [OUT / 'thresholds816.json', OUT / 'cert816_verdict.json', OUT / 'cal816_design.json',
           OUT / 'cal816_cert.json', ROOT / 'scripts' / 'voynich.py', PHD / 'PRE_REGISTRATION.md',
           ROOT / 'data' / 'transcriptions' / 'interlinear_full_words.txt']
    # Q2's run-time inputs (confirmation pass S4): MIN-D and its dependencies, the gibberish loader and its data
    fs += [PH / 'PHASE_779_MINIMAL_DEVICE' / 'scripts' / 'mind779.py',
           PH / 'PHASE_779_MINIMAL_DEVICE' / 'results' / 'fidelity779.json',
           PH / 'PHASE_757_NAIBBE_RIVAL_PANEL' / 'scripts' / 'panel_stats.py',
           PH / 'PHASE_778_GRILLE_RIVAL_PANEL' / 'scripts' / 'grille778.py',
           PH / 'PHASE_786_LINE_START_AVOIDANCE' / 'scripts' / 'ctl786.py',
           PH / 'PHASE_786_LINE_START_AVOIDANCE' / 'scripts' / 'ls786.py']
    fs += sorted((ROOT / 'external' / 'gaskell-bowern' / 'unz' / 'gib').glob('*.txt'))
    return sorted(set(Path(f).resolve() for f in fs))


JUNCTION_MODULES = ('key775', 'ef774', 'gen775', 'gen774', 'hr768', 'hr768v2', 'c957_joint_null_n5', 'naibbe_harness',
                    'tu767')


def skeleton_sha(sk):
    return hashlib.sha256(json.dumps([sk['lines'], sk['folios'], sk['types']]).encode()).hexdigest()


def rel(p):
    return str(Path(p).resolve().relative_to(ROOT.resolve())).replace('\\', '/')


def provenance():
    files = input_files()
    cur = {rel(p): sha(p) for p in files}
    locked = json.loads(CHECKSUMS.read_text(encoding='utf-8')) if CHECKSUMS.exists() else None
    lf = locked['files'] if locked is not None else None
    changed = sorted(k for k in set(cur) | set(lf) if cur.get(k) != lf.get(k)) if lf is not None else None
    stems = {Path(k).stem for k in cur}
    tagged = git('show', f'{LOCK_TAG}:{rel(CHECKSUMS)}')
    in_repo = [k for k in cur if git('ls-files', '--error-unmatch', k) is not None]
    diff = subprocess.run(['git', 'diff', '--quiet', LOCK_TAG, '--'] + in_repo, cwd=ROOT).returncode \
        if git('rev-parse', f'{LOCK_TAG}^{{commit}}') else None
    return {'git_head': git('rev-parse', 'HEAD'), 'lock_tag': git('rev-parse', f'{LOCK_TAG}^{{commit}}'),
            'lock_tag_name': LOCK_TAG, 'checksums': cur, 'checksum_file_present': locked is not None,
            'locked_skeleton_sha256': locked.get('skeleton_sha256') if locked else None,
            'changed_since_lock_checksums': changed,
            'checksum_file_matches_tag': (tagged is not None and locked is not None
                                          and json.loads(tagged) == locked),
            'tracked_inputs_match_tag': diff == 0 if diff is not None else None,
            'junction_modules_missing': [m for m in JUNCTION_MODULES if m not in stems]}


def smoke_shuffle(sk, seed):
    """Smoke only: B's certain tokens permuted within each folio (no statistic of B is computed on this)."""
    rng = np.random.default_rng(seed)
    pos = {}
    for li, (ln, f) in enumerate(zip(sk['lines'], sk['folios'])):
        for p, w in enumerate(ln):
            if w is not None:
                pos.setdefault(f, []).append((li, p))
    out = [list(ln) for ln in sk['lines']]
    for ps in pos.values():
        toks = [sk['lines'][li][p] for li, p in ps]
        for (li, p), j in zip(ps, rng.permutation(len(ps))):
            out[li][p] = toks[j]
    return out


def call(e, arm, th, cert):
    a = th['arms'].get(arm, {})
    if arm not in th['armed']:
        return 'DESCRIPTIVE (no threshold from the design)'
    if not cert['arms'][arm]['call_available']:
        return 'DESCRIPTIVE (certification R2 failed on this arm)'
    present = e['G'] >= a['tau'] and e['G_p'] <= th['alpha']
    if not present:
        return 'not PRESENT'
    if cert['arms'][arm]['lag_wording'] and a.get('delta') is not None:
        return 'PRESENT-ORDERED' if e['ordered_index'] >= a['delta'] else 'PRESENT-CLUSTERED'
    return 'PRESENT'


def main():
    if '--write-checksums' in sys.argv:
        import gen816 as GN
        cs = {rel(p): sha(p) for p in input_files()}
        missing = [m for m in JUNCTION_MODULES if m not in {Path(k).stem for k in cs}]
        assert not missing, f'imported modules missing from the checksum set: {missing}'
        CHECKSUMS.write_text(json.dumps({'files': cs, 'skeleton_sha256': skeleton_sha(GN.b_skeleton())}, indent=1),
                             encoding='utf-8')
        print(f'wrote {CHECKSUMS} ({len(cs)} files)')
        return
    if len(sys.argv) > 1:
        raise SystemExit(f'unknown arguments {sys.argv[1:]}: run816.py takes no argument except --write-checksums')
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    stem = STEM + ('_smoke' if SMOKE else '')
    OUT.mkdir(parents=True, exist_ok=True)
    if not SMOKE and ((OUT / f'{stem}.json').exists() or (OUT / f'{stem}_log.txt').exists()):
        raise SystemExit('a locked run already exists: the confirmatory run is run once (confirmation pass note)')
    fh = open(OUT / f'{stem}_log.txt', 'w', encoding='utf-8')

    def log(msg):
        print(msg, flush=True)
        fh.write(msg + '\n')
        fh.flush()
    t0 = time.time()
    res = {'R': R_B, 'seed': SEED, 'smoke': SMOKE, 'provenance': provenance()}
    pv = res['provenance']
    if not SMOKE:
        if not pv['lock_tag']:
            raise SystemExit(f'tag {LOCK_TAG} not found: the locked run needs the lock')
        if not pv['checksum_file_present']:
            raise SystemExit('the lock checksum file is missing: the locked run needs it')
        if pv['changed_since_lock_checksums']:
            raise SystemExit(f'input files differ from the lock checksums: {pv["changed_since_lock_checksums"]}')
        if not pv['checksum_file_matches_tag']:
            raise SystemExit('the checksum file differs from the one at the lock tag')
        if not pv['tracked_inputs_match_tag']:
            raise SystemExit('tracked input files differ from the lock tag')
        if pv['junction_modules_missing']:
            raise SystemExit(f'imported modules not covered by the checksums: {pv["junction_modules_missing"]}')
    import gen816 as GN
    import key816 as KP
    th = json.loads((OUT / 'thresholds816.json').read_text(encoding='utf-8'))
    cert = json.loads((OUT / 'cert816_verdict.json').read_text(encoding='utf-8'))
    if th.get('errors') or cert.get('errors'):
        raise SystemExit('design or certification runs failed')
    sk = GN.b_skeleton()
    if not SMOKE:
        if skeleton_sha(sk) != pv['locked_skeleton_sha256']:
            raise SystemExit('B skeleton differs from the one at the lock')
    groups = GN.ef_groups(sk)
    lines = smoke_shuffle(sk, SEED + 1) if SMOKE else sk['lines']
    res['skeleton'] = {'lines': len(sk['lines']), 'certain': sum(w is not None for ln in sk['lines'] for w in ln),
                       'sha256': skeleton_sha(sk)}
    log(f"{'SMOKE (within-folio shuffle of B)' if SMOKE else 'Currier B'}: {res['skeleton']}")
    log(f"thresholds: armed {th['armed']} alpha {th['alpha']}; " + '; '.join(
        f"{a} tau {th['arms'][a].get('tau')} delta {th['arms'][a].get('delta')} O_S {th['arms'][a].get('O_S')}"
        for a in ARMS))
    keys = ('K0',) + ARMS + DESC
    r = KP.run(lines, groups, keys=keys, R=R_B, seed=SEED, nulls=('EFP', 'EFK2P'), plain=False)
    res['EFP'], res['EFK2P'] = r['EFP'], r['EFK2P']
    for nl in ('EFP', 'EFK2P'):
        for k, e in r[nl].items():
            log(f"{nl} {k}: G {e['G']:+.5f} (z {e['G_z']:+.2f}, p {e['G_p']:.4f}); dS_K {e['dS_K']:+.5f} dS_K0 "
                f"{e['dS_K0']:+.5f}; lags " + ' '.join(f"{d}:{g:+.5f}" for d, g in e['G_lags'].items())
                + f"; ordered {e['ordered_index']:+.5f}; movable {e['cells']['frac_movable']:.3f} effective "
                  f"{e['cells']['frac_effective']:.3f}")
    res['calls'] = {}
    for a in ARMS:
        c = {'call': call(r['EFP'][a], a, th, cert)}
        if a in cert['arms']:
            r1 = cert['arms'][a]['R1']
            c['certification_R1'] = f"{'pass' if r1['pass'] else 'FAIL'} ({r1['n_present']}/{r1['n_in_scope']})"
            # confirmation pass S3: lag wording only on an arm that keeps its call; the arm's R4 column
            c['lag_wording_certified'] = cert['arms'][a]['lag_wording'] and cert['arms'][a]['call_available']
            c['R4_column'] = {k: v.get(a) for k, v in cert['R4_confusion'].items()}
        res['calls'][a] = c
    log('CALLS: ' + '; '.join(f'{a} {c}' for a, c in res['calls'].items()))
    res['EF_plain'] = KP.run_plain(lines, groups, ('K0', 'KZ', 'KI', 'KIL'), R=R_PLAIN, seed=SEED + 2)
    log('plain EF (descriptive, PHASE_775 comparability): ' + '; '.join(
        f"{k} dS {v['dS']:+.5f} z {v['z']:+.2f}" + (f" G {v['G']:+.5f} p {v['G_p']:.3f}" if 'G' in v else '')
        for k, v in res['EF_plain'].items() if k != '_cells'))
    res['transfer'], res['profile_shape'] = {}, {}
    for k in ARMS + DESC:
        res['transfer'][k] = KP.transfer(lines, groups, k, R=R_DESC, seed=SEED + 3)
        res['profile_shape'][k] = KP.profile_shape(lines, groups, k, R=R_DESC, seed=SEED + 4)
        t, s = res['transfer'][k], res['profile_shape'][k]
        log(f"descriptive {k}: transfer excess {t['excess']:+.5f} (z {t['z']:+.2f}), K0 {t['K0']['excess']:+.5f}, "
            f"gain {t['gain']['excess']:+.5f} (z {t['gain']['z']:+.2f}); profile shape excess {s['excess']:+.3f} "
            f"(z {s['z']:+.2f}, places {s['places']})")
    # B's descriptives placed among the controls' (design audit S9): share of each reference set at or below B
    res['descriptives_vs_controls'] = {}
    for k in ARMS:
        ref = th['reference_descriptives'][k]
        bv = {'transfer_excess': res['transfer'][k]['excess'], 'transfer_gain_excess': res['transfer'][k]['gain']['excess'],
              'profile_shape_excess': res['profile_shape'][k]['excess']}
        res['descriptives_vs_controls'][k] = {
            g: {m: {'B': bv[m], 'share_at_or_below_B': float(np.mean(np.array(v) <= bv[m])) if v else None,
                    'n': len(v)} for m, v in d.items()} for g, d in ref.items()}
        log(f"descriptives {k} vs controls: {json.dumps(res['descriptives_vs_controls'][k], default=float)}")
    res['runtime_s'] = time.time() - t0
    (OUT / f'{stem}.json').write_text(json.dumps(res, indent=1, default=float), encoding='utf-8')
    log(f"runtime {res['runtime_s']:.0f} s")


if __name__ == '__main__':
    main()
