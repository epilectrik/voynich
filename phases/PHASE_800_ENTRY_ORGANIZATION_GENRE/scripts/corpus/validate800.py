# -*- coding: utf-8 -*-
"""Validate a PHASE_800 corpus file against CORPUS_SPEC.md and print summary statistics.

Usage: python -I validate800.py <file.json> [<file.json> ...]
Exit code 1 if any file has errors. Computes no PHASE_800 feature: sizes and form checks only.
"""
import json
import re
from collections import Counter
import statistics as st
import sys

GENRES = {'HERBAL', 'RECIPE', 'ASTRO', 'REGIMEN', 'TREATISE', 'RECORDS', 'EXCLUDED'}
BASIS = {'author', 'printer', 'editor', 'none'}
HBASIS = {'original', 'editorial', 'none'}
LIC = {'open', 'research_only'}
REQ = ['work_id', 'family_id', 'title', 'author', 'language', 'date', 'genre', 'genre_basis', 'source',
       'licence_class', 'entry_level', 'break_basis', 'subentry_basis', 'entries', 'removed', 'notes']
WORD = re.compile(r'[^\W\d_]+|\d+', re.UNICODE)
# marker-like tokens: digits, TCP DIV, page/folio/signature words, catchword-like single capitals are not caught here
MARKER = re.compile(r'^(?:\d+|DIV|div|fol|Fol|pag|Pag|page|Page|sig|Sig|cap|Cap|CAP|CHAP|Chap|caput|Caput|capitulo|Capitulo|capitel|Capitel|item|Item)$')
SUSPECT = [(re.compile(r'ſ'), 'long s left'),
           (re.compile(r'\w-\s*$', re.M), 'line-end hyphen left'),
           (re.compile(r'\[WOODCUT\]|\bUNCLEAR\b|@@DIV'), 'placeholder left'),
           (re.compile(r'\b(?:Cap(?:ut|itulum|\.)|CHAP\.)\s+[IVXLC\d]+\b', re.I), 'chapter number left in text'),
           (re.compile(r'\bp(?:age|\.)\s*\d+\b|\bfol\.\s*\d+', re.I), 'page/folio marker left')]


def check(path):
    errs, warns = [], []
    try:
        d = json.load(open(path, encoding='utf-8'))
    except Exception as e:
        return [f'not valid JSON: {e}'], [], None
    for k in REQ:
        if k not in d:
            errs.append(f'missing field {k}')
    if errs:
        return errs, warns, None
    if d['genre'] not in GENRES:
        errs.append(f"genre {d['genre']!r} not in {sorted(GENRES)}")
    for k in ('break_basis', 'subentry_basis'):
        if d[k] not in BASIS:
            errs.append(f'{k} {d[k]!r} not in {sorted(BASIS)}')
    if d['licence_class'] not in LIC:
        errs.append(f"licence_class {d['licence_class']!r} not in {sorted(LIC)}")
    ents = d['entries']
    if not isinstance(ents, list) or not ents:
        errs.append('entries empty')
        return errs, warns, None
    ids = set()
    ntok, nsub, att, head = [], [], 0, 0
    first_tok, last_tok, edge_hits = Counter(), Counter(), {}
    hits = {}
    for i, e in enumerate(ents):
        for k in ('id', 'heading', 'heading_label', 'heading_verse', 'group', 'heading_basis', 'break_attested',
                  'subentries'):
            if k not in e:
                errs.append(f'entry {i}: missing {k}')
        if errs:
            break
        if e['id'] in ids:
            errs.append(f"duplicate entry id {e['id']}")
        ids.add(e['id'])
        if e['heading_basis'] not in HBASIS:
            errs.append(f"entry {e['id']}: heading_basis {e['heading_basis']!r}")
        if not isinstance(e['subentries'], list) or not e['subentries'] or not all(isinstance(s, str) for s in e['subentries']):
            errs.append(f"entry {e['id']}: subentries must be a non-empty list of strings")
            continue
        if any(not s.strip() for s in e['subentries']):
            errs.append(f"entry {e['id']}: empty subentry string")
        text = ' '.join(e['subentries'])
        words = WORD.findall(text)
        ntok.append(len(words))
        if words:
            first_tok[words[0].lower()] += 1
            last_tok[words[-1].lower()] += 1
            edge = words[:8] + words[-8:]
            for w_ in edge:
                if MARKER.match(w_):
                    edge_hits.setdefault(w_, []).append(e['id'])
        nsub.append(len(e['subentries']))
        att += bool(e['break_attested'])
        head += bool(e['heading'].strip())
        if e['heading'].strip() and text.strip().lower().startswith(e['heading'].strip().lower()[:30]) and len(e['heading'].strip()) > 8:
            warns.append(f"entry {e['id']}: subentries appear to repeat the heading")
        for rx, label in SUSPECT:
            if rx.search(text):
                hits.setdefault(label, []).append(e['id'])
    for label, idl in hits.items():
        warns.append(f'{label}: {len(idl)} entries (e.g. {idl[:5]})')
    if edge_hits:
        warns.append('marker-like tokens at entry edges: ' +
                      '; '.join(f'{k} x{len(v)} (e.g. {v[:3]})' for k, v in sorted(edge_hits.items(), key=lambda x: -len(x[1]))[:15]))
    stats_extra = {'top_initial': first_tok.most_common(15), 'top_final': last_tok.most_common(15)}
    if len(ents) < 20:
        warns.append(f'only {len(ents)} entries (< 20): dropped by the stocking rule')
    zero = sum(1 for n in ntok if n == 0)
    if zero:
        errs.append(f'{zero} entries with no word tokens')
    stats = {'entries': len(ents), 'tokens': sum(ntok), 'median_tok': st.median(ntok) if ntok else 0,
             'min_tok': min(ntok) if ntok else 0, 'max_tok': max(ntok) if ntok else 0,
             'share_lt16_tok': round(sum(n < 16 for n in ntok) / len(ntok), 3) if ntok else 0,
             'median_subentries': st.median(nsub) if nsub else 0, 'attested_breaks': att, 'with_heading': head,
             'with_label': sum(bool(e.get('heading_label', '').strip()) for e in ents),
             'with_verse': sum(bool(e.get('heading_verse', '').strip()) for e in ents),
             'groups': len({e.get('group', '') for e in ents} - {''})}
    stats.update(stats_extra)
    return errs, warns, stats


def main():
    bad = False
    for p in sys.argv[1:]:
        errs, warns, stats = check(p)
        print(f'== {p}')
        if stats:
            for k, v in stats.items():
                print(f'    {k}: {v}')
        for w in warns:
            print('   WARN', w)
        for e in errs[:30]:
            print('   ERROR', e)
        bad |= bool(errs)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
