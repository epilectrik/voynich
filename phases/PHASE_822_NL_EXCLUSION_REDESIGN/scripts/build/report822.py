"""PHASE_822 build report for class S (counts only): per built S candidate (data/built/<text_id>.json), the S rules,
the S selection, the target check and the hashes.

REUSE. The per-text counts use PHASE_821's report functions UNCHANGED, imported from
../../../PHASE_821_NL_EXCLUSION_BASIS/scripts/build/report821.py: text_lines (non-excluded lines with zone breaks),
retained (PHASE_821 §3: not excluded, L >= 5, not unit-first/unit-last, not interrupted, no unreadable or uncertain
edge, no interior gap), split_screen (marked splits rejoined / not rejoinable, PHASE_820's lexical rule for unmarked
splits, fragment starts; per text line) and p5 (C2091's pour of the analysable stream into B's line skeleton,
phrase-repeating iff P5 >= 8 * min(n, 21610) / 21610). Analysable tokens = readable (non-null) tokens of retained lines.

Nothing here conditions on a token's position in its line except the split screen, which reports counts only. No list
of line-initial or line-final words is computed, printed or stored. Voynich data: only the slot patterns of
PHASE_821's data/b_skeleton_slots.json are read (for P5).

S rules (PRE_REGISTRATION §2 class S; the other PHASE_821 inclusion rules):
  S1 layout: run-on (text written continuously across manuscript lines), not verse or line-unit layout (metadata);
  S2 split marking complete in the transcription, stated by the documentation (metadata);
  S3 lexically detected unmarked splits <= 0.01 per text line (the build's screen);
  S4 PHASE_821 split residue (marked not rejoinable + lexical + fragment starts) <= 0.03 per text line;
  S5 the five PHASE_821 inclusion flags (manuscript lines, splits recoverable, abbreviations unexpanded or marked,
     hand-corrected transcription, word division not editorial);
  S6 at least 1,500 analysable tokens after §3 (PRE_REGISTRATION §5 then asks S texts to hold at least N; reported);
  S7 one witness per work (within S and against the PHASE_821 decisive panel);
  S8 at most 3 texts per language (German = MHG + ENHG; Middle Low German separate) and per hand cluster, within S.
Selection among texts passing S1-S6 (declared): rank by P5 / threshold ascending (so every P5 < 8 text ranks before
every phrase-repeating one), then analysable tokens descending, then text_id; take texts in that order unless S7 or
S8 would be broken. The rest of the passing texts are S alternates, in rank order.

Run: python -I scripts/build/report822.py   (writes results/build822_report.json, results/build822_report.md,
                                              results/build822_hashes.json)
"""
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s822 as S  # noqa: E402  (registers common822 as common821)

C = S.C
R821 = S.builder('report821')                       # PHASE_821's report functions, unchanged

RES = C.PH / 'results'
SKEL = C.PH821 / 'data' / 'b_skeleton_slots.json'
REP821 = C.PH821 / 'results' / 'build821_report.json'
MIN_TOKENS = 1500
N_EXPECTED = 1800
MAX_LEX = 0.01
MAX_RESIDUE = 0.03
CAP = 3
RULE_KEYS = ('S1_layout_run_on', 'S2_marking_complete_documented', 'S3_lexical_unmarked_le_0.01',
             'S4_residue_le_0.03', 'S5_manuscript_lines', 'S5_splits_recoverable', 'S5_abbr_unexpanded_or_marked',
             'S5_hand_corrected', 'S5_word_division_not_editorial', 'S6_analysable_ge_1500')


def load_texts():
    out = []
    for p in sorted(C.BUILT.glob('*.json')):
        if p.name.startswith('B_'):
            continue                                  # Voynich data: never opened by this script
        d = json.loads(p.read_text(encoding='utf-8'))
        if d.get('class') != 'S':
            continue
        out.append((p, d))
    return out


def per_text(d, skel):
    seq = R821.text_lines(d)
    lines = [ln for ln in seq if ln is not None]
    ret = [ln for ln in lines if R821.retained(ln)]
    stream = [t for ln in ret for t in ln['tokens'] if t is not None]
    ss = R821.split_screen(seq, len(lines))
    n = len(lines)
    lex_rate = ss['lexical_unmarked'] / n if n else None
    unrej_rate = ss['marked_not_rejoinable'] / n if n else None
    rej_rate = ss['marked_rejoined'] / n if n else None
    m = d['meta']
    sr = m.get('s_rules', {})
    inc = m['inclusion']
    rules = {'S1_layout_run_on': bool(sr.get('layout_run_on')),
             'S2_marking_complete_documented': bool(sr.get('split_marking_complete_documented')),
             'S3_lexical_unmarked_le_0.01': lex_rate is not None and lex_rate <= MAX_LEX,
             'S4_residue_le_0.03': ss['residue_per_line'] is not None and ss['residue_per_line'] <= MAX_RESIDUE,
             'S5_manuscript_lines': bool(inc['manuscript_lines']),
             'S5_splits_recoverable': bool(inc['splits_recoverable']),
             'S5_abbr_unexpanded_or_marked': bool(inc['abbr_unexpanded_or_marked']),
             'S5_hand_corrected': bool(inc['hand_corrected']),
             'S5_word_division_not_editorial': bool(inc['word_division_not_editorial']),
             'S6_analysable_ge_1500': len(stream) >= MIN_TOKENS}
    drop = {'L_lt_5': sum(1 for ln in lines if len(ln['tokens']) < 5),
            'unit_first': sum(1 for ln in lines if ln['flags']['unit_first']),
            'unit_last': sum(1 for ln in lines if ln['flags']['unit_last']),
            'interrupted': sum(1 for ln in lines if ln['flags']['interrupted']),
            'unreadable_edge': sum(1 for ln in lines if ln['flags']['unreadable_edge']),
            'interior_gap': sum(1 for ln in lines if ln['flags']['interior_gap'])}
    allx = Counter(ln['flags']['excluded'] for pg in d['pages'] for ln in pg['lines'] if ln['flags']['excluded'])
    r = {'text_id': d['text_id'], 'title': d['title'], 'language': d['language'], 'class': d['class'],
         'source': d['source'], 'layer': d['layer'], 'case_kept': d['case_kept'],
         'status_at_build': m['status'], 'work': m['work'], 'hand_cluster': m['hand_cluster'], 'genre': m['genre'],
         'genre_class': m['genre_class'], 'date': m['date'], 'in_period': m['in_period'],
         's_rules_meta': sr, 's_judgement': m.get('s_judgement'), 's_notes': m.get('s_notes'),
         'pages': len(d['pages']),
         'tokens': sum(1 for ln in lines for t in ln['tokens'] if t is not None),
         'null_tokens': sum(1 for ln in lines for t in ln['tokens'] if t is None),
         'filler_tokens': sum(len(ln['filler_idx']) for ln in lines),
         'lines': n, 'excluded_lines': dict(sorted(allx.items())), 'lines_dropped_by_reason': drop,
         'lines_retained': len(ret), 'retained_line_fraction': len(ret) / n if n else 0.0,
         'analysable_tokens': len(stream),
         'mean_tokens_per_retained_line': (sum(len(ln['tokens']) for ln in ret) / len(ret)) if ret else 0.0,
         'types_analysable': len(set(stream)),
         'split_screen': ss, 'marked_splits_rejoined': ss['marked_rejoined'],
         'marked_rejoined_per_line': rej_rate, 'marked_not_rejoinable_per_line': unrej_rate,
         'lexical_unmarked_per_line': lex_rate,
         'split_end_rejoined_lines_retained': sum(1 for ln in ret if ln['flags']['split_end'] == 'rejoined'),
         'split_end_unrejoined_lines_retained': sum(1 for ln in ret if ln['flags']['split_end'] == 'unrejoined'),
         'p5': R821.p5(stream, skel), 'rules': rules,
         'fails': [k for k in RULE_KEYS if not rules[k]], 'ge_N_expected': len(stream) >= N_EXPECTED}
    r['passes_S1_S6'] = not r['fails']
    return r


def panel821_works():
    rep = json.loads(REP821.read_text(encoding='utf-8'))
    by = {t['text_id']: t for t in rep['texts']}
    return {by[t]['work']: t for t in rep['decisive_final']}, Counter(by[t]['language'] for t in rep['decisive_final'])


def rank_declared(r):
    """The declared ordering: P5 / threshold ascending, analysable tokens descending, text_id."""
    return (r['p5']['P5'] / r['p5']['threshold'] if r['p5']['threshold'] else float('inf'), -r['analysable_tokens'],
            r['text_id'])


def rank_size_first(r):
    """Sensitivity ordering (not decisive): P5 < 8 texts first, largest first; then phrase-repeating texts by
    P5 / threshold ascending. P5 = 0 in a 2,500-token text is weaker evidence of low repetition than P5 = 2 in a
    10,000-token text, which the declared ordering ranks lower."""
    rep = r['p5']['phrase_repeating']
    ratio = r['p5']['P5'] / r['p5']['threshold'] if r['p5']['threshold'] else float('inf')
    return (rep, ratio if rep else 0.0, -r['analysable_tokens'], r['text_id'])


def select(rows, panel_works, drop=frozenset(), key=rank_declared):
    ok = [r for r in rows if r['passes_S1_S6'] and r['text_id'] not in drop]
    ok.sort(key=key)
    chosen, alts, log = [], [], []
    lang, hand, works = Counter(), Counter(), set()
    for r in ok:
        why = []
        if r['work'] in panel_works:
            why.append(f"S7 work in PHASE_821 panel ({panel_works[r['work']]})")
        if r['work'] in works:
            why.append('S7 work already in S')
        if lang[r['language']] >= CAP:
            why.append(f"S8 language cap ({r['language']})")
        if hand[r['hand_cluster']] >= CAP:
            why.append(f"S8 hand-cluster cap ({r['hand_cluster']})")
        if why:
            alts.append(r)
            log.append({'text_id': r['text_id'], 'action': 'alternate', 'why': why})
            continue
        chosen.append(r)
        lang[r['language']] += 1
        hand[r['hand_cluster']] += 1
        works.add(r['work'])
        log.append({'text_id': r['text_id'], 'action': 'selected'})
    return chosen, alts, log


def summary(chosen):
    langs = sorted({r['language'] for r in chosen})
    p5lt8 = [r for r in chosen if not r['p5']['phrase_repeating']]
    return {'n_texts': len(chosen), 'n_languages': len(langs), 'languages': langs,
            'per_language': dict(Counter(r['language'] for r in chosen)),
            'target_ge5_texts_ge3_languages': len(chosen) >= 5 and len(langs) >= 3,
            'p5_lt_8': {'texts': len(p5lt8), 'languages': len({r['language'] for r in p5lt8}),
                        'text_ids': [r['text_id'] for r in p5lt8]},
            'all_ge_N_expected': all(r['ge_N_expected'] for r in chosen),
            'in_period': sum(1 for r in chosen if r['in_period'])}


def fmt(x, k=3):
    return f'{x:.{k}f}' if isinstance(x, float) else ('n/a' if x is None else str(x))


def write_md(rows, chosen, alts, log, summ, sens, lang821):
    L = ['# PHASE_822 build report, class S (counts only)', '',
         'Generated by `scripts/build/report822.py` from `data/built/*.json` (class S only). Per-text counts use '
         "PHASE_821's report functions unchanged (`text_lines`, `retained`, `split_screen`, `p5`). No statistic "
         "conditioned on a token's line position was computed beyond the split screen (counts only). Voynich data: "
         'only the slot patterns of PHASE_821 `data/b_skeleton_slots.json` were read (for P5).', '',
         '## Per text', '',
         '| text | language | date | hand cluster | genre | tokens | lines | retained | analysable | marked splits '
         'rejoined (per line) | not rejoinable | lexical unmarked (per line) | residue | P5 / thr | P5 flag | status | '
         'fails |',
         '|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    st = {r['text_id']: 'decisive_S' for r in chosen}
    st.update({r['text_id']: 'alternate' for r in alts})
    order = {'decisive_S': 0, 'alternate': 1, 'descriptive': 2}
    for r in sorted(rows, key=lambda r: (order[st.get(r['text_id'], 'descriptive')], r['language'], r['text_id'])):
        s = r['split_screen']
        L.append(f"| {r['text_id']} | {r['language']} | {r['date'][:28]} | {r['hand_cluster'][:40]} | "
                 f"{r['genre_class']} | {r['tokens']} | {r['lines']} | {r['lines_retained']} | "
                 f"{r['analysable_tokens']} | {s['marked_rejoined']} ({fmt(r['marked_rejoined_per_line'])}) | "
                 f"{s['marked_not_rejoinable']} | {s['lexical_unmarked']} ({fmt(r['lexical_unmarked_per_line'], 4)}) | "
                 f"{fmt(s['residue_per_line'], 4)} | {r['p5']['P5']} / {fmt(r['p5']['threshold'], 2)} | "
                 f"{'repeating' if r['p5']['phrase_repeating'] else '<8'} | {st.get(r['text_id'], 'descriptive')} | "
                 f"{', '.join(r['fails']) or 'pass'} |")
    L += ['', '## Selection log (declared rule: P5/threshold ascending, then analysable tokens descending; S7, S8)', '']
    for e in log:
        L.append(f"- {e['text_id']}: {e['action']}" + (f" ({'; '.join(e['why'])})" if e.get('why') else ''))
    L += ['', '## decisive_S', '',
          '| # | text | language | date | hand cluster | genre | lines / retained | analysable tokens | marked splits '
          'rejoined | unrejoined lines retained | lexical unmarked per line | P5 / threshold | P5 flag |',
          '|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    for i, r in enumerate(chosen, 1):
        L.append(f"| {i} | {r['text_id']} | {r['language']} | {r['date'][:30]} | {r['hand_cluster'][:45]} | "
                 f"{r['genre_class']} | {r['lines']} / {r['lines_retained']} | {r['analysable_tokens']} | "
                 f"{r['marked_splits_rejoined']} | {r['split_end_unrejoined_lines_retained']} | "
                 f"{fmt(r['lexical_unmarked_per_line'], 4)} | {r['p5']['P5']} / {fmt(r['p5']['threshold'], 2)} | "
                 f"{'phrase-repeating' if r['p5']['phrase_repeating'] else 'P5 < 8'} |")
    L += ['', '## Target', '',
          f"- S: {summ['n_texts']} texts in {summ['n_languages']} languages ({', '.join(summ['languages'])}); "
          f"per language {summ['per_language']}",
          f"- target (at least 5 texts in at least 3 languages): {'MET' if summ['target_ge5_texts_ge3_languages'] else 'NOT MET'}",
          f"- P5 < 8: {summ['p5_lt_8']['texts']} texts in {summ['p5_lt_8']['languages']} languages "
          f"({', '.join(summ['p5_lt_8']['text_ids']) or 'none'})",
          f"- every S text holds at least N = {N_EXPECTED} analysable tokens: {summ['all_ge_N_expected']}",
          f"- in period (14th-15th c.): {summ['in_period']} of {summ['n_texts']}",
          f"- PHASE_821 decisive panel per language (L + N): {dict(lang821)}", '']
    if sens:
        L += ['## Sensitivity to the judgement calls (counts only)', '']
        for k, v in sens.items():
            L.append(f"- {k}: {v['n_texts']} texts in {v['n_languages']} languages; target "
                     f"{'MET' if v['target_ge5_texts_ge3_languages'] else 'NOT MET'}; P5 < 8: {v['p5_lt_8']['texts']} "
                     f"texts in {v['p5_lt_8']['languages']} languages; list {v['text_ids']}")
    (RES / 'build822_report.md').write_text('\n'.join(L) + '\n', encoding='utf-8')


def main():
    skel = json.loads(SKEL.read_text(encoding='utf-8'))['slots']
    texts = load_texts()
    rows = [per_text(d, skel) for _, d in texts]
    panel_works, lang821 = panel821_works()
    chosen, alts, log = select(rows, panel_works)
    summ = summary(chosen)
    judged = sorted({r['text_id'] for r in rows if r['s_judgement']})
    sens = {}
    if judged:
        c2, _, _ = select(rows, panel_works, drop=frozenset(judged))
        s2 = summary(c2)
        s2['text_ids'] = [r['text_id'] for r in c2]
        sens['without_judgement_texts (' + ', '.join(judged) + ')'] = s2
    c3, _, _ = select(rows, panel_works, key=rank_size_first)
    s3 = summary(c3)
    s3['text_ids'] = [r['text_id'] for r in c3]
    sens['size_first_among_P5_lt_8 (ordering not declared; reported only)'] = s3
    rep = {'phase': 'PHASE_822', 'what': 'class S build report, counts only',
           'rules': {'S1': 'layout run-on (metadata)', 'S2': 'split marking complete per documentation (metadata)',
                     'S3': f'lexical unmarked splits per text line <= {MAX_LEX}',
                     'S4': f'PHASE_821 residue per text line <= {MAX_RESIDUE}',
                     'S5': 'PHASE_821 inclusion flags', 'S6': f'analysable tokens >= {MIN_TOKENS}',
                     'S7': 'one witness per work (within S and against the PHASE_821 decisive panel)',
                     'S8': f'<= {CAP} per language and per hand cluster within S',
                     'selection': 'P5/threshold ascending, analysable tokens descending, text_id; then S7, S8',
                     'retained_line': 'PHASE_821 report821.retained (unchanged)',
                     'p5': 'PHASE_821 report821.p5 (unchanged), skeleton from PHASE_821 data/b_skeleton_slots.json'},
           'texts': sorted(rows, key=lambda r: r['text_id']), 'selection_log': log,
           'decisive_S': [r['text_id'] for r in chosen], 'alternates_S': [r['text_id'] for r in alts],
           'descriptive_S': sorted(r['text_id'] for r in rows if not r['passes_S1_S6']),
           'summary': summ, 'sensitivity': sens, 'panel821_languages': dict(lang821)}
    RES.mkdir(exist_ok=True)
    (RES / 'build822_report.json').write_text(json.dumps(rep, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    write_md(rows, chosen, alts, log, summ, sens, lang821)
    # hashes: every source file named by a built text, every built JSON, the skeleton, and the build scripts
    src, built = {}, {}
    for p, d in texts:
        built[C.rel(p)] = C.sha256_file(p)
        for s in d['build']['source_files']:
            path = s.split('::')[0]
            fp = C.REPO / path
            if path not in src:
                src[path] = C.sha256_file(fp) if fp.exists() else 'MISSING'
    scripts = {}
    for fp in sorted(Path(__file__).resolve().parent.glob('*.py')):
        scripts[C.rel(fp)] = C.sha256_file(fp)
    for name in ('common821.py', 'cora821.py', 'report821.py', 'build821_ref.py', 'build821_ren.py',
                 'build821_hsms.py', 'build821_laeme.py', 'build821_mvn.py'):
        fp = C.BUILD821 / name
        scripts[C.rel(fp)] = C.sha256_file(fp)
    hashes = {'algorithm': 'sha256', 'source_files': dict(sorted(src.items())), 'built_json': dict(sorted(built.items())),
              'b_skeleton_slots': {C.rel(SKEL): C.sha256_file(SKEL)}, 'scripts': scripts,
              'note': 'Paths are relative to the repository root. ZL_official.txt is not hashed (Voynich data; this '
                      'build reads only the slot patterns of b_skeleton_slots.json).'}
    (RES / 'build822_hashes.json').write_text(json.dumps(hashes, indent=1) + '\n', encoding='utf-8')
    print(f"S candidates {len(rows)}; decisive_S {len(chosen)}: {[r['text_id'] for r in chosen]}")
    print('summary', summ)


if __name__ == '__main__':
    main()
