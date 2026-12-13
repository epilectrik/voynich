#!/usr/bin/env python3
"""PHASE_820 v3 repair library (PRE_REGISTRATION §2): line-end word breaks repaired in place on PHASE_810's lines.

No work at import. Text only: no bits.

The lexical join rule is the design audit's (results/audit/lean_design_audit_v1.md D1; its check script
chk_unmarked_raw.py), copied exactly:
- raw lines = the non-empty lines of the source after build_corpora810's page-marker removal;
- a raw line's mark = its last character if it is '-', '=' or '¬' directly after a letter; its tokens =
  WORD.findall(fold(line without the mark));
- interior counts `mid` = tokens of every raw line except its first and last;
- a pair (raw line i, raw line i+1) is a candidate if line i is marked, or if its last character is a letter;
- it is FLAGGED iff, with l = last token of line i and f = first token of line i+1:
  len(f) >= 2 and mid[f] == 0 and mid[l + f] >= 2.

The in-place repair (primary). On build_corpora810's processed text (page markers removed, its '-'/'¬' rejoin applied,
folded), each boundary between a non-empty line L and the next non-empty line L2 is repaired when
- L ends in '=' directly after a letter and L2 starts with a letter (the marked class, as v2; '-' and '¬' breaks are
  already joined by PHASE_810's builder), or
- L ends in a letter and (last token of L, first token of L2) is FLAGGED by the lexical rule (unmarked class).
A repair appends L2's first token to L's last token and removes it from L2; lines are never merged, dropped or
re-filtered. Chains pass the fragment to the line that received the previous piece. The corpus lines are PHASE_810's
built lines, verified equal to raw_lines[run_start : run_start + n]; kept-or-not follows PHASE_810's original counts.
"""
import collections
import json
import random
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PH = HERE.parent
ROOT = PH.parents[1]
P810 = ROOT / 'phases' / 'PHASE_810_GLYPH_UNIT_COMPRESSION'
if str(P810 / 'scripts') not in sys.path:
    sys.path.insert(0, str(P810 / 'scripts'))
import build_corpora810 as B  # noqa: E402  imported unedited

OLD_PATTERN = r'[-¬]\s*\n\s*'
MARKS = '-=¬'
RAW_CORPORA = ('LAT-EBEN', 'LAT-PICC', 'GER-BR1500', 'ITA-DANTE')
SEED_PRECISION = 820_500
N_PRECISION = 50
SEED_VOY_NULL = 820_600
N_VOY_NULL = 1000
_SENT = re.compile(r'[.!?;]+')


# ---------------------------------------------------------------- the audit's rule (exact)
def raw_lines_audit(name):
    raw = B.PAGE_MARK.sub('\n', B.RAW_SOURCES[name].read_text(encoding='utf-8', errors='ignore'))
    rl = [ln for ln in raw.split('\n') if ln.strip()]
    marks, toks = [], []
    for ln in rl:
        s = ln.rstrip()
        m = s[-1] if s and s[-1] in MARKS and len(s) > 1 and s[-2].isalpha() else None
        marks.append(m)
        toks.append(B.WORD.findall(B.fold(s[:-1] if m else s)))
    return rl, marks, toks


def interior_counts(toks):
    return collections.Counter(w for t in toks for w in t[1:-1])


def flagged(l, f, mid):
    return len(f) >= 2 and mid[f] == 0 and mid[l + f] >= 2


def audit_pairs(name):
    """The audit's raw-level census: per mark class, (flagged, candidates); and the unmarked flags themselves."""
    rl, marks, toks = raw_lines_audit(name)
    mid = interior_counts(toks)
    flag, tot = collections.Counter(), collections.Counter()
    unmarked_flags = []
    for i in range(len(rl) - 1):
        a, b = toks[i], toks[i + 1]
        if not a or not b:
            continue
        key = marks[i] or 'none'
        if key == 'none' and not rl[i].rstrip()[-1:].isalpha():
            continue
        tot[key] += 1
        if flagged(a[-1], b[0], mid):
            flag[key] += 1
            if key == 'none':
                unmarked_flags.append({'raw_line': i, 'l': a[-1], 'f': b[0], 'joined': a[-1] + b[0],
                                       'joined_interior_count': mid[a[-1] + b[0]],
                                       'context': f"{rl[i].rstrip()[-40:]} | {rl[i + 1].lstrip()[:40]}"})
    return {'flagged': dict(flag), 'candidates': dict(tot), 'unmarked_flags': unmarked_flags, 'mid': mid}


def recall(census):
    """Share of marked breaks the lexical rule recovers on its own (marks stripped), pooled over the mark classes."""
    f = sum(v for k, v in census['flagged'].items() if k != 'none')
    t = sum(v for k, v in census['candidates'].items() if k != 'none')
    by = {k: [census['flagged'].get(k, 0), census['candidates'][k]] for k in census['candidates'] if k != 'none'}
    return {'recovered': f, 'marked': t, 'recall': (f / t) if t else None, 'by_mark': by}


# ---------------------------------------------------------------- in-place repair on PHASE_810's lines
def processed_chunks(name):
    """build_corpora810.raw_lines step by step, keeping every chunk with its processed-line index."""
    text = B.RAW_SOURCES[name].read_text(encoding='utf-8', errors='ignore')
    text = B.PAGE_MARK.sub('\n', text)
    text = re.sub(OLD_PATTERN, '', text)
    text = B.fold(text)
    lines = text.split('\n')
    chunks, line_of = [], []
    for li, ln in enumerate(lines):
        for c in _SENT.split(ln):
            chunks.append(c)
            line_of.append(li)
    if chunks != B.SENT_SPLIT.split(text):
        raise AssertionError('two-level split differs from SENT_SPLIT')
    return lines, chunks, line_of, [B.WORD.findall(c) for c in chunks]


def repair_corpus(name, marked=True, lexical=True, mid=None):
    """In-place repair of PHASE_810's built corpus `name`. Returns (record, repaired lines, changed-line list)."""
    lines, chunks, line_of, words = processed_chunks(name)
    orig = [list(w) for w in words]
    kept = [ci for ci, w in enumerate(orig) if 3 <= len(w) <= 30]
    if [orig[ci] for ci in kept] != B.raw_lines(B.RAW_SOURCES[name]):
        raise AssertionError(f'{name}: reconstruction differs from raw_lines')
    built = json.load(open(P810 / 'data' / f'{name}.json', encoding='utf-8'))
    s0 = json.load(open(P810 / 'data' / 'build_report.json', encoding='utf-8'))[name]['run_start_line']
    run = kept[s0:s0 + len(built['lines'])]
    if [r['words'] for r in built['lines']] != [orig[ci] for ci in run]:
        raise AssertionError(f"{name}: PHASE_810's lines are not raw_lines[run_start : run_start + n]")
    pos_in_run = {ci: j for j, ci in enumerate(run)}
    if lexical and mid is None:
        mid = interior_counts(raw_lines_audit(name)[2])
    first_chunk, last_chunk = {}, {}
    for ci, li in enumerate(line_of):
        first_chunk.setdefault(li, ci)
        last_chunk[li] = ci
    nonempty = [li for li, ln in enumerate(lines) if ln.strip()]
    breaks, chains = [], 0
    dest = {}
    for a, b in zip(nonempty, nonempty[1:]):
        s = lines[a].rstrip()
        is_marked = s.endswith('=') and len(s) >= 2 and s[-2].isalpha() and lines[b].lstrip()[:1].isalpha()
        is_letter_end = s[-1:].isalpha()
        if not (marked and is_marked) and not (lexical and is_letter_end):
            continue
        lt = [w for ci in range(first_chunk[a], last_chunk[a] + 1) for w in words[ci]]
        fc = next((ci for ci in range(first_chunk[b], last_chunk[b] + 1) if words[ci]), None)
        lc = next((ci for ci in range(last_chunk[a], first_chunk[a] - 1, -1) if orig[ci]), None)
        if fc is None or lc is None:
            continue
        f = words[fc][0]
        l_orig = orig[lc][-1]
        kind = 'marked' if (marked and is_marked) else None
        if kind is None and lexical and flagged(l_orig, f, mid):
            kind = 'lexical'
        if kind is None:
            continue
        tgt = lc
        while not words[tgt] and tgt in dest:
            tgt = dest[tgt]
            chains += 1
        if not words[tgt]:
            continue
        words[fc].pop(0)
        words[tgt][-1] += f
        dest[fc] = tgt
        breaks.append({'kind': kind, 'from_chunk': fc, 'to_chunk': tgt, 'l': l_orig, 'f': f, 'word': words[tgt][-1],
                       'to_in_corpus': tgt in pos_in_run, 'from_in_corpus': fc in pos_in_run,
                       'to_line': pos_in_run.get(tgt), 'from_line': pos_in_run.get(fc)})
        del lt
    out_lines, changed, emptied = [], [], []
    for r, ci in zip(built['lines'], run):
        w = words[ci]
        if w != r['words']:
            changed.append({'line': pos_in_run[ci], 'unit': r['unit'], 'split': r['split'], 'before': r['words'],
                            'after': w})
        if not w:
            emptied.append(pos_in_run[ci])
        out_lines.append({'unit': r['unit'], 'split': r['split'], 'words': w})
    inc = [b for b in breaks if b['to_in_corpus'] or b['from_in_corpus']]
    test_units = sorted({c['unit'] for c in changed if c['split'] == 'test'})
    rec = {
        'corpus': name, 'run_start_line': s0, 'lines': len(out_lines),
        'repaired_in_source': {k: sum(1 for b in breaks if b['kind'] == k) for k in ('marked', 'lexical')},
        'touching_corpus': {k: sum(1 for b in inc if b['kind'] == k) for k in ('marked', 'lexical')},
        'pairs_both_lines_in_corpus': sum(1 for b in inc if b['to_in_corpus'] and b['from_in_corpus']),
        'pairs_only_extended_line_in_corpus': sum(1 for b in inc if b['to_in_corpus'] and not b['from_in_corpus']),
        'pairs_only_fragment_line_in_corpus': sum(1 for b in inc if b['from_in_corpus'] and not b['to_in_corpus']),
        'chains': chains, 'emptied_lines': emptied, 'lines_changed': len(changed),
        'lines_changed_by_split': {s: sum(1 for c in changed if c['split'] == s) for s in ('train', 'val', 'test')},
        'test_units_with_changes': test_units, 'test_units': len({r['unit'] for r in built['lines'] if r['split'] == 'test'}),
        'test_lines': sum(1 for r in built['lines'] if r['split'] == 'test'),
        'words_before': sum(len(r['words']) for r in built['lines']), 'words_after': sum(len(r['words']) for r in out_lines),
        'letters_before': sum(len(w) for r in built['lines'] for w in r['words']),
        'letters_after': sum(len(w) for r in out_lines for w in r['words']),
    }
    return rec, built, out_lines, changed, inc


# ---------------------------------------------------------------- precision sample, residual estimate, Voynich
def precision_sample(census, n=N_PRECISION, seed=SEED_PRECISION):
    flags = census['unmarked_flags']
    idx = sorted(random.Random(seed).sample(range(len(flags)), min(n, len(flags))))
    return [{'sample_index': k, **flags[i]} for k, i in enumerate(idx)]


def residual_estimate(lexical_in_window, precision, rec):
    """Unrepaired unmarked breaks in the window, if the rule's recall on marked breaks transfers to unmarked ones:
    true breaks flagged = lexical_in_window x precision; all true breaks = that / recall; residual = the difference."""
    if not precision or not rec:
        return None
    found = lexical_in_window * precision
    return {'flagged_in_window': lexical_in_window, 'precision': precision, 'recall': rec,
            'true_breaks_repaired_est': found, 'residual_est': found / rec - found}


def voynich_descriptive(lines=None, n_null=N_VOY_NULL, seed=SEED_VOY_NULL):
    """What the lexical rule would flag on VOY-ALL (not repaired): consecutive lines within a folio, interior counts
    from VOY-ALL's own lines; null = line order permuted within each folio (n_null draws). Counts only."""
    if lines is None:
        lines = json.load(open(P810 / 'data' / 'VOY-ALL.json', encoding='utf-8'))['lines']
    mid = interior_counts([r['words'] for r in lines])
    folios = collections.OrderedDict()
    for r in lines:
        folios.setdefault(r['unit'], []).append(r['words'])

    def count(groups):
        return sum(1 for g in groups for a, b in zip(g, g[1:]) if a and b and flagged(a[-1], b[0], mid))
    obs = count(folios.values())
    rng = random.Random(seed)
    null = []
    for _ in range(n_null):
        gs = []
        for g in folios.values():
            g2 = list(g)
            rng.shuffle(g2)
            gs.append(g2)
        null.append(count(gs))
    null = np.array(null)
    return {'observed': obs, 'pairs': sum(max(len(g) - 1, 0) for g in folios.values()), 'null_mean': float(null.mean()),
            'null_sd': float(null.std(ddof=1)), 'null_p_ge_observed': float((1 + (null >= obs).sum()) / (n_null + 1)),
            'n_null': n_null}
