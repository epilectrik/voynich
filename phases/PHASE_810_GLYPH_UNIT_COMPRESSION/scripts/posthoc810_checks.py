# -*- coding: utf-8 -*-
"""PHASE_810 POST HOC checks requested by the lean-expert results check (results/audit/lean_results_check.md, R3 and R8).
Not pre-registered; written after the registered run and the diag810_p691 diagnostic were read.

R3  Like-for-like with PHASE_691.6: the n-gram cloze (train/val selection as in diag810_p691) scored on exactly the
    positions three_lm_comparison.py scored: the first 300 lines of each PHASE_691 test file, lines with fewer than
    4 ids skipped, ids truncated at 256 (CLS + letters/spaces + SEP), content letters only.
R8  Digraph merges in the NL corpora (full-size PHASE_810 set): does scoring NL letter by letter while Voynich is
    scored in glyph units explain the G2 cloze/h1 contrast?
Output: results/posthoc/posthoc810_checks.json, .txt
"""
import json
import math
import re
import sys
from pathlib import Path

PH = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import entropy810 as E  # noqa: E402
import diag810_p691 as D  # noqa: E402

OUT = PH / 'results' / 'posthoc'
T691 = {'VOY-691': (0.893086368567342, 20), 'LAT-691-orig': (1.7036584587578618, 26),
        'ENG-691-orig': (1.4033979613489627, 26)}           # committed three_lm_comparison.json (a7ddf0c9)
DIGRAPHS = {
    'LAT': r'qu|ae|oe|ch|ph|th|.',
    'GER': r'sch|ch|ck|qu|.',
    'ENG': r'th|sh|ch|ph|wh|qu|ck|.',
}
NL_LANG = {'LAT-691': 'LAT', 'LAT-EBEN': 'LAT', 'LAT-PICC': 'LAT', 'GER-BR1500': 'GER', 'ENG-691': 'ENG'}


def first300(lines):
    """the PHASE_691.6 scoring set: first 300 test lines in file order, ids = CLS + units/spaces + SEP truncated at 256
    (truncation keeps ids[:255] + SEP), lines with < 4 ids skipped."""
    test = [r for r in lines if r['split'] == 'test'][:300]
    out = []
    for r in test:
        n_ids = 2 + sum(len(w) for w in r['words']) + max(0, len(r['words']) - 1)
        if n_ids < 4:
            continue
        if n_ids > 256:   # keep the first 254 letters/spaces, as encode_for_eval does
            keep, words, used = 254, [], 0
            for i, w in enumerate(r['words']):
                need = len(w) + (1 if i else 0)
                if used + need > keep:
                    rest = keep - used - (1 if i else 0)
                    if rest > 0:
                        words.append(w[:rest])
                    break
                words.append(w)
                used += need
            r = {**r, 'words': words}
        out.append(r)
    return out


def r3():
    rows = {}
    for name, d in (('VOY-691', D.P691), ('LAT-691-orig', D.P691 / 'lang_latin'), ('ENG-691-orig', D.P691 / 'lang_english')):
        lines = D.load(d)
        st = E.streams(lines, 'G0')
        sp = {k: [x for x, r in zip(st, lines) if r['split'] == k] for k in ('train', 'val')}
        cz = E.Cloze(sp['train'])
        vf = [f for _, s, _ in sp['val'] for f in cz.features(s)]
        grid = {(K, b): E.Cloze.bits(vf, K, b) for K in range(1, E.KMAX + 1) for b in E.BETAS}
        K, beta = min(grid, key=grid.get)
        ts = E.streams(first300(lines), 'G0')
        feats = [f for _, s, _ in ts for f in cz.features(s)]
        bits = E.Cloze.bits(feats, K, beta) / len(feats)
        tb, V = T691[name]
        best = min(bits, tb)
        rows[name] = {'positions': len(feats), 'K': K, 'beta': beta, 'ngram_cloze_bits': bits, 'transformer_bits': tb,
                      'ngram_minus_transformer': bits - tb, 'best_bound_bits': best,
                      'best_bound_over_log2V': best / math.log2(V)}
    # ratios on C2015's own normalisation (bits / log2 V), and in raw bits
    v = rows['VOY-691']['best_bound_over_log2V']
    vb = rows['VOY-691']['best_bound_bits']
    c = {n: T691[n][0] / math.log2(T691[n][1]) for n in T691}
    ratios = {'LAT/VOY (/log2V)': rows['LAT-691-orig']['best_bound_over_log2V'] / v,
              'ENG/VOY (/log2V)': rows['ENG-691-orig']['best_bound_over_log2V'] / v,
              'C2015 LAT/VOY (/log2V)': c['LAT-691-orig'] / c['VOY-691'], 'C2015 ENG/VOY (/log2V)': c['ENG-691-orig'] / c['VOY-691'],
              'LAT/VOY (bits)': rows['LAT-691-orig']['best_bound_bits'] / vb,
              'ENG/VOY (bits)': rows['ENG-691-orig']['best_bound_bits'] / vb}
    return rows, ratios


def r8():
    rows = {}
    for name, lang in NL_LANG.items():
        E.SEGS['DG-' + lang] = re.compile(DIGRAPHS[lang])
        lines = json.load(open(E.DATA / f'{name}.json', encoding='utf-8'))['lines']
        a = E.run(name, lines, 'G0')
        b = E.run(name, lines, 'DG-' + lang)
        rows[name] = {'letters_cloze_h1': a['cloze_h1'], 'digraphs_cloze_h1': b['cloze_h1'],
                      'letters_causal_h1': a['causal_h1'], 'digraphs_causal_h1': b['causal_h1'],
                      'digraph_set': DIGRAPHS[lang]}
    return rows


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    r3rows, ratios = r3()
    r8rows = r8()
    txt = ['POST HOC (lean-expert R3, R8)', 'R3 like-for-like with PHASE_691.6 (same scored positions):']
    for n, r in r3rows.items():
        txt.append(f"  {n:<13s} positions {r['positions']:>6d}  n-gram cloze {r['ngram_cloze_bits']:.3f}  transformer "
                   f"{r['transformer_bits']:.3f}  n-gram - transformer {r['ngram_minus_transformer']:+.3f}  best bound "
                   f"{r['best_bound_bits']:.3f} (/log2V {r['best_bound_over_log2V']:.3f})")
    txt.append('  best-bound ratios: ' + ', '.join(f'{k} {v:.2f}' for k, v in ratios.items()))
    txt.append('R8 NL digraph merges (full-size set):')
    for n, r in r8rows.items():
        txt.append(f"  {n:<11s} cloze/h1 {r['letters_cloze_h1']:.3f} -> {r['digraphs_cloze_h1']:.3f}; causal/h1 "
                   f"{r['letters_causal_h1']:.3f} -> {r['digraphs_causal_h1']:.3f}  ({r['digraph_set']})")
    (OUT / 'posthoc810_checks.json').write_text(json.dumps({'R3': r3rows, 'R3_ratios': ratios, 'R8': r8rows}, indent=1),
                                                encoding='utf-8')
    (OUT / 'posthoc810_checks.txt').write_text('\n'.join(txt) + '\n', encoding='utf-8')
    print('\n'.join(txt))


if __name__ == '__main__':
    main()
