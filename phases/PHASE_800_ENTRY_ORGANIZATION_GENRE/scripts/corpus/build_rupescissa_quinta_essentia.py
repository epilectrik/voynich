# -*- coding: utf-8 -*-
"""PHASE_800 corpus builder: Rupescissa, De consideratione quintae essentiae (Basel 1561 print, OCR), TREATISE.

Entry = chapter (Book I canons 1-2 and Cap. III-XLIV; Book II remedies, chapter I unlabelled, Cap. II-XX).
Run:    python -I build_rupescissa_quinta_essentia.py [--debug]
Output: external/phase800_corpora/_clean/rupescissa_quinta_essentia.json

Steps:
1. Keep Book I and Book II only: from the first 'LIBER' line to the line before the appended EPISTOLA.
2. Pages: a page starts after >= 2 blank lines. Its first line is a running head (title or author words, page
   number) and is dropped. At a page end, signature marks (short line such as 'B 3') and the catchword (a one-word
   line that repeats the first word of the next page, fuzzy because of OCR) are dropped.
3. Hyphenation: a line ending in the OCR hyphen sign, '-', '=' (or '*' before a lowercase continuation) is joined to
   the next text line, across page breaks too.
4. Chapters: a label line (Cap./Gap./CaV/C A P. + Roman numeral, OCR variants; 'Canon primus/secundus') starts a
   chapter; the blank-line block right before it (if short) is the printed italic title = heading. Book II
   chapter I has no label: its title 'Remedium primum ...' starts it. The proem of Book I and the short
   introduction of Book II are cut as prologues.
5. Repairs (certain only): split drop caps at chapter starts ('S Ecretum' -> 'Secretum'); long s read as f before
   t, p, c, q, m (no Latin word has f before these letters) and in a closed list of words whose f-form is not
   Latin. Everything else keeps the OCR spelling.
"""
import difflib
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
SRC = os.path.join(ROOT, 'sources', 'rupescissa', 'rupescissa_latin_1561.txt')
OUT = os.path.join(ROOT, 'external', 'phase800_corpora', '_clean', 'rupescissa_quinta_essentia.json')
DEBUG = '--debug' in sys.argv

RH = re.compile(r'(?i)ess|qv|q[yu]i|rvp|rup|scis|remed|med\W|gene|cener|^\W*\d+\W*$')
SIG = re.compile(r'^[\W_]{0,3}[A-Za-z€§]{0,2}\s?[\divjl]{1,2}\W{0,2}$|^[\W_]{0,3}[A-Z€§]\s?[a-z*\d]?\W{0,2}$')
LABEL = re.compile(r'^[\W_]{0,3}[CG][aA][pPvVJ][iI]?[.,»]*([XLVIlrj1Hxvi]+)[.,iIlL]*$')
# first words of the printed italic chapter titles (OCR variants)
TITLE_START = re.compile(r'^(?:v\s+)?(?:Scie|Remed|R\s?medi|Kemed|B\s?emed|Canon|Docet|Indago|Excu|PRACTICA|'
                         r'A[dij]\s|M\s+extrah)')


def is_label(t):
    t = t.strip()
    nospace = t.replace(' ', '')
    return bool(CANON12.match(t) or (LABEL.match(nospace) and len(nospace) <= 14))
CANON12 = re.compile(r'^Canon\s+(primus|fecundus|secundus)\.?$')
HYPH_END = re.compile(r'(?:¬|-|=)\s*$')
REM1 = re.compile(r'^Remedium primum\b')

SWORDS = {'eft': 'est', 'funt': 'sunt', 'fed': 'sed', 'fic': 'sic', 'ficut': 'sicut', 'fi': 'si', 'fuper': 'super',
          'femper': 'semper', 'fe': 'se', 'fua': 'sua', 'fuae': 'suae', 'fuam': 'suam', 'fuas': 'suas',
          'fuis': 'suis', 'fuo': 'suo', 'fuos': 'suos', 'fuum': 'suum', 'femel': 'semel', 'neceffe': 'necesse',
          'Effentia': 'Essentia', 'Effentiam': 'Essentiam', 'Effentiae': 'Essentiae', 'Effentias': 'Essentias',
          'fol': 'sol', 'folis': 'solis', 'fole': 'sole', 'folem': 'solem', 'fal': 'sal', 'falis': 'salis',
          'fanguis': 'sanguis', 'fanguine': 'sanguine', 'fanguinem': 'sanguinem', 'fanguinis': 'sanguinis'}
SWORD_RX = re.compile(r'\b(' + '|'.join(sorted(SWORDS, key=len, reverse=True)) + r')\b')
FCLUSTER = re.compile(r'(?<=[A-Za-z])f(?=[tpcqm])|\bf(?=[tpcqm])')
FPREFIX = re.compile(r'\b(fecret|fimil|fimplic|fcien)')


def long_s(t):
    t = FCLUSTER.sub('s', t)
    t = FPREFIX.sub(lambda m: 's' + m.group(1)[1:], t)
    return SWORD_RX.sub(lambda m: SWORDS[m.group(1)], t)


def first_word(lines):
    for l in lines:
        w = re.findall(r'[A-Za-z]+', l)
        if w:
            return w[0]
    return ''


def pages_of(lines):
    pages, cur, blank = [], [], 0
    for l in lines:
        if not l.strip():
            blank += 1
            cur.append('')
            continue
        if blank >= 2 and cur:
            pages.append(cur)
            cur = []
        blank = 0
        cur.append(l.rstrip())
    pages.append(cur)
    return pages


def main():
    raw = open(SRC, encoding='utf-8').read().replace('\r\n', '\n').split('\n')
    s = next(i for i, l in enumerate(raw) if l.strip().startswith('LIBER '))
    e = next(i for i, l in enumerate(raw) if i > s and re.match(r'^\s*E[VP]ISTOL', l))
    pages = pages_of(raw[s:e])
    log = []
    # strip running heads (first line of every page except the first chunk)
    for k, p in enumerate(pages):
        if k == 0:
            continue
        idx = next(i for i, l in enumerate(p) if l.strip())
        if RH.search(p[idx]) and len(p[idx].strip()) < 45:
            log.append(('RH', p[idx].strip()))
            p[idx] = ''
        else:
            log.append(('RH?kept', p[idx].strip()))
    # strip signatures and catchwords at page ends
    for k, p in enumerate(pages[:-1]):
        nxt = first_word([l for l in pages[k + 1] if l.strip()])
        for _ in range(3):
            idx = max((i for i, l in enumerate(p) if l.strip()), default=None)
            if idx is None:
                break
            t = p[idx].strip()
            if SIG.match(t) and len(t) <= 6:
                log.append(('SIG', t))
                p[idx] = ''
                continue
            words = re.findall(r'[A-Za-z«]+', t)
            if len(t.split()) <= 2 and len(words) <= 2 and words and nxt and not is_label(t):
                r = max(difflib.SequenceMatcher(None, w.lower(), nxt.lower()).ratio() for w in words)
                if r >= 0.55 or any(len(w) >= 3 and w.lower()[:3] == nxt.lower()[:3] for w in words) or \
                        (len(t) <= 8 and t.endswith('-')):
                    log.append(('CATCH', t, nxt, round(r, 2)))
                    p[idx] = ''
                    continue
                log.append(('CATCH?kept', t, nxt, round(r, 2)))
            break
    # join pages: hyphen joins across the break; otherwise a blank line separates pages
    lines = []
    for p in pages:
        body = [l for l in p]
        while body and not body[0].strip():
            body.pop(0)
        while body and not body[-1].strip():
            body.pop()
        if not body:
            continue
        if lines and HYPH_END.search(lines[-1]) and not is_label(body[0]):
            lines[-1] = HYPH_END.sub('', lines[-1]) + body[0].lstrip()
            body = body[1:]
        elif lines:
            lines.append('')
        lines.extend(body)
    # within-page hyphenation
    out = []
    for l in lines:
        if out and out[-1] and l.strip() and not is_label(l) and \
                (HYPH_END.search(out[-1]) or (out[-1].rstrip().endswith('*') and re.match(r'\s*[a-z]', l))):
            out[-1] = re.sub(r'(?:¬|-|=|\*)\s*$', '', out[-1]) + l.lstrip()
        else:
            out.append(l)
    lines = out
    # chapters
    starts = []  # (line index of label, label text, book)
    book = 0
    for i, l in enumerate(lines):
        t = l.strip()
        if t.startswith('LIBER '):
            book += 1
            starts.append((i, None, book, 'BOOK'))
            continue
        if is_label(t):
            starts.append((i, t, book, 'LABEL'))
        elif book == 2 and REM1.match(t):
            starts.append((i, '', book, 'REM1'))
    chapters = []
    for j, (i, lab, bk, kind) in enumerate(starts):
        if kind == 'BOOK':
            continue
        end = starts[j + 1][0] if j + 1 < len(starts) else len(lines)
        # the next chapter's title block belongs to the next chapter: cut it here
        body = lines[i + 1:end] if kind == 'LABEL' else lines[i:end]
        chapters.append({'book': bk, 'label': lab, 'kind': kind, 'body': body, 'start': i})
    # attach title blocks: the block just before a label belongs to that label's chapter
    for c_i, c in enumerate(chapters):
        c['heading'] = ''
        if c['kind'] == 'REM1':
            # title = the first block of the body
            k = c['body'].index('') if '' in c['body'] else 0
            c['heading'], c['body'] = ' '.join(x.strip() for x in c['body'][:k]), c['body'][k:]
            continue
        if c['kind'] != 'LABEL' or c['label'].startswith('Canon'):
            continue
        prev = chapters[c_i - 1]['body'] if c_i else None
        if prev is None:
            continue
        while prev and not prev[-1].strip():
            prev.pop()
        # nearest line (within the last 6 non-blank lines) that opens a printed title
        nb = [k for k in range(len(prev) - 1, -1, -1) if prev[k].strip()][:6]
        hit = next((k for k in nb if TITLE_START.match(prev[k].strip())), None)
        if hit is not None:
            c['heading'] = ' '.join(x.strip() for x in prev[hit:] if x.strip())
            del prev[hit:]
        else:
            # the print sometimes sets the italic title after the label (Book I, Cap. V): a short first block
            body = c['body']
            while body and not body[0].strip():
                body.pop(0)
            k = body.index('') if '' in body else len(body)
            if 1 <= k <= 5 and k < len(body):
                c['heading'] = ' '.join(x.strip() for x in body[:k])
                c['body'] = body[k:]
                log.append(('TITLE-AFTER-LABEL', c['label'], c['heading'][:60]))
            else:
                log.append(('NO-TITLE', c['label']))
    # drop prologue material: everything before 'Canon primus' in book 1; book 2 intro is before REM1 (not kept)
    entries, n = [], 0
    for c in chapters:
        text = '\n'.join(c['body']).strip()
        text = re.sub(r'^([A-Z])\s+([A-Z])([a-z])', lambda m: m.group(1) + m.group(2).lower() + m.group(3), text)
        text = re.sub(r'^([A-Z])\s+([A-Z])\s+([a-z])(?=\s)', lambda m: m.group(1) + m.group(2).lower() + m.group(3),
                      text)
        text = re.sub(r'^([A-Z])\s+([A-Z])\b', lambda m: m.group(1) + m.group(2).lower(), text)
        text = long_s(re.sub(r'\s+', ' ', text)).strip()
        head = long_s(re.sub(r'\s+', ' ', c['heading'])).strip()
        n += 1
        lab = c['label'] if c['label'] else ''
        lab = re.sub(r'^[\W_]+(?=[CG])', '', lab)
        entries.append({'id': f'e{n:04d}', 'heading': head, 'heading_label': lab, 'heading_verse': '',
                        'group': f"Liber {'I' if c['book'] == 1 else 'II'}",
                        'heading_basis': 'original' if head else 'none', 'break_attested': True,
                        'subentries': [text]})
    if DEBUG:
        for x in log:
            print('LOG', x)
        for en in entries:
            sub = en['subentries'][0]
            print(en['id'], en['group'], repr(en['heading_label']), '|', en['heading'][:90], '|', sub[:60], '...',
                  sub[-50:], len(sub.split()))
    d = {
        'work_id': 'rupescissa_quinta_essentia',
        'family_id': 'rupescissa_quinta_essentia',
        'title': 'De consideratione quintae essentiae rerum omnium, books I-II',
        'author': 'John of Rupescissa (Jean de Roquetaillade)',
        'language': 'la',
        'date': 'c. 1351-1352; printed Basel 1561 (Conrad Waldkirch)',
        'genre': 'TREATISE',
        'genre_basis': 'alchemical-medical treatise on the quintessence (distillation, preparation, remedies), '
                       'in titled chapters',
        'source': 'sources/rupescissa/rupescissa_latin_1561.txt  (archive.org BIUSante_70211, djvu OCR of the '
                  'Basel 1561 print, ed. Gratarolus)',
        'licence_class': 'open',
        'entry_level': 'chapter',
        'break_basis': 'printer',
        'subentry_basis': 'none',
        'entries': entries,
        'removed': NOTES_REMOVED,
        'notes': NOTES,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as fh:
        json.dump(d, fh, ensure_ascii=False, indent=1)
    print('entries', len(entries), 'book I', sum(e['group'] == 'Liber I' for e in entries),
          'book II', sum(e['group'] == 'Liber II' for e in entries))


NOTES_REMOVED = ('title page, dedication of the editor (Gratarolus 1561), the proem of Book I and the short '
                 'introduction of Book II (prologues); everything from the appended EPISTOLA on (Arnald of '
                 'Villanova, Lull, Savonarola and the rest) and the INDEX; running heads with page numbers; '
                 'signature marks; catchwords; chapter labels (kept in heading_label)')
NOTES = (
    '66 chapters: Book I 46 (Canon primus and Canon secundus, then Cap. III-XLIV; the print, or the OCR, gives '
    'XXXI and XLIII twice, so Book I has 46 labelled chapters for 44 numbers), Book II 20 (remedies; chapter I has '
    'no label, its title "Remedium primum ..." starts it). group = the book. Every chapter start is the printer\'s '
    '(label line plus italic title), so break_basis printer and all breaks attested. Heading = the printed italic '
    'title, which the OCR reads badly (italic type): headings are noisy but complete; Book I Cap. V sets its title '
    'after the label; canons 1-2 have no title. heading_label keeps the label as OCR\'d (e.g. "CAJi VII.", '
    '"Cap. XI1X."); misread chapter numbers were repaired only for finding the breaks, not in the label. '
    'OCR quality: poor (archive.org djvu text of the 1561 print). Words are often run together or split, italic '
    'titles and drop caps are garbled, and decorative initials leave junk at chapter starts (stray digits and '
    'letters such as "T~* O ao"; the validator flags the digits as marker-like edge tokens: they are OCR debris of '
    'the initials, not page or note numbers, and were left because removing them would mean guessing). Split '
    'drop caps were rejoined where the pattern is certain ("S Ecretum" -> "Secretum"). Long s read as f: repaired '
    'only where certain, i.e. f before t, p, c, q or m (no Latin word has these clusters) and a closed list of words '
    'whose f-form is not Latin (est, sunt, sed, sic, sicut, si, super, semper, se, the sua/suus forms, semel, '
    'necesse, Essentia forms, sol, sal, sanguis forms, secret-, simil-, simplic-, scien-); every other f/s '
    'confusion is left (e.g. "fubtiles", "fecundum", "fine" for sine), so hapax and spelling features are '
    'affected. Line-end hyphens (the OCR sign, "-", "=") were joined, also across pages. Paragraph breaks in the '
    'OCR are not reliable, so each chapter is one subentry; a mid-chapter italic sub-rubric (Book I Cap. XXXIX, '
    '"Mundificantia cutim") is left inline. Author citations such as "Genesis cap. 3" are the author\'s text and '
    'are kept (validator: chapter number left in text, 2 entries). '
    'break check (chapter): 20/20 correct, seed 800. Family: own family (the German translation in '
    'sources/rupescissa is not in the corpus; if it is added it joins this family).')

if __name__ == '__main__':
    main()
