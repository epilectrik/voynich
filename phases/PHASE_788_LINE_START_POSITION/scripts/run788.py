#!/usr/bin/env python3
"""PHASE_788 locked run (v2). Seed 7881; every stage draws from default_rng([SEED, stage]).

  python run788.py            the run: refuses unless the locked files equal the tag phase788-lock and no run log exists
  python run788.py --smoke    every stage on SYNTHETIC starts (independent draws from one marginal on the real layout)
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
import ls788 as L  # noqa: E402

L6 = L.L6
SEED = 7881
NPERM, NBOOT = 5000, 2000
ALPHA = 0.01
PH = 'phases/PHASE_788_LINE_START_POSITION/'
LOCKED = [PH + 'PRE_REGISTRATION.md', PH + 'scripts/ls788.py', PH + 'scripts/run788.py', PH + 'scripts/cal788.py',
          PH + 'results/cal788.json', PH + 'results/cal788_log.txt',
          'phases/PHASE_786_LINE_START_AVOIDANCE/scripts/ls786.py',
          'data/transcriptions/reference/ZL_official.txt', 'data/transcriptions/interlinear_full_words.txt']
ROWS = {0: 'line2', 1: 'line3', 3: 'last'}
S_POWER = {'A': '199 of 200', 'B': '110 of 200'}       # S detections at the fitted strength in the calibration


def check_lock():
    d = subprocess.run(['git', 'diff', '--name-only', 'phase788-lock', '--'] + LOCKED, cwd=L6.ROOT, capture_output=True, text=True)
    if d.returncode != 0 or d.stdout.strip():
        sys.exit('lock check failed: ' + (d.stdout + d.stderr).strip())


def verdicts(res):
    v = {}
    for lang in 'AB':
        x, x8 = res['T'][f'ZL_{lang}'], res['T8'][f'ZL_{lang}']
        tail = f' (ratio {x["ratio"]:.2f}, z {x["z"]:+.1f}; eight classes: ratio {x8["ratio"]:.2f}, p {x8["p_low"]:.4f}) (not blind)'
        if not x['p_low'] < ALPHA:
            v[f'T_{lang}'] = 'NOT DETECTED ONCE LINE POSITION IS HELD FIXED' + tail
        elif x8['p_low'] < ALPHA:
            v[f'T_{lang}'] = 'AVOIDANCE SURVIVES WITH LINE POSITION HELD FIXED' + tail
        else:
            v[f'T_{lang}'] = 'AVOIDANCE SURVIVES WITH LINE POSITION HELD FIXED, DEPENDS ON THE FOUR-CLASS PARTITION' + tail
        s = res['interior'][f'ZL_{lang}']
        flat = '' if s['flatness']['p_min'] >= ALPHA / 4 else ' (start glyph varies with depth inside the interior)'
        rng_ = f' (ratio {s["ratio"]:.2f}, about 90% interval {s["ci_low"]:.2f} to {s["ci_high"]:.2f})'
        if s['p_low'] < ALPHA:
            v[f'S_{lang}'] = 'AVOIDANCE PRESENT IN THE INTERIOR' + rng_ + flat + ' (not blind)'
        else:
            v[f'S_{lang}'] = 'AVOIDANCE NOT DETECTED IN THE INTERIOR' + rng_ + f' (power at the fitted strength: {S_POWER[lang]})' + flat + ' (not blind)'
        h = res['share'][f'ZL_{lang}']
        rng_ = f' (share {h["share"]:+.2f}, 95% {h["ci_low"]:+.2f} to {h["ci_high"]:+.2f}) (not blind)'
        if not h['resamples_without_deficit'] / NBOOT < 0.025:
            v[f'SHARE_{lang}'] = 'NO ESTABLISHED DEFICIT; SHARE NOT READ'
        elif h['ci_high'] < 0.25:
            v[f'SHARE_{lang}'] = 'POSITION EXPLAINS LITTLE OF THE DEFICIT AGAINST ONE MARGINAL' + rng_
        elif h['ci_low'] > 0.5:
            v[f'SHARE_{lang}'] = 'POSITION EXPLAINS MOST OF THE DEFICIT AGAINST ONE MARGINAL' + rng_
        else:
            v[f'SHARE_{lang}'] = 'POSITION EXPLAINS PART OF THE DEFICIT AGAINST ONE MARGINAL' + rng_
        p2 = res['position'][f'ZL_{lang}']['line2']['p']
        g = res['after_gallows'][f'ZL_{lang}']['t_k']['p']
        if not p2 < ALPHA:
            v[f'P_{lang}'] = f'LINE 2: NO START DISTRIBUTION OF ITS OWN DETECTED (p {p2:.4f}) (not blind)'
        elif g != g:
            v[f'P_{lang}'] = f'LINE 2 HAS ITS OWN START DISTRIBUTION; COMPARISON AFTER t OR k NOT COMPUTABLE (p {p2:.4f}) (not blind)'
        elif g < ALPHA:
            v[f'P_{lang}'] = f'LINE 2 HAS ITS OWN START DISTRIBUTION, AND NOT ONLY BECAUSE IT FOLLOWS A t OR k LINE (lines 2 after t or k heads) (p {p2:.4f}; after t or k, p {g:.4f}) (not blind)'
        else:
            v[f'P_{lang}'] = f'LINE 2 HAS ITS OWN START DISTRIBUTION, NOT SEPARATED FROM FOLLOWING A GALLOWS LINE (p {p2:.4f}; after t or k, p {g:.4f}) (not blind)'
    return v


def check_verdicts():
    def mk(tp, t8, sp, flat, nodef, lo, hi, pp, gp):
        one = {'T': {'p_low': tp, 'ratio': 0.5, 'z': -5.0}, 'T8': {'p_low': t8, 'ratio': 0.5, 'z': -5.0},
               'interior': {'p_low': sp, 'ratio': 0.5, 'ci_low': 0.3, 'ci_high': 0.7, 'flatness': {'p_min': flat}},
               'share': {'resamples_without_deficit': nodef, 'share': (lo + hi) / 2, 'ci_low': lo, 'ci_high': hi},
               'position': {'line2': {'p': pp}}, 'after_gallows': {'t_k': {'p': gp}}}
        return {k: {f'ZL_{l}': one[k] for l in 'AB'} for k in one}
    nan = float('nan')
    cases = [(mk(0.001, 0.001, 0.001, 0.5, 0, 0.0, 0.1, 0.001, 0.001), 'AVOIDANCE SURVIVES WITH LINE POSITION HELD FIXED (', 'PRESENT IN THE INTERIOR (ratio', 'LITTLE', 'AND NOT ONLY'),
             (mk(0.2, 0.2, 0.2, 0.001, 0, 0.6, 0.9, 0.2, 0.2), 'NOT DETECTED ONCE', 'power at the fitted strength', 'MOST', 'NO START DISTRIBUTION'),
             (mk(0.001, 0.2, 0.001, 0.001, 0, 0.1, 0.6, 0.001, 0.2), 'DEPENDS ON THE FOUR-CLASS', 'varies with depth', 'PART', 'NOT SEPARATED'),
             (mk(0.2, 0.001, 0.2, 0.5, 400, 0.1, 0.6, 0.001, nan), 'NOT DETECTED ONCE', 'NOT DETECTED IN THE INTERIOR', 'NO ESTABLISHED DEFICIT', 'NOT COMPUTABLE')]
    for r, wt, ws, wh, wp in cases:
        v = verdicts(r)
        for l in 'AB':
            assert wt in v[f'T_{l}'] and ws in v[f'S_{l}'] and wh in v[f'SHARE_{l}'] and wp in v[f'P_{l}'], (wt, ws, wh, wp, v)
    return len(cases)


def main():
    out = HERE.parent / 'results'
    out.mkdir(exist_ok=True)
    smoke = '--smoke' in sys.argv
    tag = 'smoke788' if smoke else 'phase788'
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
    tracks = (('ZL', L6.load_zl()), ('H', L6.load_h()))
    for key in ('full', 'T', 'T8', 'interior', 'share', 'pairs', 'position', 'after_gallows', 'marginals'):
        res[key] = {}
    cn = ('line2', 'line3', 'interior', 'last')
    for ci, (name, paras) in enumerate(tracks):
        for li, lang in enumerate('AB'):
            k0 = 100 * (ci + 1) + 10 * li
            tagk = f'{name}_{lang}'
            try:
                c = L.corpus(paras, lang)
                K = len(c['code'])
                names = {v: k for k, v in c['code'].items()}
                seqs = c['seqs']
                if smoke:
                    lab, _ = L.flat(seqs)
                    p = np.bincount(lab[lab >= 0], minlength=K) / np.sum(lab >= 0)
                    g = gen(9000 + k0)
                    seqs = [np.where(s >= 0, g.choice(K, size=len(s), p=p), -1) for s in seqs]
                full, _, _ = L.shuffle_all(seqs, gen(k0), NPERM, K)
                res['full'][tagk] = full
                say(f'R  {tagk}: paragraphs {full["paragraphs"]}, pairs {full["pairs"]}, same start {full["obs"]} expected {full["expected"]:.1f} ratio {full["ratio"]:.3f} z {full["z"]:+.2f} p {full["p_low"]:.5f}')
                for key, cls, kk, what in (('T', L.classes(seqs), 4, 'four classes'), ('T8', L.classes8(seqs), 7, 'eight classes')):
                    x = L.stratified_test(seqs, c['sect'], cls, gen(k0 + kk), NPERM)
                    res[key][tagk] = x
                    say(f'{key:<2} {tagk}: same start {x["obs"]} against starts permuted within section and position class ({what}, {x["cells"]} cells) {x["null_mean"]:.1f} +- {x["null_sd"]:.1f}; ratio {x["ratio"]:.3f} z {x["z"]:+.2f} p {x["p_low"]:.5f}')
                s = L.interior_test(seqs, gen(k0 + 1), NPERM, NBOOT, K)
                res['interior'][tagk] = s
                say(f'S  {tagk}: interior paragraphs {s["paragraphs"]}, pairs {s["pairs"]}, same start {s["obs"]} expected {s["expected"]:.1f} ratio {s["ratio"]:.3f} ({s["ci_low"]:.3f} to {s["ci_high"]:.3f}) z {s["z"]:+.2f} p {s["p_low"]:.5f}')
                say(f'F  {tagk}: start glyph by depth in the interior, smallest p {s["flatness"]["p_min"]:.4f}; ' + ', '.join(f'line {d}: X {x["X"]:.1f} p {x["p"]:.4f}' for d, x in s['flatness']['by_depth'].items()))
                parts, ptab = L.share_parts(seqs, K)
                h = L.share_summary(parts, gen(k0 + 2), NBOOT)
                res['share'][tagk] = h
                say(f'H  {tagk}: same start {h["obs"]:.0f}; expected with one marginal {h["expected_one_marginal"]:.1f}, by position {h["expected_by_position"]:.1f}; deficit {h["deficit"]:.1f}, of which position {h["position_effect"]:+.1f}; share {h["share"]:+.3f} (95% {h["ci_low"]:+.3f} to {h["ci_high"]:+.3f}); resamples without a deficit {h["resamples_without_deficit"]}')
                res['pairs'][tagk] = {f'{cn[a]}>{cn[b]}': {'obs': ptab[a, b, 0], 'expected_by_position': ptab[a, b, 1]}
                                      for a in range(4) for b in range(4) if ptab[a, b, 1] > 0}
                say(f'   {tagk} pairs by position (observed / expected by position): ' + '; '.join(f'{k} {x["obs"]:.0f}/{x["expected_by_position"]:.1f}' for k, x in res['pairs'][tagk].items()))
                pt = L.position_test(seqs, gen(k0 + 3), NPERM, K)
                res['position'][tagk] = {ROWS[r]: x for r, x in pt['p'].items()}
                top = np.argsort(-pt['obs'].sum(0))[:9]
                res['marginals'][tagk] = {cn[r]: {names[g]: [pt['obs'][r, g], pt['E'][r, g]] for g in top} for r in range(4)}
                for r, nm in ROWS.items():
                    say(f'P  {tagk} {nm}: against shuffles of line order X {pt["p"][r]["X"]:.1f} (null mean {pt["p"][r]["null_mean_X"]:.1f}) p {pt["p"][r]["p"]:.5f}')
                    say('      ' + ' '.join(f'{names[g]} {pt["obs"][r, g]:.0f}/{pt["E"][r, g]:.1f}' for g in top) + '   (observed / expected under shuffles)')
                res['after_gallows'][tagk] = {}
                for nm, wh, kk in (('t_k', ('t', 'k'), 5), ('all_gallows', L.GALLOWS, 6)):
                    st = L.after_gallows(seqs, c['heads'], c['code'], wh)
                    g = L.two_sample(st, gen(k0 + kk), NPERM, K)
                    g['counts'] = {gl: {grp: {names[i]: int(n) for i, n in enumerate(np.bincount(arr, minlength=K)) if n}
                                        for grp, arr in (('line2', ab[0]), ('interior', ab[1]))} for gl, ab in st.items()}
                    res['after_gallows'][tagk][nm] = g
                    say(f'G  {tagk} {nm}: line 2 against interior lines after the same glyph; strata [line 2, interior] {g["strata"]}, used {g["strata_used"]}: X {g["X"]:.1f} p {g["p"]:.5f}')
                    for gl, d in g['counts'].items():
                        say(f'      after {gl}: line 2 {d["line2"]}')
                        say(f'      after {gl}: interior {d["interior"]}')
            except Exception as e:  # noqa: BLE001
                say(tagk, 'FAILED', repr(e)[:300])
                if name == 'ZL':
                    raise
            save()
    v = verdicts(res)
    if smoke:
        say('verdict branches checked on constructed results:', check_verdicts())
    res['verdicts'] = v
    say('VERDICTS', json.dumps(v))
    say(f'done in {time.time() - t0:.0f} s')
    save()


if __name__ == '__main__':
    main()
