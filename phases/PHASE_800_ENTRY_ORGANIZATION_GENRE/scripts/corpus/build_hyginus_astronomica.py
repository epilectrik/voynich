# -*- coding: utf-8 -*-
"""PHASE_800 corpus: Hyginus, De astronomia I-IV (The Latin Library) -> cleaned entries. Regex only (untrusted HTML).

Entries: chapters, at the bold "XXII. GEMINI." markers that open a paragraph; heading = the caption words
("GEMINI"), heading_label = the numeral ("XXII."). Group = the book. Sub-entries: the web paragraphs.
Removed: the dedication of Book I and the transitional proem of Book II (text before chapter I); transliterated
Greek quotations (italics); page head, navigation.
Run: python -I build_hyginus_astronomica.py
"""
import html
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import astro_common as ac  # noqa: E402

WORK = 'hyginus_astronomica'
BOOKS = [('1', 'I'), ('2', 'II'), ('3', 'III'), ('4', 'IV')]
MARK = re.compile(r'^\s*<b>(.*?)</b>', re.I | re.S)
NUM = re.compile(r'^([IVXLC]+\.)?\s*(.*?)\.?\s*$')


EDMARKS = {'supplied': 0, 'deleted': 0, 'lacuna/crux': 0}


def plain(s):
    s = re.sub(r'<br\s*/?>', ' ', s, flags=re.I)
    s = re.sub(r'<[^>]+>', ' ', s)
    s = html.unescape(s)
    # editorial marks in the text: <supplied>, [deleted] (and one stray [110]), lacuna asterisks, cruces (+)
    EDMARKS['supplied'] += len(re.findall(r'<[^<>]{1,40}>', s))
    s = re.sub(r'<[^<>]{1,40}>', '', s)
    EDMARKS['deleted'] += len(re.findall(r'\[[^\[\]]{1,40}\]', s))
    s = re.sub(r'\[[^\[\]]{1,40}\]', ' ', s)
    EDMARKS['lacuna/crux'] += len(re.findall(r'\*+\??|(?<!\w)\+', s))
    s = re.sub(r'\*+\??|(?<!\w)\+', ' ', s)
    s = re.sub(r'\s+([.,;:])', r'\1', s)
    return re.sub(r'\s+', ' ', s).strip()


def main():
    entries, removed_pre, greek, runin = [], [], 0, []
    for fn, rom in BOOKS:
        raw = open(ac.raw_path('hyginus_astronomica', f'hyginus{fn}.shtml'), encoding='utf-8', errors='replace').read()
        borders = [m.end() for m in re.finditer(r'<p class=border>\s*</p>', raw, re.I)]
        body = raw[borders[0]:raw.lower().index('<p class=border>', borders[0])]
        greek += len(re.findall(r'<i>', body, re.I))
        body = re.sub(r'<i>.*?</i>', ' ', body, flags=re.S | re.I)      # transliterated Greek quotations
        paras = re.findall(r'<p\b[^>]*>(.*?)(?=<p\b|\Z)', body, flags=re.S | re.I)
        cur = None
        for p in paras:
            m = MARK.match(p)
            if m:
                cap = plain(m.group(1))
                n = NUM.match(cap)
                label, heading = (n.group(1) or ''), n.group(2).strip()
                text = plain(p[m.end():])
                if heading and not cap.endswith('.'):
                    # run-in caption ("X. ANDROMEDA proxime Cassiepiam ..."): the word is the sentence's first
                    # word, so it stays in the text and is not repeated as a heading
                    text = heading + ('' if text.startswith(',') else ' ') + text
                    heading = ''
                    runin.append(f'{rom}.{label}')
                cur = ac.entry(0, heading, label, False, [], group=f'Book {rom}',
                               heading_basis='editorial' if heading else 'none')
                entries.append(cur)
            else:
                text = plain(p)
            if not re.search(r'[^\W\d_]', text):
                continue
            if cur is None:
                removed_pre.append(f'Book {rom}: {text[:50]}')
                continue
            cur['subentries'].append(text)
    for e in entries:
        if not e['subentries']:
            raise SystemExit(f'empty chapter {e}')
    print('removed before chapter I:', *removed_pre, sep='\n  ')
    print('greek italics removed:', greek)
    print('run-in captions:', len(runin), runin)
    print('editorial marks removed:', EDMARKS)
    meta = {
        'work_id': WORK, 'family_id': WORK,
        'title': 'De astronomia, Books I-IV',
        'author': 'Hyginus (Gaius Iulius Hyginus, attributed)', 'language': 'la',
        'date': '1st c. BC - 2nd c. AD',
        'genre': 'ASTRO', 'subtype': 'astrological_treatise',
        'genre_basis': 'catalogue subject: astronomy, constellation myths, star catalogue',
        'source': ('external/phase800_corpora/hyginus_astronomica/hyginus1.shtml ... hyginus4.shtml  (The Latin '
                   'Library; public-domain text, no licence stated; edition not named on the pages)'),
        'licence_class': 'open',
        'entry_level': 'chapter (one constellation per chapter in Books II-III)',
        'break_basis': 'editor', 'subentry_basis': 'editor',
        'removed': ('Book I dedication (three paragraphs before chapter I); Book II transitional proem (one '
                    'paragraph before chapter I); transliterated Greek quotations in italics (3 lines, from '
                    'Aratus; the Latin verse quotation that follows one of them is kept); editorial marks: 2 '
                    'supplements in angle brackets, 2 bracketed deletions (one is a stray "[110]"), lacuna asterisks '
                    'and one crux; page heads; borders; navigation table'),
        'notes': (
            'break check (entry: chapter): 20/20 correct, seed 800 (each sampled start is a bold chapter marker '
            'in the source at a change of constellation or topic). '
            'Entries: Book I 9 chapters (cosmography), Book II 43 (one constellation myth each, then planets and '
            'the Milky Way), Book III 39 (star catalogue, one constellation each, formulaic and ending with the '
            'star total, e.g. "Omnino est stellarum XIII"), Book IV 19 (circles, day and night, planets); group = '
            'the book. Books II and III treat the same constellations in two different kinds of entry. '
            'Headings: the numerals and capitalised captions are the modern edition\'s (the page names no '
            'edition), so break_basis is editor, break_attested is false throughout and captions have '
            'heading_basis editorial. heading_label keeps the numeral as printed, including the source\'s slips '
            '(two "XVII." and two "XLII." in Book II, "XXXIII." for XXXVIII in Book III). 32 captions are run-in: '
            'printed without a full stop, the capitalised word is the subject of the first sentence ("ANDROMEDA '
            'proxime Cassiepiam ...", "CORONAM ..."); these words stay in the text and heading is empty, so only '
            '54 entries have a heading. Chapters without a caption (most of Books I and IV) have heading empty. '
            'Sub-entries are the web paragraphs (editorial); most chapters have one. '
            'Validator: "caput" at entry edges and one "chapter number" hit are the Latin word for the head of '
            'a constellation ("supra caput III"), not residue. Final numerals in Book III are star totals. '
            'Dependence: none within this set; family_id = work_id.'),
    }
    return meta, entries


if __name__ == '__main__':
    meta, entries = main()
    ac.write(ac.clean_path(WORK), meta, entries)
