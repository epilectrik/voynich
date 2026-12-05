# -*- coding: utf-8 -*-
"""PHASE_800 corpus: Firmicus Maternus, Mathesis, Books II-VIII (Kroll-Skutsch-Ziegler text on LacusCurtius)
-> cleaned entries. Regex only; the HTML pages are untrusted data.

Entries: the edition's chapters (H3 headings; in Book VII the chapter anchors). Group = the book.
Removed: the chapters the edition labels Praefatio / Prooemium; editors' supplements <...>; words the editors delete
[...] (a bracketed rubric at the very start of a chapter is kept as its heading); cruces; lacuna asterisks; section
numbers; page numbers; tables; Thayer's notes and note markers; navigation.
Sub-entries: the paragraphs of the web edition (editorial).
Run: python -I build_firmicus_mathesis.py
"""
import html
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import astro_common as ac  # noqa: E402

WORK = 'firmicus_mathesis'
BOOKS = ['2', '3', '4', '5', '6', '7', '8']
ROMAN = {'2': 'II', '3': 'III', '4': 'IV', '5': 'V', '6': 'VI', '7': 'VII', '8': 'VIII'}
RUB_OPEN, RUB_CLOSE = '\x03', '\x04'
SPAN_TAG = re.compile(r'<(/?)SPAN\b[^>]*>', re.I)


def replace_spans(t, cls, fn):
    """Replace each <SPAN CLASS=cls ...>...</SPAN> (nesting-aware) with fn(inner_html)."""
    opener = re.compile(r'<SPAN\b[^>]*CLASS="?' + cls + r'\b[^>]*>', re.I)
    out, pos = [], 0
    while True:
        m = opener.search(t, pos)
        if not m:
            break
        depth, i = 1, m.end()
        while depth:
            n = SPAN_TAG.search(t, i)
            if n is None:
                raise SystemExit(f'unbalanced span {cls} at {m.start()}')
            depth += -1 if n.group(1) else 1
            i = n.end()
        out.append(t[pos:m.start()])
        out.append(fn(t[m.end():n.start()]))
        pos = i
    out.append(t[pos:])
    return ''.join(out)


def plain(s):
    s = re.sub(r'<[^>]+>', ' ', s)
    return re.sub(r'\s+', ' ', html.unescape(s)).strip()


STATS = {'emend': 0, 'deleted': 0, 'rubric': 0, 'tables': 0, 'crux': 0}


def book_text(b):
    raw = open(ac.raw_path('firmicus_mathesis', f'book_{b}.html'), encoding='utf-8', errors='replace').read()
    start = raw.index('<H2 CLASS="start2"')
    ends = [raw.find(x, start) for x in ('<HR CLASS="endnotes"', '<TABLE CLASS="footer"')]
    t = raw[start:min(e for e in ends if e > 0)]
    t = re.sub(r'<!--.*?-->', ' ', t, flags=re.S)
    t = re.sub(r'<(script|style)\b.*?</\1>', ' ', t, flags=re.S | re.I)
    # popup handlers carry HTML inside attribute strings: drop the attribute values before any tag processing
    STATS['popups'] = STATS.get('popups', 0) + len(re.findall(r'onMouseOver=', t, re.I))
    t = re.sub(r'\s(?:onMouseOver|onMouseOut)="[^"]*"', ' ', t, flags=re.I)
    t = re.sub(r'<A CLASS="(?:comment|correction)"[^>]*>.*?</A>', '', t, flags=re.S)   # Thayer's markers
    t = re.sub(r'<H2\b.*?</H2>', ' ', t, flags=re.S | re.I)                     # book title
    STATS['tables'] += len(re.findall(r'<TABLE\b', t, re.I))
    t = re.sub(r'<TABLE\b.*?</TABLE>', '\n<P>\n', t, flags=re.S | re.I)          # in-text tables
    t = re.sub(r'<A ID="p\d+">\s*<SPAN CLASS="pagenum">.*?</SPAN>\s*</A>', ' ', t, flags=re.S)
    t = re.sub(r'<SPAN CLASS="pagenum">.*?</SPAN>', ' ', t, flags=re.S)
    t = re.sub(r'<A CLASS="sec"[^>]*>[^<]*</A>', ' ', t)                          # editors' section numbers
    t = re.sub(r'<A CLASS="ref"[^>]*>.*?</A>', '', t, flags=re.S)                 # Thayer's note markers
    t = re.sub(r'<A CLASS="chapter" NAME="(\d+)">\d+</A>', r'\n@@CHAP \1\n', t)   # Book VII chapter anchors
    t = t.replace('&#8288;', '')

    def h3(m):   # editors' angle brackets are protected from the tag stripper as ‹ ›
        return '\n@@H3 ' + plain(m.group(1)).replace('<', '‹').replace('>', '›') + '\n'
    t = re.sub(r'<H3\b[^>]*>(.*?)</H3>', h3, t, flags=re.S | re.I)

    def emend(inner):
        STATS['emend'] += 1
        return ''

    def deleted(inner):
        return RUB_OPEN + plain(inner) + RUB_CLOSE

    def crux(inner):
        STATS['crux'] += 1
        return ''
    t = replace_spans(t, 'emend', emend)
    t = replace_spans(t, 'poor_reading', deleted)
    t = replace_spans(t, 'crux', crux)
    t = replace_spans(t, 'asterisks?', lambda inner: ' ')
    t = re.sub(r'<P\b[^>]*>', '\n\n', t, flags=re.I)
    STATS['italic_rubrics'] = STATS.get('italic_rubrics', 0) + len(re.findall(r'<I>', t))
    t = re.sub(r'<I>', '\n\n', t)       # italic sub-rubrics (Book IV: "A Saturno Luna ad Iovem.") start a sub-entry
    t = re.sub(r'<BR\s*/?>', ' ', t, flags=re.I)
    t = re.sub(r'<[^>]+>', ' ', t)
    t = html.unescape(t).replace('⁠', '').replace('†', ' ')
    t = re.sub(r'(?:[ \t\xa0]*\.[ \t\xa0]*){4,}', ' … ', t)                       # lacuna dots (one line)
    return t


HEAD = re.compile(r'^(?:p\d+\s+)?([IVXLC]+\.)?\s*(.*)$')


def parse_heading(s):
    """'III. De Altitudinibus ...' -> ('De Altitudinibus ...', 'III.', kind) kind: title / supplied / bracketed / none"""
    m = HEAD.match(s.strip())
    label, rest = (m.group(1) or ''), m.group(2).strip()
    if not rest:
        return '', label, 'none'
    if re.match(r'^‹?(?:Praefatio|Prooemium)›?$', rest):
        return rest.strip('‹›'), label, 'proem'
    if rest.startswith('‹') and rest.rstrip('.').endswith('›'):
        return '', label, 'supplied'
    if rest.startswith('[') and rest.rstrip('.').endswith(']'):
        return rest.strip('[]. ').strip(), label, 'bracketed'
    rest = re.sub(r'\s+', ' ', re.sub(r'‹[^›]*›', ' ', rest)).strip()   # a supplied word inside a title
    return rest, label, 'title'


def main():
    entries, removed_proems, supplied = [], [], []
    kinds = {}
    for b in BOOKS:
        t = book_text(b)
        parts = re.split(r'\n(@@H3 [^\n]*|@@CHAP \d+)\n', t)
        assert not parts[0].strip(), (b, parts[0][:80])
        for k in range(1, len(parts), 2):
            marker, body = parts[k], parts[k + 1]
            if marker.startswith('@@H3'):
                heading, label, kind = parse_heading(marker[5:])
            else:
                heading, label, kind = '', marker.split()[1], 'none'
            paras = [re.sub(r'\s+', ' ', p).strip() for p in re.split(r'\n\s*\n', body)]
            paras = [p for p in paras if re.search(r'[^\W\d_]', p.replace(RUB_OPEN, '').replace(RUB_CLOSE, ''))]
            # a bracketed rubric at the very start of the chapter's text is the chapter's (transmitted) title
            if paras and paras[0].startswith(RUB_OPEN) and not heading:
                rub = paras[0][1:paras[0].index(RUB_CLOSE)]
                paras[0] = paras[0][paras[0].index(RUB_CLOSE) + 1:].strip()
                heading, kind = rub.strip('[]. ').strip(), 'bracketed'
                STATS['rubric'] += 1
                if not paras[0]:
                    paras = paras[1:]
            # other [deleted] words are removed
            STATS['deleted'] += sum(p.count(RUB_OPEN) for p in paras)
            paras = [re.sub(RUB_OPEN + '[^' + RUB_CLOSE + ']*' + RUB_CLOSE, ' ', p) for p in paras]
            paras = [re.sub(r'\s+([.,;:])', r'\1', re.sub(r'\s+', ' ', p)).strip() for p in paras]
            paras = [p for p in paras if re.search(r'[^\W\d_]', p)]
            if kind == 'proem':
                removed_proems.append(f'{ROMAN[b]} {heading}')
                continue
            if kind == 'supplied':
                supplied.append(f'{ROMAN[b]}.{label}')
            if not paras:
                print('WARN empty chapter', b, label, heading)
                continue
            kinds[kind] = kinds.get(kind, 0) + 1
            entries.append(ac.entry(0, heading, f'{label}' if label else '',
                                    kind in ('title', 'bracketed'), paras, group=f'Book {ROMAN[b]}',
                                    heading_basis='original' if heading else 'none'))
    for e in entries:
        if not e['heading']:
            e['heading_basis'] = 'none'
    print('stats', STATS, 'kinds', kinds)
    print('proems removed', removed_proems, 'supplied titles', supplied)
    meta = {
        'work_id': WORK, 'family_id': WORK,
        'title': 'Mathesis, Books II-VIII',
        'author': 'Iulius Firmicus Maternus', 'language': 'la', 'date': 'c. 335',
        'genre': 'ASTRO', 'subtype': 'astrological_treatise',
        'genre_basis': 'catalogue subject: astrology (genethlialogy), late antique Latin handbook',
        'source': ('external/phase800_corpora/firmicus_mathesis/book_2.html ... book_8.html  (LacusCurtius, '
                   'B. Thayer, text of Kroll, Skutsch and Ziegler, Teubner 1897-1913; public domain text)'),
        'licence_class': 'open',
        'entry_level': 'chapter',
        'break_basis': 'editor', 'subentry_basis': 'editor',
        'removed': ('Book I (not requested: an apology for astrology) and the four chapters the edition labels '
                    'Praefatio / Prooemium (II, III, IV, V); editors\' supplements in angle brackets (749 spans, '
                    'including five supplied chapter titles: II.X, II.XI, II.XXVIII, III.XIV, IV.XX); words the '
                    'editors delete in square brackets (464 spans; bracketed sub-rubrics in Books V-VI included); '
                    '136 cruces; lacuna asterisks; editors\' section numbers; page numbers; 13 in-text tables; '
                    'Thayer\'s notes, note markers, comment/correction markers and popup texts; navigation. Lacuna '
                    'dots are kept as a single "…".'),
        'notes': (
            'break check (entry: chapter): 20/20 correct, seed 800 (each sampled start is a chapter of the '
            'edition at a topical boundary; 15 of the 20 also carry a transmitted or bracketed rubric). '
            'Entries are the chapters of the Kroll-Skutsch-Ziegler edition (H3 heads; in Book VII, which has one '
            'head only, the chapter anchors 2-26); group = the book (7 groups). heading_label is the edition\'s '
            'chapter numeral (Roman; Arabic for the Book VII anchors). '
            'Headings: 53 chapters have a transmitted title in the head; 88 have a rubric that the editors print '
            'in square brackets (in the head, or at the very start of the chapter text, as in all of Book VII '
            'and most of VI and VIII); these are kept as heading (heading_basis original) although the editors '
            'judge them not Firmicus\'s own; 34 chapters have only the editors\' numeral or a supplied title '
            '(heading empty, heading_basis none, break_attested false). break_basis is editor because the '
            'chapter division and numbering are the edition\'s; break_attested marks chapters whose start '
            'carries a transmitted or bracketed rubric (141 of 175). Bracket conventions are taken to be the '
            'Teubner ones (<> supplied, [] deleted); the web page gives no legend. '
            'Book VII is split at its anchors because every anchor chapter (2-26) opens with a transmitted '
            '(bracketed) rubric. Chapters VI.1, VII.1 and VIII.1 are proems addressed to Mavortius (or the oath '
            'of secrecy); they are kept because the edition numbers them as chapters. '
            'Sub-entries are the paragraphs of the web edition (editorial), with a new sub-entry also at each '
            'italic sub-rubric (Book IV: "A Saturno Luna ad Iovem." etc., kept in the text; Books V-VI: bracketed '
            'sub-rubrics such as "[Horoscopus in Ariete.]", whose words are removed). Chapter VI.31 is very long '
            '(5.2K tokens, 108 paragraphs). '
            'Quality: LacusCurtius marks Books II, III, V and VIII as proofread, Books IV and VI as proofread only '
            'in part ("THRU yyy"), and Book VII as not proofread; expect transcription slips there (for example '
            '"Se servili genitura" at VII.4). Removing supplements leaves a few sentences that begin mid-clause '
            '(e.g. VIII.6). '
            'Dependence: no other work of this set shares its text; family_id = work_id.'),
    }
    return meta, entries


if __name__ == '__main__':
    meta, entries = main()
    ac.write(ac.clean_path(WORK), meta, entries)
