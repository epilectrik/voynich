# -*- coding: utf-8 -*-
"""PHASE_800 corpus: William Turner, A New Herball, parts I-III (London 1568 edition; EEBO-TCP A14059, CC0).

  python -I build_turner_herbal_1568.py [--check] [--show]

Entry = one top-level article div in the <body> of each of the three parts (TCP div type="plant"; two articles keyed
as type="part" at body level are plants too), in source order, part I then II then III.
Heading = the article's first <head>. Sub-entries = the printed paragraphs (<p>, also verse/list blocks) of the
article and of every div nested in it ("The vertues of ...", "Out of Galene", sections), in order; a nested div's head
is prefixed to its first paragraph. Figures (with their captions), margin notes, trailers (FINIS), closers and page
breaks are dropped. Logic only; no source text here.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import herbal800 as H  # noqa: E402

SRC = H.raw('external', 'phase800_corpora', 'turner_herbal_1568', 'A14059.xml')
PILCROW = re.compile(r'\s*[¶☞❧]\s*')
SKIP = {'figure', 'trailer', 'closer', 'pb', 'note', 'fw', 'gap', 'milestone', 'table'}

META = {
    'work_id': 'turner_herbal_1568', 'family_id': 'turner_herbal_1568',
    'title': 'A New Herball, parts I-III', 'author': 'William Turner', 'language': 'en', 'date': '1568',
    'genre': 'HERBAL', 'genre_basis': 'catalogue subject: herbal (plants and their virtues)',
    'source': 'external/phase800_corpora/turner_herbal_1568/A14059.xml  (EEBO-TCP A14059, CC0; STC 24367)',
    'licence_class': 'open', 'entry_level': 'plant', 'break_basis': 'printer', 'subentry_basis': 'printer',
}


def blocks(div, out, stats, top=True):
    """Append the paragraphs of div (and nested divs) to out; nested heads prefix their first paragraph."""
    pending = ''
    first_head = True          # a div's own first head: the entry heading (top) or prefixed by the caller (nested)
    for c in div:
        t = H.tag(c)
        if t in SKIP:
            if t == 'figure':
                stats['figures'] += 1
            continue
        if t == 'head':
            if first_head:
                first_head = False
                continue
            pending = (pending + ' ' + H.tei_inline(c)).strip()
            continue
        if t.startswith('div'):
            sub = []
            h = c.find(H.NS + 'head')
            blocks(c, sub, stats, top=False)
            if h is not None:
                ht = H.tei_inline(h)
                if sub:
                    sub[0] = ht + ' ' + sub[0]
                elif ht:
                    sub = [ht]
            if pending and sub:
                sub[0] = pending + ' ' + sub[0]
                pending = ''
            out.extend(sub)
            stats['nested'] += 1
            continue
        txt = H.tei_inline(c)
        parts = [p for p in PILCROW.split(txt) if re.search(r'[^\W\d_]', p)]
        if pending and parts:
            parts[0] = pending + ' ' + parts[0]
            pending = ''
        out.extend(parts)
    if pending:
        out.append(pending)


def main():
    root = H.load_tei(SRC)
    entries, empty = [], []
    stats = {'figures': 0, 'nested': 0}
    for pi, body in enumerate(root.iter(H.NS + 'body'), 1):
        for d in body:
            if H.tag(d) != 'div' or d.get('type') not in ('plant', 'part'):
                if H.tag(d) == 'div':
                    print('skipped body div', d.get('type'))
                continue
            head = d.find(H.NS + 'head')
            htxt = H.tidy_heading(H.tei_inline(head)) if head is not None else ''
            subs = []
            blocks(d, subs, stats)
            subs = [s for s in subs if re.search(r'[^\W\d_]', s)]
            if not subs:
                empty.append((pi, htxt))
                continue
            e = H.entry(len(entries) + 1, htxt, 'original', bool(htxt), subs)
            e['part'] = pi
            entries.append(e)
    meta = dict(META)
    meta['removed'] = ('title pages, dedications, prefaces (author and Peter Turner to the reader), lists of authors, '
                       'tables of names, errata (all three parts); part III front treatise on degrees and its lists; '
                       'figures with their captions; margin notes; FINIS trailers and closers; page breaks; TCP '
                       'placeholders for foreign script (Greek), missing and duplicate pages.')
    meta['notes'] = ('All three parts of the 1568 edition in order (extra field part = 1, 2, 3); the bath book named '
                     'on the title page is not in this file. One entry per article (TCP div plant; two articles '
                     'keyed as body-level part divs are included). Articles that hold only a missing-page gap are '
                     f'skipped ({len(empty)}). Text missing where TCP marks missing pages (a few articles are '
                     'truncated, e.g. Of Arbutus). Sub-entries are the printed paragraphs; heads of nested divs '
                     '(The vertues of ..., Out of Galene, The description of ...) open the paragraph that follows '
                     'them; a plant div nested inside another article is kept as part of that article. Repairs: EOL '
                     'hyphens and TCP unhyphenated breaks joined; superscripts rejoined; decorated initials rejoined '
                     '(A Bsinthium -> Absinthium); long s -> s; abbreviation strokes kept where a precomposed letter '
                     'exists, otherwise dropped (base letter kept); the -que sign written as q; illegible letters '
                     'dropped and the word joined; Greek words (TCP gap foreign) are absent. Latin quotations kept '
                     '(the work\'s own text). Validator WARN "chapter number left in text" (6 entries): Turner\'s own '
                     'citations of his sources (Pliny lib. 25. cap. 5.), not chapter labels. family: own family (no '
                     'other Turner witness in the set). break check (plant): 20/20 correct, seed 800.')
    H.write(meta, entries)
    print('empty articles skipped:', empty, '| figures dropped:', stats['figures'], '| nested divs:', stats['nested'])
    if '--check' in sys.argv:
        H.break_sample(entries, seed=800)
    if '--show' in sys.argv:
        n = len(entries)
        H.show(entries, [0, 1, n // 2, n // 2 + 1, n - 2, n - 1], width=300)


if __name__ == '__main__':
    main()
