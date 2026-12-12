#!/usr/bin/env python3
"""PHASE_816 design calibration (controls only; Currier B is never scored).

Expected outcomes (written before the first run of this script):
  POS  position-keyed carriers (words or letters, true key KZ / KI / KIL, homophones words 1-2, letters 1-8-32):
       G positive on the true key's arm, larger for letters (few units, strong letter bigrams) than for words, falling
       with homophones; KI and KIL carriers also positive on each other's arm; KZ carriers weaker (zone keys pool most
       tokens into one context).
  TWIN the carriers with hidden units shuffled within folio: G near 0 on every arm.
  CROSS PHASE_775's K1/K2-keyed ciphers and a plain word code: G near 0 or negative on the place arms (any positive
       value is a specificity problem to report, design consult A4).
  NEG  no-message controls: PHASE_774/775's habit chains and M1; position-aware ending-level chains cross-fitted by
       folio half; line-register plants; place scrambles of B; real texts and gibberish with their own line breaks:
       G at or below 0 on every arm; the largest NEG value per arm sets that arm's threshold tau_K.
  Lag profile: carriers' G concentrated at lag 1 (ordered); line-register plants, if positive, spread over lags.
Writes results/cal816_design.json and results/cal816_design_log.txt. R (EF-P samples) = R816 env, default 200.
"""
import json
import multiprocessing as mp
import os
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
OUT = HERE.parent / 'results'
R = int(os.environ.get('R816', 200))
WORKERS = 4
PLAIN = [('LAT_rec', 0), ('NT_la', 0), ('LAT_mesue', 0), ('ITA_dante', 0)]


def specs():
    S = []
    i = 0
    for unit, homs in (('words', (1, 2)), ('letters', (1, 8, 32))):
        for key in ('KZ', 'KI', 'KIL'):
            for pt, seg in PLAIN:
                for h in homs:
                    S.append(('POS', unit, key, pt, seg, h, 816_100 + i))
                    i += 1
    for unit in ('words', 'letters'):
        for key in ('KI', 'KIL'):
            for pt, seg in PLAIN[:2]:
                S.append(('TWIN', unit, key, pt, seg, 1, 816_300 + i))
                i += 1
    for k in (1, 2):
        for pt, seg in PLAIN[:2]:
            S.append(('CROSS', f'K{k}', None, pt, seg, 1, 816_400 + i))
            i += 1
    for pt, seg in PLAIN[:2]:
        S.append(('CROSS', 'codebook', None, pt, seg, 1, 816_400 + i))
        i += 1
    for gen, n in (('habit3', 4), ('habit3b', 4), ('habit3_sec', 2), ('habit2', 2), ('M1', 2), ('habit', 2),
                   ('poschain_KI', 3), ('poschain_KIL', 3), ('register_KI', 3), ('register_KIL', 3),
                   ('scramble_section_type', 3), ('scramble_folio', 3)):
        for j in range(n):
            S.append(('NEG', gen, None, None, None, None, 816_500 + 10 * j + len(gen)))
    for txt in ('aberdeen', 'brunschwig1500', 'gibberish', 'seraphinianus'):
        S.append(('NEG', 'text_' + txt, None, None, None, None, 816_600))
    return S


def text_corpus(name):
    """A real text or gibberish with its own line breaks: lines and EF groups (page x first line of block)."""
    import gen816 as GN
    ctl = GN.KP._imp('ctl786', 'phases/PHASE_786_LINE_START_AVOIDANCE/scripts/ctl786.py')
    paras, _ = getattr(ctl, name)()
    lines, groups = [], []
    for p in paras:
        for j, ln in enumerate(p['lines']):
            lines.append([w if w else None for w in ln])
            groups.append(f'{p["page"]}|{"H" if j == 0 else "B"}')
    return lines, groups


def run_one(spec):
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
        os.environ[v] = '1'
    import gen816 as GN
    import key816 as KP
    G = GN.G
    kind, fam, key, pt, seg, hom, seed = spec
    t0 = time.time()
    sk = GN.b_skeleton()
    groups = GN.ef_groups(sk)
    info = {}
    if kind in ('POS', 'TWIN'):
        words = G.plaintext_words(pt)
        if fam == 'words':
            stream = G.segment_stream(words, sk, seg)
        else:
            stream = GN.letter_stream(words, sk, offset=0)
        if kind == 'TWIN':
            stream = GN.shuffled_twin(stream, sk, seed + 1)
        lines = GN.position_keyed(stream, sk, key, seed, homophones=hom)
    elif kind == 'CROSS':
        words = G.plaintext_words(pt)
        stream = G.segment_stream(words, sk, seg)
        if fam in ('K1', 'K2'):
            lines = GN.GK.keyed_cipher(stream, sk, int(fam[1]), seed)
        else:
            lines, _ = G.bform_codebook(words, sk, seed, stream)
    else:
        if fam.startswith('text_'):
            lines, groups = text_corpus(fam[5:])
        else:
            gens = {'habit3': G.HR.habit3_lines, 'habit3b': G.HR2.habit3b_lines, 'habit2': G.HR.habit2_lines,
                    'habit': G.HR.habit_lines}
            if fam == 'M1':
                lines = G.m1_lines(sk, seed)
            elif fam.endswith('_sec'):
                lines = G.section_fitted(gens[fam[:-4]], sk, seed)
            elif fam.startswith('poschain_'):
                lines = GN.poschain(sk, seed, key=fam.split('_')[1])
            elif fam.startswith('register_'):
                lines = GN.line_register(sk, seed, key=fam.split('_')[1])
            elif fam.startswith('scramble_'):
                lines = GN.place_scramble(sk, seed, level=fam[len('scramble_'):])
            else:
                lines = gens[fam](sk, seed)
            assert lines != sk['lines'], 'refusing to score B'
    res = KP.run(lines, groups, R=R, seed=seed)
    ntypes = len({w for ln in lines for w in ln if w is not None})
    name = '|'.join(str(x) for x in spec)
    return name, {'kind': kind, 'family': fam, 'true_key': key, 'plaintext': pt, 'segment': seg, 'homophones': hom,
                  'seed': seed, 'types': ntypes, **info, 'res': res, 'runtime_s': time.time() - t0}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    fh = open(OUT / 'cal816_design_log.txt', 'w', encoding='utf-8')

    def log(s):
        print(s, flush=True)
        fh.write(s + '\n')
        fh.flush()
    import psutil
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    t0 = time.time()
    S = specs()
    log(f'{len(S)} design runs, R {R}')
    rows = {}
    with mp.Pool(WORKERS, maxtasksperchild=10) as pool:
        for name, r in pool.imap_unordered(run_one, S):
            rows[name] = r
            e = r['res']['EFP']
            log(f'{name}: ' + '; '.join(f'{k} G {v["G"]:+.4f} (p {v["G_p"]:.3f}, ord {v["ordered_index"]:+.4f}, '
                                        f'eff {v["cells"]["frac_effective"]:.2f})' for k, v in e.items())
                + f' | types {r["types"]} | {r["runtime_s"]:.0f} s')
            (OUT / 'cal816_design.json').write_text(json.dumps(rows, indent=1, default=float), encoding='utf-8')
    neg = [r for r in rows.values() if r['kind'] == 'NEG']
    tau = {k: max(r['res']['EFP'][k]['G'] for r in neg) for k in ('KZ', 'KI', 'KIL')}
    log(f'NEG maxima (tau candidates): {tau}')
    for k in ('KZ', 'KI', 'KIL'):
        pos = [r for r in rows.values() if r['kind'] == 'POS' and r['true_key'] == k]
        det = sum(r['res']['EFP'][k]['G'] > tau[k] for r in pos)
        log(f'  arm {k}: true-key carriers above the NEG maximum {det} of {len(pos)}')
    log(f'runtime {time.time() - t0:.0f} s')
    (OUT / 'cal816_design.json').write_text(json.dumps({'tau_candidates': tau, 'rows': rows}, indent=1, default=float),
                                            encoding='utf-8')


if __name__ == '__main__':
    main()
