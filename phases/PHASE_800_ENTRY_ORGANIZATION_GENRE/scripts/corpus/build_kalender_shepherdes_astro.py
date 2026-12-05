# -*- coding: utf-8 -*-
"""PHASE_800 corpus: The Kalender of Shepherdes (London, 1570? ed.), EEBO-TCP A12110 -> astrological and calendrical
divisions only.

The work is a miscellany. Only these top-level divisions are kept (index in the TCP body order; each is checked
against the first words of its head): the shepherds' question on the stars; the twelve ages / computus / months
parts of chapter 2; the three computus-figure explanations of chapter 3; the eclipse chapter 6 (English text only);
chapters 22-23 and 34 (signs and planets ruling the body); 27 (seasonal regimen); 29 (elements and complexions by
hour); 31-40 (the astrology: spheres, circles, earth, fixed stars, houses, planets); 43-46 (night quadrant,
impressions in the air, the twelve months and ages); 52-53 (nativities under the twelve signs).
Everything else (prologues, sins, hell, prayers, creed, commandments, ballads, anatomy and phlebotomy, signs of
health, regimen of health, physiognomy, Christian nations, proverbs) is left out.
Entries: chapters, and inside them the printer's divisions (signs, stars, planets, months, seasons, headed parts).
Run: python -I build_kalender_shepherdes_astro.py
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import astro_common as ac  # noqa: E402

WORK = 'kalender_shepherdes_astro'
SRC = ac.raw_path('tcp_A12110', 'A12110.xml')

# top-level index -> (expected head start, treatment)
#   entry: the division is an entry (children by CHILD rules); transparent: own text dropped, children walked
KEEP = {
    5: ('A great question asked', 'entry'),
    8: ('Here after foloweth an other Prologue', 'transparent'),
    9: ('Hereafter foloweth a kalender', 'transparent'),
    10: ('The figure of the Eclips', 'entry'),
    26: ('Howe Shepardes by calculation', 'entry'),
    27: ('Hereafter foloweth the nature of the', 'entry'),
    28: ('A picture of the Phisnomy', 'entry'),
    32: ('A deuision and regyme of tyme', 'entry'),
    34: ('Here after foloweth the iiii. elementes', 'entry'),
    36: ('Thus endeth the Physycke', 'entry'),
    37: ('Here after the great mayster', 'entry'),
    38: ('Of the Equinoctial and zodyake', 'entry'),
    39: ('Here foloweth the story of the twelue', 'entry'),
    40: ('Of the rysing and resconsyng', 'entry'),
    41: ('Of the deuysyons of the earth', 'entry'),
    42: ('Of the variation that is', 'entry'),
    43: ('Of the Pomell of the skyes', 'entry'),
    44: ('Of the deuision of the .xii. houses', 'entry'),
    45: ('Of the twelue signes, which be good', 'entry'),
    46: ('How the planets raigne', 'entry'),
    50: ('Shepardes practyse their quadrant', 'entry'),
    51: ('Of dyuers impressions', 'entry'),
    52: ('How the yere goth about', 'entry'),
    53: ('Of the commodities of the xii. monthes', 'entry'),
    58: ('To know the fortunes and destenyes', 'entry'),
    59: ('A prologue of the authour vpon the twelue', 'entry'),
}

# child divisions dropped inside kept chapters (head start or type)
DROP_CHILD_HEADS = (
    'Ianuary. Cir',               # (subpart) Cisiojanus syllable lines for the feasts of each month: a mnemonic chart
    'Egilogius sequitur',         # Latin poem after the eclipse months
    'De duodecim signis',         # Latin poem
    'Sterres erratykes',          # figure labels over a Latin verse unrelated to them
    'Here foloweth the Epitaphe',  # Latin verse epitaph of the thunder stone
)
SUB_TYPES = {'example', 'explication'}


def head_text(div):
    h = div.find(ac.NS + 'head')
    return ac.inline(h) if h is not None else ''


def first_text(div):
    for c in div:
        if ac.tag(c) in ('p', 'lg', 'l', 'head'):
            return ac.inline(c)
    return ''


TOP = {}


def kind(div):
    if id(div) in TOP:
        return TOP[id(div)]
    t = div.get('type', '')
    h = ac.strip_pilcrow(head_text(div))
    ft = ac.strip_pilcrow(first_text(div))
    if t == 'month' and div_parent.get(id(div)) in ('chapter|3', 'chapter|6'):
        return 'drop'            # calendar pages (Latin verses, day numbers) and Latin moon-in-sign verses
    if t in ('calendar_of_movable_feasts',):
        return 'drop'            # a table
    if t == 'poem' and not h.startswith('How euery moneth'):
        return 'drop'            # Latin poems and the January verse of the calendar page
    if any(h.startswith(x) or ft.startswith(x) for x in DROP_CHILD_HEADS):
        return 'drop'
    if t == 'calendar':
        return 'transparent'     # figure instructions and Latin verses; its English declaration is kept
    if t in SUB_TYPES:
        return 'sub'
    if t == 'part' and div_parent.get(id(div), '').startswith('planet'):
        return 'sub'             # "Of his proprieties." inside a planet
    return 'entry'


div_parent = {}
GROUP = {}


def group_id(div):
    return GROUP.get(id(div))


LATIN = re.compile(r'\b(?:est|et|significat|quod|cum|qui|que|sunt|non|Domine|autem|ad|hominem|habentem|neque)\b')
ENGL = re.compile(r'\b(?:the|and|of|is|that|he|shall|to|be)\b', re.I)


def latin_opening(s):
    la, en = len(LATIN.findall(s)), len(ENGL.findall(s))
    return len(s.split()) >= 6 and la >= 2 and en * 4 <= la


def block_filter(el, div):
    txt = ac.strip_pilcrow(ac.inline(el))
    if ac.tag(el) in ('p', 'ab') and len(txt.split()) <= 25:
        # closing formulas and announcements of the next section at the end of a division
        if re.match(r'^(?:Thus|Here) endeth\b', txt):
            return True
        if re.match(r'^And here ?after foloweth\b', txt):
            return True
    return False


def main():
    root = ac.load_tei(SRC)
    text = root.find(ac.NS + 'text')
    tops = [d for part in text for d in part if ac.tag(d).startswith('div')]
    seen = {}
    for i, d in enumerate(tops):
        for anc in d.iter():
            for c in anc:
                if ac.tag(c).startswith('div'):
                    div_parent[id(c)] = f"{anc.get('type', '')}|{anc.get('n', '')}"
        if i in KEEP:
            exp, how = KEEP[i]
            h = ac.strip_pilcrow(head_text(d))
            assert h.startswith(exp), (i, h[:60])
            TOP[id(d)] = how
            t, n = d.get('type', ''), d.get('n', '')
            key = f'chapter {n}' if t == 'chapter' else t.replace('_', ' ')
            seen[key] = seen.get(key, 0) + 1
            GROUP[id(d)] = key + (f' ({seen[key]})' if seen[key] > 1 else '')
    w = ac.Walker(kind, lambda h, d: ac.split_chapnum_en(h), group_id=group_id, block_filter=block_filter)
    kept_heads, left_out = [], []
    for i, d in enumerate(tops):
        if i in KEEP:
            kept_heads.append(f"{i}:{ac.strip_pilcrow(head_text(d))[:40]}")
            w.walk(d)
        else:
            left_out.append(f"{i}:{d.get('type')}|{d.get('n')}|{ac.strip_pilcrow(head_text(d))[:40]}")
    # an opening Latin quotation (psalm verse, Latin planet description) goes to heading_verse
    for e in w.entries:
        if len(e['subentries']) > 1 and latin_opening(e['subentries'][0]):
            e['heading_verse'] = e['subentries'].pop(0)
    for x in w.warn:
        print('WARN', x)
    print('dropped divs:', *w.dropped, sep='\n  ')
    print('dropped blocks:', *w.dropped_blocks, sep='\n  ')
    print('left out top-level:', *left_out, sep='\n  ')
    meta = {
        'work_id': WORK, 'family_id': 'kalender_bergiers',
        'title': 'The Kalender of Shepherdes (astrological and calendrical divisions only)',
        'author': 'anonymous; English version of the Compost et kalendrier des bergiers', 'language': 'en',
        'date': '1570',
        'genre': 'ASTRO', 'subtype': 'calendar',
        'genre_basis': 'catalogue subject: calendars, astrology, almanacs (miscellany; astro subset)',
        'source': 'external/phase800_corpora/tcp_A12110/A12110.xml  (EEBO-TCP A12110; STC 22423; CC0)',
        'licence_class': 'open',
        'entry_level': 'chapter; sign, star, planet, month, season and headed part inside chapters',
        'break_basis': 'printer', 'subentry_basis': 'printer',
        'removed': (
            'LEFT OUT (not astrological or calendrical): title page; illustration; prologue; table of contents; '
            '"Addycions"; the plowman poem; the author\'s prologue; the master shepherd\'s prologue (own text of '
            'chapter 2: the four seasons as ages, labelled a prologue); chapters 7-8 (trees of vices, pains of '
            'hell); 9-21 and the unnumbered divisions among them (Pater noster, Ave Maria, Creed, commandments, '
            'man in the ship, field of virtues, ballads, song of death, commandments of the devil, the pale horse, '
            'estates); the second chapter 12 (trees of vices and virtues); the second chapter 14 (bones, veins, '
            'phlebotomy); 25-26 (signs of health and illness); 28 (things good and evil for the body); 30 '
            '(governance of health); the physiognomy introduction and chapters 41-42 (complexions, judgements of '
            'the body); 47-49 and 51 (snail, passion meditations, dead man, horn); 54 (Christian nations); 55 '
            '(proverbs); colophon. '
            'REMOVED INSIDE KEPT DIVISIONS: the Cisiojanus syllable lines for each month (a mnemonic chart); the '
            'calendar page with its figure instructions and Latin verses on the signs and planets (its English '
            '"declaration" is kept) and its January verse; the twelve calendar month pages of chapter 3 (Latin '
            'regimen verses and day numbers; the table of movable feasts); the twelve Latin moon-in-sign verses, '
            'the Latin eclogue and the Latin poem on the signs and seasons in chapter 6; the part of chapter 44 '
            'whose heads are figure labels over an unrelated Latin verse; the Latin epitaph of the thunder stone; '
            'all figures with their labels and captions (including the Latin descriptions of the planets\' '
            'figures and the caption of the night-quadrant figure); tables; closing formulas ("Thus endeth ...") '
            'and one announcement of the next section; page breaks; TCP hyphen/word-break markers joined; '
            'superscripts rejoined'),
        'notes': (
            'break check (entry: chapter and the printer\'s divisions inside chapters): 20/20 correct, seed 800 '
            '(each sampled start is a printer head in the TCP transcription). '
            'KEPT divisions (TCP body order): the shepherds\' question on the stars; chapter 2 parts: twelve ages '
            'as twelve months with the computus, an ingenious practise (computus), feast days on the hand, the '
            'poem of the twelve months, the declaration of the Latin (signs over the body, natures of the months); '
            'chapter 3: the three computus figure explanations (letter tabular, golden number and dominical '
            'letter, Easter); chapter 6 (eclipses, English text only); 22 (signs ruling the body); 23 (nature of '
            'the twelve signs); 34 (planets ruling the body); 27 with its four seasons; 29 (elements and '
            'complexions by hour); 31 (astrology introduction); 32; 33; the second 33 with its two circle parts; '
            '35; 36; 37 with its two parts; 38 (pole star) with the twelve fixed stars; 39 (houses); the second '
            '39 (signs for journeys); 40 (planetary hours, with its example and verse) with the seven planets; 43 '
            '(night quadrant); 44 (impressions in the air, the two headed parts and the thunder stone); 45; 46 '
            'with the twelve months; 52 (fortunes under the signs); 53 with the twelve signs. '
            'Two levels: entries are chapters and the printer\'s headed divisions inside them (signs, stars, '
            'planets, months, seasons, parts); group = the chapter ("chapter 38", "chapter 33 (2)" for a repeated '
            'TCP chapter number; chapter 2 and 3 group their parts). Chapters 2, 3 and 46 have no kept own text; '
            'their heads survive only as groups. '
            'Headings: heading_label holds the chapter-number formula; heading holds the printer\'s head, often a '
            'sentence; chapter 23\'s head includes the line on Aries as printed. Chapter 31 opens with a Latin '
            'psalm verse, stored in heading_verse. '
            'Content flags: e0005 is a verse poem (one stanza per month as sub-entries); chapter 40\'s last '
            'sub-entry is an English verse prologue to the planets; e0002-e0004 contain Latin computus mnemonic '
            'verses and syllable strings inside English paragraphs (kept). Chapter 23 prints each sign\'s bleeding '
            'line and its description as separate paragraphs (26 sub-entries). '
            'Gaps (TCP <gap>, whole file): 589 illegible-letter gaps rendered as nothing (those words lack '
            'letters), 49 illegible words and 11 illegible spans rendered as word breaks; about half fall in the '
            'kept divisions, so some words are incomplete. '
            'Dependence: the same French Compost et kalendrier des bergiers as the Compost of Ptholomeus; the '
            'astrology chapters (spheres, circles, earth, fixed stars, houses, planets, the twelve-sign '
            'nativities) are often word for word the Compost text; family kalender_bergiers as in the spec.'),
    }
    return meta, w


if __name__ == '__main__':
    meta, w = main()
    ac.write(ac.clean_path(WORK), meta, w.entries)
