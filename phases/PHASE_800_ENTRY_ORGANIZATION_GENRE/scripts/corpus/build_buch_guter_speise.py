# -*- coding: utf-8 -*-
"""PHASE_800 corpus builder: Das Buch von guter Speise (Middle High German, c. 1350; Hajek 1958, Gloning 1994-2001).

Usage: python -I build_buch_guter_speise.py <bvgs.htm> <out.json>

Regex parse of the Gloning page. Each line carries a reference '|N:k|' (recipe N, line k); '|Vsp:k|' is the
verse prologue (skipped), '|End:1|' the explicit (removed). Line 1 of a recipe is its title (heading);
lines 2.. are the recipe text, one subentry. Superscript letters (u with o above, written u<sup>o</sup>)
are rejoined to the letter ('uo'), as in Gloning's own plain form.
"""
import html
import json
import re
import sys

REF = re.compile(r'^\|([^|:]+):(\d+)\|\s*(.*)$')


def text_of(frag):
    frag = re.sub(r'<sup>\s*(?:<small>)?(.*?)(?:</small>)?\s*</sup>', r'\1', frag, flags=re.S)
    frag = re.sub(r'<[^>]+>', '', frag)
    return re.sub(r'\s+', ' ', html.unescape(frag)).strip()


def main():
    src, outp = sys.argv[1], sys.argv[2]
    s = open(src, encoding='utf-8', errors='replace').read()
    hdr = re.search(r'<blockquote>(.*?)</blockquote>', s, re.S)
    header = text_of(hdr.group(1)) if hdr else ''
    a = s.index('</blockquote>')
    b = s.index('</section>', a)
    body = s[a:b]
    # one logical line per <br /> (the page wraps long lines inside a reference line)
    lines = [text_of(x) for x in re.split(r'<br\s*/?>|</?p>', body)]
    recs, order, skipped = {}, [], []
    for ln in lines:
        m = REF.match(ln)
        if not m:
            if ln.strip():
                skipped.append(ln[:40])
            continue
        key, k, t = m.group(1), int(m.group(2)), m.group(3).strip()
        if not key.isdigit():
            skipped.append(f'|{key}:{k}| ' + t[:40])
            continue
        n = int(key)
        if n not in recs:
            recs[n] = []
            order.append(n)
        recs[n].append((k, t))
    out = []
    for i, n in enumerate(order, 1):
        ls = [t for k, t in sorted(recs[n])]
        head, rest = ls[0], ' '.join(ls[1:]).strip()
        if not rest:            # a one-line recipe: no separate title
            head, rest = '', ls[0]
        out.append({'id': f'e{i:04d}', 'heading': head.rstrip('.').strip(), 'heading_label': f'{n}.',
                    'heading_verse': '', 'group': '', 'heading_basis': 'original' if head else 'none',
                    'break_attested': True, 'subentries': [rest]})
    assert order == sorted(order), 'recipe numbers out of order'
    doc = {
        'work_id': 'buch_guter_speise',
        'family_id': 'buch_guter_speise',
        'title': 'Daz buoch von guoter spise (Würzburg-Munich manuscript)',
        'author': 'anonymous (Würzburg, Michael de Leone\'s Hausbuch)',
        'language': 'gmh',
        'date': 'c. 1350',
        'genre': 'RECIPE',
        'genre_basis': 'catalogue subject: cookery book (one recipe per titled item)',
        'source': ('external/phase800_corpora/buch_guter_speise/bvgs.htm (uni-giessen.de/gloning/tx/bvgs.htm). Header of '
                   'the digital version: ' + header),
        'licence_class': 'research_only',
        'entry_level': 'recipe',
        'break_basis': 'author',
        'subentry_basis': 'none',
        'entries': out,
        'removed': ('site navigation; the digital edition header (kept in source); the rhymed prologue |Vsp:1-22| '
                    '(Diz buoch sagt von guoter spise ...); the explicit |End:1| (Hie get vz die lere von der kocherie); '
                    'Gloning\'s line references |N:k|; superscript markup rejoined (u<sup>o</sup> -> uo). '
                    f'Unreferenced residue skipped: {len([x for x in skipped if not x.startswith("|")])} lines.'),
        'notes': NOTES.format(n=len(out)),
    }
    json.dump(doc, open(outp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('entries', len(out), 'skipped', skipped[:8])


NOTES = (
    'Research use only (Gloning corpus; no open licence). Entries: {n} recipes, numbered 1-96 by Hajek; each recipe '
    'begins with a title line in the manuscript ("Ein konkavelite", "Von einer hirz lebern"), kept as heading '
    '(original; break_basis author); heading_label = Hajek\'s recipe number (editorial, for checks only). One '
    'subentry per recipe (no internal division). Four recipes repeat their title in their first words ("Diz heizzet '
    'ris von Kriechen. Diz heizzet ris von Kriechen. Du solt ..."): manuscript wording (validator WARN). Superscript '
    'vowels (uo, ue, oe written as one letter with a small letter above) are rejoined as two letters, so "buoch", '
    '"guoter"; Gloning\'s correction 18:5 satz -> saltz is in the text. Small work (7.3K tokens). '
    'break check (recipe): 20/20 correct, seed 800 (every break is at a title line). No group level. Family: none '
    'found; the Dessau parallel manuscript (ed. Adamson 2000) is a second witness of the same text and is not used.')


if __name__ == '__main__':
    main()
