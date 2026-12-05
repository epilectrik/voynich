# -*- coding: utf-8 -*-
"""PHASE_800 corpus: Godfridus, The boke of knowledge of thynges vnknowen apperteynynge to astronomye (1554 ed.),
EEBO-TCP A72185 -> cleaned entries.

Entries: each weekday prognostic (Christmas day falling on Sunday ... Saturday), each day of the moon (1-30), and each
following part (thunder, evil days, perilous days, elements, qualities, quarters of the year, rules ...). Group = the
TCP part. Tables and table-like lists (onomantic number alphabets) are removed.
Run: python -I build_godfridus_1554.py
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import astro_common as ac  # noqa: E402

WORK = 'godfridus_1554'
SRC = ac.raw_path('tcp_A72185', 'A72185.xml')
DROP = {'title_page', 'illustration', 'colophon_and_license', 'table'}
state = {'part': 0}


def kind(div):
    t = div.get('type', '')
    if t in DROP:
        return 'drop'
    if t in ('text', 'front', 'body', 'back'):
        return 'transparent'
    return 'entry'


def group_id(div):
    if div.get('type') == 'part':
        state['part'] += 1
        return f"part {state['part']}"
    return None


NUMTOK = re.compile(r'^\W*(?:\d+|[ivxlcdmj]+|[A-Z]|•+|℥)\W*$', re.I)


def table_like(txt):
    """A paragraph of letter/number pairs (onomantic value lists) is a table printed as running text."""
    toks = txt.split()
    return len(toks) >= 6 and sum(bool(NUMTOK.match(t)) for t in toks) / len(toks) >= 0.45


def block_filter(el, div):
    t = ac.tag(el)
    txt = ac.inline(el)
    if t in ('p', 'l', 'ab') and table_like(txt):
        return True
    # closing formula of the weekday section ("Finis the vii. dayes.")
    if t in ('p', 'trailer') and re.match(r'^\W*Finis\b', txt) and len(txt.split()) <= 6:
        return True
    # the Sphere of Plato at the end of the bloodletting part: an (empty) figure, its Latin verses, two number
    # tables and the closing line -- a diagram with its inscriptions, removed as a chart
    head = div.find(ac.NS + 'head')
    if head is not None and 'profytablest' in ac.inline(head):
        ps = [c for c in div if ac.tag(c) in ('p', 'l', 'figure')]
        if el in ps and ps.index(el) > 0:
            return True
    return False


DAYLABEL = re.compile(r'^(The\W*(?:[ivxlcdmj]+|Fyrste|seconde)\W*\s*daye?)\W*$', re.I)


def split_heading(h, div):
    h = ac.tidy(h)
    m = DAYLABEL.match(h)
    if m:
        return '', h
    return ac.split_chapnum_en(h)


def main():
    root = ac.load_tei(SRC)
    text = root.find(ac.NS + 'text')
    w = ac.Walker(kind, split_heading, group_id=group_id, block_filter=block_filter)
    for part in text:
        for div in part:
            if ac.tag(div).startswith('div'):
                w.walk(div)
    for e in w.entries:   # a transcriber's query mark inside one paragraph
        e['subentries'] = [s.replace('(???)', '').strip() for s in e['subentries']]
    for x in w.warn:
        print('WARN', x)
    print('dropped divs:', w.dropped)
    print('dropped blocks:', *w.dropped_blocks, sep='\n  ')
    print('gaps rendered as space:', ac.GAPLOG)
    meta = {
        'work_id': WORK, 'family_id': 'godfridus_errapater',
        'title': 'The boke of knowledge of thynges vnknowen apperteynynge to astronomye',
        'author': 'Godfridus super Palladium (attributed)', 'language': 'en', 'date': '1554',
        'genre': 'ASTRO', 'subtype': 'prognostic',
        'genre_basis': 'catalogue subject: astrology, prognostications, weather lore',
        'source': 'external/phase800_corpora/tcp_A72185/A72185.xml  (EEBO-TCP A72185; CC0)',
        'licence_class': 'open',
        'entry_level': 'day (weekday, day of the moon) and part',
        'break_basis': 'printer', 'subentry_basis': 'printer',
        'removed': ('title page; illustration; the book\'s opening head ("Here begynneth the Booke of Knowledge") '
                    'and closing "Explicit."; colophon and licence; the "Finis the vii. dayes." closing line; the '
                    'TCP table div "Another Alphebet"; three onomantic letter/number value lists printed as running '
                    'paragraphs in the A. B. C. part (tables); the Sphere of Plato at the end of the bloodletting '
                    'part (empty figure, its Latin verses, two number tables, "Thus endeth the Sphere of Platon"); '
                    'all other tables; printed symbols and manicules (☞); a transcriber\'s "(???)"; page breaks; '
                    'TCP hyphen/word-break markers joined; superscripts rejoined (y+e -> ye)'),
        'notes': (
            'break check (entry: weekday, moon day and part): 20/20 correct, seed 800 (each sampled start is a '
            'printer head in the TCP transcription). '
            'Two levels: entries are the seven weekday prognostics (Christmas falling on Sunday ... Saturday), the '
            '30 days of the moon, and the 13 later parts; group = the TCP part ("part 1" weekdays, "part 3" moon '
            'days, "part 2" and "part 4" ... "part 16" one entry each). Parts 1 and 3 have no own text: part 3\'s '
            'head (the nature of the days of the moon) survives only as the group. '
            'Headings: moon-day heads ("The .iii. daye.", "The Fyrste daye.") are labels only: heading_label holds '
            'them, heading is empty (the misprint "The .xxxvi. daye." for day 26 is kept). '
            'Part 16 has no head: it starts on a new page after the closing line of the Sphere of Plato and is '
            'kept as one headless entry (St Bede on perilous days, then 31 one-paragraph sick-day prognostics as '
            'sub-entries); its break is counted as attested because the source closes the preceding section. '
            'A page is missing in the source after part 8 (perilous days and the signs ruling the body), so part '
            '8 ends mid-sentence and part 9 starts after the gap. '
            'Content: a prognostic compilation; part 7 is a health regimen and part 11 (quarters of the year and '
            'complexions) continues with a uroscopy section (urine colours and contents, sub-entries 10-61 of '
            'e0046) and the four principal limbs; kept because they sit inside a printed part without a head of '
            'their own. Sub-entries are the printer\'s paragraphs and lines, each marked with a paragraph mark. '
            'Gaps (TCP <gap>): 306 illegible-letter gaps are rendered as nothing (those words lack letters); 36 '
            'illegible words, 4 illegible spans, 20 printed symbols and the missing page are rendered as word '
            'breaks; the print is damaged in places, so some words are incomplete. '
            'Dependence: printed with Erra Pater in the same tradition (family godfridus_errapater); the weekday '
            'prognostics, the four complexions and quarters of the world, and the monthly bloodletting days '
            'overlap Erra Pater in content, though the passages are not the same text.'),
    }
    return meta, w


if __name__ == '__main__':
    meta, w = main()
    ac.write(ac.clean_path(WORK), meta, w.entries)
