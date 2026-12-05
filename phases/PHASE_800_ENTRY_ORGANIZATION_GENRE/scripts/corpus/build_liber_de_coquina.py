# -*- coding: utf-8 -*-
"""PHASE_800 corpus builder: Liber de coquina (Latin, early 14th c.; Mulon 1971, digitised by T. Gloning 2002).

Usage: python -I build_liber_de_coquina.py <mul2-lib.htm> <out.json>

The page is parsed with regular expressions only (no HTML parser, nothing from the download is executed).
Structure: <h3> part numerals I-V; <p> paragraphs; a recipe paragraph opens with Mulon's number
'N. -- ' (also 'N bis. -- ', '33. De ...'); unnumbered paragraphs continue the recipe before them.
Entry = numbered recipe; subentries = its paragraphs; heading = the rubric before ' : ' when the
recipe opens with one ('De caulibus', 'Aliter'); heading_label = Mulon's number; group = part numeral.
"""
import html
import json
import re
import sys

NUM = re.compile(r'^(\d+(?:\s+(?:bis|ter|quater))?)\.\s*(?:--\s*)?(.*)$', re.S)
RUBRIC = re.compile(r'^([^:]{1,90}?)\s+:\s+(.*)$', re.S)


def text_of(frag):
    frag = re.sub(r'<sup>(.*?)</sup>', r'\1', frag, flags=re.S)      # superscript letters rejoined: 3<sup>a</sup>
    frag = re.sub(r'\[\s*<i>\s*sic\s*</i>\s*\]', ' ', frag)           # editor's [sic]
    frag = re.sub(r'<br\s*/?>', ' ', frag)
    frag = re.sub(r'<[^>]+>', '', frag)
    t = html.unescape(frag)
    t = re.sub(r'<<\d+>>', ' ', t)                                     # Mulon page numbers
    t = re.sub(r'\(\?\)', ' ', t)                                      # editor's query mark
    return re.sub(r'\s+', ' ', t).strip()


def main():
    src, outp = sys.argv[1], sys.argv[2]
    s = open(src, encoding='utf-8', errors='replace').read()
    hdr = re.search(r'<blockquote>(.*?)</blockquote>', s, re.S)
    header = text_of(hdr.group(1)) if hdr else ''
    a = s.index('<h2>LIBER DE COQUINA</h2>')
    b = s.index('<hr', a)
    body = s[a:b]
    parts = re.split(r'(<h[23]>.*?</h[23]>|<p>|</p>)', body, flags=re.S)
    entries, group, removed_intro, n_cont = [], '', [], 0
    pending_intro = True
    for t in parts:
        if not t or not t.strip() or t in ('<p>', '</p>'):
            continue
        m = re.match(r'<h3>(.*?)</h3>', t, re.S)
        if m:
            group = text_of(m.group(1))
            pending_intro = True
            continue
        if t.startswith('<h2'):
            continue
        txt = text_of(t)
        if not txt:
            continue
        mn = NUM.match(txt)
        if mn:
            pending_intro = False
            label, rest = mn.group(1) + '.', mn.group(2).strip()
            heading = ''
            mr = RUBRIC.match(rest)
            if mr and len(mr.group(1).split()) <= 12:
                heading, rest = mr.group(1).strip(), mr.group(2).strip()
            entries.append({'label': label, 'heading': heading, 'group': group, 'subs': [rest]})
        elif pending_intro or not entries:
            removed_intro.append(f'[{group or "incipit"}] ' + txt[:60])
        else:
            entries[-1]['subs'].append(txt)
            n_cont += 1
    out = []
    for i, e in enumerate(entries, 1):
        subs = [x for x in e['subs'] if x.strip()]
        out.append({'id': f'e{i:04d}', 'heading': e['heading'], 'heading_label': e['label'],
                    'heading_verse': '', 'group': e['group'],
                    'heading_basis': 'original' if e['heading'] else 'none',
                    'break_attested': bool(e['heading']), 'subentries': subs})
    doc = {
        'work_id': 'liber_de_coquina',
        'family_id': 'liber_de_coquina',
        'title': 'Liber de coquina ubi diuersitates ciborum docentur',
        'author': 'anonymous',
        'language': 'la',
        'date': 'early 14th c.',
        'genre': 'RECIPE',
        'genre_basis': 'catalogue subject: cookery book (one recipe per paragraph group)',
        'source': ('external/phase800_corpora/liber_de_coquina/mul2-lib.htm (uni-giessen.de/gloning/tx/mul2-lib.htm). '
                   'Header of the digital version, kept as required: ' + header),
        'licence_class': 'research_only',
        'entry_level': 'recipe',
        'break_basis': 'editor',
        'subentry_basis': 'editor',
        'entries': out,
        'removed': ('site navigation and page furniture; the incipit rubric (Incipit liber de coquina ... Et primo de '
                    'caulis albis) and the part introductions before the first numbered recipe of a part: '
                    + ' | '.join(removed_intro) + '; Mulon page numbers <<NNN>>; the editor\'s [sic] and (?) marks; '
                    'superscripts rejoined (3a, 4o).'),
        'notes': NOTES.format(n=len(out), c=n_cont),
    }
    json.dump(doc, open(outp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('entries', len(out), 'continuation paragraphs', n_cont, 'intro removed', len(removed_intro))


NOTES = (
    'Terms of the digital version: scholarly, private and non-profit use only; the header must be kept (it is kept '
    'in source). Entries: {n} recipes as numbered by Mulon per part (I-V), including the editor\'s 17 bis / 17 ter; '
    'numbering is editorial (break_basis editor). heading = the recipe\'s rubric before " : " where it has one '
    '("De caulibus", "Aliter", "Item, aliter", "Pisa pilata sic prepara"); such recipes count as break_attested '
    '(the rubric marks the start); recipes opening straight into the text ("Si uis caulles albos ...") have no '
    'heading and break_attested false. Rubric detection is by the colon only: a few colon phrases are incipits '
    'rather than titles. heading_label = Mulon\'s number. group = part numeral I-V (5 parts; the group level has '
    'fewer than 20 units). Subentries = the edition\'s paragraphs ({c} unnumbered paragraphs attached to the recipe '
    'before them; paragraphing is the editor\'s). No apparatus in the digital version (Gloning omitted it). '
    '"Item" opening a recipe (6 entries) is the text\'s own connective and is kept; the edge numerals 4 and 8 are '
    'quantities in the text (".4. dies"). Five recipes repeat their rubric as their opening words ("Pro grua assata '
    ': pro grua assata, accipe ..."): source wording (validator WARN). Some numbered items are variants of the '
    'recipe before them ("In diebus ieiunii fiat cum oleo ...", "Idem potest fieri cum carnibus cerui ..."); they '
    'are kept as the edition numbers them. break check (recipe): 20/20 correct against the edition\'s numbered '
    'paragraphs, seed 800. break check (group = part): 4/4 part breaks correct (all there are). Family: none found '
    '(the text shares recipe types with the Italian cookery tradition, not checked further).')


if __name__ == '__main__':
    main()
