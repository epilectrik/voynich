#!/usr/bin/env python3
"""PHASE_787 locked run (v2). Seed 7871; every stage draws from default_rng([SEED, stage]).

  python run787.py            the run: refuses unless the locked files equal the tag phase787-lock and no run log exists
  python run787.py --smoke    every stage on a SYNTHETIC corpus (random words on the real layouts)
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ls787 as L  # noqa: E402

L6 = L.L6
SEED = 7871
NPERM, NBOOT = 5000, 2000
ALPHA, ALPHA_GUARD = 0.01, 0.05
FS = ('0.0', '0.25', '0.5', '1.0')
PH = 'phases/PHASE_787_LINE_START_MECHANISM/'
LOCKED = [PH + 'PRE_REGISTRATION.md', PH + 'scripts/ls787.py', PH + 'scripts/run787.py', PH + 'results/cal787.json',
          'phases/PHASE_786_LINE_START_AVOIDANCE/scripts/ls786.py',
          'data/transcriptions/reference/ZL_official.txt', 'data/transcriptions/interlinear_full_words.txt']


def check_lock():
    d = subprocess.run(['git', 'diff', '--name-only', 'phase787-lock', '--'] + LOCKED, cwd=L6.ROOT, capture_output=True, text=True)
    if d.returncode != 0 or d.stdout.strip():
        sys.exit('lock check failed: ' + (d.stdout + d.stderr).strip())


def synthetic(rng, layout):
    letters = list('odyqsktlraeich')
    return [dict(p, lines=[[''.join(rng.choice(letters, size=rng.integers(3, 7))) if w else '' for w in ws]
                           for ws in p['lines']]) for p in layout]


def f_of_share(curve, share):
    """The calibrated fraction f that gives this share (linear between calibration cells; clipped to 0..1)."""
    xs, ys = [c[1] for c in curve], [c[0] for c in curve]
    return float(np.interp(share, xs, ys)) if all(np.diff(xs) > 0) else float('nan')


def verdicts(res, cal):
    v = {}
    for lang in 'AB':
        b = res['break'][f'ZL_{lang}']
        curve = [(cal[f'{lang}|made|{f}']['effective_f'], cal[f'{lang}|made|{f}']['Q2_share'][0]) for f in FS]
        half = cal[f'{lang}|made|0.5']['Q2_share'][0]
        bar = max(0.0, cal[f'{lang}|made|0.0']['Q2_share'][0], cal[f'{lang}|madeword|0.0']['Q2_share'][0])
        q = b['Q2']
        if not b['deficit'] > 0:
            v[f'BREAK_{lang}'] = 'NO DEFICIT'
        elif q['ci_low'] >= half:
            v[f'BREAK_{lang}'] = f'EARLY BREAK ACCOUNTS FOR MORE THAN HALF OF THE DEFICIT (share {q["share"]:+.2f})'
        elif q['ci_low'] > bar:
            v[f'BREAK_{lang}'] = f'EARLY BREAK ACCOUNTS FOR PART OF THE DEFICIT (share {q["share"]:+.2f}, f about {f_of_share(curve, q["share"]):.2f})'
        else:
            v[f'BREAK_{lang}'] = f'EARLY BREAK: NOT DETECTED (share {q["share"]:+.2f}; upper bound {q["ci_high"]:+.2f}, f at most about {f_of_share(curve, q["ci_high"]):.2f})'
        k1, k3 = res['first_word'][f'ZL_{lang}']['K'], res['third_word'][f'ZL_{lang}']['K']
        if k1['p_two_sided'] >= ALPHA:
            v[f'K_{lang}'] = 'NO LIKENESS (bounded: a tenth of the lines) OR UNLIKENESS (not bounded) BENEATH THE FIRST GLYPH DETECTED'
        else:
            same = k3['p_two_sided'] < ALPHA_GUARD and np.sign(k3['z']) == np.sign(k1['z'])
            word = 'ALIKE' if k1['z'] > 0 else 'UNLIKE'
            v[f'K_{lang}'] = (f'{word}, NOT SEPARATED FROM ADJACENT-LINE LIKENESS' if same else
                              f'{word} UNDERNEATH THE FIRST GLYPH')
        n = res['first_word'][f'ZL_{lang}']['nesting']
        v[f'NEST_{lang}'] = ('PREFIXED START (partly unblinded)' if n['p_high'] < ALPHA else 'PREFIXED START: NOT DETECTED')
    return v


def check_verdicts(cal):
    """Smoke only: every branch of verdicts() on constructed results."""
    def mk(deficit, lo, hi, kp, kz, gp, gz, npv):
        one = {'break': {'deficit': deficit, 'Q2': {'share': (lo + hi) / 2, 'ci_low': lo, 'ci_high': hi}},
               'K1': {'p_two_sided': kp, 'z': kz}, 'K3': {'p_two_sided': gp, 'z': gz}, 'nest': {'p_high': npv}}
        return {'break': {f'ZL_{l}': one['break'] for l in 'AB'},
                'first_word': {f'ZL_{l}': {'K': one['K1'], 'nesting': one['nest']} for l in 'AB'},
                'third_word': {f'ZL_{l}': {'K': one['K3']} for l in 'AB'}}
    half = max(cal[f'{l}|made|0.5']['Q2_share'][0] for l in 'AB')
    bar = max(0.0, *(cal[f'{l}|{c}|0.0']['Q2_share'][0] for l in 'AB' for c in ('made', 'madeword')))
    cases = [(mk(-1, 0.1, 0.3, 0.5, 0, 0.5, 0, 0.5), 'NO DEFICIT', 'NO LIKENESS', 'NOT DETECTED'),
             (mk(80, half + 0.1, half + 0.5, 0.001, 3.5, 0.01, 2.6, 0.001), 'MORE THAN HALF', 'ALIKE, NOT SEPARATED', 'PREFIXED START (partly'),
             (mk(80, (bar + half) / 2, half + 0.2, 0.001, 3.5, 0.5, 0.2, 0.2), 'PART OF', 'ALIKE UNDERNEATH', 'NOT DETECTED'),
             (mk(80, bar - 0.05, bar + 0.2, 0.001, -3.5, 0.01, -2.6, 0.2), 'EARLY BREAK: NOT DETECTED', 'UNLIKE, NOT SEPARATED', 'NOT DETECTED'),
             (mk(80, -0.2, 0.1, 0.001, -3.5, 0.01, 2.6, 0.2), 'EARLY BREAK: NOT DETECTED', 'UNLIKE UNDERNEATH', 'NOT DETECTED')]
    for r, wb, wk, wn in cases:
        v = verdicts(r, cal)
        for l in 'AB':
            assert wb in v[f'BREAK_{l}'], (wb, v)
            assert v[f'K_{l}'].startswith(wk), (wk, v)
            assert wn in v[f'NEST_{l}'], (wn, v)
    return len(cases)


def main():
    out = HERE.parent / 'results'
    out.mkdir(exist_ok=True)
    smoke = '--smoke' in sys.argv
    tag = 'smoke787' if smoke else 'phase787'
    if not smoke:
        check_lock()
        if (out / f'{tag}_log.txt').exists():
            sys.exit('a run log exists already; the locked run is made once')
    try:
        import psutil
        psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    except Exception:  # noqa: BLE001
        pass
    cal = json.load(open(out / 'cal787.json', encoding='utf-8'))['cells']
    log = open(out / f'{tag}_log.txt', 'w', encoding='utf-8')
    res = {'seed': SEED, 'smoke': smoke,
           'sha256': {f: hashlib.sha256((L6.ROOT / f).read_bytes()).hexdigest() for f in LOCKED[-2:]}}

    def say(*a):
        s = ' '.join(str(x) for x in a)
        print(s, flush=True)
        log.write(s + '\n')
        log.flush()

    def save():
        json.dump(res, open(out / f'{tag}_results.json', 'w', encoding='utf-8'), indent=1, default=float)

    def gen(k):
        return np.random.default_rng([SEED, k])

    t0 = time.time()
    zl, h = L6.load_zl(), L6.load_h()
    if smoke:
        zl, h = synthetic(gen(90), zl), synthetic(gen(91), h)

    def guarded(name, what, fn):
        """ZL is confirmatory and may stop the run; H is descriptive and may not."""
        try:
            return fn()
        except Exception as e:  # noqa: BLE001
            say(name, what, 'FAILED', repr(e)[:300])
            if name == 'ZL':
                raise
            return None

    for key in ('break', 'Q1', 'first_word', 'third_word'):
        res[key] = {}
    for ci, (name, paras) in enumerate((('ZL', zl), ('H', h))):
        for li, lang in enumerate('AB'):
            ps = [p for p in paras if p['lang'] == lang]
            k0 = 100 * (ci + 1) + 10 * li
            tagk = f'{name}_{lang}'
            r = guarded(name, 'break', lambda: L.break_summary(L.break_parts(ps), gen(k0), NBOOT))
            if r:
                res['break'][tagk] = r
                say(f'R  {name} {lang}: same-start pairs {r["pairs_same_start"]:.0f} expected {r["expected"]:.1f} deficit {r["deficit"]:.1f}')
                for q, wd in (('Q2', 'second'), ('Q3', 'third')):
                    x = r[q]
                    say(f'{q} {name} {lang}: {wd} word of the lower line begins like the upper line: {x["obs"]:.0f} expected {x["expected"]:.1f}; raw excess {x["raw_excess"]:+.1f}, induced by the avoidance {x["induced"]:+.1f}, corrected {x["excess"]:+.1f}; share {x["share"]:+.3f} (95% {x["ci_low"]:+.3f} to {x["ci_high"]:+.3f})')
            r = guarded('H', 'Q1', lambda: L.squeeze_summary(ps, gen(k0 + 1), NBOOT))
            if r:
                res['Q1'][tagk] = r
                for kk, x in r.items():
                    say(f'Q1 {name} {lang} {kk}: lines {x["lines"]}; last word like own start {x["last_like_own_start"]:.4f}, interior {x["interior_like_own_start"]:.4f}; excess {x["excess_lines"]:+.1f} lines (95% {x["ci_low"]:+.1f} to {x["ci_high"]:+.1f})')
            for key, pos, kk in (('first_word', 0, 2), ('third_word', 2, 3)):
                r = guarded(name, key, lambda: L.exchange_test(L.word_blocks(ps, pos), gen(k0 + kk), NPERM))
                if r:
                    res[key][tagk] = r
                    x, y = r['K'], r['nesting']
                    say(f'K  {name} {lang} {key}: kin one line apart {x["mean_kin_lag1"]:.4f}, two apart {x["mean_kin_lag2"]:.4f}, difference {x["stat"]:+.5f} null {x["null_mean"]:+.5f} ± {x["null_sd"]:.5f} z {x["z"]:+.2f} p {x["p_two_sided"]:.5f} (lines {r["lines"]}, in exchange groups {r["lines_in_exchange_groups"]})')
                    if pos == 0:
                        say(f'N  {name} {lang}: nesting pairs {y["obs"]:.0f} null {y["null_mean"]:.1f} ± {y["null_sd"]:.1f} z {y["z"]:+.2f} p_high {y["p_high"]:.5f}')
            save()

    v = verdicts(res, cal)
    if smoke:
        say('verdict branches checked on constructed results:', check_verdicts(cal))
    res['verdicts'] = v
    say('VERDICTS', json.dumps(v))
    say(f'done in {time.time() - t0:.0f} s')
    save()


if __name__ == '__main__':
    main()
