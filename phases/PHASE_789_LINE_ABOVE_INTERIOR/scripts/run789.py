#!/usr/bin/env python3
"""PHASE_789 locked run (v2, after the design audit). Seed 7891; every stage draws from default_rng([SEED, stage]).

  python run789.py            the run: refuses unless the locked files equal the tag phase789-lock and no run log exists
  python run789.py --smoke    every stage on the manuscript's lines in a RANDOM order inside each paragraph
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
import ls789 as L  # noqa: E402

L6 = L.L6
SEED = 7891
NPERM, NBOOT, NMATCH = 10000, 2000, 5000
ALPHA = 0.01
PH = 'phases/PHASE_789_LINE_ABOVE_INTERIOR/'
LOCKED = [PH + 'PRE_REGISTRATION.md', PH + 'scripts/ls789.py', PH + 'scripts/run789.py', PH + 'scripts/cal789.py',
          PH + 'results/cal789.json', PH + 'results/cal789_log.txt',
          'phases/PHASE_786_LINE_START_AVOIDANCE/scripts/ls786.py', 'phases/PHASE_786_LINE_START_AVOIDANCE/scripts/ctl786.py',
          'phases/PHASE_782_SERAPHINIANUS_LINE_POSITION/scripts/anchor782.py', 'phases/PHASE_782_SERAPHINIANUS_LINE_POSITION/scripts/core782.py',
          'data/transcriptions/reference/ZL_official.txt', 'data/transcriptions/interlinear_full_words.txt']
WORD = {'G': 'first glyph', 'W': 'word', 'U': 'word beneath another first glyph'}
CONTROL_FILES = ['sources/brunschwig_1500/brunschwig_1500_corrected.txt', 'sources/aberdeen_bestiary/aberdeen_pages.json',
                 'external/phase782_seraphinianus/CS_OCR_TRANSLITERATION.txt']


def check_lock():
    d = subprocess.run(['git', 'diff', '--name-only', 'phase789-lock', '--'] + LOCKED, cwd=L6.ROOT, capture_output=True, text=True)
    if d.returncode != 0 or d.stdout.strip():
        sys.exit('lock check failed: ' + (d.stdout + d.stderr).strip())
    for f in LOCKED:                       # a path that is not in the tag passes the diff silently
        if subprocess.run(['git', 'cat-file', '-e', f'phase789-lock:{f}'], cwd=L6.ROOT, capture_output=True).returncode != 0:
            sys.exit('lock check failed: not in the tag: ' + f)


def verdicts(res):
    v = {}
    for lang in 'AB':
        r = res['V'][f'ZL_{lang}']
        hits = []
        for s in L.STATS:
            if r[s]['p'] < ALPHA / 3:
                hits.append(f'THE WORD OVERHEAD HAS THE SAME {WORD[s].upper()} {"MORE" if r[s]["z"] > 0 else "LESS"} OFTEN THAN THE REST OF THE LINE ABOVE (z {r[s]["z"]:+.1f}, p {r[s]["p"]:.4f})')
        tail = '; '.join(f'{s}: z {r[s]["z"]:+.2f}, p {r[s]["p"]:.3f}' for s in L.STATS)
        v[f'V_{lang}'] = ('; '.join(hits) + f' [{tail}]') if hits else f'NOTHING SPECIFIC TO THE WORD OVERHEAD DETECTED [{tail}]'
        x = res['X'][f'ZL_{lang}']
        pl, dr, d = x['plain'], x['dressed'], x['dressed_minus_plain']
        nums = (f' (ordinary words: ratio {pl["ratio"]:.2f}, 95% {pl["ci"][0]:.2f} to {pl["ci"][1]:.2f}, p {pl["p_low"]:.4f}; '
                f'dressed: ratio {dr["ratio"]:.2f}, {dr["ci"][0]:.2f} to {dr["ci"][1]:.2f}, p {dr["p_low"]:.4f}; '
                f'dressed against ordinary within first glyph, log ratio {d["log_ratio"]:+.2f}, {d["ci"][0]:+.2f} to {d["ci"][1]:+.2f})')
        if pl['p_low'] < ALPHA:
            if d['ci'][1] < 0:
                v[f'X2_{lang}'] = 'THE AVOIDANCE HOLDS AMONG ORDINARY WORDS, AND IS STRONGER AMONG DRESSED STARTS' + nums
            elif d['ci'][0] > 0:
                v[f'X2_{lang}'] = 'THE AVOIDANCE HOLDS AMONG ORDINARY WORDS, AND IS WEAKER AMONG DRESSED STARTS' + nums
            else:
                v[f'X2_{lang}'] = 'THE AVOIDANCE HOLDS AMONG ORDINARY WORDS, NOT SEPARATED FROM DRESSED STARTS' + nums
        elif dr['p_low'] < ALPHA:
            v[f'X2_{lang}'] = 'THE AVOIDANCE IS DETECTED ONLY AMONG DRESSED STARTS' + nums
        else:
            v[f'X2_{lang}'] = 'THE AVOIDANCE IS DETECTED IN NEITHER CLASS' + nums
        n = x['nested_dressed']
        nums = f' ({n["count"]:.0f} against {n["null"][0]:.1f} ± {n["null"][1]:.1f}, p {n["p_high"]:.4f}; excess {n["excess"]:+.1f} lines, {n["share_of_deficit"]:+.2f} of the deficit of {x["deficit"]:.0f})'
        v[f'X3_{lang}'] = ('A GLYPH PUT IN FRONT WHERE THE STARTS WOULD AGREE: DETECTED' if n['p_high'] < ALPHA
                           else 'A GLYPH PUT IN FRONT WHERE THE STARTS WOULD AGREE: NOT DETECTED') + nums
    return v


def check_verdicts():
    def mk(pg, zg, ppl, pdr, lo, hi, pn):
        one_v = {s: {'p': 0.5, 'z': 0.1} for s in L.STATS}
        one_v['G'] = {'p': pg, 'z': zg}
        cls = lambda p: {'ratio': 0.5, 'ci': [0.3, 0.7], 'p_low': p}
        one_x = {'plain': cls(ppl), 'dressed': cls(pdr), 'dressed_minus_plain': {'ci': [lo, hi], 'log_ratio': (lo + hi) / 2}, 'deficit': 80.0,
                 'nested_dressed': {'count': 30.0, 'null': [20.0, 4.0], 'p_high': pn, 'excess': 10.0, 'share_of_deficit': 0.12}}
        return {'V': {f'ZL_{l}': one_v for l in 'AB'}, 'X': {f'ZL_{l}': one_x for l in 'AB'}}
    cases = [(mk(0.001, 4.0, 0.001, 0.001, -0.5, 0.5, 0.001), 'SAME FIRST GLYPH MORE OFTEN', 'NOT SEPARATED', 'AGREE: DETECTED'),
             (mk(0.001, -4.0, 0.001, 0.001, -0.9, -0.1, 0.5), 'SAME FIRST GLYPH LESS OFTEN', 'STRONGER AMONG', 'NOT DETECTED'),
             (mk(0.2, 1.0, 0.001, 0.5, 0.1, 0.9, 0.5), 'NOTHING SPECIFIC', 'WEAKER AMONG', 'NOT DETECTED'),
             (mk(0.2, 1.0, 0.2, 0.001, -0.9, -0.1, 0.5), 'NOTHING SPECIFIC', 'ONLY AMONG DRESSED', 'NOT DETECTED'),
             (mk(0.2, 1.0, 0.2, 0.2, -0.5, 0.5, 0.5), 'NOTHING SPECIFIC', 'NEITHER CLASS', 'NOT DETECTED')]
    for r, wv, w2, w3 in cases:
        v = verdicts(r)
        for l in 'AB':
            assert wv in v[f'V_{l}'] and w2 in v[f'X2_{l}'] and w3 in v[f'X3_{l}'], (wv, w2, w3, v)
    return len(cases)


def main():
    out = HERE.parent / 'results'
    out.mkdir(exist_ok=True)
    smoke = '--smoke' in sys.argv
    tag = 'smoke789' if smoke else 'phase789'
    if not smoke:
        check_lock()
        if (out / f'{tag}_log.txt').exists():
            sys.exit('a run log exists already; the locked run is made once')
    try:
        import psutil
        psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    except Exception:  # noqa: BLE001
        pass
    log = open(out / f'{tag}_log.txt', 'w', encoding='utf-8')
    res = {'seed': SEED, 'smoke': smoke, 'V': {}, 'X': {}, 'baseline': {},
           'sha256': {f: hashlib.sha256((L6.ROOT / f).read_bytes()).hexdigest() for f in LOCKED[-2:] + CONTROL_FILES if (L6.ROOT / f).exists()}}

    def say(*a):
        s = ' '.join(str(x) for x in a)
        print(s, flush=True)
        log.write(s + '\n')
        log.flush()

    def save():
        json.dump(res, open(out / f'{tag}_results.json', 'w', encoding='utf-8'), indent=1, default=float)

    t0 = time.time()
    say(f'verdict branches checked: {check_verdicts()}')
    tracks = {'ZL': L.load_zl(), 'H': L6.load_h()}
    for ci, (name, paras) in enumerate(tracks.items()):
        for li, lang in enumerate('AB'):
            k0 = 100 * (ci + 1) + 10 * li
            key = f'{name}_{lang}'
            pars = L.kept(paras, lang)
            lines = L.all_lines(paras, lang)
            V = L.interior_vocab(lines)
            if smoke:
                pars = L.shuffled(pars, np.random.default_rng([SEED, 9000 + k0]))
            say(f'--- {key}: {len(pars)} paragraphs, {sum(len(p) for p in pars)} lines, interior vocabulary {len(V)} types; '
                f'lines with a drawing break {sum(1 for p in pars for l in p if L.cut_of(l) < len(l))}; word-count correlation of adjacent lines {L.length_lag1(pars):+.2f}')
            r = res['V'][key] = L.v_test(pars, np.random.default_rng([SEED, k0 + 1]), NPERM)
            say(f'V pairs overhead {r["pairs_overhead"]:.0f}, elsewhere {r["pairs_elsewhere"]:.0f}')
            for s in L.STATS:
                q = r[s]
                say(f'  {s} ({WORD[s]}): overhead {q["overhead_count"]:.0f} (within-pair expectation {q["expected_within_pair"]:.1f}; shuffle {q["overhead_null_count"]:.1f}); rate overhead {q["overhead_rate"]:.4f}, '
                    f'elsewhere {q["elsewhere_rate"]:.4f}; log ratio {q["log_ratio"]:+.3f} against {q["null_log_ratio"][0]:+.3f} ± {q["null_log_ratio"][1]:.3f}; '
                    f'z {q["z"]:+.2f}, p {q["p"]:.4f}; overhead/shuffle {q["overhead_vs_shuffle"]:.3f}, elsewhere/shuffle {q["elsewhere_vs_shuffle"]:.3f}')
            x = res['X'][key] = L.x_test(pars, V, np.random.default_rng([SEED, k0 + 2]), NPERM, NBOOT, NMATCH)
            say(f'X same start {x["same"]:.0f} of {x["pairs"]} against {x["same_null"]:.1f} (ratio {x["ratio"]:.2f}); first words by class {x["first_words_by_class"]}')
            for c in L.CLS:
                q = x[c]
                say(f'  lower line {c}: {q["same"]:.0f} against {q["null"][0]:.1f} ± {q["null"][1]:.1f} (exact {q["exact"]:.1f}); ratio {q["ratio"]:.2f} '
                    f'(95% {q["ci"][0]:.2f} to {q["ci"][1]:.2f}); p {q["p_low"]:.4f}')
            d = x['dressed_minus_plain']
            say(f'  dressed against ordinary within first glyph, log ratio {d["log_ratio"]:+.2f} (95% {d["ci"][0]:+.2f} to {d["ci"][1]:+.2f}); unstratified {d["unstratified"]:+.2f}')
            for nm in ('nested_dressed', 'nested_all'):
                q = x[nm]
                say(f'  {nm}: {q["count"]:.0f} against {q["null"][0]:.1f} ± {q["null"][1]:.1f} (orders with the same number of equal starts); excess {q["excess"]:+.1f}; p {q["p_high"]:.4f}; share of deficit {q["share_of_deficit"]:+.2f}; plain shuffle {q["shuffle_null"][0]:.1f} ± {q["shuffle_null"][1]:.1f}, p {q["p_high_shuffle"]:.4f}')
            b = res['baseline'][key] = L.x_baseline(pars, lines, V)
            say(f'  baseline: first words {b["first"]}; middle words reweighted {b["middle_reweighted"]}')
            save()
    res['verdicts'] = verdicts(res)
    for k, s in res['verdicts'].items():
        say(f'VERDICT {k}: {s}')
    save()
    # descriptive, after the verdicts: displacement profile, then the controls
    res['profile'], res['controls'] = {}, {}
    for li, lang in enumerate('AB'):
        pars = L.kept(tracks['ZL'], lang)
        if smoke:
            pars = L.shuffled(pars, np.random.default_rng([SEED, 9500 + li]))
        pr = res['profile'][f'ZL_{lang}'] = L.profile(pars, np.random.default_rng([SEED, 500 + li]), 2000)
        for d, q in pr.items():
            say(f'profile {lang} displacement {d:>2}: pairs {q["pairs"]:.0f}; G {q["G"][0]:.0f} / {q["G"][1]:.1f}; W {q["W"][0]:.0f} / {q["W"][1]:.1f}; U {q["U"][0]:.0f} / {q["U"][1]:.1f}')
        save()
    sys.path.insert(0, str(HERE.parents[1] / 'PHASE_786_LINE_START_AVOIDANCE' / 'scripts'))
    import ctl786 as C
    for ki, (name, fn) in enumerate((('aberdeen', C.aberdeen), ('brunschwig1500', C.brunschwig1500), ('gibberish', C.gibberish),
                                     ('seraphinianus', C.seraphinianus))):
        try:
            cp, u = fn()
            L.set_units(u)
            pars = [p['lines'][1:] for p in cp if len(p['lines']) - 1 >= 3]
            if smoke:
                pars = L.shuffled(pars, np.random.default_rng([SEED, 9600 + ki]))
            r = res['controls'][name] = L.v_test(pars, np.random.default_rng([SEED, 600 + ki]), 2000)
            say(f'control {name}: ' + '; '.join(f'{s} z {r[s]["z"]:+.2f} p {r[s]["p"]:.4f} overhead/shuffle {r[s]["overhead_vs_shuffle"]:.2f} elsewhere/shuffle {r[s]["elsewhere_vs_shuffle"]:.2f}' for s in L.STATS))
        except Exception as e:  # noqa: BLE001
            res['controls'][name] = {'status': 'failed', 'error': repr(e)[:300]}
            say('control', name, 'FAILED', repr(e)[:300])
        finally:
            L.set_units(L6.eva_units)
        save()
    res['seconds'] = time.time() - t0
    save()
    say(f'done {res["seconds"]:.0f}s')


if __name__ == '__main__':
    main()
