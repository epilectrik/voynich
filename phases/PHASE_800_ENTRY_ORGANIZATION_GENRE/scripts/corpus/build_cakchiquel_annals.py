# -*- coding: utf-8 -*-
"""PHASE_800 corpus builder: Annals of the Cakchiquels (Xajil chronicle; Kaqchikel), RECORDS, entry = annal year.

Source: Gaskell & Bowern 'meaningful' zip (Brinton 1885 text), read with zipfile (nothing extracted to disk).
Run:    python -I build_cakchiquel_annals.py
Output: external/phase800_corpora/_clean/cakchiquel_annals.json

Structure used:
- The text is in blank-line blocks: numbered sections '<N>. ' (Brinton's numbering), italic subtitles '_..._'
  in Kaqchikel, and, in the annal part, the author's year-end formula as its own block ('Chi <day> Ah xel
  <ordinal> yuhuh': on day N Ah, year K of the revolt was completed).
- The annal part starts at the subtitle before Brinton's section 99 (the revolt at Iximche): the author's year
  count is reckoned from this revolt, and from here to the end every year is closed by the year-end formula.
  Everything before is undated migration legend, genealogy and narrative, and is cut.
- Entry = one year: the blocks after the previous year-end formula up to and including this year's formula.
  The formula is the author's own sentence and is kept as the entry's last subentry. Years with no events (the
  formula alone) are kept as entries; they are the author's dated items.
- Subentries = Brinton's sections (section numbers removed) plus the formula; a subtitle that opens an entry is
  its heading, a subtitle inside an entry is prefixed to the section it introduces.
- Italic underscores are dropped. The digits 4 and 9 and the letter epsilon are letters of Brinton's
  orthography and are kept exactly.
"""
import json
import os
import re
import zipfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
ZIP = os.path.join(ROOT, 'external', 'gaskell-bowern', 'data', 'meaningful.zip')
MEMBER = 'texts/Historical - Mayan (Kaqchikel) - Literary - Annals of the Cakchiquels.txt'
OUT = os.path.join(ROOT, 'external', 'phase800_corpora', '_clean', 'cakchiquel_annals.json')

SEC = re.compile(r'^(\d{1,3})\.\s+')
SUBTITLE = re.compile(r'^_[^\n]*_\s*(\([^)]*\))?\s*\.?$')
# year-end formula: a short unnumbered block with 'xel' or a year ordinal, and the day name 'Ah'
YEAR_END = re.compile(r'^(?:Ha4a\s+)?(?:Chi\s+)?[\w\s,]{0,25}?\bAh\b.{0,60}$|^Xel\b.{0,60}$', re.I)
START_SECTION = 99   # the subtitle immediately before this section opens the annal part
# filled in after the by-eye check of 20 random breaks (breakcheck_tr800.py, seed 800)
BREAK_CHECK = ('break check (year): 20/20 correct, seed 800 (each sampled entry starts right after the previous '
               'year-end formula and ends with its own).')


def clean(s):
    s = s.replace('_', '')
    s = re.sub(r'(\w)-\s*\n\s*(\w)', r'\1\2', s)
    return re.sub(r'\s+', ' ', s).strip()


def main():
    t = zipfile.ZipFile(ZIP).read(MEMBER).decode('utf-8').replace('\r\n', '\n')
    blocks = [b.strip() for b in re.split(r'\n\s*\n', t) if b.strip()]
    # locate the annal start: the subtitle block right before section START_SECTION
    i99 = next(i for i, b in enumerate(blocks) if (m := SEC.match(b)) and int(m.group(1)) == START_SECTION)
    assert SUBTITLE.match(blocks[i99 - 1]), 'expected a subtitle before the first annal section'
    blocks = blocks[i99 - 1:]
    years, cur = [], {'heading': '', 'subs': [], 'secs': [], 'pending': ''}
    nyear_end = 0
    for b in blocks:
        m = SEC.match(b)
        if m:
            txt = clean(b[m.end():])
            if cur['pending']:
                txt = cur['pending'] + ' ' + txt
                cur['pending'] = ''
            cur['subs'].append(txt)
            cur['secs'].append(int(m.group(1)))
        elif SUBTITLE.match(b):
            if not cur['subs'] and not cur['heading']:
                cur['heading'] = clean(b)
            else:
                cur['pending'] = clean(b)
        elif YEAR_END.match(' '.join(b.split())) and len(b.split()) <= 14:
            assert not cur['pending'], 'subtitle left dangling before a year-end formula'
            cur['subs'].append(clean(b))
            nyear_end += 1
            years.append(cur)
            cur = {'heading': '', 'subs': [], 'secs': [], 'pending': ''}
        else:
            raise SystemExit(f'unclassified block: {b[:60]!r}')
    assert not cur['subs'] and not cur['heading'], 'text left after the last year-end formula'
    secs = [s for y in years for s in y['secs']]
    assert secs == list(range(START_SECTION, secs[-1] + 1)), 'section sequence broken'
    entries = []
    for k, y in enumerate(years, 1):
        entries.append({'id': f'e{k:04d}', 'heading': y['heading'], 'heading_label': '', 'heading_verse': '',
                        'group': '', 'heading_basis': 'original' if y['heading'] else 'none',
                        'break_attested': True,
                        'editor_sections': (f"{y['secs'][0]}-{y['secs'][-1]}" if y['secs'] else ''),
                        'subentries': y['subs']})
    empty = sum(1 for y in years if not y['secs'])
    d = {
        'work_id': 'cakchiquel_annals',
        'family_id': 'cakchiquel_annals',
        'title': 'Annals of the Cakchiquels (Memorial de Solola, Xajil chronicle): the year-dated annals from the '
                 'revolt at Iximche, years 1-34',
        'author': 'Francisco Hernandez Arana Xajila and continuators (ed. D. G. Brinton 1885)',
        'language': 'cak',
        'date': '16th century (events from c. 1493; text written from c. 1571)',
        'genre': 'RECORDS',
        'genre_basis': 'annals: each year since the revolt at Iximche is closed by a dated year-count formula',
        'source': "external/gaskell-bowern/data/meaningful.zip :: " + MEMBER + "  (Gaskell & Bowern 'meaningful' "
                  "corpus; Brinton 1885, Library of Aboriginal American Literature VI, Project Gutenberg #20775)",
        'licence_class': 'research_only',
        'entry_level': 'year',
        'break_basis': 'author',
        'subentry_basis': 'editor',
        'entries': entries,
        'removed': f'Brinton sections 1-{START_SECTION - 1} (undated migration legend, genealogy and narrative before '
                   'the year count); Brinton\'s section numbers; italic markup',
        'notes': (f'{len(entries)} year entries = the {nyear_end} year-end formulas of the revolt count (years 1-34, '
                  f'complete and in order), Brinton sections {START_SECTION}-{secs[-1]}. The annal part starts at '
                  'the Kaqchikel subtitle before Brinton section 99 (the revolt at Iximche): the author reckons all '
                  'later years from this revolt, and from here on each year ends with a formula of the form "on '
                  'day N Ah, year K of the revolt was completed"; before it the text is undated narrative, so it '
                  'is cut. An entry runs from after the previous formula to its own formula, which is kept as '
                  f'the last subentry (it is the author\'s own dated sentence). {empty} years have no events and '
                  'consist of the formula alone (4-9 words); they are kept as the author\'s dated items, but a '
                  'reader may drop them. The first entry (the revolt year) opens with two sections of background '
                  'to the revolt. Subentries are Brinton\'s sections (editorial paragraphing) plus the formula; '
                  'the optional field editor_sections gives Brinton\'s section numbers, so a cut at sections '
                  '(break_basis editor, about 66 entries) can be rebuilt from this file. Kaqchikel subtitles '
                  '(italic in Brinton) are taken as original: they are in the source language; they are not '
                  'checked against the manuscript. Inside a year, many sections are dated by 20-day periods '
                  '(vinak) or day names, but not all, so the section is not a uniform dated item. Orthography: '
                  'the digits 4 and 9 and the letter epsilon are letters in Brinton\'s Kaqchikel spelling and are '
                  'kept inside words: a letters-only tokenizer breaks these words, and the validator\'s edge check '
                  'flags the digit 4 at entry edges for this reason only (no footnote numerals are left). '
                  'Entry-final tokens are dominated by the year-end formula (mostly ending in yuhuh); it is the '
                  'author\'s dated sentence and always the last subentry, so a sensitivity can drop it. '
                  'Brinton\'s parenthesis "(Ahpoco9il)" after one formula is kept as printed. '
                  + BREAK_CHECK + ' Family: own family. G&B gives no explicit licence '
                  '(the Gutenberg text itself is public domain): research only.'),
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as fh:
        json.dump(d, fh, ensure_ascii=False, indent=1)
    print('year entries', len(entries), 'empty years', empty, 'sections', secs[0], '-', secs[-1])


if __name__ == '__main__':
    main()
