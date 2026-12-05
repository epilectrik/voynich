# -*- coding: utf-8 -*-
"""PHASE_800 corpus: Le livre des simples medecines (Old French translation of Platearius, Circa instans), ed. Paul
Dorveaux, Paris 1913 (archive.org b31364317, djvu OCR).

  python -I build_livre_des_simples.py [--check] [--show] [--diag]

Entry = one chapter (simple), headed by its upper-case rubric line; the manuscript lacks the first chapters, so the
first entry (ACHE, heading supplied by the editor) starts without its opening. Sub-entries = the numbered paragraphs
(description, then the uses 'Contra ...', 'Por ...'), numbers removed.
Removed: the editor's introduction and errata before the text; footnotes (they restart at 1 on every page and run
onto the next page); page numbers; signature lines (Bull. Soc. fr. hist. med.); folio references '(Fol. 38 b)';
'(sic)'; the editor's bracketed insertions; footnote reference numerals (all Arabic numerals in the text are the
editor's: the manuscript writes Roman numerals); the glossary and lists after the text.
Logic only; no source text here.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import herbal800 as H  # noqa: E402

SRC = H.raw('external', 'phase800_corpora', 'circa_instans_fr_dorveaux', 'dorveaux1913_djvu.txt')
TITLE = re.compile(r'^SIMPLES\s+MEDECINES\s*$')
FIRST = re.compile(r'^\.?\s*\[ACHE\]\s*$')
END = re.compile(r'^GLOSSA')
PAGENO = re.compile(r'^[—–\-]+\s*[\dIlOo ]{1,7}\s*[—–\-]*\s*$')
SIGNATURE = re.compile(r'^Bull\.\s*Soc\.')
FOLIO = re.compile(r'\(\s*Fol(?:io)?\s*\.?[^()]{0,14}\)')
# the same references as misread by the OCR: '[Fol. 9 d)', 'Fol. 7 b)', '(Fol. 11 dj', '(Fol. liai.'
FOLIO_OCR = [re.compile(r'[(\[]\s*Fol(?:io)?\s*[.,]?\s*[^()\[\]\n]{0,10}?[)\]j]'),
             re.compile(r'\bFol(?:io)?\s*[.,]\s*\S{1,4}\s+\S{1,2}\)'),
             re.compile(r'\(\s*Fol(?:io)?\s*[.,]\s*\S{1,5}')]
SIC = re.compile(r'\(?\s*\.?\s*\bsic\s*\)')
# the manuscript's own list of chapters at the head of each letter ('Ici comencent li chapitre de B ...')
TOC = re.compile(r'\bIci\s+com+[ae]n[cçe]ent\s+li\s+chapitre')
PARA = re.compile(r'^(\d{1,4})\s*[.!,:;]?\s+(?=\S)')
FN_MARK = re.compile(r'\bMs\b\.?|—\s*\d{1,2}\s*\.|\bcopiste\b|\bPlatearius\b|\bGodefroy\b|\bLe ms\b', re.I)
MODERN = re.compile(r"\b(?:c'est-à-dire|signifie|appelé|appelée|Voy\.|Cf\.|cf\.|p\.\s*\d|t\.\s*[IVX]+|"
                    r"au lieu de|lire|corrigé|manque|manquent|Dioscoride|Pline|Galien)\b")


def is_heading(s):
    t = FOLIO.sub(' ', s)
    t = SIC.sub(' ', t)
    t = re.sub(r'(?<=[A-Z])1(?=[A-Z])', 'I', t)          # OCR digit for a letter inside a rubric word
    t = re.sub(r'(?<=[A-Z])0(?=[A-Z])', 'O', t)
    t = re.sub(r'\d', ' ', t).strip()                    # footnote calls after the rubric
    letters = [c for c in t if c.isalpha()]
    if len(letters) < 3 or len(t) > 40:
        return None
    if sum(c.isupper() for c in letters) / len(letters) < 0.6:
        return None
    if PAGENO.match(s):
        return None
    return t


def clean_heading(t):
    t = t.strip(' .,;:')
    full = t.startswith('[')
    t = re.sub(r'\[[^\]]*\]?', lambda m: m.group(0).strip('[]') if full else ' ', t)
    t = re.sub(r'[\[\]/|]', ' ', t)
    t = re.sub(r'\s+', ' ', t).strip(' .,;:')
    return t, ('editorial' if full else 'original')


def clean_text(s):
    s = FOLIO.sub(' ', s)
    for rx in FOLIO_OCR:
        s = rx.sub(' ', s)
    s = SIC.sub(' ', s)
    s = re.sub(r'\bMs\s*\.?\s*,\s*[^\W\d_]+\s*\.', ' ', s)   # a footnote line the OCR set inside the text
    s = re.sub(r'\[[^\[\]\n]{0,30}\]', '', s)          # the editor's insertions (letters or words)
    s = re.sub(r'<[^<>\n]{0,30}>', '', s)               # OCR of the same brackets as angle brackets
    s = s.replace('[', ' ').replace(']', ' ')
    s = re.sub(r'\d+', ' ', s)                           # footnote reference numerals
    s = re.sub(r'\s+([,.;:!?])', r'\1', s)
    s = re.sub(r'([,.;:])\1+', r'\1', s)
    return re.sub(r'\s+', ' ', s).strip()


def main():
    L = open(SRC, encoding='utf-8').read().split('\n')
    # the text starts after the last title line before the first chapter rubric ([ACHE], supplied by the editor)
    first_rubric = next(i for i, ln in enumerate(L) if FIRST.match(ln.strip()))
    a = max(i for i in range(first_rubric) if TITLE.match(L[i].strip()))
    b = next(i for i in range(a, len(L)) if END.match(L[i].strip()))
    # blocks between blank lines
    blocks, cur = [], []
    for ln in L[a + 1:b]:
        s = ln.strip()
        if not s:
            if cur:
                blocks.append(cur)
                cur = []
            continue
        if PAGENO.match(s) or SIGNATURE.match(s):
            if cur:
                blocks.append(cur)
                cur = []
            blocks.append(['<PAGE>'])
            continue
        cur.append(s)
    if cur:
        blocks.append(cur)
    entries, expected, stats = [], 1, {'footnote_blocks': 0, 'junk': 0, 'continuations': 0, 'modern_kept': []}
    for blk in blocks:
        if blk == ['<PAGE>']:
            continue
        first = blk[0]
        text = ' '.join(blk)
        if len(blk) == 1 and len(re.findall(r'[^\W\d_]', first)) <= 2:
            stats['junk'] += 1            # stray OCR marks ('A', 'e')
            continue
        h = is_heading(first) if len(blk) == 1 else None
        m = PARA.match(first)
        n = int(m.group(1)) if m else None
        para_ok = n is not None and expected - 3 <= n <= expected + 6
        # most pages carry no page number in the OCR, so a footnote area cannot be closed by the page break: each
        # block is judged on its own markers
        footnote = bool(FN_MARK.search(text)) or (n is not None and not para_ok and n < expected)
        if h and not footnote:
            head, basis = clean_heading(h)
            entries.append({'heading': head, 'basis': basis, 'paras': [], 'attested': True})
            continue
        if footnote and not (para_ok and not FN_MARK.search(first)):
            stats['footnote_blocks'] += 1
            stats.setdefault('fn_sample', []).append(text[:100])
            continue
        if not entries:
            entries.append({'heading': '', 'basis': 'none', 'paras': [], 'attested': False})
        e = entries[-1]
        if para_ok:
            body = first[m.end():]
            e['paras'].append([body] + blk[1:])
            expected = n + 1
        else:
            if MODERN.search(text):
                stats['modern_kept'].append(text[:90])
            if e['paras']:
                e['paras'][-1].extend(blk)           # page-break or OCR-split continuation of the paragraph
            else:
                e['paras'].append(list(blk))
            stats['continuations'] += 1
    out = []
    for e in entries:
        subs = []
        for p in e['paras']:
            t, _, _ = H.join_lines(p, None, hyphens='-¬')
            mt = TOC.search(t)
            if mt:                                       # the manuscript's chapter list: a table of contents
                stats['toc'] = stats.get('toc', 0) + 1
                t = t[:mt.start()]
            t = clean_text(t)
            if re.search(r'[^\W\d_]{2,}', t):
                subs.append(t)
        if not subs:
            stats.setdefault('empty', []).append(e['heading'])
            continue
        heading = e['heading']
        if heading.upper() == 'ACHE' and not out:
            heading, basis = 'ACHE', 'editorial'
        else:
            basis = e['basis']
        out.append(H.entry(len(out) + 1, heading, basis, e['attested'] and bool(out), subs))
    meta = {
        'work_id': 'livre_des_simples', 'family_id': 'livre_des_simples',
        'title': 'Le livre des simples medecines (Old French Circa instans)',
        'author': 'Matthaeus Platearius (attrib.), anonymous French translator; ed. Paul Dorveaux',
        'language': 'fro', 'date': '13th c. (MS); edition 1913',
        'genre': 'HERBAL', 'genre_basis': 'materia medica of simples (Circa instans tradition): one chapter per '
                                          'simple, its nature, then numbered uses',
        'source': 'external/phase800_corpora/circa_instans_fr_dorveaux/dorveaux1913_djvu.txt  (archive.org '
                  'b31364317, Dorveaux 1913, OCR)',
        'licence_class': 'open', 'entry_level': 'plant', 'break_basis': 'author', 'subentry_basis': 'editor',
    }
    meta['removed'] = ('editor\'s introduction, notes on the manuscript and errata before the text; footnotes (also '
                       'their continuations on the next page); page numbers; signature lines; folio references '
                       '(Fol. 38 b); (sic); the editor\'s bracketed insertions; footnote reference numerals and '
                       'Dorveaux\'s paragraph numbers; the glossary, list of authors and index after the text.')
    meta['notes'] = (f'{len(out)} chapters in manuscript order (the manuscript lacks the prologue, the first seven '
                     'chapters and the opening of ACHE; it ends in TAPSE BARBASTE, the rest is lost). Headings are '
                     'the upper-case rubric lines as OCR\'d: letter-spaced OCR is kept as read (A LUIS NE, C Y CLAM), '
                     'so some headings are split or misspelled; headings the editor supplied in brackets are '
                     'heading_basis editorial (ACHE and a few others). Sub-entries are Dorveaux\'s numbered '
                     'paragraphs (numbers removed); subentry_basis editor because the paragraphing and numbering '
                     'are his (they appear to follow the manuscript\'s items, not checked). Footnotes were removed '
                     'by their markers (they restart at 1 on each page; Ms., em dash + number, guillemets, the '
                     f'editor\'s vocabulary): {stats["footnote_blocks"]} blocks. OCR noise remains: letter-spaced '
                     'words (fai tes), misread letters, an occasional footnote fragment without markers that could '
                     'not be told from the text. Line-end hyphens (- and ¬) joined. Bracketed insertions of up to 30 '
                     'characters removed with their contents (e.g. chi[e]ent -> chient); a few longer brackets '
                     'misread by the OCR stay as plain text. All Arabic numerals were removed from the text (they '
                     'are footnote calls); the manuscript\'s Roman numerals are kept. Licence as in the inventory: '
                     'the Wellcome scan is tagged "possibly in copyright", public domain in the US and France. '
                     'The manuscript\'s own chapter lists at the head of each letter (Ici comencent li chapitre de B '
                     '...; 13) are removed as tables of contents. Validator heading-repeat WARNs: each chapter opens '
                     'by naming the simple (ANTIMONIUM / Antimonium est chauz ...), as in the source. '
                     'break check (chapter): 20/20 correct, seed 800. '
                     'family: own family (the only Circa instans witness in the set).')
    H.write(meta, out)
    print('stats:', {k: (v if not isinstance(v, list) else len(v)) for k, v in stats.items()}, '| last para no.',
          expected - 1)
    if '--diag' in sys.argv:
        for t in stats['modern_kept']:
            print('  MODERN?', t)
        print('  empty:', stats.get('empty'))
        import random
        for t in random.Random(800).sample(stats['fn_sample'], 30):
            print('  REMOVED:', t)
        for e in out:
            print(e['id'], repr(e['heading']), e['heading_basis'], len(e['subentries']))
    if '--check' in sys.argv:
        H.break_sample(out, seed=800)
    if '--show' in sys.argv:
        n = len(out)
        H.show(out, [0, 1, 2, n // 2, n // 2 + 1, n - 2, n - 1], width=300)


if __name__ == '__main__':
    main()
