# -*- coding: utf-8 -*-
"""PHASE_800 corpus builder: Annales Fuldenses (MGH SS rer. Germ. 7, ed. Kurze 1891; openMGH TEI, CC BY 4.0).

Usage: python -I build_annales_fuldenses.py <bsb00000760.zip> <out.json>

Regex-only TEI reading (no XML parser, no DTD). One entry per annal year, in the edition's order:
Pars I (to 838), Pars II (838-863), Pars III (864-887), Continuatio Ratisbonensis (882-897),
Continuationes Altahenses (897-901). Overlapping years of two parts stay as separate entries.
Rules (see the JSON 'removed' and 'notes' fields):
- left parallel columns on pp. 63-64 (Appendices partis secundae) dropped; right columns (Pars III) kept;
- split words rejoined from the TEI word pairs (printed spelling, not the lemma); other line-end hyphens joined;
- square brackets dropped with their content; round brackets kept without the brackets (one recension);
  angle brackets dropped with their content; editorial notes and the appended Fulda short annal cut;
- year: the editor's bold Arabic year opens a section; the manuscript's Roman year that follows goes to
  heading_label; Pars I has only the Roman years at line starts.
"""
import html
import json
import re
import sys
import zipfile

ROMAN_LINE = re.compile(r'^\s*(D[CO]{2}[CDLXVIOT]*\.)(?=\s)')       # Pars I year lines (715-838)
LABEL = re.compile(r'^\s*((?:M|D)[CDLXVIOT]*\.)(?:[a-z](?=\s))?\s*')  # MS year numeral at section start
EDYEAR = re.compile(r'^\s*\{B:\s*\[?(\d{3,4})\]?\.\s*\}\s*$|^\s*(\d{3,4})\.\s*$')
PART_END_NOTE = re.compile(r"\s*H[nu]c ?usque [A-Z]\w+\.\s*$")       # 'hucusque <author>' note closing a part
PART_NAMES = ['I (Seligenstadensis)', 'II (Fuldensis)', 'III (Mogontiacensis)', 'Continuatio Ratisbonensis',
              'Continuationes Altahenses']


def roman(s):
    s = s.upper().replace('O', 'C').replace('T', 'I').rstrip('.')
    v = {'M': 1000, 'D': 500, 'C': 100, 'L': 50, 'X': 10, 'V': 5, 'I': 1}
    tot = 0
    for i, ch in enumerate(s):
        x = v.get(ch, 0)
        nxt = v.get(s[i + 1], 0) if i + 1 < len(s) else 0
        tot += -x if x < nxt else x
    return tot


def load(zpath):
    z = zipfile.ZipFile(zpath)
    t = z.read(z.namelist()[0]).decode('utf-8')
    b = t[t.index('<body>'):t.index('</body>')]
    # 1. drop the left parallel columns: <cb n="1" spanTo="#cbK"/> ... <anchor xml:id="cbK"/>
    ncol = 0

    def dropcol(m):
        nonlocal ncol
        ncol += 1
        assert '<div' not in m.group(2) and '</div' not in m.group(2), 'div inside a dropped column'
        return ''
    b = re.sub(r'<cb type="parallel" n="1" spanTo="#(cb\d+)"/>(.*?)<anchor xml:id="\1"/>', dropcol, b, flags=re.S)
    assert ncol == 3, ncol
    b = re.sub(r'<cb[^>]*/>|<anchor[^>]*/>', '', b)
    # 2. split words: join the printed halves of each TEI word pair
    pairs = list(re.finditer(r'<w\s+lemma="[^"]*"\s+xml:id="(w\d+)"\s+corresp="#(w\d+)\s+#(w\d+)">(.*?)</w>', b, re.S))
    byid = {m.group(1): m for m in pairs}
    rep, joined, orphan = [], 0, 0
    for m in pairs:
        wid, a, c = m.group(1), m.group(2), m.group(3)
        if wid != a:
            continue
        first = re.sub(r'<[^>]+>', '', m.group(4))
        if c in byid:
            second = re.sub(r'<[^>]+>', '', byid[c].group(4))
            rep.append((m.start(), m.end(), re.sub(r'[-\u00ac]$', '', first) + second))
            rep.append((byid[c].start(), byid[c].end(), '\x02'))
            joined += 1
        else:
            rep.append((m.start(), m.end(), first))
            orphan += 1
    for s, e, x in sorted(rep, reverse=True):
        b = b[:s] + x + b[e:]
    b = re.sub(r'<w\b[^>]*>(.*?)</w>', r'\1', b, flags=re.S)
    # 3. structure markers, then strip tags
    b = re.sub(r'<pb[^>]*/>', '', b)
    b = re.sub(r'<lb[^>]*/>', '\n', b)
    b = re.sub(r'<div type="section">', '\n@@SEC\n', b)
    b = re.sub(r'<div type="part">', '\n@@PART\n', b)
    b = re.sub(r'<hi rend="BOLD">(.*?)</hi>', r'{B:\1}', b, flags=re.S)
    b = re.sub(r'<[^>]+>', '', b)
    b = html.unescape(b)
    b = re.sub(r'\s*\x02', '', b)                       # second half of a joined word: glue what followed
    b = re.sub(r'(\w)-[ \t]*\n\s*(?=\w)', r'\1', b)      # remaining line-end hyphens (orphaned pairs)
    return b, joined, orphan


def clean_text(s):
    s = re.sub(r'\b(\w{1,2})\[[^\]]*\](?=[\s.,;:])', '', s)   # fragment + bracketed supplement (lacuna fill)
    s = re.sub(r'\[[^\]]*\]', '', s)                            # other square brackets: other recension / supplement
    s = re.sub(r'\(FINIS PRIMAE RECENSIONIS\)\.?', '', s)
    s = re.sub(r'\(([^()]*)\)', r'\1', s)                       # round brackets: keep the reading, drop brackets
    s = re.sub(r'\u3008[^\u3009]*\u3009', '', s)                # angle-bracket editorial additions
    s = s.replace('\u066d', '').replace('\u2032', '').replace('\u2020', '')
    s = re.sub(r'\{B:([^}]*)\}', r'\1', s)
    s = re.sub(r'\s+', ' ', s).strip()
    s = re.sub(r'\s+([,.;:])', r'\1', s)
    return s


def main():
    zpath, out = sys.argv[1], sys.argv[2]
    b, joined, orphan = load(zpath)
    parts = b.split('\n@@PART\n')[1:]
    assert len(parts) == 5, len(parts)
    entries = []

    def add(pi, year, label, text_parts, attested):
        subs = [clean_text(x) for x in text_parts]
        subs = [x for x in subs if re.search(r'[^\W\d_]', x)]
        if not subs:
            return False
        entries.append({'heading': '', 'heading_label': label, 'heading_verse': '', 'group': '',
                        'heading_basis': 'none', 'break_attested': attested, 'subentries': subs,
                        'part': PART_NAMES[pi], 'year': year})
        return True

    empty = []
    # Pars I: title lines, then the 714 opening, then one entry per Roman year line
    p = parts[0]
    lines = p.split('\n')
    start = next(i for i, l in enumerate(lines) if re.match(r'\s*GESTA\b', l)) + 1
    body = '\n'.join(lines[start:])
    body = re.sub(PART_END_NOTE, '\n', body.rstrip())
    chunks, cur, curlab = [], [], ''
    for l in body.split('\n'):
        m = ROMAN_LINE.match(l)
        if m:
            chunks.append((curlab, '\n'.join(cur)))
            curlab, cur = m.group(1), [l[m.end():]]
        else:
            cur.append(l)
    chunks.append((curlab, '\n'.join(cur)))
    for k, (lab, txt) in enumerate(chunks):
        yr = 714 if k == 0 else roman(lab)
        if not add(0, yr, lab, [txt], True):
            empty.append((0, yr))
    # Pars II-V: sections opened by the editor's year
    for pi in range(1, 5):
        p = re.sub(PART_END_NOTE, '\n', parts[pi].rstrip())
        if pi == 4:
            p = re.split(r'\n\s*DCCXLII\.\s*\u2020', p)[0]          # appended Fulda short annal (pp. 137-138)
        secs = p.split('\n@@SEC\n')[1:]
        cur = None
        for s in secs:
            ls = [l for l in s.split('\n') if l.strip()]
            m = EDYEAR.match(ls[0]) if ls else None
            if not m:
                # a section without a year: chapter of a document quoted inside the year (Pars II, 863)
                txt = '\n'.join(ls)
                txt = re.sub(r'\.?\s*CAP\.\s*[IVXL]+\.', '.', txt)
                cur[1].append(txt)
                continue
            if cur:
                if not add(pi, cur[0], cur[2], cur[1], cur[3]):
                    empty.append((pi, cur[0]))
            yr = int(m.group(1) or m.group(2))
            txt = '\n'.join(ls[1:])
            lm = LABEL.match(txt)
            lab = lm.group(1) if lm else ''
            if lm:
                txt = txt[lm.end():]
            first_of_part = cur is None
            dated = bool(re.match(r'\s*(?:\S+\s+){0,4}anno\b[^.]{0,60}\b[DM][CDLXVI]+\b', txt, re.I))
            cur = [yr, [txt], lab, bool(lab) or first_of_part or dated]
        if cur and not add(pi, cur[0], cur[2], cur[1], cur[3]):
            empty.append((pi, cur[0]))
    for i, e in enumerate(entries):
        e['id'] = f'e{i + 1:04d}'
    entries = [{k: e[k] for k in ('id', 'heading', 'heading_label', 'heading_verse', 'group', 'heading_basis',
                                  'break_attested', 'subentries', 'part', 'year')} for e in entries]
    natt = sum(e['break_attested'] for e in entries)
    doc = {
        'work_id': 'annales_fuldenses',
        'family_id': 'annales_fuldenses',
        'title': 'Annales Fuldenses sive Annales regni Francorum orientalis (Pars I-III, Continuatio Ratisbonensis, Continuationes Altahenses)',
        'author': 'anonymous (Pars I attributed to Einhard, Pars II to Rudolf of Fulda, Pars III to Meginhard; continuators at Regensburg and Niederaltaich)',
        'language': 'la',
        'date': '9th century (annals 714-901)',
        'genre': 'RECORDS',
        'genre_basis': 'year annal: one dated entry per year (East Frankish royal annals)',
        'source': 'external/phase800_corpora/annales_fuldenses/bsb00000760.zip  (openMGH TEI of MGH SS rer. Germ. 7, ed. F. Kurze, Hannover 1891; https://data.mgh.de/openmgh/bsb00000760.zip; TEI annotations CC BY 4.0 by MGH and BSB, text believed public domain)',
        'licence_class': 'open',
        'entry_level': 'year',
        'break_basis': 'author',
        'subentry_basis': 'none',
        'entries': entries,
        'removed': ('edition front matter and footnotes (not in the openMGH TEI body); part titles and author lines; '
                    'the work title before the first entry; the part-end attribution note after 838 (Pars I); '
                    'the left parallel columns on pp. 63-64 (Appendices partis secundae, 864-865); '
                    "square-bracketed text (the edition's second-recension readings in Pars III, supplements and "
                    'later additions elsewhere, incl. a supplied passage in 896 and the dangling letter before it); '
                    "the round brackets themselves (their first-recension readings kept); angle-bracket additions; "
                    "the editor's note on the end of the first recension; the editor's bold Arabic years (kept only "
                    "in the extra field 'year'); asterisk and dagger signs; 'CAP. N.' labels of the synod document "
                    'quoted in 863; the appended Fulda short annal (pp. 137-138); page and line numbers'),
        'notes': (
            'Entry = annal year, in the edition order: Pars I 714-838 (124 years plus the opening on 714), Pars II '
            '838-863, Pars III 864-887, Continuatio Ratisbonensis 882-897, Continuationes Altahenses 897-901. '
            'Years covered by two parts (838; 882-887; 897) are separate entries written by different annalists. '
            "Extra fields per entry: 'part' and 'year' (Pars I: the manuscript numeral read with OCR repair; "
            "Pars II-V: the editor's bold Arabic year); the second 773 in Pars I is an OCR misreading of 774. "
            "heading_label holds the manuscript's Roman year numeral that opens the entry (as printed, OCR errors "
            "such as DOCCLXXI. kept); heading is empty for every entry (bare year markers, no title words). "
            'break_attested is false for 2 entries (863, 899) that have only the editor\'s year; true where the '
            'manuscript numeral, an anno-dating in the opening words, or the start of a part marks the break. '
            'Paragraphs inside a year are not marked in the TEI, so each entry is one subentry, except 863, whose '
            'quoted synod decree (5 rubricated chapters, Pope Nicholas I) gives 5 further subentries; this entry is '
            'the largest (about 1.7K tokens). In Pars III the edition prints two recensions with variant words in '
            'round and square brackets; the round-bracket (first recension) readings were kept, which gives one '
            'coherent text. Dropping square-bracket supplements leaves two visible gaps (896: a sentence about pope '
            'Stephen breaks off; 900: a clause). Text layer: OCR from the 1891 print (openMGH), good but with '
            'residual errors (e.g. Franeorum, Trancorum, antem, For o iuliensis, a stray i in 863). No footnotes or '
            'apparatus in the TEI body. Pars I depends on the Annales regni Francorum / Einhard tradition '
            '(no such work is in the PHASE_800 set). '
            'break check (year): 20/20 correct, seed 800.'),
    }
    with open(out, 'w', encoding='utf-8') as fh:
        json.dump(doc, fh, ensure_ascii=False, indent=1)
    print('entries', len(entries), 'attested', natt, 'joined', joined, 'orphans', orphan, 'empty', empty)


if __name__ == '__main__':
    main()
