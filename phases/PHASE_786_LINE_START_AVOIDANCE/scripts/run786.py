#!/usr/bin/env python3
"""PHASE_786 locked run. Seed 7861; every stage draws from its own generator, default_rng([SEED, stage]).

  python run786.py --checksums   write results/input_checksums.json (before the lock)
  python run786.py               the run: refuses unless the locked files equal the tag phase786-lock, the inputs
                                 match their checksums, and no run log exists yet
  python run786.py --smoke       every stage on a SYNTHETIC corpus; controls and generators with their line order
                                 shuffled inside each paragraph, and for the D1 control the first words
                                 exchanged among a paragraph's lines. No real statistic is produced.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ctl786 as C  # noqa: E402
import ls786 as L  # noqa: E402

SEED = 7861
NPERM, NSIM, NPERM_CTL, MEMBERS = 5000, 2000, 1000, 10
ALPHA = 0.01
PH = 'phases/PHASE_786_LINE_START_AVOIDANCE/'
LOCKED = [PH + 'PRE_REGISTRATION.md', PH + 'scripts/ls786.py', PH + 'scripts/ctl786.py', PH + 'scripts/run786.py',
          PH + 'results/input_checksums.json', 'scripts/voynich.py',
          'phases/PHASE_757_NAIBBE_RIVAL_PANEL/scripts/naibbe_harness.py',
          'phases/PHASE_757_NAIBBE_RIVAL_PANEL/scripts/panel_stats.py',
          'phases/PHASE_778_GRILLE_RIVAL_PANEL/scripts/grille778.py',
          'phases/PHASE_778_GRILLE_RIVAL_PANEL/scripts/run778.py',
          'phases/PHASE_778_GRILLE_RIVAL_PANEL/scripts/fit778.py',
          'phases/PHASE_779_MINIMAL_DEVICE/scripts/mind779.py',
          'phases/PHASE_782_SERAPHINIANUS_LINE_POSITION/scripts/core782.py',
          'phases/PHASE_782_SERAPHINIANUS_LINE_POSITION/scripts/anchor782.py']
INPUTS = ['data/transcriptions/reference/ZL_official.txt', 'data/transcriptions/interlinear_full_words.txt',
          'sources/brunschwig_1500/brunschwig_1500_corrected.txt', 'sources/aberdeen_bestiary/aberdeen_pages.json',
          'external/phase782_seraphinianus/CS_OCR_TRANSLITERATION.txt',
          'phases/PHASE_779_MINIMAL_DEVICE/results/fidelity779.json',
          'phases/PHASE_778_GRILLE_RIVAL_PANEL/results/fit778.json',
          'phases/PHASE_778_GRILLE_RIVAL_PANEL/results/variant_bands778.json',
          'phases/SELF_CITATION_HEAD_TO_HEAD/results/p1_generator_fit.json',
          'external/naibbe-cipher/naibbe.py', 'external/naibbe-cipher/references/naibbe_tables.csv',
          'sources/codicillus/codicillus_complete_latin.txt',
          'phases/CLASS_COSURVIVAL_TEST/results/class_token_map.json']


def checksums():
    out = {}
    for f in INPUTS:
        p = L.ROOT / f
        if not p.exists():
            sys.exit('input missing: ' + f)
        out[f] = hashlib.sha256(p.read_bytes()).hexdigest()
    h = hashlib.sha256()
    for f in sorted((L.ROOT / 'external' / 'gaskell-bowern' / 'unz' / 'gib').glob('*.txt')):
        h.update(f.name.encode() + b'\0' + f.read_bytes())
    out['external/gaskell-bowern/unz/gib/*.txt'] = h.hexdigest()
    return out


def check_lock():
    d = subprocess.run(['git', 'diff', '--name-only', 'phase786-lock', '--'] + LOCKED, cwd=L.ROOT, capture_output=True, text=True)
    if d.returncode != 0 or d.stdout.strip():
        sys.exit('lock check failed: ' + (d.stdout + d.stderr).strip())
    want = json.load(open(HERE.parent / 'results' / 'input_checksums.json', encoding='utf-8'))
    got = checksums()
    bad = [k for k in want if got.get(k) != want[k]]
    if bad:
        sys.exit('input checksum mismatch: ' + ', '.join(bad))


def synthetic(rng, layout):
    """Random-word corpus on the given layout (empty placeholders kept) with chain-simulated starts, for the smoke
    run."""
    letters = list('odyqsktlraeich')
    T = np.full((6, 6), 0.19)
    np.fill_diagonal(T, 0.05)
    out = []
    for p in layout:
        lines, x = [], int(rng.integers(6))
        for ws in p['lines']:
            x = int(rng.choice(6, p=T[x]))
            body = [''.join(rng.choice(letters, size=rng.integers(3, 7))) if w else '' for w in ws]
            if body[0]:
                body[0] = 'odyqst'[x] + body[0]
            lines.append(body)
        out.append(dict(p, lines=lines))
    return out


def main():
    out = HERE.parent / 'results'
    out.mkdir(exist_ok=True)
    if '--checksums' in sys.argv:
        json.dump(checksums(), open(out / 'input_checksums.json', 'w', encoding='utf-8'), indent=1)
        print('checksums written')
        return
    smoke = '--smoke' in sys.argv
    tag = 'smoke786' if smoke else 'phase786'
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
    res = {'seed': SEED, 'smoke': smoke}
    members = 1 if smoke else MEMBERS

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
    if smoke:
        zl, h = synthetic(gen(90), L.load_zl()), synthetic(gen(91), L.load_h())
    else:
        zl, h = L.load_zl(), L.load_h()
    corp = {'ZL': zl, 'H': h}

    def lang_of(paras, lang):
        return [p for p in paras if p['lang'] == lang]

    # ---------------- R: the measurement and its reproduction on H
    say('== R: same first glyph on consecutive lines (line order shuffled inside each paragraph) ==')
    rng = gen(0)
    res['R'] = {}
    for name, paras in corp.items():
        for lang in 'AB':
            r = L.shuffle_test(L.start_seqs(lang_of(paras, lang)), rng, 1, NPERM)
            res['R'][f'{name}_{lang}'] = r
            say(f'R {name} {lang}: pairs {r["pairs"]} same {r["obs"]} shuffle {r["null_mean"]:.1f} ratio {r["ratio"]:.3f} z {r["z"]:+.2f} p_low {r["p_low"]:.5f}')
    save()
    say('== R: other places in the line ==')
    rng = gen(1)
    res['positions'] = {}
    for name, paras in corp.items():
        for lang in 'AB':
            for label, pos, upos in (('word 1, unit 2', 0, 1), ('word 2, unit 1', 1, 0), ('word 3, unit 1', 2, 0),
                                     ('last word, unit 1', -1, 0), ('last word, last unit', -1, -1)):
                r = L.shuffle_test(L.start_seqs(lang_of(paras, lang), pos=pos, upos=upos), rng, 1, NPERM_CTL)
                res['positions'][f'{name}_{lang}_{label}'] = r
                say(f'P {name} {lang} {label:22s} ratio {r["ratio"]:.3f} z {r["z"]:+.2f} p_low {r["p_low"]:.4f} p_high {r["p_high"]:.4f}')
    save()
    say('== R: by glyph, and line above -> line below (ZL) ==')
    rng = gen(2)
    res['labels'], res['transitions'] = {}, {}
    for lang in 'AB':
        seqs = L.start_seqs(lang_of(zl, lang))
        res['labels'][lang] = L.per_label(seqs, rng)
        for x in res['labels'][lang]:
            say(f'G ZL {lang} {x["label"]:3s} starts {x["starts"]:4d} same-adjacent {x["obs"]:3d} expected {x["expected"]:6.1f} ratio {x["ratio"]:.2f}')
        tt = L.transition_table(seqs, rng, [x['label'] for x in res['labels'][lang][:8]])
        res['transitions'][lang] = tt
        say('T ZL', lang, 'observed/expected, rows = line above:', tt['labels'])
        for i, a in enumerate(tt['labels']):
            say('   ', f'{a:3s}', ' '.join(f'{(o / e if e > 0.5 else float("nan")):5.2f}' for o, e in zip(tt['obs'][i], tt['exp'][i])))
    save()
    say('== R: by illustration type, hand and page (ZL) ==')
    rng = gen(3)
    res['groups'] = {}
    groups, pages = defaultdict(list), defaultdict(list)
    for p in zl:
        groups[f'{p["lang"]} type {p["sect"]}'].append(p)
        groups[f'hand {p["hand"]}'].append(p)
        pages[p['page']].append(p)
    for k in sorted(groups):
        seqs = L.start_seqs(groups[k])
        if sum(len(s) - 1 for s in seqs) >= 60:
            r = L.shuffle_test(seqs, rng, 1, NPERM_CTL)
            res['groups'][k] = r
            say(f'S {k:12s} pairs {r["pairs"]:5d} ratio {r["ratio"]:.3f} z {r["z"]:+.2f}')
    below = tot = 0
    for ps in pages.values():
        seqs = L.start_seqs(ps)
        if sum(len(s) - 1 for s in seqs) >= 15:
            r = L.shuffle_test(seqs, rng, 1, 200)
            tot += 1
            below += r['obs'] < r['null_mean']
    res['pages'] = {'pages_with_15_pairs': tot, 'below_shuffle_mean': int(below)}
    say(f'S pages with 15 or more pairs: {tot}; same-start count below the page\'s own shuffle mean: {below}')
    save()

    # ---------------- D3 (descriptive): the line-end route
    say('== D3: is the deficit predictable from the last glyph of the line above? (baseline: corpus-wide starts) ==')
    res['D3'] = {}
    for name, paras in corp.items():
        for lang in 'AB':
            try:
                r = L.line_end_route(lang_of(paras, lang))
                band = 'mostly' if r['share_of_deficit'] >= 0.5 else 'partly' if r['share_of_deficit'] >= 0.2 else 'not'
                res['D3'][f'{name}_{lang}'] = dict(r, band=band)
                say(f'D3 {name} {lang}: pairs {r["pairs"]} same {r["obs"]:.0f} expected overall {r["expected_overall"]:.1f} expected given the line end {r["expected_given_line_end"]:.1f} deficit {r["deficit"]:.1f} share {r["share_of_deficit"]:.3f} ({band} predictable); same first word {r["same_first_word"]}')
            except Exception as e:  # noqa: BLE001
                res['D3'][f'{name}_{lang}'] = {'status': 'failed', 'error': repr(e)[:300]}
                say('D3', name, lang, 'FAILED', repr(e)[:300])
    save()

    # ---------------- D1 and its negative control, D2
    say('== D1: does the rest of the line know its first glyph? ==')
    rng = gen(4)
    res['D1'] = {}
    for name, paras in corp.items():
        for lang in 'AB':
            try:
                r = L.d1(lang_of(paras, lang), rng, NPERM)
            except Exception as e:  # noqa: BLE001
                if name == 'ZL':
                    raise
                res['D1'][f'{name}_{lang}'] = {'status': 'failed', 'error': repr(e)[:300]}
                say('D1', name, lang, 'FAILED', repr(e)[:300])
                continue
            res['D1'][f'{name}_{lang}'] = r
            say(f'D1 {name} {lang}: z unit pairs {r["z_unit_pairs"]:+.2f} z word types {r["z_word_types"]:+.2f} omnibus p {r["p"]:.5f} (lines {r["lines"]}, paragraphs {r["paragraphs"]}, classes {" ".join(r["classes"])})')
            save()
    say('== D1 negative control: Currier B on the H skeleton against minimal-device members (no line memory) ==')
    rng = gen(5)
    res['D1_control'] = {'status': 'not run'}
    try:
        sk = C.skeleton()
        own = C.b_real(sk) if not smoke else C.scramble_starts(C.b_real(sk), rng)
        rb = L.d1(own, rng, NPERM_CTL)
        zs = []
        for m in range(members):
            ps = C.minimal_device(sk, 786_500 + m)
            ps = C.scramble_starts(ps, rng) if smoke else ps
            zs.append(L.d1(ps, rng, NPERM_CTL)['z_omnibus'])
            say(f'D1c member {m}: z omnibus {zs[-1]:+.2f}')
        res['D1_control'] = {'status': 'ok', 'B_z': rb['z_omnibus'], 'B_p': rb['p'], 'members_z': zs,
                             'B_above_all': bool(rb['z_omnibus'] > max(zs))}
        say(f'D1c B (H skeleton): z omnibus {rb["z_omnibus"]:+.2f} p {rb["p"]:.4f}; members max {max(zs):+.2f}; B above all members: {rb["z_omnibus"] > max(zs)}')
    except Exception as e:  # noqa: BLE001
        res['D1_control'] = {'status': 'failed', 'error': repr(e)[:300]}
        say('D1c FAILED', repr(e)[:300])
    save()
    say('== D2: more than one line back? ==')
    rng = gen(6)
    res['D2'] = {}
    for name, paras in corp.items():
        for lang in 'AB':
            try:
                r = L.first_order_test(L.start_seqs(lang_of(paras, lang)), rng, NSIM)
            except Exception as e:  # noqa: BLE001
                if name == 'ZL':
                    raise
                res['D2'][f'{name}_{lang}'] = {'status': 'failed', 'error': repr(e)[:300]}
                say('D2', name, lang, 'FAILED', repr(e)[:300])
                continue
            res['D2'][f'{name}_{lang}'] = r
            say(f'D2 {name} {lang}: lag 2 obs {r["lag2"]["obs"]} sim {r["lag2"]["sim_mean"]:.1f} z {r["lag2"]["z"]:+.2f}; lag 3 obs {r["lag3"]["obs"]} sim {r["lag3"]["sim_mean"]:.1f} z {r["lag3"]["z"]:+.2f}; p {r["p_two_sided"]:.5f}')
            save()

    # ---------------- verdicts (ZL is the confirmatory transcription)
    v = {}
    rep = all(res['R'][f'H_{l}']['ratio'] < 0.8 and res['R'][f'H_{l}']['p_low'] <= 0.001 for l in 'AB')
    v['R'] = 'REPRODUCED ON H (same pages, second reading; not independent)' if rep else 'NOT REPRODUCED ON H'
    for lang in 'AB':
        d = res['D1'][f'ZL_{lang}']
        if d['p'] >= ALPHA:
            v[f'D1_{lang}'] = 'NOT DETECTED'
        elif lang == 'A':
            v['D1_A'] = 'START-BODY ASSOCIATION (not separated from within-line rules; no control for A)'
        elif res['D1_control'].get('status') != 'ok':
            v['D1_B'] = 'NOT RESOLVED (negative control did not run; not blind)'
        elif res['D1_control']['B_above_all']:
            v['D1_B'] = 'BODY KNOWS THE START (not blind)'
        else:
            v['D1_B'] = 'NOT SEPARATED FROM WITHIN-LINE RULES (not blind)'
        d = res['D2'][f'ZL_{lang}']
        if d['p_two_sided'] >= ALPHA:
            v[f'D2_{lang}'] = 'MORE THAN ONE LINE BACK: NOT DETECTED'
        else:
            z2, z3 = d['lag2']['z'], d['lag3']['z']
            kind = ('period 2' if z2 > 0 > z3 else 'drift or slow dependence' if (z2 > 0 and z3 > 0)
                    else 'longer-range avoidance' if (z2 < 0 or z3 < 0) else 'unclassified')
            v[f'D2_{lang}'] = f'MORE THAN ONE LINE BACK ({kind})'
    res['verdicts'] = v
    say('VERDICTS', json.dumps(v))
    save()

    # ---------------- C: controls (descriptive; after the verdicts; each on its own)
    say('== C: controls ==')
    rng = gen(7)
    res['controls'] = {}
    for name, fn in (('aberdeen', C.aberdeen), ('brunschwig1500', C.brunschwig1500), ('gibberish', C.gibberish),
                     ('seraphinianus', C.seraphinianus)):
        try:
            paras, units = fn()
            paras = C.scramble(paras, rng) if smoke else paras
            r = L.shuffle_test(L.start_seqs(paras, units), rng, 1, NPERM_CTL)
            res['controls'][name] = r
            say(f'C {name:16s} pairs {r["pairs"]:6d} same {r["obs"]:5d} shuffle {r["null_mean"]:8.1f} ratio {r["ratio"]:.3f} (shuffle 95%: {r["null_q025"]:.3f}-{r["null_q975"]:.3f}) z {r["z"]:+.2f}')
        except Exception as e:  # noqa: BLE001
            res['controls'][name] = {'status': 'failed', 'error': repr(e)[:300]}
            say('C', name, 'FAILED', repr(e)[:300])
        save()
    try:
        sk = C.skeleton()
        b_ratio = L.shuffle_test(L.start_seqs(C.b_real(sk) if not smoke else C.scramble(C.b_real(sk), rng)), rng, 1, NPERM_CTL)
        res['controls']['B itself (H skeleton)'] = b_ratio
        say(f'C B itself (H skeleton): ratio {b_ratio["ratio"]:.3f} z {b_ratio["z"]:+.2f}')
        gens = [(f'B, line breaks moved {k} word(s)', (lambda s, k=k: C.shifted(sk, k)), 1) for k in (1, 2, 3)]
        gens += [('Timm self-citation', lambda s: C.timm(sk, s), members), ('Naibbe (stream)', lambda s: C.naibbe(sk, s), members),
                 ('minimal device', lambda s: C.minimal_device(sk, s), members)]
        gens += [('grille ' + gv['name'], (lambda s, gv=gv: C.grille(sk, gv, s)), members) for gv in C.grille_variants()]
    except Exception as e:  # noqa: BLE001
        gens = []
        say('C generators FAILED at set-up', repr(e)[:300])
    for name, fn, n in gens:
        try:
            rs = []
            for m in range(n):
                ps = fn(786_000 + m)
                ps = C.scramble(ps, rng) if smoke else ps
                rs.append(L.shuffle_test(L.start_seqs(ps), rng, 1, NPERM_CTL))
            ra = [r['ratio'] for r in rs]
            rank = 1 + sum(x < b_ratio['ratio'] for x in ra)
            where = ('B below all members' if rank == 1 else 'B above all members' if rank == n + 1 else 'B inside the members\' range') if n > 1 else ''
            res['controls'][name] = {'members': rs, 'B_rank_from_below': rank, 'reading': where}
            say(f'C {name:58s} members {n:2d} ratio min {min(ra):.3f} median {float(np.median(ra)):.3f} max {max(ra):.3f}; B rank from below {rank} of {n + 1} {where}')
        except Exception as e:  # noqa: BLE001
            res['controls'][name] = {'status': 'failed', 'error': repr(e)[:300]}
            say('C', name, 'FAILED', repr(e)[:300])
        save()
    say(f'done in {time.time() - t0:.0f} s')
    save()


if __name__ == '__main__':
    main()
