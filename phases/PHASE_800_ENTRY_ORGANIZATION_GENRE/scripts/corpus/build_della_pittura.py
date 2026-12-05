# -*- coding: utf-8 -*-
"""PHASE_800 corpus builder: Alberti, Della pittura (Italian, 1436), TREATISE, entry = editorial section (§).

Source: Gaskell & Bowern 'meaningful' zip, read with zipfile (nothing extracted to disk).
Run:    python -I build_della_pittura.py
Output: external/phase800_corpora/_clean/della_pittura.json

Rules (CORPUS_SPEC.md):
- drop the dedication to Brunelleschi and the PROLOGO (front matter, not an entry of the work);
- an entry starts at a line '<N>. ' (the section numbers are a modern editor's, so break_basis 'editor');
  the section number is removed from the text; the three book headings LIBRO PRIMO/SECONDO/TERZO are the
  author's divisions: kept as an optional 'group' field and the first section of each book is break_attested;
- no internal paragraphs in this transcription: one subentry per section;
- join line-end hyphens (none are expected); a spaced dash ' - ' at line end is a parenthesis dash and is kept.
"""
import json
import os
import re
import zipfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
ZIP = os.path.join(ROOT, 'external', 'gaskell-bowern', 'data', 'meaningful.zip')
MEMBER = 'texts/Historical - Italian - Technical - Della Pittura.txt'
OUT = os.path.join(ROOT, 'external', 'phase800_corpora', '_clean', 'della_pittura.json')

BOOK = re.compile(r'^LIBRO (PRIMO|SECONDO|TERZO)\s*$')
SEC = re.compile(r'^(\d{1,2})\.\s+(?=\S)')
# filled in after the by-eye check of 20 random breaks (breakcheck_tr800.py, seed 800)
BREAK_CHECK = 'break check (section): 20/20 correct, seed 800.'


def norm(s):
    s = re.sub(r'(\w)-\s*\n\s*(\w)', r'\1\2', s)
    return re.sub(r'\s+', ' ', s).strip()


def main():
    t = zipfile.ZipFile(ZIP).read(MEMBER).decode('utf-8').replace('\r\n', '\n')
    lines = t.split('\n')
    start = next(i for i, l in enumerate(lines) if BOOK.match(l.strip()))
    ents, book, cur, nums = [], None, None, []
    first_in_book = False
    for l in lines[start:]:
        s = l.strip()
        m = BOOK.match(s)
        if m:
            book, first_in_book = 'LIBRO ' + m.group(1), True
            continue
        m = SEC.match(s)
        if m:
            cur = {'num': int(m.group(1)), 'book': book, 'att': first_in_book, 'lines': [s[m.end():]]}
            first_in_book = False
            ents.append(cur)
            nums.append(cur['num'])
            continue
        if cur is not None:
            cur['lines'].append(l.rstrip())
    missing = sorted(set(range(1, max(nums) + 1)) - set(nums))
    assert nums == sorted(nums), 'section order broken'
    entries = []
    for i, e in enumerate(ents, 1):
        txt = norm('\n'.join(e['lines']))
        entries.append({'id': f'e{i:04d}', 'heading': '', 'heading_label': f"{e['num']}.", 'heading_verse': '',
                        'group': e['book'], 'heading_basis': 'none',
                        'break_attested': bool(e['att']), 'subentries': [txt]})
    d = {
        'work_id': 'della_pittura',
        'family_id': 'della_pittura',
        'title': 'Della pittura (vernacular version), books I-III',
        'author': 'Leon Battista Alberti',
        'language': 'it',
        'date': '1436',
        'genre': 'TREATISE',
        'genre_basis': 'technical treatise on painting (perspective, composition, the painter); chapter-like sections',
        'source': "external/gaskell-bowern/data/meaningful.zip :: " + MEMBER + "  (Gaskell & Bowern 'meaningful' "
                  "corpus; modern edition text with editorial section numbers)",
        'licence_class': 'research_only',
        'entry_level': 'section',
        'break_basis': 'editor',
        'subentry_basis': 'none',
        'entries': entries,
        'removed': 'dedication line to Filippo Brunelleschi and the PROLOGO (front matter); book headings '
                   'LIBRO PRIMO/SECONDO/TERZO (kept only as the group field); editorial section numbers',
        'notes': (f'{len(entries)} entries = the editor\'s numbered sections 1-{max(nums)} '
                  f'(no section {", ".join(map(str, missing)) or "-"} in this transcription; the numbering jumps). '
                  'The section numbers are a modern editor\'s, so break_basis is editor; only the starts of the '
                  'three books (sections 1, 25, 51) are the author\'s own divisions and are break_attested; the '
                  'book is given in group (three books: group is the book, not an alternative entry level). The '
                  'editor\'s section number is kept in heading_label. Sections carry no headings. '
                  + BREAK_CHECK + ' Family: own family (no other version of the work in the corpus). '
                  'The transcription has '
                  'no paragraphing inside sections, so each entry has one subentry. Spaced dashes are the '
                  'edition\'s parenthesis dashes, not hyphenation. G&B gives no explicit licence: research only.'),
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as fh:
        json.dump(d, fh, ensure_ascii=False, indent=1)
    print('entries', len(entries), 'missing section numbers', missing)


if __name__ == '__main__':
    main()
