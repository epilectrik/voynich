# -*- coding: utf-8 -*-
"""PHASE_800 corpus builder: Theophilus, De diversis artibus (Hendrie 1847, IA OCR), TREATISE, entry = chapter.

Latin only. Hendrie prints the Latin on even pages and his English translation on odd pages.
Run:    python -I build_theophilus_diversis_artibus.py [--debug]
Output: external/phase800_corpora/_clean/theophilus_diversis_artibus.json

Steps:
1. Ranges: the chapters of each book, from 'INCIPIT LIBER ...' (the one that opens the chapters, after the book's
   prologue) to 'NOTES TO BOOK I' / 'EXPLICIT LIBER SECUNDUS' / 'EXPLICIT THEOPHILUS'. Front matter, Hendrie's
   preface, the three prologues, Hendrie's notes and the ADDENDA (other MSS, after the Explicit) are outside.
2. Page/language state: Latin page heads ('NN THEOPHILI LIBER I.') and English page heads ('TRANSLATION. N') set
   the state; every blank-line block is also classified by Latin vs English function words, and a decisive
   block sets the state too (the first pages of each book have no head). Ambiguous blocks (headings, short
   lines) take the current state. Only Latin blocks are kept.
3. Footnotes: on a Latin page, a line opening with a note number ('1 Vel sinopidem ...') starts the notes; it and
   the rest of that page's lines are dropped. Note-reference digits glued to words ('cenobrium1') are removed.
   Signature marks ('b 2', 'u 2') are dropped.
4. Latin text runs are joined across the English pages; a page break never starts a paragraph; a line-end hyphen
   is joined. Blank lines inside a Latin page are paragraph breaks (subentries).
5. Chapters: 'CAPUT N.' (OCR variants) starts a chapter; the title block right after it is the heading.
"""
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
SRC = os.path.join(ROOT, 'sources', 'theophilus', 'theophilus_hendrie_1847.txt')
OUT = os.path.join(ROOT, 'external', 'phase800_corpora', '_clean', 'theophilus_diversis_artibus.json')
DEBUG = '--debug' in sys.argv

LAT_HDR = re.compile(r'^\s*\d*\s*THEOPH\S*\s+LIBER\b')
ENG_HDR = re.compile(r'^\s*[A-Za-z]{0,2}[RB]A[NJ]{1,2}[S89]L\W?A\W?T|^\s*\S*(?i:slat)\S*\s+\d+\s*$')
# 'CAPUT N.' with OCR variants (GAPUT, CAPTJT, CAiUT), a leading bullet and a trailing note mark
LABEL = re.compile(r'^\s*\W{0,3}\s*[CG]A\S{1,3}T\s+([IVXLC1l]+)\s*[.,]?\s*[\'"\d■*]{0,2}\s*$')
# the AE ligature in capitalised words, read by the OCR as 7E, iE, >E, ,E or .E (LIM7E, GR,ECO, TERR.E)
AE_RX = re.compile(r'(?<=[A-Z]{2})(?:7E|iE|JE|>E|,E|\.E)(?=[A-Z\s.,;:]|$)')
# a one-line chapter title in capitals (DE ..., QUOMODO ..., QUALITER ..., ITEM ...); after chapter text it opens an
# unnumbered chapter (two at the end of Book III)
TITLE_LINE = re.compile(r'^\s*(?:DE|QUOMODO|QUALITER|ITEM)\b[^a-z]*\.\s*$')
EXPLICIT = re.compile(r'^\s*EXPL\S*\s+LIBER')
# Arabic digits in Hendrie's Latin are note references (the text writes numbers in Roman numerals or words)
REFNUM = re.compile(r'(?<=[A-Za-z,;:.])\s*\d{1,2}(?=[\s,.;:]|$)')
NOTE = re.compile(r'^\s*(?:\d{1,2}|\*)\s{1,4}["\'(A-Za-z]')
SIG = re.compile(r'^\s*[a-zA-Z]{1,2}\s*\d?\s*$')
EN = set('the and of to which with you be this that are will for from upon when then they them their '
         'your shall should into been its there these those book beginning'.split())
LA = set('et est cum ad quod vel sic ut si non qui quae quam super eum eam ita autem sit inde ex hoc ac sive '
         'atque tibi tunc donec deinde usque ipsum fac pone tolle'.split())


def lang(block):
    w = re.findall(r'[a-z]+', ' '.join(block).lower())
    e = sum(x in EN for x in w)
    la = sum(x in LA for x in w)
    if e >= 2 and e > 2 * la:
        return 'en'
    if la >= 2 and la > 2 * e:
        return 'la'
    if len(block) <= 3 and e >= 1 and la == 0:  # short English blocks: titles of the translation
        return 'en'
    if len(block) <= 3 and la >= 1 and e == 0:
        return 'la'
    if any(re.match(r'^\s*CHAPTER\b', l) for l in block):
        return 'en'
    if any(LABEL.match(l) for l in block):
        return 'la'
    return None


def find(lines, rx, start=0):
    return next(i for i in range(start, len(lines)) if re.search(rx, lines[i]))


def book_ranges(L):
    b1s = find(L, r'^\s*INCIPIT\s+LIBER\s+PRIMUS', find(L, r'^\s*PROLOGUS\s+LIBRI\s+PRIMI'))
    b1e = find(L, r'^\s*NOTES\s+TO\s+BOOK', b1s)
    b2s = find(L, r'^\s*INCIPIT\s+LIBER\s+SECUNDUS', find(L, r'^\s*EXPLICIT\s+PR', b1e))
    b2e = find(L, r'^\s*EXPLICIT\s+LIBER\s+SECUNDUS', b2s)
    b3s = find(L, r'^\s*INCIPIT\s+LIBER\s+TERTIUS', find(L, r'^\s*EXPLICIT\s+[FP]ROLOGUS', b2e))
    b3e = find(L, r'^\s*EXPLICIT\s+THEOPHILUS', b3s)
    return [('I', b1s + 1, b1e), ('II', b2s + 1, b2e), ('III', b3s + 1, b3e)]


def latin_lines(L, a, b, log):
    """Return the Latin lines of L[a:b] in order, with '' for paragraph breaks and None for page breaks."""
    blocks, cur = [], []
    for l in L[a:b]:
        if l.strip():
            cur.append(l.rstrip())
        elif cur:
            blocks.append(cur)
            cur = []
    if cur:
        blocks.append(cur)
    out, state, in_notes = [], 'la', False
    for blk in blocks:
        # page heads may sit inside a block
        rest = []
        for l in blk:
            if LAT_HDR.match(l):
                state, in_notes = 'la', False
                out.append(None)
                continue
            if ENG_HDR.match(l):
                state, in_notes = 'en', False
                out.append(None)
                continue
            rest.append(l)
        if not rest:
            continue
        g = lang(rest)
        if g and g != state:
            state, in_notes = g, False
            out.append(None)
        if state != 'la':
            continue
        kept = []
        for l in rest:
            if in_notes:
                log.append(('NOTE', l.strip()[:70]))
                continue
            if NOTE.match(l) and not LABEL.match(l):
                in_notes = True
                log.append(('NOTE', l.strip()[:70]))
                continue
            if SIG.match(l) and not LABEL.match(l):
                log.append(('SIG', l.strip()))
                continue
            kept.append(l)
        if kept:
            out.extend(kept)
            out.append('')
    return out


def norm(s):
    s = re.sub(r'(\w)-\s*\n\s*(\w)', r'\1\2', s)
    s = re.sub(r'(?<=[A-Za-z])\d{1,2}(?=[\s,.;:!?)]|$)', '', s)
    s = REFNUM.sub('', s)
    s = AE_RX.sub('AE', s)
    return re.sub(r'\s+', ' ', s).strip()


def main():
    L = open(SRC, encoding='utf-8').read().replace('\r\n', '\n').split('\n')
    log, entries = [], []
    for book, a, b in book_ranges(L):
        seq = latin_lines(L, a, b, log)
        # merge: None = page break (continuation); '' = paragraph break
        paras, cur, last_blank, boundary = [], [], False, True
        for x in seq:
            if x is None:
                last_blank, boundary = False, True  # page break: continue the paragraph
                continue
            if x == '':
                last_blank = boundary = True
                continue
            if EXPLICIT.match(x):
                log.append(('EXPLICIT', x.strip()))
                continue
            if LABEL.match(x) or (boundary and TITLE_LINE.match(x)):  # always its own paragraph
                if cur:
                    paras.append(cur)
                paras.append([x])
                cur, last_blank, boundary = [], False, False
                continue
            boundary = False
            if last_blank and cur and not HY.search(cur[-1]):
                paras.append(cur)
                cur = []
            last_blank = False
            cur.append(x)
        if cur:
            paras.append(cur)
        # paragraph breaks recorded at page breaks are not real: undo a break when the paragraph before ends
        # without sentence-final punctuation and the next one starts in lowercase
        merged = []
        for p in paras:
            if merged and not LABEL.match(merged[-1][0]) and not LABEL.match(p[0]) and \
                    not TITLE_LINE.match(merged[-1][0]) and not TITLE_LINE.match(p[0]) and \
                    not re.search(r'[.:;!?]\s*$', merged[-1][-1]) and re.match(r'\s*[a-z]', p[0]):
                merged[-1].extend(p)
            else:
                merged.append(p)
        chap = None
        for p in merged:
            if LABEL.match(p[0]):
                lab = 'CAPUT ' + LABEL.match(p[0]).group(1) + '.'
                chap = {'book': book, 'label': lab, 'heading': '', 'paras': []}
                entries.append(chap)
                rest = p[1:]
                if rest:
                    chap['paras'].append(rest)
                continue
            if chap is None:
                log.append(('BEFORE-FIRST-LABEL', book, ' '.join(p)[:80]))
                continue
            if len(p) == 1 and TITLE_LINE.match(p[0]) and chap['paras']:
                chap = {'book': book, 'label': '', 'heading': norm(p[0]), 'paras': []}
                entries.append(chap)
                log.append(('UNNUMBERED-CHAPTER', book, chap['heading']))
                continue
            if not chap['heading'] and not chap['paras'] and is_title(p):
                chap['heading'] = norm('\n'.join(p))
                continue
            chap['paras'].append(p)
    out = []
    for i, c in enumerate(entries, 1):
        subs = [norm('\n'.join(p)) for p in c['paras']]
        subs = [s for s in subs if re.search(r'[A-Za-z]', s)]
        if not subs:
            log.append(('EMPTY', c['book'], c['label'], c['heading']))
            subs = []
        out.append({'id': f'e{i:04d}', 'heading': c['heading'], 'heading_label': c['label'], 'heading_verse': '',
                    'group': f"Liber {c['book']}", 'heading_basis': 'original' if c['heading'] else 'none',
                    'break_attested': True, 'subentries': subs})
    out = [e for e in out if e['subentries']]
    for i, e in enumerate(out, 1):
        e['id'] = f'e{i:04d}'
    if DEBUG:
        for x in log:
            print('LOG', x)
        for e in out:
            t = ' '.join(e['subentries'])
            print(e['id'], e['group'], e['heading_label'], '|', e['heading'][:60], '|', len(t.split()),
                  len(e['subentries']), '|', t[:50], '...', t[-40:])
    d = {
        'work_id': 'theophilus_diversis_artibus',
        'family_id': 'theophilus_diversis_artibus',
        'title': 'De diversis artibus (Schedula diversarum artium), books I-III, Latin text',
        'author': 'Theophilus Presbyter',
        'language': 'la',
        'date': 'c. 1100-1125; ed. R. Hendrie, London 1847',
        'genre': 'TREATISE',
        'genre_basis': 'technical treatise on the arts (painting, glass, metalwork) in titled chapters',
        'source': 'sources/theophilus/theophilus_hendrie_1847.txt  (Internet Archive OCR of Hendrie 1847, Latin '
                  'and English on facing pages)',
        'licence_class': 'open',
        'entry_level': 'chapter',
        'break_basis': 'author',
        'subentry_basis': 'editor',
        'entries': out,
        'removed': NOTES_REMOVED,
        'notes': NOTES,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as fh:
        json.dump(d, fh, ensure_ascii=False, indent=1)
    print('entries', len(out), {b: sum(e['group'] == f'Liber {b}' for e in out) for b in ('I', 'II', 'III')})


HY = re.compile(r'\w-\s*$')


def is_title(p):
    t = ' '.join(p)
    letters = [ch for ch in t if ch.isalpha()]
    return len(p) <= 3 and letters and sum(ch.isupper() for ch in letters) / len(letters) > 0.7


NOTES_REMOVED = ('title pages, Hendrie\'s preface and introduction; the three prologues (Book I, II, III); '
                 'Hendrie\'s English translation (every odd page); his notes to each book; the ADDENDA printed after '
                 'EXPLICIT THEOPHILUS (recipes from other manuscripts); footnotes (variant readings) with their '
                 'reference digits; page heads; signature marks; the incipit lines of Book I; chapter labels (kept '
                 'in heading_label)')
NOTES = (
    '185 chapters: Book I 40, Book II 31, Book III 114 (CAPUT I-CXI, where Hendrie numbers two chapters LXXXVI, '
    'plus two unnumbered titled chapters after CXI, "DE TEMPERAMENTO VESICAE ESCINI" and "DE SIGNIS '
    'INVESTIGANDAE AQUAE", with an empty heading_label). group = the book. Breaks are the manuscripts\' rubricated chapters '
    '(break_basis author: each chapter has its own title); the chapter numbers are Hendrie\'s. Heading = the Latin '
    'chapter title (e.g. "DE COLORE PRASINO."); heading_label = "CAPUT N." with the numeral as printed (OCR '
    'forms of the word such as GAPUT, CAiUT, CAPTJT are written CAPUT). The AE ligature in capitalised words, '
    'which the OCR reads as 7E, iE, >E, ,E or .E (LIM7E, GR,ECO), is restored to AE; the lowercase ligature read '
    'as "se" (quadrse, aquse) is left, since "se" is also a Latin word. Arabic digits in the Latin are Hendrie\'s '
    'note references (the text writes numbers in Roman numerals or words) and were removed. '
    'Latin and English were separated by a page-state pass '
    '(Latin page heads, English page heads, and a function-word test on every block for pages without heads); '
    'a search of the output for common English words finds none. Subentries are the paragraphs of Hendrie\'s '
    'Latin text (subentry_basis editor); a page break never starts a paragraph, so a paragraph that really '
    'begins at the top of a page is merged with the one before. OCR is good, but some footnote references were '
    'read as letters or brackets ("quae x latior", "(Mapidem)") and could not be told from the text; reference '
    'digits glued to words were removed. Hendrie\'s footnotes say that the last chapters of Book III (about XCVI '
    'or XCVII to CXI and the two unnumbered chapters) seem to be chapters of Eraclius; the manuscript does not '
    'mark them as additions, so they are kept; drop the entries from CAPUT XCVI to the end for a Theophilus-only '
    'sensitivity. "EXPLICIT LIBER PRIMUS" was dropped (a division marker). The validator flags "Item" at two '
    'entry starts (the author\'s "Item incudes ...", "Item mallei ...") and a "1" at one (the OCR of the drop '
    'cap T in "TABULAE"): neither is residue. Chapters in '
    'Book III are much longer than in Book I (bell founding, organ pipes, censers). '
    'break check (chapter): 20/20 correct, seed 800. Family: own family.')

if __name__ == '__main__':
    main()
