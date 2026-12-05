# -*- coding: utf-8 -*-
"""PHASE_800 corpus: A pronostycacyon of Erra Pater (London, 1545?), EEBO-TCP A17630 -> cleaned entries.

Entries: the four seasons, the four quarters of the world, the twelve months and the seven weekdays, as the printer
divides them (TCP div season/part). Group = the printer's section (seasons, quarters, months, days).
Run: python -I build_erra_pater_1545.py
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import astro_common as ac  # noqa: E402

WORK = 'erra_pater_1545'
SRC = ac.raw_path('tcp_A17630', 'A17630.xml')
DROP = {'title_page', 'colophon', 'privilege'}


def kind(div):
    t = div.get('type', '')
    if t in DROP:
        return 'drop'
    if t in ('front', 'body', 'back'):
        return 'transparent'
    return 'entry'


def group_id(div):
    t, n = div.get('type', ''), div.get('n', '')
    if t == 'season':
        return 'seasons'
    if t == 'part' and n in ('east', 'west', 'north', 'south'):
        return 'quarters of the world'
    if t == 'part' and n in ('months', 'days'):
        return n
    if t == 'prognostication':
        return 'prognostication'
    return None


def split_heading(h, div):
    return ac.split_chapnum_en(h)


def main():
    root = ac.load_tei(SRC)
    text = root.find(ac.NS + 'text')
    w = ac.Walker(kind, split_heading, group_id=group_id)
    for part in text:
        for div in part:
            if ac.tag(div).startswith('div'):
                w.walk(div)
    for x in w.warn:
        print('WARN', x)
    print('dropped divs:', w.dropped)
    print('dropped blocks:', *w.dropped_blocks, sep='\n  ')
    print('gaps rendered as space:', ac.GAPLOG)
    meta = {
        'work_id': WORK, 'family_id': 'godfridus_errapater',
        'title': 'A pronostycacyon of Erra Pater, Doctor in Astronomye, and phesyke',
        'author': 'Erra Pater (pseudonymous)', 'language': 'en', 'date': '1545',
        'genre': 'ASTRO', 'subtype': 'prognostic',
        'genre_basis': 'catalogue subject: prognostications, astrology, bloodletting calendar',
        'source': 'external/phase800_corpora/tcp_A17630/A17630.xml  (EEBO-TCP A17630; CC0)',
        'licence_class': 'open',
        'entry_level': 'season, quarter, month, weekday',
        'break_basis': 'printer', 'subentry_basis': 'printer',
        'removed': ('title page; colophon; privilege; closing formulas ("Thus endeth these .xii. Monthes.", '
                    '"Finis. Thus endeth the Pronostycacyon for euer."); printed manicules; printer\'s fleurons; page '
                    'breaks; TCP hyphen/word-break markers joined; superscripts rejoined (y+e -> ye)'),
        'notes': (
            'break check (entry: season, quarter, month, weekday): 20/20 correct, seed 800 (each sampled start is a '
            'printer head in the TCP transcription). '
            '28 entries: the opening section on the four humours (no head; it follows the title page and is the '
            'first section of the text, so it is kept as an entry), 4 seasons, 4 quarters of the world, 12 months '
            '(bloodletting and diet) and 7 weekdays (the year whose January begins on that day). '
            'Two levels in print: the months and weekdays sit under head-only sections ("The dysposyon of the .xii. '
            'Monthes, vpon blode lettynge.", "For to vnderstande & know the yeres that shall be plentuous ..."); '
            'group = "prognostication", "seasons", "quarters of the world", "months", "days" (5 groups, too few to '
            'serve as entries). '
            'Headings: a season or quarter head is followed by a printed sub-title (its three signs, or a Latin '
            'element-age-season triple such as "Ignis Inuentus et Estas."); both are kept in heading. '
            'Small work (2.7K tokens): above the 20-entry minimum but entries are short and formulaic. '
            'Dependence: catalogued with the Book of knowledge (Godfridus) tradition and printed with it; content '
            'overlaps Godfridus (weekday prognostics, the four complexions and quarters of the world, monthly '
            'bloodletting days), though the passages are not the same text; family godfridus_errapater as in the '
            'spec table.'),
    }
    return meta, w


if __name__ == '__main__':
    meta, w = main()
    ac.write(ac.clean_path(WORK), meta, w.entries)
