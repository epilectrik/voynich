# -*- coding: utf-8 -*-
"""PHASE_800 corpus: Hildegard of Bingen, Physica (Subtilitates diversarum naturarum creaturarum), Book I De plantis
and Book III De arboribus, from Migne PL 197 (Corpus Corporum plain text).

  python -I build_hildegard_physica.py [--check] [--show]

Entry = one chapter 'CAP. N.--DE X' of Book I, then of Book III (appended in source order as the same work).
heading = the title words ('DE SILIGINE'); heading_label = Migne's chapter number ('CAP. II.'); the concordance
brackets to the 1533 edition ('[II, 2]') are dropped. Removed: everything bracketed in the text (Migne's variant
readings 'ed.', the 1533 additions 'Add. ed.', editorial queries, footnote reference numerals), footnote blocks,
page markers, prefaces, the plant lists before the books, Book II and Books IV-IX. Logic only; no source text here.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import herbal800 as H  # noqa: E402

SRC = H.raw('external', 'phase800_corpora', 'hildegard_physica', 'physica_pl197.txt')
PAGE = re.compile(r'^-{5,}\[page [^\]]*\]-*\s*$')
FNSEP = re.compile(r'^_{10,}\s*$')
FNLINE = re.compile(r'^\s*\d+:\s')
HEAD = re.compile(r'^\s*CAP\.\s*([IVXLC]+)\s*\.?\s*(?:--|-)?\s*(.*?)\s*$')
# a variant reading opened with '[' but closed with ')' in the e-text: '[renibus ed. )'
MISMATCH = re.compile(r'\[[^\[\]()\n]{0,60}?\bed\.\s*\)')
FNINDENT = re.compile(r'^ {5}\S')
# editorial queries in parentheses: '(?)', '( sic )', '(smalx? )'
QUERY = re.compile(r'\(\s*(?:\?|sic|[^()\s]{1,12}\?)\s*\)')
# a chapter whose only content is an editor's cross-reference ('... etc., ut infra cap. N', '( Idem est cum capitulo N')
XREF = re.compile(r'etc\.,\s*ut infra cap\.|^\(\s*Idem est cum capitulo')
CONCORD = re.compile(r'\s*[\[(]\s*(?:In edit\.,\s*)?[IV]+(?:,\s*[IV]+)?,\s*\d+\s*[\])]')

BOOKS = [('I', re.compile(r'^\s*INCIPIT LIBER PRIMUS\s*$'), re.compile(r'^\s*LIBER SECUNDUS\. DE ELEMENTIS')),
         ('III', re.compile(r'^\s*INCIPIT LIBER TERTIUS\.\s*$'), re.compile(r'^EXPLICIT LIBER III DE ARBORIBUS'))]

META = {
    'work_id': 'hildegard_physica', 'family_id': 'hildegard_physica',
    'title': 'Physica (Subtilitates diversarum naturarum creaturarum), Book I De plantis and Book III De arboribus',
    'author': 'Hildegard of Bingen', 'language': 'la', 'date': 'c.1150-1158 (text); Migne PL 197, 1855',
    'genre': 'HERBAL', 'genre_basis': 'book subjects: De plantis, De arboribus (one chapter per plant or tree, with '
                                       'its nature and medical uses)',
    'source': 'external/phase800_corpora/hildegard_physica/physica_pl197.txt  (Corpus Corporum cps_2.Hildeg.SuDiNaC, '
              'from Migne PL 197)',
    'licence_class': 'research_only', 'entry_level': 'plant', 'break_basis': 'author', 'subentry_basis': 'none',
}


def strip_brackets(s):
    """Remove every outermost [...] span (nesting allowed). Returns (text, n_spans, longest span in chars)."""
    out, depth, n, start, longest = [], 0, 0, 0, 0
    for i, ch in enumerate(s):
        if ch == '[':
            if depth == 0:
                start = i
            depth += 1
        elif ch == ']' and depth > 0:
            depth -= 1
            if depth == 0:
                n += 1
                longest = max(longest, i - start)
                out.append(' ')
        elif depth == 0:
            out.append(ch)
    if depth:
        raise SystemExit(f'unclosed bracket at char {start}: {s[start:start + 80]!r}')
    return ''.join(out), n, longest


def book_lines(L, start_rx, end_rx):
    a = next(i for i, ln in enumerate(L) if start_rx.match(ln))
    b = next(i for i in range(a, len(L)) if end_rx.match(L[i]))
    return L[a + 1:b]


def main():
    L = open(SRC, encoding='utf-8').read().split('\n')
    entries, dropped, stats = [], [], {'spans': 0, 'longest': 0, 'mismatch': 0}
    for book, a_rx, b_rx in BOOKS:
        lines, in_fn = [], False
        for ln in book_lines(L, a_rx, b_rx):
            if FNSEP.match(ln):
                in_fn = True           # footnote block: its lines are indented by 5 spaces, up to the next text
                continue
            if in_fn and (not ln.strip() or FNINDENT.match(ln)):
                continue
            in_fn = False
            if PAGE.match(ln) or FNLINE.match(ln):
                continue
            lines.append(ln)
        txt = '\n'.join(lines)
        txt, k = MISMATCH.subn(' ', txt)
        stats['mismatch'] += k
        # chapter heads: cut before removing brackets so that a bracket can never swallow a head
        chunks = re.split(r'(?m)^(?=\s*CAP\.\s*[IVXLC]+\b)', txt)
        for ch in chunks:
            if not ch.strip():
                continue
            first, _, body = ch.partition('\n')
            m = HEAD.match(first)
            if not m:
                if re.search(r'[^\W\d_]{3,}', ch):
                    print('text before the first chapter (dropped):', ch.strip()[:80])
                continue
            label = f'CAP. {m.group(1)}.'
            head = CONCORD.sub('', m.group(2))
            head = re.sub(r'\s*\[[^\]]*\]', '', head)
            head = H.tidy_heading(head.replace('--', ' '))
            body, n, longest = strip_brackets(body)
            stats['spans'] += n
            stats['longest'] = max(stats['longest'], longest)
            text, _, _ = H.join_lines(body.split('\n'))
            text, k = QUERY.subn(' ', text)
            stats['queries'] = stats.get('queries', 0) + k
            text = re.sub(r'\s*--\s*$', '', text)          # a dash left at a chapter end by a removed addition
            text = re.sub(r'\s+([,.;:])', r'\1', text)
            if XREF.search(text.strip()):
                dropped.append(f'{book}:{label} {head} (editorial cross-reference only)')
                continue
            if not re.search(r'[^\W\d_]{2,}', text):
                dropped.append(f'{book}:{label} {head}')
                continue
            e = H.entry(len(entries) + 1, head, 'original', True, [text], label=label)
            e['book'] = book
            entries.append(e)
    meta = dict(META)
    nI = sum(e['book'] == 'I' for e in entries)
    meta['removed'] = ('Prolegomena and Migne/Daremberg introduction; Book I and Book III prefaces (Praefatio) and the '
                       'plant lists printed before the books; Book II (De elementis) and Books IV-IX; all bracketed '
                       'matter in the text: variant readings marked ed., the 1533 Schott edition additions marked '
                       'Add. ed., editorial queries and footnote reference numerals; footnote blocks; page markers; '
                       'concordance numbers in the headings.')
    meta['notes'] = (f'Book I De plantis ({nI} chapters) followed by Book III De arboribus ({len(entries) - nI}), one '
                     'work, source order; extra field book = I or III. heading_label holds Migne\'s chapter number '
                     '(CAP. II.); the chapter division and the plant headings are taken as the author\'s (the '
                     'numbers are Migne\'s). Chapters left with no text after the 1533 additions were removed are '
                     f'dropped ({len(dropped)}: {"; ".join(dropped) if dropped else "none"}). Book III includes a '
                     'remedy chapter (CONTRA SCROPHULAS) in source order. The e-text joins some words (farinatritici) '
                     'and keeps vernacular German plant words; both kept. Editorial queries in parentheses ((?), ( sic )) '
                     'removed. Line-end hyphens joined. No sub-entries: '
                     'blank lines in the e-text are edition artefacts, so each chapter is one string. '
                     'Book I also has chapters on non-plant simples (honey, sugar, milk, salt ...) and Book III a few '
                     'non-tree chapters (DE FUMO, an ointment of Hilarius, CONTRA SCROPHULAS), all kept in source '
                     'order. Validator edge flag "caput": the Latin word for head, not a label. '
                     'family: own family. break check (plant chapter): 20/20 correct, seed 800.')
    H.write(meta, entries)
    print('bracket spans removed:', stats, '| dropped:', dropped)
    if '--check' in sys.argv:
        H.break_sample(entries, seed=800)
    if '--show' in sys.argv:
        n = len(entries)
        H.show(entries, [0, 1, 2, nI - 1, nI, n // 2, n - 2, n - 1], width=400)


if __name__ == '__main__':
    main()
