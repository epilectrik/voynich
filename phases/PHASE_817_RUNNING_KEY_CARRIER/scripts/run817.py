#!/usr/bin/env python3
"""PHASE_817 locked run: Currier B scored once for running-count periodicity (PRE_REGISTRATION.md v2).

Reads the S0 gate (results/size817.json: strata, tau_T) and the certification verdict (results/cert817_verdict.json);
both are checksummed at the lock. Scores B's P-text skeleton (PHASE_816's: line_key lines, H track, uncertain words as
count-holding blockers) with rk817 under the chosen strata, arms UP and UF, R 4000.
Calls per arm: PRESENT if p <= alpha and T >= tau_T and the arm passed S1; not PRESENT otherwise if the arm passed S1;
DESCRIPTIVE if the arm failed S1.
Locked descriptives (no call; §7): the z(P) profile, P_hat, observed / null-mean A at P_hat; harmonics (2 P_hat, 3 P_hat)
and divisors (>= 5) of P_hat; mean z on even and on odd P and the two-sided minimum z; D(P_hat) decomposed by pair kind,
line distance, without the 5 most paired types and with 1 / (m - 1) weights (R 2000); the other strata's profile (R 2000);
folio halves (R 2000); the same statistic on transcriber F's transcription with H's paragraph layout (R 2000); the
parity contrast and its rank among the certification NEG / CROSS runs; the UF split at P_hat into same-paragraph and
cross-paragraph pairs (R 2000). (Confirmation pass B1, B3, N1-N3.)
Writes results/run817.json (atomically, after the calls and again at the end) and results/run817_log.txt; the lock checks
run before the log is opened. --write-checksums writes the lock checksums. Any non-empty PHASE817_SMOKE scores a
within-folio token shuffle of B instead of B, and of F instead of F (pipeline check before the lock; no statistic of B
or F in its own order).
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
sys.path.insert(1, str(HERE.parents[1] / 'PHASE_816_POSITION_KEYED_CARRIER' / 'scripts'))
PHD = HERE.parent
PH = PHD.parent
ROOT = PH.parent
OUT = PHD / 'results'
STEM = 'run817'
LOCK_TAG = 'phase817-lock'
CHECKSUMS = OUT / 'input_checksums817.json'
SMOKE = bool(os.environ.get('PHASE817_SMOKE'))
R_B, R_DESC = 4000, 2000
SEED = 817_817_817


def git(*a):
    try:
        return subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    except Exception:
        return None


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def rel(p):
    return str(Path(p).resolve().relative_to(ROOT.resolve())).replace('\\', '/')


def input_files():
    import gen816  # noqa: F401
    import gen817  # noqa: F401
    import rk817  # noqa: F401
    fs = sorted(HERE.glob('*.py'))
    fs += [Path(m.__file__).resolve() for m in list(sys.modules.values())
           if getattr(m, '__file__', None) and str(Path(m.__file__).resolve()).startswith(str(PH.resolve()))]
    fs += [OUT / 'cert817_verdict.json', OUT / 'cal817_cert.json', OUT / 'cal817_design.json',
           OUT / 'size817.json', OUT / 'design817_tables.json',
           ROOT / 'scripts' / 'voynich.py', PHD / 'PRE_REGISTRATION.md',
           ROOT / 'data' / 'transcriptions' / 'interlinear_full_words.txt']
    return sorted(set(Path(f).resolve() for f in fs))


def skeleton_sha(sk):
    return hashlib.sha256(json.dumps([sk['lines'], sk['folios'], sk['types']]).encode()).hexdigest()


def provenance():
    files = input_files()
    cur = {rel(p): sha(p) for p in files}
    locked = json.loads(CHECKSUMS.read_text(encoding='utf-8')) if CHECKSUMS.exists() else None
    lf = locked['files'] if locked is not None else None
    changed = sorted(k for k in set(cur) | set(lf) if cur.get(k) != lf.get(k)) if lf is not None else None
    tagged = git('show', f'{LOCK_TAG}:{rel(CHECKSUMS)}')
    in_repo = [k for k in cur if git('ls-files', '--error-unmatch', k) is not None]
    diff = subprocess.run(['git', 'diff', '--quiet', LOCK_TAG, '--'] + in_repo, cwd=ROOT).returncode \
        if git('rev-parse', f'{LOCK_TAG}^{{commit}}') else None
    return {'git_head': git('rev-parse', 'HEAD'), 'lock_tag': git('rev-parse', f'{LOCK_TAG}^{{commit}}'),
            'lock_tag_name': LOCK_TAG, 'checksums': cur, 'checksum_file_present': locked is not None,
            'locked_skeleton_sha256': locked.get('skeleton_sha256') if locked else None,
            'changed_since_lock_checksums': changed,
            'checksum_file_matches_tag': (tagged is not None and locked is not None and json.loads(tagged) == locked),
            'tracked_inputs_match_tag': diff == 0 if diff is not None else None}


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


def f_skeleton(sk_h):
    """Transcriber F's P-text of the Currier B folios, built as PHASE_816's skeleton (lines by line_key in transcript
    order, uncertain words as blockers). F's rows carry no paragraph marks, so F's lines take the paragraph layout of
    H's lines, matched by line key (confirmation pass B1); an F line with no H key stays in the preceding paragraph.
    Returns (lines, groups, folios, info)."""
    import gen816 as GN
    import rk817 as RK
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from scripts.voynich import Transcript
    _, par_h, _ = RK.layout(sk_h['lines'], GN.ef_groups(sk_h))
    hpar = {k: int(par_h[i]) for i, k in enumerate(sk_h['keys'])}
    lines, fol = {}, {}
    for t in Transcript().currier_b(h_only=False, exclude_uncertain=False):
        if t.transcriber != 'F' or not (t.placement and t.placement.startswith('P')):
            continue
        w = t.word.strip()
        if not w:
            continue
        k = t.line_key
        lines.setdefault(k, []).append(None if t.is_uncertain else w)
        fol[k] = t.folio
    keys = list(lines)
    groups, prev_f, prev_p, n_nokey = [], None, None, 0
    for k in keys:
        p = hpar.get(k)
        if p is None:
            p, n_nokey = prev_p, n_nokey + 1
        opens = fol[k] != prev_f or p != prev_p
        groups.append(f'{fol[k]}|{"H" if opens else "B"}')
        prev_f, prev_p = fol[k], p
    h_open = {k for i, k in enumerate(sk_h['keys']) if i == 0 or par_h[i] != par_h[i - 1]}
    info = {'lines': len(keys), 'lines_with_H_key': sum(k in hpar for k in keys), 'lines_without_H_key': n_nokey,
            'H_paragraph_openings_present_in_F': len(h_open & set(keys)), 'H_paragraph_openings': len(h_open),
            'F_paragraphs': sum(g.endswith('|H') for g in groups)}
    return [lines[k] for k in keys], groups, [fol[k] for k in keys], info


def uf_split(B, P, R, seed, strata):
    """§7 item 8: z of D(P) over UF's same-paragraph pairs and over its cross-paragraph pairs (rk817 kernels; rk817 is
    not edited)."""
    import rk817 as RK
    L, ka, kb, base = B['L'], B['ka'], B['kb'], B['base']
    st_idx, st_ptr = B[f'st_idx_{strata}'], B[f'st_ptr_{strata}']
    W = {'same_paragraph': B['same_par'].astype(np.float64), 'cross_paragraph': (~B['same_par']).astype(np.float64)}
    gmax = B['gmax']
    gaps = np.zeros(ka.shape[0], np.int64)
    RK._gaps(L, ka, kb, base, gaps)
    obs = {k: RK._count_at(gaps, w, P, gmax) for k, w in W.items()}
    nul = {k: np.zeros(R) for k in W}
    Lam = np.zeros_like(L)
    seeds = np.random.default_rng(seed).integers(0, 2**31 - 1, size=R).astype(np.int64)
    for r in range(R):
        RK._permute_lengths(L, st_idx, st_ptr, Lam, seeds, r)
        RK._gaps(Lam, ka, kb, base, gaps)
        for k, w in W.items():
            nul[k][r] = RK._count_at(gaps, w, P, gmax)
    out = {}
    for k in W:
        sd = nul[k].std(ddof=1)
        out[k] = {'D_obs': float(obs[k]), 'D_null_mean': float(nul[k].mean()),
                  'z': float((obs[k] - nul[k].mean()) / sd) if sd > 0 else 0.0, 'pairs': float(W[k].sum())}
    return out


def parity_contrast(z, lo):
    z = np.asarray(z)
    Ps = np.arange(lo, lo + len(z))
    return float(z[Ps % 2 == 1].mean() - z[Ps % 2 == 0].mean())


def parity_reference(arm):
    """Parity contrasts of the certification NEG / CROSS runs (§6 parity clause, §7 item 3)."""
    import rk817 as RK
    rows = json.loads((OUT / 'cal817_cert.json').read_text(encoding='utf-8'))
    lo = RK.P_RANGE[arm][0]
    return [parity_contrast(r['res'][arm]['z'], lo) for r in rows.values() if r['kind'] in ('NEG', 'CROSS')]


def atomic_json(path, obj):
    tmp = path.with_name(path.name + '.tmp')
    tmp.write_text(json.dumps(obj, indent=1, default=float), encoding='utf-8')
    os.replace(tmp, path)


def call(e, arm, cert, tau):
    if not cert['arms'][arm]['call_available']:
        return 'DESCRIPTIVE (certification S1 failed on this arm)'
    return 'PRESENT' if (e['p'] <= cert['alpha'] and e['T'] >= tau[arm]) else 'not PRESENT'


def halves(sk):
    order = list(dict.fromkeys(sk['folios']))
    h = {f: i % 2 for i, f in enumerate(order)}
    return [h[f] for f in sk['folios']]


def main():
    import gen816 as GN
    import rk817 as RK
    if '--write-checksums' in sys.argv:
        cs = {rel(p): sha(p) for p in input_files()}
        CHECKSUMS.write_text(json.dumps({'files': cs, 'skeleton_sha256': skeleton_sha(GN.b_skeleton())}, indent=1),
                             encoding='utf-8')
        print(f'wrote {CHECKSUMS} ({len(cs)} files)')
        return
    if len(sys.argv) > 1:
        raise SystemExit(f'unknown arguments {sys.argv[1:]}: run817.py takes no argument except --write-checksums')
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    stem = STEM + ('_smoke' if SMOKE else '')
    OUT.mkdir(parents=True, exist_ok=True)
    if not SMOKE and ((OUT / f'{stem}.json').exists() or (OUT / f'{stem}_log.txt').exists()):
        raise SystemExit('a locked run already exists: the confirmatory run is run once')
    t0 = time.time()
    res = {'R': R_B, 'seed': SEED, 'smoke': SMOKE, 'provenance': provenance()}
    pv = res['provenance']
    if not SMOKE:                       # lock checks before the log file exists (confirmation pass N1)
        if not pv['lock_tag']:
            raise SystemExit(f'tag {LOCK_TAG} not found: the locked run needs the lock')
        if not pv['checksum_file_present']:
            raise SystemExit('the lock checksum file is missing')
        if pv['changed_since_lock_checksums']:
            raise SystemExit(f'input files differ from the lock checksums: {pv["changed_since_lock_checksums"]}')
        if not pv['checksum_file_matches_tag']:
            raise SystemExit('the checksum file differs from the one at the lock tag')
        if not pv['tracked_inputs_match_tag']:
            raise SystemExit('tracked input files differ from the lock tag')
    cert = json.loads((OUT / 'cert817_verdict.json').read_text(encoding='utf-8'))
    sz = json.loads((OUT / 'size817.json').read_text(encoding='utf-8'))
    if cert.get('errors'):
        raise SystemExit('certification runs failed')
    strata, tau = sz['strata'], sz['tau_T']
    if strata != cert['strata']:
        raise SystemExit('the certification used another strata than S0 chose')
    if cert.get('role') != 'cert' or cert['tau_T'] != tau:            # confirmation pass N2
        raise SystemExit('the verdict file is not the certification role, or its tau_T differs from S0')
    bad = [k for k, v in json.loads((OUT / 'cal817_cert.json').read_text(encoding='utf-8')).items()
           if v['status'] != 'ok' or any(v['res'][a]['R'] != 4000 or v['res'][a]['strata'] != strata for a in RK.ARMS)]
    if bad:
        raise SystemExit(f'certification rows with another R or strata: {bad[:3]}')
    other = 'page' if strata == 'paragraph' else 'paragraph'
    fh = open(OUT / f'{stem}_log.txt', 'w', encoding='utf-8')

    def log(msg):
        print(msg, flush=True)
        fh.write(msg + '\n')
        fh.flush()
    sk = GN.b_skeleton()
    if not SMOKE and skeleton_sha(sk) != pv['locked_skeleton_sha256']:
        raise SystemExit('B skeleton differs from the one at the lock')
    groups = GN.ef_groups(sk)
    lines = smoke_shuffle(sk, SEED + 1) if SMOKE else sk['lines']
    res['skeleton'] = {'lines': len(sk['lines']), 'certain': sum(w is not None for ln in sk['lines'] for w in ln),
                       'sha256': skeleton_sha(sk)}
    res['strata'], res['tau_T'], res['alpha'] = strata, tau, cert['alpha']
    log(f"{'SMOKE (within-folio shuffle of B)' if SMOKE else 'Currier B'}: {res['skeleton']}; strata {strata}; "
        f"alpha {cert['alpha']}; tau_T {tau}")
    B = RK.build(lines, groups)
    r = RK.score(B, R=R_B, seed=SEED, strata=strata)
    res['arms'], res['calls'] = r, {}
    for a in RK.ARMS:
        e = r[a]
        lo, hi = RK.P_RANGE[a]
        z = np.array(e['z'])
        Ps = np.arange(lo, hi + 1)
        Ph = e['P_hat']
        e['harmonics_z'] = {f'{m}P': (float(z[m * Ph - lo]) if m * Ph <= hi else None) for m in (2, 3)}
        e['divisors_z'] = {str(d): float(z[d - lo]) for d in range(lo, Ph) if Ph % d == 0}
        e['mean_z_even'], e['mean_z_odd'] = float(z[Ps % 2 == 0].mean()), float(z[Ps % 2 == 1].mean())
        e['min_z'], e['P_min_z'] = float(z.min()), int(Ps[z.argmin()])
        ref = parity_reference(a)
        e['parity_contrast'] = parity_contrast(e['z'], lo)
        e['parity_rank_among_cert_neg_cross'] = {'n_controls': len(ref),
                                                 'n_controls_at_or_above': int(sum(v >= e['parity_contrast'] for v in ref)),
                                                 'n_controls_at_or_below': int(sum(v <= e['parity_contrast'] for v in ref))}
        c = {'call': call(e, a, cert, tau), 'S2': cert['arms'][a]['S2']}
        res['calls'][a] = c
        log(f"{a}: T {e['T']:+.3f} (tau_T {tau[a]:.2f}) p {e['p']:.5f} P_hat {Ph} A_obs/A_null at P_hat "
            f"{e['A_obs_at_P_hat']:.0f}/{e['A_null_at_P_hat']:.1f} (o/e {e['oe_at_P_hat']:.3f}); pairs {e['pairs']}; "
            f"harmonics {e['harmonics_z']}; divisors {e['divisors_z']}; mean z even {e['mean_z_even']:+.3f} odd "
            f"{e['mean_z_odd']:+.3f}; min z {e['min_z']:+.2f} at P {e['P_min_z']}; zero-sd P {e['n_P_zero_sd']}; "
            f"parity contrast (odd - even) {e['parity_contrast']:+.3f}, controls at or above / at or below "
            f"{e['parity_rank_among_cert_neg_cross']['n_controls_at_or_above']} / "
            f"{e['parity_rank_among_cert_neg_cross']['n_controls_at_or_below']} of {len(ref)}")
        log(f"{a} z(P), P {lo}..{hi}: " + ' '.join(f'{lo + i}:{v:+.2f}' for i, v in enumerate(e['z'])))
    log('CALLS: ' + '; '.join(f"{a} {c['call']} (S2 {c['S2']['sensitivity']} {c['S2']['n_detected']}/"
                              f"{c['S2']['n_in_scope']}; HF point {c['S2']['HF_point_lam1_eta0.04']}; smallest lambda "
                              f"{c['S2']['smallest_lambda_ge_0.8']})" for a, c in res['calls'].items()))
    res['runtime_calls_s'] = time.time() - t0
    atomic_json(OUT / f'{stem}.json', res)      # the calls are on disk before any descriptive (§9 Interruptions)
    res['uf_split'] = uf_split(B, r['UF']['P_hat'], R=R_DESC, seed=SEED + 50, strata=strata)
    log(f"UF split at P {r['UF']['P_hat']} (descriptive, §7 item 8): " + '; '.join(
        f"{k} z {v['z']:+.2f} (D obs {v['D_obs']:.1f}, null mean {v['D_null_mean']:.1f}, pairs {v['pairs']:.0f})"
        for k, v in res['uf_split'].items()))
    res['decomposition'] = {}
    for a in RK.ARMS:
        dec = RK.decompose(B, r[a]['P_hat'], a, R=R_DESC, seed=SEED + 20, strata=strata)
        res['decomposition'][a] = dec
        log(f"{a} decomposition at P {r[a]['P_hat']} (descriptive): " + '; '.join(
            f"{k} z {v['z']:+.2f} (pairs {v['pairs']:.0f})" for k, v in dec.items() if isinstance(v, dict))
            + f"; top-5 types {dec['top5_types']}, share of excess {dec['share_of_excess_top5']}")
    ro = RK.score(B, R=R_DESC, seed=SEED + 30, strata=other)
    res['other_strata'] = {'strata': other}
    for a in RK.ARMS:
        zc = float(np.corrcoef(r[a]['z'], ro[a]['z'])[0, 1])
        res['other_strata'][a] = {k: ro[a][k] for k in ('T', 'p', 'P_hat', 'z')} | {'corr_z_profiles': zc}
        log(f"{a} other strata ({other}, descriptive): T {ro[a]['T']:+.2f} p {ro[a]['p']:.4f} P_hat {ro[a]['P_hat']}; "
            f"corr of z profiles {zc:+.3f}")
    hv = halves(sk)
    res['halves'] = {}
    for h in (0, 1):
        idx = [i for i in range(len(lines)) if hv[i] == h]
        rh = RK.score(RK.build([lines[i] for i in idx], [groups[i] for i in idx]), R=R_DESC, seed=SEED + 10 + h,
                      strata=strata)
        res['halves'][h] = {a: {k: rh[a][k] for k in ('T', 'p', 'P_hat', 'pairs', 'oe_at_P_hat')} for a in RK.ARMS}
        log(f"half {h} (descriptive): " + '; '.join(f"{a} T {v['T']:+.2f} p {v['p']:.4f} P_hat {v['P_hat']} pairs "
                                                     f"{v['pairs']}" for a, v in res['halves'][h].items()))
    fl, fg, ff, finfo = f_skeleton(sk)
    if SMOKE:                                   # smoke: F's tokens shuffled within folio (no statistic of F)
        fl = smoke_shuffle({'lines': fl, 'folios': ff}, SEED + 2)
    rf = RK.score(RK.build(fl, fg), R=R_DESC, seed=SEED + 40, strata=strata)
    res['F_transcription'] = {**finfo, 'certain': sum(w is not None for ln in fl for w in ln), 'smoke_shuffle': SMOKE,
                              **{a: {k: rf[a][k] for k in ('T', 'p', 'P_hat', 'pairs', 'oe_at_P_hat')}
                                 for a in RK.ARMS}}
    log(f"F transcription{' (SMOKE: within-folio shuffle of F)' if SMOKE else ''} (descriptive): "
        f"{res['F_transcription']}")
    res['runtime_s'] = time.time() - t0
    atomic_json(OUT / f'{stem}.json', res)
    log(f"runtime {res['runtime_s']:.0f} s")


if __name__ == '__main__':
    main()
