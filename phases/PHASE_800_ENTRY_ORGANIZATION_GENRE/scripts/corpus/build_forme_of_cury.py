# -*- coding: utf-8 -*-
"""PHASE_800 corpus builder: The Forme of Cury (Middle English, c. 1390; Pegge 1780, Project Gutenberg #8102).

Usage: python -I build_forme_of_cury.py <pg8102.txt> <out.json>

Only the roll itself (recipes I to XX.IX.XVI) is used; Pegge's preface, the roll's proem, the
'Ancient Cookery' manuscript that follows, the index and glossary are left out.
A recipe starts at a title line (after a blank line) that ends in the roll's number ('DREPEE [1]. XIX.',
'NOTA. XX.II. XV.', 'Mawmenee [1]. XX.'); some titles run straight into the text ('PUR FAIT YPOCRAS [1].
XX.IX. XI. Treys Unces ...'). The body runs to Pegge's first footnote line ('[1] ...'); footnotes and their
indented continuations are dropped up to the next title. Inline footnote markers '[n]' are removed.
"""
import json
import re
import sys

LABEL = r'(?:(?:XX\.\s*[IVX]+|C)\.?\s*(?:[IVXL]+\.?)?|[IVXL]+\.)'
HEAD = re.compile(r'^(?P<title>[A-ZÞȜ][^\[]*?(?:\s*\[\d+\])?(?:[^a-z\[]*?(?:\s*\[\d+\])?)*?)[.,]?\s+'
                  r'(?P<num>' + LABEL + r')\s*(?P<rest>[A-ZÞ][a-zþ].*)?$')
FOOT = re.compile(r'^\[\d+\]')


def is_head(line):
    m = HEAD.match(line)
    if not m:
        return None
    title = re.sub(r'\s*\[\d+\]', '', m.group('title')).strip().rstrip('.,').strip()
    words = title.split()
    if not words or len(words) > 12:
        return None
    # titles are in capitals, except one ('Mawmenee'); text lines never end in a roll number
    if sum(w.isupper() for w in words) == 0 and len(words) > 2:
        return None
    return title, re.sub(r'\s+', ' ', m.group('num')).strip(), (m.group('rest') or '').strip()


def join(lines):
    out = ''
    for l in lines:
        l = l.strip()
        if not l:
            continue
        if out.endswith('-') and not out.endswith(' -'):
            out = out[:-1] + l
        else:
            out = (out + ' ' + l) if out else l
    out = re.sub(r'\s*\[\d+\]', '', out)          # Pegge's footnote markers
    return re.sub(r'\s{2,}', ' ', out).strip()


def main():
    src, outp = sys.argv[1], sys.argv[2]
    L = open(src, encoding='utf-8').read().splitlines()
    a = next(i for i, l in enumerate(L) if l.startswith('FOR TO MAKE GRONDEN BENES'))
    b = next(i for i, l in enumerate(L) if re.match(r'^\[1\]XPLICIT', l))
    ents, cur, state = [], None, None
    for i in range(a, b):
        l = L[i]
        prev_blank = i == a or not L[i - 1].strip()
        h = is_head(l) if (prev_blank and l[:1].strip() and not FOOT.match(l)) else None
        if h:
            cur = {'title': h[0], 'num': h[1], 'paras': [[h[2]]] if h[2] else [[]]}
            ents.append(cur)
            state = 'body'
            continue
        if cur is None:
            continue
        if FOOT.match(l) and prev_blank:
            # Pegge's notes start after a blank line; a text line can also begin with a marker ('[3]. clowes')
            state = 'foot'
            continue
        if state == 'foot':
            continue
        if not l.strip():
            if cur['paras'][-1]:
                cur['paras'].append([])
            continue
        cur['paras'][-1].append(l)
    out = []
    for i, e in enumerate(ents, 1):
        subs = []
        for p in e['paras']:
            t = join(p)
            if not t:
                continue
            if subs and t[:1].islower():      # a blank line inside a sentence (run-in title lines)
                subs[-1] += ' ' + t
            else:
                subs.append(t)
        out.append({'id': f'e{i:04d}', 'heading': e['title'], 'heading_label': e['num'], 'heading_verse': '',
                    'group': '', 'heading_basis': 'original', 'break_attested': True, 'subentries': subs})
    doc = {
        'work_id': 'forme_of_cury',
        'family_id': 'forme_of_cury',
        'title': 'The Forme of Cury (roll of the master cooks of Richard II)',
        'author': 'anonymous (master cooks of Richard II)',
        'language': 'enm',
        'date': 'c. 1390',
        'genre': 'RECIPE',
        'genre_basis': 'catalogue subject: cookery roll (one recipe per titled item)',
        'source': ('external/phase800_corpora/forme_of_cury/pg8102.txt (Project Gutenberg #8102: S. Pegge, The Forme of '
                   'Cury, London 1780)'),
        'licence_class': 'open',
        'entry_level': 'recipe',
        'break_basis': 'author',
        'subentry_basis': 'editor',
        'entries': out,
        'removed': ('Gutenberg header and licence; Pegge\'s title, preface, contents and notes; the roll\'s proem '
                    '(This forme of cury was compiled ...) and its notes; the roll\'s explicit and the memorandum at the end '
                    'of the roll; the second manuscript "Ancient Cookery, A.D. 1381" (Pegge\'s own MS) with its own '
                    'explicits; the index and glossary; Pegge\'s footnotes after each recipe and the inline markers [n]; '
                    'the roll\'s recipe numbers moved from the title to heading_label.'),
        'notes': NOTES.format(n=len(out)),
    }
    json.dump(doc, open(outp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('entries', len(out))


NOTES = (
    'Entries: {n} recipes of the roll, numbered I to XX.IX.XVI in the roll\'s own score notation (heading_label as '
    'printed, e.g. "XX.II. VI." = 46); number XX.II.II (42) is missing in the roll (Pegge\'s note), and 188 is '
    'printed with the label of 187 (XX.IX. VII.). Two items titled NOTA are numbered items of the roll and kept. '
    'Headings are the roll\'s titles as Pegge prints them (capitals), with Pegge\'s note markers removed. Subentries '
    '= Pegge\'s paragraphs (mostly one per recipe). Spelling as printed by Pegge (þ, z for yogh). Some titles run on '
    'into the recipe (PUR FAIT YPOCRAS ... Treys Unces ...); the title is split off. "&c." at recipe ends is the '
    'roll\'s own (edge token c). break check (recipe): 20/20 correct, seed 800. No group level. Family: none found; '
    'the "Ancient Cookery" manuscript printed after the roll (Pegge\'s MS) is a separate text and is not used.')


if __name__ == '__main__':
    main()
