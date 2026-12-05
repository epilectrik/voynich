# -*- coding: utf-8 -*-
"""PHASE_800 corpus: Alfonso X's translation of Aly aben Ragel, Libro conplido en los iudizios de las estrellas
(Judizios de las estrellas), Madrid BNE MSS/3065, from the OSTA transcription HSMS-0077 -> cleaned entries.

Entries: chapters, starting at rubrics that open a chapter ("El .xij. capitulo fabla ...", "El .xiiij. fabla ...").
Group: the book, from the running heads (LIBRO I ... V). Other rubrics inside a chapter (planet sections, parts of a
chapter, aphorism heads, "dicho de Alquindi") are the author's subdivisions: they start a sub-entry and stay in the
text. Removed: the opening matter before the first chapter (praise, division of the book, tables of contents,
prologue), the chapter lists and book openings placed before each book or part, part headers, glosses.
Sub-entries: paragraphs opened by a painted initial or a paragraph mark.
Run: python -I build_judizios_estrellas.py
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import astro_common as ac  # noqa: E402
import osta_common as oc  # noqa: E402

WORK = 'judizios_estrellas'
SRC = ac.raw_path('osta_old_spanish', 'texts', 'TEXT.JUZ.txt')
M = '̄'
CAPWORD = r'\bca' + M + r'?p[\w' + M + r']*lo\b'
# a chapter rubric: "El <up to 3 words> capitulo ..." or "El .xiiij. fabla ..."
CH = re.compile(r'\bE(?:n\s?e)?[lL]\b[\s.]*(?:[\w' + M + r'-]+[\s.]*){0,3}?' + CAPWORD +
                r'|\bE[lL]\b[\s.]*[ivxlcdmj][ivxlcdmj.\s-]*[oa]?\.?\s+(?=fabla\b)', re.I)
LABEL = re.compile(r'^(.*?' + CAPWORD + r'(?:\s+de\s?la\s+\S+\s+p\S*te|\s+\S+(?=\s+fabla\b))?'
                   r'(?:\s*\.?\s*(?:fabla|es)\b)?)\s*(.*)$', re.I)
BOOKORD = re.compile(r'\b(?:deste|del)\s+(?:\.)?(seg\S*|t\S*cero|\.?iij\S*|q\S*arto|\.?iiij\S*|qu\S*nto|\.?v[o' + M +
                     r']?\.?)\s+lib', re.I)


def book_of(rub):
    m = BOOKORD.search(rub)
    if not m:
        return None
    w = m.group(1).lower().lstrip('.')
    if w.startswith('iiij'):
        return 'IIII'
    if w.startswith('iij'):
        return 'III'
    if w.startswith('seg'):
        return 'II'
    if w.startswith('qu') and ('nto' in w or 'īto' in w):
        return 'V'
    if w.startswith('q'):
        return 'IIII'
    if w.startswith('t'):
        return 'III'
    if w.startswith('v'):
        return 'V'
    return None
LABEL2 = re.compile(r'^(E[lL]\b[\s.]*[ivxlcdmj][ivxlcdmj.\s-]*[oa]?\.?\s+fabla)\s*(.*)$', re.I)
TOC = re.compile(r'ca' + M + r'?p[\w' + M + r']*los\b', re.I)
PART = re.compile(r'^\W*(?:E\s+)?(?:Esta es|Aqui|a\s+seg)\b.*\b(?:p' + M + r'?(?:ar)?te|partida)\b', re.I)
OPENING = re.compile(r'^\W*En\s?el nombre de dios', re.I)
NOMERGE = re.compile(r'^\W*E[lL]\b.{0,30}' + CAPWORD + r'|^\W*(?:Esta es|Estos? s|Aqui|E aqui|En\s?el nombre)',
                     re.I)


def split_heading(rub):
    m = LABEL.match(rub) or LABEL2.match(rub)
    if not m:
        return rub, ''
    return oc.tidy(m.group(2)), oc.tidy(m.group(1))


def main():
    cv = oc.Converter(table=('DIAG',), heads=True, initial_para=True, big_initial=99)
    t = cv.convert(open(SRC, encoding='utf-8').read())
    secs = oc.sections(t, split_after_table=False, no_merge=NOMERGE)
    entries, removed, inner, book, runbook = [], [], [], 'I', None
    started = False
    cur = None
    disagree = []
    for s in secs:
        hm = re.search(r'\b([IVX]+)\b', s.get('head') or '')
        if hm:
            runbook = hm.group(1)
        rub = oc.tidy(s['rub'] or '')
        paras = [oc.tidy(p) for _, p in s['paras']]
        # the book changes at the chapter lists / part headers that name it ("... deste quinto libro")
        b = book_of(rub) or (book_of(paras[0]) if paras and started and OPENING.match(rub or '') else None)
        if b and started:
            book = b
        m = CH.search(rub) if rub else None
        if m:
            if runbook and runbook != book:
                disagree.append(f'{rub[m.start():m.start() + 30]!r}: rubric book {book}, running head {runbook}')
            prefix = rub[:m.start()].strip()
            if prefix:
                removed.append(f'header before chapter rubric: {prefix[:70]}')
            heading, label = split_heading(rub[m.start():])
            cur = ac.entry(0, heading, label, True, paras, group=f'libro {book}',
                           heading_basis='original' if heading or label else 'none')
            entries.append(cur)
            started = True
            continue
        if not started:
            removed.append(f'opening matter: {rub[:50]!r} ({sum(len(p.split()) for p in paras)} words)')
            continue
        if rub and (TOC.search(rub) or OPENING.match(rub) or PART.match(rub)):
            if paras:
                removed.append(f'{rub[:60]!r} + {sum(len(p.split()) for p in paras)} words')
            continue
        # inner rubric (or text without rubric): the author's subdivision inside the current chapter
        if rub:
            inner.append(rub)
            if paras:
                paras[0] = rub + ' ' + paras[0]
            else:
                paras = [rub]
        cur['subentries'].extend(paras)
    for e in entries:
        e['subentries'] = [x for x in e['subentries'] if re.search(r'[^\W\d_]', x)]
    empty = [e for e in entries if not e['subentries']]
    for e in empty:
        removed.append(f'chapter with no text: {e["heading_label"]} {e["heading"][:40]}')
    entries = [e for e in entries if e['subentries']]
    print('codes:', cv.log)
    print('inner rubrics kept as sub-entry starts:', len(inner), *inner, sep='\n  | ')
    print('book from rubrics vs running head (disagreements):', *disagree, sep='\n  ')
    print('removed:', *removed, sep='\n  ')
    meta = {
        'work_id': WORK, 'family_id': 'alfonsine',
        'title': 'Judizios de las estrellas (Libro conplido en los iudizios de las estrellas)',
        'author': 'Aly aben Ragel (Ibn Abi l-Rijal); Castilian translation by Yhuda fi de Mosse for Alfonso X',
        'language': 'es', 'date': '1254',
        'genre': 'ASTRO', 'subtype': 'astrological_treatise',
        'genre_basis': 'catalogue subject: judicial astrology (interrogations, nativities)',
        'source': ('external/phase800_corpora/osta_old_spanish/OSTA-1.0.0.zip -> texts/TEXT.JUZ.txt (OSTA, Zenodo '
                   '18931376; HSMS-0077, transcription by L. Kasten, J. Nitti, W. Jonxis-Henkemans; Madrid BNE '
                   'MSS/3065); CC BY-NC-SA 4.0'),
        'licence_class': 'research_only',
        'entry_level': 'chapter',
        'break_basis': 'author', 'subentry_basis': 'author',
        'removed': ('the opening matter before the first chapter (the praise of Alfonso X and the account of the '
                    'translation, the division of the book, the chapter lists of the parts of Book I, the prologue '
                    'of Aly; about 1.6K words); before each later book its chapter lists ("Estos son los capitulos '
                    'dela ... parte deste ... libro", 4.6K words in all) and the opening of Book IV ("Aqui conpieça '
                    'la Quarta partida ...", 149 words); part headers ("Esta es la .va. parte del primero libro & a '
                    'enella .ix. capitulos"), also where they share a rubric with the following chapter heading; '
                    'running heads; catchwords; glosses ({GL}, mostly "id est" explanations, and one marked '
                    'addition {AD}); words the scribe deleted (^); transcriber-supplied letters and punctuation [..] '
                    '(supplied initials of unpainted capitals are kept); the space code %2; folio markers'),
        'notes': (
            'break check (entry: chapter): 20/20 correct, seed 800 (each sampled start is a chapter rubric in the '
            'transcription; the preceding chapter ends with its closing formula, typically "con dios"). '
            'Entries: chapters at rubrics that open a chapter ("El .xij. capitulo fabla ...", "Enel segundo '
            'capitulo fabla ...", once "El .xiiijo. fabla ..." without the word capitulo). The numbering runs '
            'without gaps in every book: Book I 1-60, II 1-48, III 1-37, IV 1-18, V 1-15 (178). The feasibility '
            'count of 215 included rubrics that are not chapter starts. group = the book; the book is taken from '
            'the chapter lists that open each book ("... deste quinto libro"); the running heads (LIBRO I ...) '
            'agree except for the first two chapters of Book V, where the running head still reads IIII. '
            'Headings: heading_label holds "El .xij. capitulo fabla" (number word plus verb), heading the subject '
            '("del ascendente & quantas questiones a enel"); a few chapter rubrics run on into a sub-heading as '
            'written in the manuscript, and e0173\'s rubric is garbled in the source. '
            'Inner rubrics: 101 rubrics inside chapters (the seven planets in I.4, the parts of II.2 on the sick, '
            'aphorism heads, "dicho de Alquindi", the Arabic parts "Pars celati" ...) are the author\'s '
            'subdivisions; each starts a sub-entry and its words stay in the text. Rubric fragments marked as '
            'continuing ("+") are joined to their rubric. '
            'Sub-entries: paragraphs opened by a painted initial or a paragraph mark (author/scribe). '
            'Validator: "capitulo" at a few entry edges is running text ("enel Capitulo del furto", "En este '
            'Capitulo ..."); "dios"/"quisiere" as last words are the closing formulas. Chapters are long and very '
            'uneven (44 to 10K tokens). '
            'Transcription codes as in the other OSTA files (abbreviations not expanded but marked with U+0304; '
            'superscripts rejoined; c\' -> ç; &\' (Tironian et) -> &); in this manuscript (x) marks a scribal '
            'error the transcriber flags (kept as written), (^x) a word the scribe deleted (removed), [^x] a '
            'word the scribe added (kept), and a letter in parentheses before an initial is the guide letter '
            '(removed). '
            'Licence CC BY-NC-SA 4.0: research_only, never to enter the repository. '
            'Dependence: same Alfonsine translation workshop as the Libro de las cruzes (family alfonsine); the '
            'text is a translation of an Arabic work, and other versions of Ibn Abi l-Rijal (Latin, Portuguese) '
            'would belong to the same family.'),
    }
    return meta, entries, removed, inner


if __name__ == '__main__':
    meta, entries, removed, inner = main()
    ac.write(ac.clean_path(WORK), meta, entries)
