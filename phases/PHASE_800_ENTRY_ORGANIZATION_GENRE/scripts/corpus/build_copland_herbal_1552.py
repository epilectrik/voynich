# -*- coding: utf-8 -*-
"""PHASE_800 corpus: A boke of the propreties of herbes (Banckes tradition), London: W. Copland 1552 (EEBO-TCP A03040).

  python -I build_copland_herbal_1552.py [--check] [--show]

Entry = one TEI <div type="herb"> (the printer's herb articles under the letter sections A-W), in source order.
Heading = the div's <head>; the opening formula of a letter section's first article ('Et primo de', 'and fyrst of')
goes to heading_label. Sub-entries = the article's <p> blocks, split at run-in paragraph marks (printer's divisions).
Removed: title page, the three appended parts after the herbs (stilled waters, time of gathering, general rule),
the table at the back, colophon, letter-section heads, page breaks. Logic only; no source text here.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import herbal800 as H  # noqa: E402

SRC = H.raw('external', 'phase800_corpora', 'copland_herbal_1552', 'A03040.xml')
LABEL = re.compile(r'^(?:(?:Et|et)\s+primo\s+de|and\s+fyrst\s+of)\s+', re.I)
PILCROW = re.compile(r'\s*[¶☞❧]\s*')

META = {
    'work_id': 'copland_herbal_1552', 'family_id': 'copland_herbal_1552',
    'title': 'A boke of the propreties of herbes called an herball (Banckes tradition)',
    'author': 'anonymous (Banckes herbal; printed by William Copland)', 'language': 'en', 'date': '1552',
    'genre': 'HERBAL', 'genre_basis': 'catalogue subject: herbal (Botany, Medical; Herbs; Materia medica)',
    'source': 'external/phase800_corpora/copland_herbal_1552/A03040.xml  (EEBO-TCP A03040, Phase I; STC 13175.15)',
    'licence_class': 'open', 'entry_level': 'plant', 'break_basis': 'printer', 'subentry_basis': 'printer',
}


def main():
    root = H.load_tei(SRC)
    body = root.find('.//' + H.NS + 'body')
    entries, nlab, nsplit, merged = [], 0, 0, []
    for sec in body:
        if H.tag(sec) != 'div' or sec.get('type') != 'alphabetical_section':
            continue
        for d in sec:
            if H.tag(d) != 'div' or d.get('type') != 'herb':
                continue
            head = d.find(H.NS + 'head')
            htxt = H.tidy_heading(H.tei_inline(head)) if head is not None else ''
            label = ''
            m = LABEL.match(htxt)
            if m:
                label, htxt = m.group(0).strip(), htxt[m.end():]
                nlab += 1
            subs = []
            for c in d:
                if H.tag(c) in ('p', 'list', 'lg', 'q'):
                    txt = H.tei_inline(c)
                    parts = [p for p in PILCROW.split(txt) if re.search(r'[^\W\d_]', p)]
                    nsplit += max(0, len(parts) - 1)
                    subs.extend(parts)
            if entries and subs and subs[0][:1].islower() and len(htxt.split()) >= 3:
                # a verse line keyed by TCP as the head of a new herb div; its text continues the verse: it is
                # part of the preceding article, so head and text are appended there as one sub-entry
                entries[-1]['subentries'].append(H.tidy(htxt + ' ' + ' '.join(subs)))
                merged.append(htxt)
                continue
            entries.append(H.entry(len(entries) + 1, htxt, 'original', True, subs, label=label))
    meta = dict(META)
    meta['removed'] = ('title page; letter-section heads (Hic incipit littera ...); the three parts printed after the '
                       'herb articles (the vertues of waters stylled, the tyme of gathering, a generall rule of all '
                       'maner of herbes: not herb articles); table of the boke; colophon; page breaks; paragraph '
                       'marks and printer\'s fists.')
    meta['notes'] = ('Herb articles as encoded by TCP (div type=herb), 208 in source order (207 entries, see below). '
                     'Opening formulas of the '
                     'first article of each letter ("Et primo de", "and fyrst of") are kept in heading_label. '
                     'Repairs: EOL hyphens and TCP unhyphenated breaks joined; superscript letters rejoined (y e -> '
                     'ye); decorated initials rejoined; long s -> s. Abbreviation strokes kept where Unicode has a '
                     'precomposed letter (NFC: a e i o u with macron); strokes over other letters (m, n, p ...) '
                     'dropped so that the word is not split by the tokenizer; nothing expanded. Illegible letters '
                     '(TCP gap, 1-4 letters, about 140) are dropped and the rest of the word joined, so some words '
                     'lack a letter. Sub-entries are the printed paragraphs (TCP p), split further at run-in paragraph '
                     'marks; most articles are one paragraph. One TCP herb div is headed by a verse line '
                     '(Fracturas solidat ...) whose text continues the verse; it is merged into the preceding article (Portum) '
                     'as its last sub-entry, so 207 entries remain. Some articles open by naming the plant again '
                     '(validator heading-repeat WARN on 3 entries): that is the source text, not a copied heading. family: own family; the Banckes herbal (1525) is the '
                     'text this print reproduces, and no other Banckes witness is in the corpus set. '
                     'break check (plant): 20/20 correct, seed 800.')
    H.write(meta, entries)
    print(f'labels split off: {nlab}; extra sub-entries from run-in paragraph marks: {nsplit}; merged: {merged}')
    if '--check' in sys.argv:
        H.break_sample(entries, seed=800)
    if '--show' in sys.argv:
        n = len(entries)
        H.show(entries, [0, 1, 2, n // 2, n // 2 + 1, n - 2, n - 1])


if __name__ == '__main__':
    main()
