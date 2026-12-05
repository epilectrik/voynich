# -*- coding: utf-8 -*-
"""PHASE_800 corpus builder: Antidotarium Nicolai (Latin, text of the 1471 print in van den Berg 1917).

Usage: python -I build_antidotarium_nicolai.py <antidotarium_nicolai_pdftotext.txt> <out.json>

Source: the pdftotext dump of the DBNL PDF of van den Berg 1917 (the same dump from which
antidotarium_nicolai_latin.txt and _latin_plain.txt were made). Those derived files were made by a
per-paragraph Latin/Dutch vote and keep stray footnote digits and folio residue, so this script goes
back to the dump and works block by block:
  * pages are cut at the running head; the trailing footnote block of each page is dropped;
  * the body is cut at the edition's headers: Dutch '+N. Name' / letter '[A]', Latin 'N.' (the
    marginal sequence number of the 1471 copy) and the editor's L2 insertions (doubled title line);
  * header-less top-of-page blocks are assigned to Dutch or Latin by marker words and symbols;
  * Latin blocks are joined into one stream; Dutch blocks and L2 insertions are dropped.
Entries: one per numbered Latin preparation, i.e. one per printed initial (two-capital word).
A pre-line between the number and the initial is a title (if it is a prefix of the opening words)
or a mnemonic verse (heading_verse).
"""
import json
import re
import sys

RUNHEAD = re.compile(r'^\s*Antidotarium Nicola')
PAGENO = re.compile(r'^\s*(?:\d+|[IVXLC]+)\s*$')
FN_LINE = re.compile(r'^\s*\d+\)?\s+\S')            # footnote line: '12) ...' (paren sometimes lost)
FN_CONT = re.compile(r'^\s{5,}\S')                    # indented footnote continuation
DUTCH_HDR = re.compile(r'^\s*(?:\+\s*)*\d+\.\s+\S')   # '+3. Acharistum', '103. Syroop ...'
LETTER_HDR = re.compile(r'^\s*\[[A-Z ,]+\]\s*$')       # '[A]', '[F, G, H, I, K, L]'
LATIN_NUM = re.compile(r'^\s*(\d+)\.\s*(?:\+\s*fol\..*)?$')
INITIAL = re.compile(r'^\s*([A-Z][A-Z]+)([a-z])')      # printed initial: 'AUrea', 'ACHaristum'
DU_WORDS = set('ende nemt iegen jegen es dat die men van goet elx elcs met sal salt een vanden vander '
               'dats gnouch het hets oec si saels wel ofte of'.split())
LA_WORDS = set('recipe valet datur est et cum vel quod ad dicitur sufficit contra ana fit ponatur que '
               'omnia libra libras uncias detur'.split())


def page_split(lines):
    pages, cur = [], []
    for l in lines:
        if RUNHEAD.match(l):
            pages.append(cur)
            cur = []
        else:
            cur.append(l)
    pages.append(cur)
    return pages


def strip_footnotes(pg):
    """Drop the page-number line and the trailing footnote block (footnotes sit at the page foot)."""
    pg = [l for l in pg if l.strip()]
    if pg and PAGENO.match(pg[0]):
        pg = pg[1:]
    # earliest j such that pg[j] is a footnote line and every later line is a footnote line,
    # an indented continuation, or a bare marker
    j = len(pg)
    for i in range(len(pg) - 1, -1, -1):
        l = pg[i]
        if FN_LINE.match(l) and not LATIN_NUM.match(l):
            j = i
        elif FN_CONT.match(l) and not LATIN_NUM.match(l):
            continue
        else:
            break
    return pg[:j]


def lang_of(lines):
    txt = ' '.join(lines)
    toks = re.findall(r'[a-zA-Z]+', txt.lower())
    d = sum(t in DU_WORDS for t in toks) + 2 * txt.count('¶')
    la = sum(t in LA_WORDS for t in toks) + 2 * len(re.findall(r'ān̄|\.[ivx]+\.', txt))
    d += len(re.findall(r'\.\d+\.\s*[ʒ℥℈℔]', txt))
    if la > d:
        return 'L'
    if d > la:
        return 'D'
    return '?'


def blocks_of(pg):
    """Cut a page body into (kind, lines) blocks at headers. kind: 'cont', 'D', 'L', 'L2'."""
    out, cur, kind = [], [], 'cont'
    i = 0
    while i < len(pg):
        l = pg[i]
        nxt = pg[i + 1] if i + 1 < len(pg) else ''
        # L2 insertion: a short title line starting with a printed initial, repeated as the next line's opening
        t1 = re.sub(r'\d+\)', '', l).strip().rstrip('.').strip()
        t2 = re.sub(r'\d+\)', '', nxt).strip()
        m_l2 = (re.match(r'^[A-Z][A-Z]', t1) and len(t1) < 60 and len(t1.split()) <= 5 and t2.startswith(t1)
                and len(t2) > len(t1))
        if LATIN_NUM.match(l):
            out.append((kind, cur)); cur, kind = [l], 'L'
        elif DUTCH_HDR.match(l) or LETTER_HDR.match(l):
            out.append((kind, cur)); cur, kind = [l], 'D'
        elif m_l2:
            out.append((kind, cur)); cur, kind = [l], 'L2'
        else:
            cur.append(l)
        i += 1
    out.append((kind, cur))
    return [(k, c) for k, c in out if c]


FOLIO = re.compile(r'\(?\+?\s*f(?:ol)?\.?\s*\d+\.?\s*[rv]\.?(?:\s*[ab]\.?)*(?:\s*;\s*\d+\s*[rv]\.?(?:[ab]\.?)*)*\s*\)?')


def clean_line(l):
    l = re.sub(r'\s+\+\s*\d+\.\s*$', '', l)          # marginal sequence numbers of inline variants ('+63.')
    l = FOLIO.sub(' ', l)
    l = l.replace('+', ' ')
    return l.strip()


def clean_text(t):
    t = FOLIO.sub(' ', t)                             # folio references split over two lines
    t = re.sub(r'ān(\d+)̄\s*\)', 'ān̄', t)             # 'ān8̄ )' -> 'ān̄'
    t = re.sub(r'(?:\d+\))+(?:\d+(?=[\s.,:;]))?', '', t)  # footnote references '4)', '5)6)', '17)18 '
    t = re.sub(r'(\.[ivxlcm]+\.)\d+(?=\s)', r'\1', t)  # reference whose paren was lost ('.ʒ.ii.16 gummi')
    t = t.replace('ʒ2;', ' ʒ')                          # pdftotext glyph residue ('piperisʒ2;.vi.')
    t = re.sub(r'\(\s*\)', ' ', t)                    # emptied parentheses
    t = re.sub(r'\s{2,}', ' ', t)
    return t.strip()


def join_lines(lines):
    out = ''
    for l in lines:
        l = clean_line(l)
        if not l:
            continue
        if out.endswith('-') and not out.endswith(' -'):
            out = out[:-1] + l
        else:
            out = (out + ' ' + l) if out else l
    return out


def fix_initial(w):
    # 'DIamoron' -> 'Diamoron'; capital V of the print is the u/v letter: 'RVbea' -> 'Rubea'
    m = re.match(r'^([A-Z])([A-Z]+)(.*)$', w)
    return m.group(1) + m.group(2).lower().replace('v', 'u') + m.group(3)


NOTES = (
    'Entries: one per preparation of the 1471 print, cut at the printed initial (the print left the capital open; '
    'an annotator of the copy drew it and numbered each preparation in the margin; the edition prints the initial as '
    'two capitals, AUrea, and the marginal number as a line "N."). The edition sets the Latin facing the Dutch MS, '
    'out of the print\'s order; entries are put back in the print\'s order by that marginal number (alphabetical, '
    'Aurea ... Zinziber conditum). heading_label = that marginal number (annotator\'s, not the printer\'s). '
    'heading_verse = the mnemonic hexameter set before 21 recipes. heading = a separate title line (9 recipes, '
    '"Oleum rosatum", "Pilule auree"; the edition marks these as only in L1); elsewhere heading is empty because the '
    'name opens the first sentence ("Aurea alexandrina dicta est ab auro") and is left in the text. For the 8 titled '
    'recipes the opening name therefore repeats the title (validator WARN): this is the print\'s own wording. '
    'Two-capital initials repaired to normal case (DIamoron -> Diamoron; capital V of the print as u: RVbea -> Rubea, '
    'QVadrumeron -> Quadrumeron). Recipes without the two-capital form: 48 Filoantropos (OCR Flloantropos repaired), 52 '
    'Ydrocopion, 145 Yerapigra (only the first letter capital), 90-91 "Ilule" -> Pilule (initial left blank in the '
    'copy; restored), 103 Syrupus violatus (no initial; kept as an entry because the edition gives it its own '
    'numbered paragraph; doubtful break). Number 104 (syrupus nenufarinus) stands mid-sentence and is merged into 103; '
    'the inline variants marked only in the margin (+32 mel myrtinum, +60 mel violatum, +63-65 olea) stay inside '
    'their recipe. "Eodem modo fit zucharum violatum" (97) has its own initial and is an entry. Arabic numerals inside '
    'quantities (".ʒ.1.") are as printed in the edition and kept (validator edge flag "1" in 3 entries). Symbols '
    'ān̄ ʒ ℈ ℥ Ѕ ℔ kept as printed. Text is the 1917 edition\'s, which corrected the print\'s misprints from the 1581 '
    'edition. break check (recipe): 20/20 correct, seed 800. No group level. Family: none found beyond the work '
    'itself (the Middle Dutch translation printed beside it is not used).')


def main():
    src, outp = sys.argv[1], sys.argv[2]
    L = open(src, encoding='utf-8').read().splitlines()
    start = next(i for i, l in enumerate(L) if l.strip() == 'Incipit Antidotarium Nicolai.')
    end = next(i for i, l in enumerate(L) if l.strip().startswith('[Woordenlijst]'))
    pages = page_split(L[start:end])
    stream = []          # Latin lines, with ('NUM', n) markers
    l2_dropped = []
    last_lang = 'L'
    latin_mode = 'L'     # the open Latin block is a 1471 recipe ('L') or an editor's L2 insertion ('L2')
    log = []
    for pno, pg in enumerate(pages):
        body = strip_footnotes(pg)
        for kind, lines in blocks_of(body):
            if kind == 'cont':
                kind = lang_of(lines)
                if kind == '?':
                    # ingredient-only continuation: fall back on symbols, else on the page's other blocks
                    kind = 'L' if re.search(r'ān̄|\.[ivx]+\.', ' '.join(lines)) else last_lang
                if kind == 'L' and latin_mode == 'L2':
                    kind = 'L2cont'          # an L2 insertion running over a page break
                log.append((pno, kind, ' '.join(lines)[:70]))
            if kind == 'D':
                continue
            if kind in ('L2', 'L2cont'):
                if kind == 'L2':
                    l2_dropped.append(re.sub(r'\d+\)', '', lines[0]).strip())
                last_lang, latin_mode = 'L', 'L2'
                continue
            if kind == 'L' and any(LATIN_NUM.match(l) for l in lines):
                latin_mode = 'L'
            last_lang = 'L'
            for l in lines:
                m = LATIN_NUM.match(l)
                if m:
                    stream.append(('NUM', int(m.group(1))))
                else:
                    stream.append(('TXT', l))
    # cut the afterword ('ET quia sufficienter ...') and colophon
    cut = next(i for i, (k, v) in enumerate(stream) if k == 'TXT' and re.match(r'^\s*ET\d*\)?\s+quia\s+sufficienter', v))
    stream = stream[:cut]
    # entries: blocks starting at NUM
    ents_raw, cur = [], None
    for k, v in stream:
        if k == 'NUM':
            cur = {'num': v, 'lines': []}
            ents_raw.append(cur)
        elif cur is not None:
            cur['lines'].append(v)
    entries, problems = [], []
    for e in ents_raw:
        lines = e['lines']
        idx = next((i for i, l in enumerate(lines) if INITIAL.match(l)), None)
        if idx is None:
            first = clean_text(join_lines(lines[:1]))
            if first[:1].islower():
                # number set by the editor mid-sentence (marginal number, no printed break): continuation
                if entries:
                    entries[-1]['text'] += ' ' + clean_text(join_lines(lines))
                    problems.append(f"block {e['num']} merged into {entries[-1]['num']} (starts lower case)")
                continue
            # initial not drawn in the copy: a pre-line ends with '+' and the recipe line follows
            idx = 1 if (len(lines) > 1 and lines[0].rstrip().endswith('+')) else 0
            problems.append(f"block {e['num']}: no two-capital initial; recipe starts '{clean_line(lines[idx])[:30]}'")
        pre = clean_text(join_lines(lines[:idx]))
        body = clean_text(join_lines(lines[idx:]))
        body = re.sub(r'^([A-Z][A-Z]+[a-z]\w*)', lambda m: fix_initial(m.group(1)), body)
        # OCR of the initial 'FI' as 'Fl' + 'l'; an initial left blank in the copy ('[P]ilule')
        body = re.sub(r'^Flloantropos', 'Filoantropos', body)
        body = re.sub(r'^Ilule\b', 'Pilule', body)
        # further printed initials inside one numbered block would be missed entries
        for l in lines[idx + 1:]:
            if INITIAL.match(l):
                problems.append(f"second initial in block {e['num']}: {l.strip()[:40]}")
        heading, verse = '', ''
        if pre:
            # a title line (only in L1: 'Oleum rosatum', 'Pilule auree') has at most 3 words; a verse has more
            pw, bw = re.findall(r'\w+', pre.lower()), re.findall(r'\w+', body.lower())
            if len(pw) <= 3 and bw and pw[0][:3] == bw[0][:3]:
                heading = pre.rstrip('.').strip()
            else:
                verse = pre
        entries.append({'num': e['num'], 'heading': heading, 'verse': verse, 'text': body})
    # restore the order of the 1471 print (the edition sets the Latin facing the Dutch MS order)
    nums = [e['num'] for e in entries]
    if len(set(nums)) != len(nums):
        problems.append('duplicate sequence numbers')
    entries.sort(key=lambda e: e['num'])
    out_entries = []
    for i, e in enumerate(entries, 1):
        out_entries.append({'id': f'e{i:04d}', 'heading': e['heading'], 'heading_label': f"{e['num']}.",
                            'heading_verse': e['verse'], 'group': '',
                            'heading_basis': 'original' if e['heading'] else 'none',
                            'break_attested': True, 'subentries': [e['text']]})
    doc = {
        'work_id': 'antidotarium_nicolai',
        'family_id': 'antidotarium_nicolai',
        'title': 'Antidotarium Nicolai (Latin text of the editio princeps, Venice: Jenson 1471)',
        'author': 'Nicolaus (Salernitanus)',
        'language': 'la',
        'date': '12th c. (text of the 1471 print)',
        'genre': 'RECIPE',
        'genre_basis': 'catalogue subject: antidotarium (compound medicines, one preparation per recipe)',
        'source': 'sources/antidotarium_nicolai/antidotarium_nicolai_pdftotext.txt (pdftotext of W.S. van den Berg, '
                  'Antidotarium Nicolai, Leiden: Brill 1917, DBNL _ant004wsva01_01); Latin = 1471 print (L1)',
        'licence_class': 'open',
        'entry_level': 'recipe',
        'break_basis': 'printer',
        'subentry_basis': 'none',
        'entries': out_entries,
        'removed': ('editor\'s introduction, preparation table and glossary (Woordenlijst); the Middle Dutch '
                    'parallel text (MS Brussels 15624-15641) on facing pages; the Latin prologue (Incipit ... EGO '
                    'Nicolaus ...) and afterword on weights (ET quia sufficienter ...) and the colophon; footnotes '
                    '(variant readings of L2, F1, F2, NM); footnote reference numerals; running heads, page numbers, '
                    'folio references of the 1471 copy (+fol. N r., (fol. N v.)); marginal sequence numbers of inline '
                    'variants (+32., +60., +63.-65.); the editor\'s insertions from the 1581 edition (L2), printed '
                    'with a doubled title line: ' + '; '.join(l2_dropped)),
        'notes': '',
    }
    doc['notes'] = NOTES
    json.dump(doc, open(outp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if len(sys.argv) > 3:   # optional debug log
        with open(sys.argv[3], 'w', encoding='utf-8') as f:
            f.write('\n'.join(problems) + '\n')
            f.write('\n'.join(f'{p} {k} {s}' for p, k, s in log))
    print('entries', len(out_entries), 'L2 dropped', len(l2_dropped), 'problems', len(problems))
    for p in problems:
        print('  ', p)


if __name__ == '__main__':
    main()
