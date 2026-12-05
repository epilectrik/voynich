# -*- coding: utf-8 -*-
"""PHASE_800 corpus: The Compost of Ptholomeus (London: Robert Wyer, 1530?), EEBO-TCP A10201 -> cleaned entries.

Entries are the printer's divisions as encoded by TCP: each chapter, each zodiac sign and each planet is an entry
(signs and planets get their chapter as `group`). Sub-divisions inside a sign or planet ("The proprytes of ...",
"The woman", "An example") are sub-entries. Paragraphs (<p>) and run-in paragraph marks are sub-entries.
Run: python -I build_compost_ptholomeus_1530.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import astro_common as ac  # noqa: E402

WORK = 'compost_ptholomeus_1530'
SRC = ac.raw_path('tcp_A10201', 'A10201.xml')

DROP = {'title_page', 'table_of_contents', 'prologue', 'colophon'}
SUB = {'properties', 'character', 'example'}
seen = {}


def kind(div):
    t = div.get('type', '')
    if t in DROP:
        return 'drop'
    if t in SUB:
        return 'sub'
    if t in ('front', 'body', 'back'):
        return 'transparent'
    return 'entry'


def group_id(div):
    t = div.get('type', '')
    if t == 'introduction':
        return 'introduction'
    if t == 'chapter':
        n = div.get('n', '')
        seen[n] = seen.get(n, 0) + 1
        return f'chapter {n}' + (f' ({seen[n]})' if seen[n] > 1 else '')
    return None


def block_filter(el, div):
    # the work-final "Finis" / "Thus endeth the Compost ..." trailers close the whole book, not an entry
    return ac.tag(el) == 'trailer' and div.get('type') == 'introduction'


def main():
    root = ac.load_tei(SRC)
    text = root.find(ac.NS + 'text')
    w = ac.Walker(kind, lambda h, d: ac.split_chapnum_en(h), group_id=group_id, block_filter=block_filter)
    for part in text:
        for div in part:
            if ac.tag(div).startswith('div'):
                w.walk(div)
    for x in w.warn:
        print('WARN', x)
    print('dropped divs:', w.dropped)
    print('dropped blocks:', w.dropped_blocks)
    meta = {
        'work_id': WORK, 'family_id': 'kalender_bergiers',
        'title': 'The Compost of Ptholomeus, prynce of astronomye (translated out of French)',
        'author': 'anonymous (attributed to Ptolemy); English translation', 'language': 'en', 'date': '1530',
        'genre': 'ASTRO', 'subtype': 'astrological_treatise',
        'genre_basis': 'catalogue subject: astrology, astronomy, medical astrology (compost)',
        'source': 'external/phase800_corpora/tcp_A10201/A10201.xml  (EEBO-TCP A10201; STC 20480; CC0)',
        'licence_class': 'open',
        'entry_level': 'chapter; sign and planet inside their chapters',
        'break_basis': 'printer', 'subentry_basis': 'printer',
        'removed': ('title page and its figures; table of contents; the three prologues (Ptholomeus figure page, '
                    'the prologue of Ptholomeus, the prologue of two other astronomers); work-final trailers '
                    '("Finis", "Thus endeth the Compost ..."); colophon and printer\'s device; figure '
                    'descriptions; page breaks; TCP hyphen/word-break markers joined; chapter-number formulas '
                    '("Capitulo .xiii.", "Cap. .v.") moved from heading to heading_label; paragraph marks (¶) '
                    'removed after use as sub-entry boundaries'),
        'notes': (
            'break check (entry: chapter/sign/planet): 20/20 correct, seed 800 (each sampled start is a printer '
            'head with a paragraph mark in the TCP transcription of the print). '
            'Two levels: entries are chapters, and inside chapters 2, 40 and 42 the signs and planets; group = the '
            'chapter ("introduction", "chapter 1" ... "chapter 44"; the unnumbered second chapter 4 is "chapter 4 '
            '(2)"). Chapter 40 is a head only ("the Natures of the .vii. Planettes ..."); its words survive only as '
            'the group of the seven planet entries. Chapter 2 has no div for Aries: the Aries paragraph is the '
            'chapter\'s own text and carries the chapter head. '
            'Content: the work is one astrological-medical compost, so all chapters are kept; chapters 3 (bones), '
            '4 and 4 (2) (phlebotomy, signs of illness), 5-7 (signs of health) and 43-44 (physiognomy, judgements '
            'of the body) are medical or physiognomic (entries e0015-e0020, e0074-e0075); chapters 8-12 are the '
            'seasonal regimen. Chapters 26-37 carry fixed-star heads but their text treats the twelve signs in turn '
            '(each names the star rising in that sign), as printed. '
            'Headings: heading_label holds the chapter-number formula ("Capitulo .xvi.", "Cap. .v." with '
            'abbreviation stroke); heading holds the rest of the printer\'s head, often a full sentence ("Here '
            'foloweth ..."). Sub-headings inside a sign or planet ("The proprytes of Saturne.", "The woman.") start '
            'their sub-entry. Run-in paragraph marks inside a paragraph are treated as sub-entry breaks. '
            'Cleaning: 5 illegible-letter gaps (TCP <gap>) are rendered as nothing, so those words lack a '
            'letter; decorated initials rejoined with the next '
            'letter lowercased ("ARies" -> "Aries"); two-capital openings printed without a decorated initial '
            '("THe") kept as written; abbreviation strokes kept as combining macrons (NFC; letters with no '
            'precomposed form keep U+0304, so a tokenizer should treat combining marks as word characters); '
            'ꝭ and ꝰ kept. '
            'Dependence: much of the text is shared with the Kalender of Shepherdes (both from the French Compost '
            'et kalendrier des bergiers): the twelve ages, phlebotomy, the seasonal regimen, the spheres and '
            'circles, the fixed stars, the planets and the twelve-sign nativities appear in both, often word for '
            'word; family kalender_bergiers as in the spec table.'),
    }
    return meta, w


if __name__ == '__main__':
    meta, w = main()
    ac.write(ac.clean_path(WORK), meta, w.entries)
