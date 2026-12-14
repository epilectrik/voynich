"""PHASE_821 build report: counts only, per built NL text (data/built/<text_id>.json; B_*.json files are Voynich data
and are never opened here), the §2 inclusion checks, the replacement rule, the feasibility gate and the proposed N.

Nothing here conditions on a token's position in its line except the split screen, which reports counts only:
  - marked splits not rejoinable (lines whose split_end is "unrejoined");
  - lexically detected unmarked splits, PHASE_820's rule (repair820.flagged, copied): at each boundary between
    adjacent text lines with no marked split, with l = last token of line i and f = first token of line i+1
    (case-folded), FLAGGED iff len(f) >= 2 and mid[f] == 0 and mid[l + f] >= 2, where mid counts the tokens of every
    text line except its first and last;
  - lines beginning with a fragment (fragment_start flags set by the source's markup).
  The residue (the three counts per text line) must be <= 0.03 (PRE_REGISTRATION §2). The raw split rate (marked
  splits rejoined + the residue's counts, per text line) must also be <= 0.03 (SCOPING §9 Q1, frozen into the
  pre-registration: under R_NL B's writer never split words, so the decisive panel keeps the same convention).
  No list of line-initial or line-final words is computed, printed or stored.

P5 (PRE_REGISTRATION §1; gen774.plaintext_p5 and hr768.pour): the analysable token stream poured into B's line
skeleton (data/b_skeleton_slots.json, slot patterns only), using only the first min(n_text, 21,610) certain slots;
P5 = the number of within-line windows of 5 consecutive tokens, no blocker inside, whose sequence occurs >= 2 times.
Phrase-repeating iff P5 >= 8 * min(n_text, 21610) / 21610.

Run: python -I report821.py   (writes results/build821_report.json, results/build821_report.md,
                                results/build821_hashes.json)
"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common821 as C  # noqa: E402

RES = C.PH / 'results'
SKEL = C.DATA / 'b_skeleton_slots.json'
MIN_TOKENS = 1500
MAX_SPLIT = 0.03
CAP = 3
N_LO, N_HI = 1500, 6000
B_CERTAIN = 21610
MANUAL_JUDGEMENTS = {
    'cremma_penn909_eneydes': 'word division: dataset documentation says spacing is manuscript in some transcriptions '
                              'and lexical in others, without saying which (strict application; flagged)',
    'cremma_bodmer168_otinel': 'word division: as Penn 909 (same dataset documentation; flagged)',
    'mvn_vds': 'word division: the edition separates words only where the scribe\'s spacing is ambiguous and joining '
               'gives odd compounds; read as a local rule, not editorial word division (passes; flagged)',
}


def load_texts():
    out = []
    for p in sorted(C.BUILT.glob('*.json')):
        if p.name.startswith('B_'):
            continue          # Voynich data: never opened by this script
        d = json.loads(p.read_text(encoding='utf-8'))
        if 'meta' not in d or 'build' not in d:
            continue
        out.append((p, d))
    return out


def text_lines(d):
    """[(line, page_continues_into_this_line)]: non-excluded lines in order, with adjacency breaks."""
    seq = []
    for pg in d['pages']:
        first = True
        for ln in pg['lines']:
            ex = ln['flags']['excluded']
            brk = first and not pg['continues']
            first = False
            if ex in C.EXCLUDE_BOUNDARY:
                seq.append(None)
                continue
            if ex is not None:
                continue
            if brk:
                seq.append(None)
            seq.append(ln)
        if first and not pg['continues']:
            seq.append(None)
    return seq


def retained(ln):
    f = ln['flags']
    return (f['excluded'] is None and len(ln['tokens']) >= 5 and not f['unit_first'] and not f['unit_last']
            and not f['interrupted'] and not f['unreadable_edge'] and not f['interior_gap'])


def split_screen(seq, n_lines):
    lines = [ln for ln in seq if ln is not None]
    mid = Counter()
    for ln in lines:
        for t in ln['tokens'][1:-1]:
            if t is not None:
                mid[t.lower()] += 1
    unrej = sum(1 for ln in lines if ln['flags']['split_end'] == 'unrejoined')
    frag = sum(1 for ln in lines if ln['flags']['fragment_start'])
    lex = cand = 0
    for a, b in zip(seq, seq[1:]):
        if a is None or b is None or not a['tokens'] or not b['tokens']:
            continue
        if a['flags']['split_end'] is not None:
            continue
        l, f = a['tokens'][-1], b['tokens'][0]
        if l is None or f is None:
            continue
        cand += 1
        l, f = l.lower(), f.lower()
        if len(f) >= 2 and mid[f] == 0 and mid[l + f] >= 2:
            lex += 1
    resid = (unrej + lex + frag) / n_lines if n_lines else None
    rej = sum(1 for ln in lines if ln['flags']['split_end'] == 'rejoined')
    raw = (rej + unrej + lex + frag) / n_lines if n_lines else None
    return {'marked_rejoined': rej, 'marked_not_rejoinable': unrej, 'lexical_unmarked': lex,
            'fragment_start_lines': frag, 'boundaries_screened': cand, 'residue_per_line': resid,
            'raw_split_rate_per_line': raw}


def p5(stream, skel):
    n = min(len(stream), B_CERTAIN)
    it = iter(stream[:n])
    left = n
    lines = []
    for sl in skel:
        cur = []
        stop = False
        for s in sl:
            if s == 0:
                cur.append(None)
            elif left > 0:
                cur.append(next(it))
                left -= 1
            else:
                stop = True
                break
        lines.append(cur)
        if stop or left == 0:
            break
    occ = Counter()
    wins = []
    for ln in lines:
        for i in range(len(ln) - 4):
            w = ln[i:i + 5]
            if any(x is None for x in w):
                continue
            t = tuple(w)
            occ[t] += 1
            wins.append(t)
    val = sum(occ[t] >= 2 for t in wins)
    thr = 8 * n / B_CERTAIN
    return {'n_poured': n, 'P5': val, 'threshold': thr, 'phrase_repeating': val >= thr}


def per_text(p, d, skel):
    seq = text_lines(d)
    lines = [ln for ln in seq if ln is not None]
    allx = Counter(ln['flags']['excluded'] for pg in d['pages'] for ln in pg['lines']
                   if ln['flags']['excluded'] is not None)
    tok = sum(1 for ln in lines for t in ln['tokens'] if t is not None)
    nulls = sum(1 for ln in lines for t in ln['tokens'] if t is None)
    fill = sum(len(ln['filler_idx']) for ln in lines)
    ret = [ln for ln in lines if retained(ln)]
    stream = [t for ln in ret for t in ln['tokens'] if t is not None]
    drop = {'L_lt_5': sum(1 for ln in lines if len(ln['tokens']) < 5),
            'unit_first': sum(1 for ln in lines if ln['flags']['unit_first']),
            'unit_last': sum(1 for ln in lines if ln['flags']['unit_last']),
            'interrupted': sum(1 for ln in lines if ln['flags']['interrupted']),
            'unreadable_edge': sum(1 for ln in lines if ln['flags']['unreadable_edge']),
            'interior_gap': sum(1 for ln in lines if ln['flags']['interior_gap'])}
    ss = split_screen(seq, len(lines))
    m = d['meta']
    r = {'text_id': d['text_id'], 'title': d['title'], 'language': d['language'], 'class': d['class'],
         'status': m['status'], 'panel_no': m['panel_no'], 'alt_rank': m['alt_rank'], 'work': m['work'],
         'hand_cluster': m['hand_cluster'], 'genre_class': m['genre_class'], 'compilation': m['compilation'],
         'in_period': m['in_period'], 'date': m['date'], 'case_kept': d['case_kept'],
         'pages': len(d['pages']), 'tokens': tok, 'null_tokens': nulls, 'filler_tokens': fill,
         'lines': len(lines), 'excluded_lines': dict(sorted(allx.items())),
         'lines_dropped_by_reason': drop, 'lines_retained': len(ret),
         'retained_line_fraction': len(ret) / len(lines) if lines else 0.0,
         'analysable_tokens': len(stream),
         'mean_tokens_per_retained_line': (sum(len(ln['tokens']) for ln in ret) / len(ret)) if ret else 0.0,
         'types_in_text': len({t for ln in lines for t in ln['tokens'] if t is not None}),
         'types_analysable': len(set(stream)),
         'split_screen': ss, 'p5': p5(stream, skel), 'inclusion_meta': m['inclusion'],
         'build_split_counts': d['build']['counts'].get('splits')}
    fails = [k for k, v in m['inclusion'].items() if not v]
    if len(stream) < MIN_TOKENS:
        fails.append('analysable_tokens_lt_1500')
    if ss['residue_per_line'] is None or ss['residue_per_line'] > MAX_SPLIT:
        fails.append('split_residue_gt_0.03')
    if ss['raw_split_rate_per_line'] is None or ss['raw_split_rate_per_line'] > MAX_SPLIT:
        fails.append('raw_split_rate_gt_0.03 (SCOPING Q1)')
    r['fails_text_rules'] = fails
    r['passes_text_rules'] = not fails
    if d['text_id'] in MANUAL_JUDGEMENTS:
        r['judgement'] = MANUAL_JUDGEMENTS[d['text_id']]
    return r, stream


def select(rows):
    """§2 replacement rule from counts only: panel texts in panel order; a text failing a rule is replaced by the next
    passing alternate in its language (alt_rank order) that keeps one witness per work and the caps; else dropped."""
    panel = sorted((r for r in rows if r['status'] == 'decisive'), key=lambda r: r['panel_no'])
    alts = defaultdict(list)
    for r in sorted((r for r in rows if r['status'] == 'alternate'), key=lambda r: (r['language'], r['alt_rank'])):
        alts[r['language']].append(r)
    final, log, used = [], [], set()
    for i, t in enumerate(panel):
        later_works = {u['work'] for u in panel[i + 1:] if u['passes_text_rules']}
        taken_works = {u['work'] for u in final} | later_works
        lang_n = Counter(u['language'] for u in final)
        hand_n = Counter(u['hand_cluster'] for u in final)

        def ok(u):
            return (u['passes_text_rules'] and u['work'] not in taken_works and lang_n[u['language']] < CAP
                    and hand_n[u['hand_cluster']] < CAP)
        if ok(t):
            final.append(t)
            log.append({'panel_no': t['panel_no'], 'text_id': t['text_id'], 'action': 'kept'})
            continue
        why = t['fails_text_rules'] or ['work/cap']
        rep = next((a for a in alts[t['language']] if a['text_id'] not in used and ok(a)), None)
        if rep is not None:
            used.add(rep['text_id'])
            final.append(rep)
            log.append({'panel_no': t['panel_no'], 'text_id': t['text_id'], 'action': 'replaced', 'fails': why,
                        'by': rep['text_id']})
        else:
            tried = [a['text_id'] + (':' + ','.join(a['fails_text_rules']) if a['fails_text_rules'] else ':work/cap')
                     for a in alts[t['language']] if a['text_id'] not in used]
            log.append({'panel_no': t['panel_no'], 'text_id': t['text_id'], 'action': 'dropped', 'fails': why,
                        'alternates_tried': tried})
    return final, log


def gate(final):
    langs = {r['language'] for r in final}
    hands = {r['hand_cluster'] for r in final}
    genres = {r['genre_class'] for r in final}
    by_class = {}
    for c in ('L', 'N'):
        cs = [r for r in final if r['class'] == c]
        by_class[c] = {'texts': len(cs), 'languages': len({r['language'] for r in cs}),
                       'callable': len(cs) >= 5 and len({r['language'] for r in cs}) >= 3}
    checks = {'texts_ge_20': len(final) >= 20, 'languages_ge_6': len(langs) >= 6, 'hands_ge_12': len(hands) >= 12,
              'genre_classes_ge_3': len(genres) >= 3, 'compilation_ge_1': any(r['compilation'] for r in final),
              'class_L_5_texts_3_languages': by_class['L']['callable'],
              'class_N_5_texts_3_languages': by_class['N']['callable']}
    return {'n_texts': len(final), 'n_languages': len(langs), 'languages': sorted(langs), 'n_hands': len(hands),
            'genre_classes': sorted(genres), 'compilations': sum(1 for r in final if r['compilation']),
            'by_class': by_class, 'checks': checks,
            'overall_minimums_met': all(checks[k] for k in ('texts_ge_20', 'languages_ge_6', 'hands_ge_12',
                                                            'genre_classes_ge_3', 'compilation_ge_1')),
            'p5_lt_8_subset': {'texts': sum(1 for r in final if not r['p5']['phrase_repeating']),
                               'languages': len({r['language'] for r in final if not r['p5']['phrase_repeating']})}}


def proposed_n(final):
    m = min(r['analysable_tokens'] for r in final)
    n = (m // 100) * 100
    return {'smallest_analysable': m, 'smallest_text': min(final, key=lambda r: r['analysable_tokens'])['text_id'],
            'N_unclamped': n, 'N': max(N_LO, min(N_HI, n))}


def sensitivity(rows):
    """The decisive list under the other reading of each flagged word-division judgement (counts only)."""
    import copy
    flips = {'vds_strict_fail': {'mvn_vds': False},
             'cremma_medieval_pass': {'cremma_penn909_eneydes': True, 'cremma_bodmer168_otinel': True},
             'both': {'mvn_vds': False, 'cremma_penn909_eneydes': True, 'cremma_bodmer168_otinel': True}}
    out = {}
    for name, fl in flips.items():
        rs = copy.deepcopy(rows)
        for r in rs:
            if r['text_id'] in fl:
                r['inclusion_meta']['word_division_not_editorial'] = fl[r['text_id']]
                f = [x for x in r['fails_text_rules'] if x != 'word_division_not_editorial']
                if not fl[r['text_id']]:
                    f.append('word_division_not_editorial')
                r['fails_text_rules'] = f
                r['passes_text_rules'] = not f
        fin, _ = select(rs)
        gg = gate(fin)
        out[name] = {'n_texts': gg['n_texts'], 'n_languages': gg['n_languages'], 'n_hands': gg['n_hands'],
                     'overall_minimums_met': gg['overall_minimums_met'], 'N': proposed_n(fin)['N'],
                     'by_class': gg['by_class']}
    return out


def fmt(x, k=3):
    return f'{x:.{k}f}' if isinstance(x, float) else str(x)


def write_md(rows, final, log, g, nn, sens=None):
    L = ['# PHASE_821 build report (counts only)', '',
         'Generated by `scripts/build/report821.py` from `data/built/*.json`. No statistic conditioned on a token\'s '
         'line position was computed beyond the split screen (counts only). Voynich data: only the slot patterns of '
         '`data/b_skeleton_slots.json` were read (for P5).', '',
         '## Per text', '',
         '| text | lang | cls | status | tokens | lines | retained | ret. frac | analysable | mean L | marked unrej. '
         '| lexical | frag. | residue | raw split | P5 / thr | P5 flag | types (text / analysable) | fails |',
         '|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    order = {'decisive': 0, 'alternate': 1, 'descriptive': 2}
    for r in sorted(rows, key=lambda r: (order[r['status']], r['panel_no'] or 99, r['language'], r['text_id'])):
        s = r['split_screen']
        tag = r['status'] + (f" {r['panel_no']}" if r['panel_no'] else (f" alt{r['alt_rank']}" if r['alt_rank'] else ''))
        L.append(f"| {r['text_id']} | {r['language']} | {r['class']} | {tag} | {r['tokens']} | {r['lines']} | "
                 f"{r['lines_retained']} | {fmt(r['retained_line_fraction'])} | {r['analysable_tokens']} | "
                 f"{fmt(r['mean_tokens_per_retained_line'], 2)} | {s['marked_not_rejoinable']} | "
                 f"{s['lexical_unmarked']} | {s['fragment_start_lines']} | {fmt(s['residue_per_line'], 4)} | "
                 f"{fmt(s['raw_split_rate_per_line'], 4)} | "
                 f"{r['p5']['P5']} / {fmt(r['p5']['threshold'], 2)} | "
                 f"{'repeating' if r['p5']['phrase_repeating'] else '<8'} | {r['types_in_text']} / "
                 f"{r['types_analysable']} | {', '.join(r['fails_text_rules']) or 'pass'} |")
    L += ['', 'Types at N (first N analysable tokens) are in the JSON (`types_at_N`).', '',
          '## Replacement rule (§2, counts only)', '']
    for e in log:
        if e['action'] == 'kept':
            L.append(f"- {e['panel_no']} {e['text_id']}: kept")
        elif e['action'] == 'replaced':
            L.append(f"- {e['panel_no']} {e['text_id']}: fails {', '.join(e['fails'])}; replaced by {e['by']}")
        else:
            L.append(f"- {e['panel_no']} {e['text_id']}: fails {', '.join(e['fails'])}; dropped (alternates: "
                     f"{'; '.join(e['alternates_tried']) or 'none'})")
    L += ['', '## Decisive list after the replacement rule', '',
          '| # | text | language | class | analysable tokens | split residue | P5 / threshold | P5 flag |',
          '|---|---|---|---|---|---|---|---|']
    for i, r in enumerate(final, 1):
        L.append(f"| {i} | {r['text_id']} | {r['language']} | {r['class']} | {r['analysable_tokens']} | "
                 f"{fmt(r['split_screen']['residue_per_line'], 4)} | {r['p5']['P5']} / {fmt(r['p5']['threshold'], 2)} | "
                 f"{'phrase-repeating' if r['p5']['phrase_repeating'] else 'P5 < 8'} |")
    L += ['', '## Feasibility gate', '']
    for k, v in g['checks'].items():
        L.append(f'- {k}: {"met" if v else "NOT met"}')
    L += [f"- texts {g['n_texts']}, languages {g['n_languages']} ({', '.join(g['languages'])}), hands {g['n_hands']}, "
          f"genre classes {len(g['genre_classes'])} ({', '.join(g['genre_classes'])}), compilations "
          f"{g['compilations']}",
          f"- class L: {g['by_class']['L']['texts']} texts in {g['by_class']['L']['languages']} languages; class N: "
          f"{g['by_class']['N']['texts']} texts in {g['by_class']['N']['languages']} languages",
          f"- overall minimums: {'met' if g['overall_minimums_met'] else 'NOT met'}",
          f"- P5 < 8 subset: {g['p5_lt_8_subset']['texts']} texts in {g['p5_lt_8_subset']['languages']} languages", '',
          '## Proposed N', '',
          f"- smallest analysable-token count among the decisive texts: {nn['smallest_analysable']} "
          f"({nn['smallest_text']}); largest multiple of 100 not above it: {nn['N_unclamped']}; clamped to "
          f"[{N_LO}, {N_HI}]: **N = {nn['N']}**", '',
          '## Judgements to confirm', '']
    for k, v in MANUAL_JUDGEMENTS.items():
        L.append(f'- {k}: {v}')
    if sens:
        L += ['', '## Sensitivity of the gate to these judgements (counts only)', '',
              '| reading | decisive texts | languages | hands | minimums | class L (texts/langs) | class N (texts/langs) '
              '| N |', '|---|---|---|---|---|---|---|---|',
              f"| as ruled (VDS passes; cremma-medieval fails) | {g['n_texts']} | {g['n_languages']} | {g['n_hands']} | "
              f"{'met' if g['overall_minimums_met'] else 'NOT met'} | {g['by_class']['L']['texts']}/"
              f"{g['by_class']['L']['languages']} | {g['by_class']['N']['texts']}/{g['by_class']['N']['languages']} | "
              f"{nn['N']} |"]
        for k, v in sens.items():
            L.append(f"| {k} | {v['n_texts']} | {v['n_languages']} | {v['n_hands']} | "
                     f"{'met' if v['overall_minimums_met'] else 'NOT met'} | {v['by_class']['L']['texts']}/"
                     f"{v['by_class']['L']['languages']} | {v['by_class']['N']['texts']}/"
                     f"{v['by_class']['N']['languages']} | {v['N']} |")
    (RES / 'build821_report.md').write_text('\n'.join(L) + '\n', encoding='utf-8')


def main():
    skel = json.loads(SKEL.read_text(encoding='utf-8'))['slots']
    texts = load_texts()
    rows, streams = [], {}
    for p, d in texts:
        r, st = per_text(p, d, skel)
        rows.append(r)
        streams[r['text_id']] = st
    final, log = select(rows)
    g = gate(final)
    nn = proposed_n(final)
    sens = sensitivity(rows)
    for r in rows:
        r['types_at_N'] = len(set(streams[r['text_id']][:nn['N']])) if len(streams[r['text_id']]) >= nn['N'] else None
    rep = {'phase': 'PHASE_821', 'what': 'build report, counts only', 'rules': {
        'min_analysable_tokens': MIN_TOKENS, 'max_split_residue_per_line': MAX_SPLIT, 'cap_per_language_or_hand': CAP,
        'N_clamp': [N_LO, N_HI], 'B_certain_slots': B_CERTAIN,
        'retained_line': 'not excluded, L >= 5, not unit_first/unit_last, not interrupted, no unreadable edge, '
                         'no interior gap; analysable tokens = non-null tokens of retained lines',
        'split_screen': 'marked not rejoinable + PHASE_820 lexical flags + fragment-start lines, per text line',
        'raw_split_rate': 'marked splits (rejoined or not) + lexical flags + fragment-start lines, per text line '
                          '(SCOPING Q1)'},
        'texts': sorted(rows, key=lambda r: r['text_id']), 'replacement_log': log,
        'decisive_final': [r['text_id'] for r in final], 'feasibility_gate': g, 'proposed_N': nn,
        'judgements_to_confirm': MANUAL_JUDGEMENTS, 'sensitivity_to_judgements': sens}
    RES.mkdir(exist_ok=True)
    (RES / 'build821_report.json').write_text(json.dumps(rep, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    write_md(rows, final, log, g, nn, sens)
    # hashes: every source file and every built JSON (B_*.json excluded: Voynich data, not part of this build)
    src, built = {}, {}
    for p, d in texts:
        built[C.rel(p)] = C.sha256_file(p)
        for s in d['build']['source_files']:
            path = s.split('::')[0]
            fp = C.PH / path
            if path not in src and fp.exists():
                src[path] = C.sha256_file(fp)
            elif not fp.exists():
                src.setdefault(path, 'MISSING')
    hashes = {'algorithm': 'sha256', 'source_files': dict(sorted(src.items())), 'built_json': dict(sorted(built.items())),
              'b_skeleton_slots': {C.rel(SKEL): C.sha256_file(SKEL)},
              'note': 'ZL_official.txt is not hashed here (Voynich data; this build reads only the slot patterns).'}
    (RES / 'build821_hashes.json').write_text(json.dumps(hashes, indent=1) + '\n', encoding='utf-8')
    print(f"texts {len(rows)}; decisive after replacement {len(final)}; gate {g['checks']}; N {nn}")
    for e in log:
        print('  ', e)


if __name__ == '__main__':
    main()
