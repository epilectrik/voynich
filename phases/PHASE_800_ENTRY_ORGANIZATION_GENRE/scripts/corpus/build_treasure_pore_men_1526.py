# -*- coding: utf-8 -*-
"""PHASE_800 corpus builder: The Treasure of pore men (London 1526; EEBO-TCP A13897).

Usage: python -I build_treasure_pore_men_1526.py <A13897.xml> <out.json>

Regex parse of the TCP TEI (no XML parser, no DTD). Front matter (title page, table) is skipped.
In <body>: each <div type="part"> is a body-region chapter ('Here foloweth ... medycynes for ...'), whose
<head> is the chapter heading and whose own <p> is the chapter's first recipe; each <div type="subpart">
is a further recipe with its own <head> ('For the Dropsye.'). Entry = recipe; group = chapter.
TCP markup: EOLhyphen / EOLunhyphen glyphs joined; superscripts rejoined (y<sup>e</sup> -> ye); the
abbreviation stroke kept as the combining macron it encodes; illegible letters (<gap>) kept as TCP's '•';
page breaks dropped; drop-cap initials rejoined (THe -> The).
"""
import html
import json
import re
import sys

TOK = re.compile(r'<div type="(part|subpart)">|<head>(.*?)</head>|<p>(.*?)</p>|<l>(.*?)</l>|<trailer>(.*?)</trailer>',
                 re.S)


def clean(frag):
    frag = re.sub(r'<g ref="char:EOL(?:un)?hyphen"/>\s*(?:<pb[^>]*/>\s*)?', '', frag)
    frag = re.sub(r'<pb[^>]*/>', ' ', frag)
    frag = re.sub(r'<gap[^>]*>.*?</gap>', '•', frag, flags=re.S)
    frag = re.sub(r'<hi rend="sup">(.*?)</hi>', r'\1', frag, flags=re.S)
    frag = re.sub(r'<g ref="char:[^"]*">(.*?)</g>', r'\1', frag, flags=re.S)
    frag = re.sub(r'<[^>]+>', '', frag)
    t = html.unescape(frag)
    t = re.sub(r'\s+', ' ', t).strip()
    t = re.sub(r'\s+([/.,:;])', r' \1', t)
    return t


def strip_mark(t):
    t = t.replace('¶', ' ')
    t = re.sub(r'\s+', ' ', t).strip()
    # drop-cap initial set as two capitals: 'THe fyrst water' -> 'The fyrst water'
    t = re.sub(r'^([A-Z])([A-Z]+)(?=[a-z])', lambda m: m.group(1) + m.group(2).lower(), t)
    return t


def main():
    src, outp = sys.argv[1], sys.argv[2]
    s = open(src, encoding='utf-8').read()
    body = s[s.index('<body>'):s.index('</body>')]
    recs, groups = [], []
    pending = None           # 'part' or 'subpart' awaiting its head
    for m in TOK.finditer(body):
        if m.group(1):
            pending = m.group(1)
            continue
        if m.group(2) is not None:
            head = strip_mark(clean(m.group(2))).rstrip('.').strip()
            if pending == 'part':
                gid = f'g{len(groups) + 1:02d}'
                groups.append((gid, head))
                recs.append({'head': head, 'group': gid, 'subs': [], 'chapter_first': True})
            else:
                recs.append({'head': head, 'group': groups[-1][0], 'subs': [], 'chapter_first': False})
            pending = None
            continue
        if m.group(3) is not None:
            recs[-1]['subs'].append(strip_mark(clean(m.group(3))))
        elif m.group(4) is not None:
            line = strip_mark(clean(m.group(4))).rstrip(' /').strip()
            if recs[-1].get('_verse'):
                recs[-1]['subs'][-1] += ' / ' + line
            else:
                recs[-1]['subs'].append(line)
                recs[-1]['_verse'] = True
    # a chapter head followed directly by a subpart (no text of its own) is not a recipe
    out, dropped_heads = [], []
    gtitle = dict(groups)
    for r in recs:
        subs = [x for x in r['subs'] if x.strip()]
        if not subs:
            dropped_heads.append(r['head'])
            continue
        out.append(r | {'subs': subs})
    entries = []
    book_title = re.compile(r'^The boke of Medycynes\.\s*')
    for i, r in enumerate(out, 1):
        head = book_title.sub('', r['head'])
        gname = book_title.sub('', gtitle[r['group']])
        entries.append({'id': f'e{i:04d}', 'heading': head, 'heading_label': '', 'heading_verse': '',
                        'group': f"{r['group']}: {gname}", 'heading_basis': 'original',
                        'break_attested': True, 'subentries': r['subs']})
    doc = {
        'work_id': 'treasure_pore_men_1526',
        'family_id': 'brunschwig_thesaurus',
        'title': 'Here begynneth a newe boke of medecynes intytulyd or callyd the Treasure of pore men',
        'author': 'anonymous (English Thesaurus pauperum tradition)',
        'language': 'en',
        'date': '1526',
        'genre': 'RECIPE',
        'genre_basis': 'catalogue subject: medicine, popular; remedies by ailment, head to foot',
        'source': 'external/phase800_corpora/treasure_pore_men_1526/A13897.xml (EEBO-TCP A13897, STC 24199; CC0)',
        'licence_class': 'open',
        'entry_level': 'recipe',
        'break_basis': 'printer',
        'subentry_basis': 'printer',
        'entries': entries,
        'removed': ('TEI header; title page and woodcut; the table of the boke (front, with its Finis); the book title '
                    '"The boke of Medycynes." before the first recipe heading; the closing FINIS; page breaks; '
                    'paragraph marks ¶; TCP glyph markup (line-end hyphens joined, superscripts rejoined). '
                    f'Chapter heads without text of their own: {len(dropped_heads)}.'),
        'notes': NOTES.format(n=len(entries), g=len(groups)),
    }
    json.dump(doc, open(outp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('recipes', len(entries), 'groups', len(groups), 'dropped heads', dropped_heads)


NOTES = (
    'Entries: {n} recipes in {g} chapters (group = "gNN: chapter heading"); the chapters run by body region, head to '
    'foot, with a few general groups (waters, fevers, pestilence). Each chapter heading ("Here foloweth good '
    'medycynes for ... and fyrste for ...") is the heading of the chapter\'s first recipe (as the spec asks) and '
    'is also the group title; later recipes carry their own printed heads ("Another for the same", "For the '
    'Dropsye"). Breaks are the printer\'s (TCP div/head). Subentries: the recipe paragraph; where a recipe ends with '
    'a Latin mnemonic verse (Uersus ...) the verse lines are a second subentry. 211 illegible letters are kept as TCP '
    '"•" (inside words they split the word for a letters-only tokenizer). Abbreviation strokes kept as the combining '
    'macron (U+0304) on the letter, as TCP encodes them; nothing expanded. Family brunschwig_thesaurus (Thesaurus '
    'pauperum tradition) per the spec table. The ear chapter (g04) has no recipe text under its own heading, so its '
    'first recipe keeps its own head ("A treue medycyne for defnesse of eeres") and the chapter heading is only in '
    'group. Chapter division is TCP\'s (div type=part): the eye remedies sit inside g02 (the waters of Hippocrates) '
    'in TCP; whether the print sets "For the clerenesse and the syght of the eyes" as a chapter head could not be '
    'checked against the page images. Five recipes repeat their head in their first words ("The thyrde water. The '
    'thyrde water is as foloweth"): source wording (validator WARN). break check (recipe): 20/20 correct, seed 800. '
    'break check (group = chapter): 20/20 correct, seed 800 (of 22 chapter breaks).')


if __name__ == '__main__':
    main()
