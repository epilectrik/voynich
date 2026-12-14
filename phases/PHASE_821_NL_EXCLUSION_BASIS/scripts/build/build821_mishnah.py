"""PHASE_821 build: Digital Mishnah, Kaufmann A 50 (Budapest, MTA, Oriental Collection), panel text 21.

Run: python -I build821_mishnah.py
Source (untrusted, parsed only): data_scout/digital_mishnah/S07326_kaufmann_A50.xml (umd-mith/mishnah-data, v0.9).
Writes data/built/dm_kaufmann.json. Counts only; no line-position statistic.

Written form (PRE_REGISTRATION §1, CORPUS_SPEC):
- The main scribe's line as it stands in the main column, read from the <lb n> milestones of <body>. Pages = folio
  sides (<pb n>), line id = column letter + line number (<cb>, <lb n>).
- Abbreviations are not expanded in this transcription (header); the abbreviation sign is kept as transcribed: the
  plain-text stroke "'" and the <am> sign "׳" (its @rend overdot / overmark / geresh is not kept: the text gives
  ׳ for all of them). <choice>: <abbr> kept, <expan> dropped. '"' (gershayim) kept.
- No case in the script (case_kept False).
- Later hand: <add rend="pointing|implied-pointing"> (letters implied by the second hand's Tiberian pointing) dropped;
  inline Hebrew points / cantillation (U+0591-U+05C7 combining marks; the pointing is the second hand's) stripped.
- <del> content kept (the first hand's letters stay visible in the line; most deletions are the second hand's);
  an empty <del> (erased, unknown letters) contributes nothing. <add> inside the line kept (overwritten, inline,
  notSpecified); interlinear (above / below) and marginal additions dropped (§3 excludes them; they are not lines of
  the main column).
- Line fillers <surplus reason="fill"> kept as tokens (filler_idx), written content as transcribed ('?' removed);
  a run of U+FB29 ornaments standing as its own token is also a filler.
- Punctuation (<pc>, ':' '.' etc.) removed; numerals kept (<num>, letter numerals with their sign).
- Scribal section numerals <label> (the mishnah numbers, encoded with visual @rend: size, padding, ornament) are
  kept as written numerals (they are manuscript features, not editorial labels: §1 keeps numerals).
- Unreadable: <gap> inside a word -> the word is unreadable (null); a free-standing <gap> -> null token and
  interior_gap (its length in words is unknown); '?' or U+05FA placeholders inside a word -> null. <unclear> ->
  uncertain (an uncertain edge token drops the line, §3). Editorial notes (<note>), forme work (<fw>), milestones,
  metamarks, an editorial reference number ('.03.02.01') are dropped.
- Splits: "_" at the end of a token = the bound particle (usually "של") joined to the next written word; at a line end
  it is a marked split and is rejoined onto the line where the word begins; inside a line the two pieces are joined.
  <lb break="no"> = a marked split.
Units (§3): a line holding only <head> material = 'heading', only <trailer> material = 'rubric' (both boundaries: the
next text line opens a unit); an empty main line = 'blank' (boundary); a line whose first token is an ornamented
section numeral <label> opens a unit (as a paraph would). A text line that also holds heading/trailer material has
that material removed and is flagged interrupted; the next text line opens a unit. Editorial <div>/<ab>/<milestone>
boundaries are not units. Lines holding only forme work: catchword / quire_mark / other_hand (owner's mark).
"""
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common821 as C  # noqa: E402

SRC = C.SCOUT / 'digital_mishnah' / 'S07326_kaufmann_A50.xml'
TEI = '{http://www.tei-c.org/ns/1.0}'
KEEP = C.KEEP_PUNCT | {"'", '׳', '״', '"'}
GAP = '\x00'          # sentinel for an unreadable stretch inside the line
JOIN = '\x01'         # sentinel for "_" (joined to the next written word)
SKIP = {'note', 'expan', 'milestone', 'metamark', 'ptr', 'anchor', 'listTranspose', 'transpose'}
FW_REASON = {'catchw': 'catchword', 'catchw-page-next': 'catchword', 'catchw-corr-end': 'catchword',
             'catch-corr-end': 'catchword', 'catchw-add-end': 'catchword', 'quireNo': 'quire_mark',
             'sig': 'quire_mark', 'ownersMark': 'other_hand'}
POINTS = re.compile('[֑-ׇֽֿׁׂׅׄ]')
EDREF = re.compile(r'\.\d\d\.\d\d\.\d\d')
CNT = Counter()
KEEP_LABELS = True        # scribal mishnah numerals (<label>) kept as written numerals (§1); False drops them
LABEL_OPENS_UNIT = True   # a line whose first token is an ornamented section numeral opens a unit (§3, as a paraph)


def local(t):
    return t.split('}')[-1] if isinstance(t, str) else ''


def dropped_add(el):
    place = (el.get('place') or '').lower()
    rend = (el.get('rend') or '').lower()
    return 'pointing' in rend or place.startswith(('above', 'below', 'margin'))


class Lines:
    def __init__(self):
        self.pages = []       # [pid, [line dicts]]
        self.cur = None
        self.col = ''

    def new_page(self, pid):
        self.pages.append([pid, []])

    def new_line(self, n, brk_no=False):
        if brk_no and self.cur is not None:
            self.cur['chars'].append((JOIN, 't'))
            CNT['break_no'] += 1
        self.cur = {'n': f'{self.col}{n}', 'chars': [], 'fw': set(), 'aside': 0}
        self.pages[-1][1].append(self.cur)

    def add(self, s, cat):
        if self.cur is None or not s:
            return
        self.cur['chars'].extend((ch, cat) for ch in s)


def walk(el, L, cat):
    t = local(el.tag)
    if t == 'pb':
        L.new_page(el.get('n'))
    elif t == 'cb':
        n = el.get('n') or ''
        L.col = n[-1] if n and n[-1].isalpha() and n[-1].isupper() else ''
    elif t == 'lb':
        if el.get('n') is not None:
            L.new_line(el.get('n'), el.get('break') == 'no')
        else:
            L.add(' ', cat)
            CNT['lb_without_n_in_kept_content'] += 1
    elif t in SKIP:
        CNT[f'dropped_{t}'] += 1
    elif t == 'fw':
        if L.cur is not None:
            L.cur['fw'].add(FW_REASON.get(el.get('type') or '', 'other_hand'))
        CNT['dropped_fw'] += 1
    elif t == 'add' and dropped_add(el):
        if 'pointing' in (el.get('rend') or '').lower():
            CNT['dropped_pointing_add'] += 1
        else:
            CNT['dropped_interlinear_or_marginal_add'] += 1
            if L.cur is not None:
                L.cur['aside'] += 1
    elif t == 'gap':
        L.add(GAP, 'g')
        CNT['gap'] += 1
    elif t == 'space' or t == 'pc':
        L.add(' ', cat)
        if t == 'pc':
            CNT['dropped_pc'] += 1
    else:
        sub = cat
        if cat in ('h', 'r', 'l', 'f'):
            pass                                  # heading, trailer, label and filler material stays so
        elif t == 'head':
            sub = 'h'
        elif t == 'trailer':
            sub = 'r'
        elif t == 'seg' and (el.get('type') or '') in ('misplaced_trailer', 'misplaced_header'):
            sub = 'r' if el.get('type') == 'misplaced_trailer' else 'h'
        elif t == 'label':
            sub = 'l'
        elif t == 'surplus' and el.get('reason') == 'fill':
            sub = 'f'
        elif t == 'unclear':
            sub = 'u'
        if t == 'del':
            if (el.text or '').strip() or len(el):
                CNT['del_with_content_kept'] += 1
            else:
                CNT['empty_del'] += 1
        L.add(el.text, sub)
        for ch in el:
            walk(ch, L, sub)
            L.add(ch.tail, sub)


def tokens_of(chars):
    """Split (char, cat) into tokens: whitespace separates; a change between the categories
    {t,u,g} / f / l / h / r separates. Returns [(text, cats set)]."""
    group = {'t': 'T', 'u': 'T', 'g': 'T', 'f': 'F', 'l': 'L', 'h': 'H', 'r': 'R'}
    toks, buf, cats, g0 = [], [], set(), None
    for ch, cat in chars:
        g = group[cat]
        if ch.isspace() or (buf and g != g0):
            if buf:
                toks.append((''.join(buf), cats))
            buf, cats = [], set()
            if ch.isspace():
                g0 = None
                continue
        buf.append(ch)
        cats.add(cat)
        g0 = g
    if buf:
        toks.append((''.join(buf), cats))
    return toks


def form_of(text):
    text = POINTS.sub(lambda m: (CNT.update(['hebrew_points_stripped']), '')[1], text)
    if GAP in text or '?' in text or '׺' in text:
        return None
    return C.strip_punct(text, keep=KEEP)


def build_line(raw):
    chars = raw['chars']
    s = ''.join(ch for ch, _ in chars)
    if EDREF.search(s):
        CNT['editorial_reference_removed'] += 1
        out, i = [], 0
        for m in EDREF.finditer(s):
            out.extend(chars[i:m.start()])
            i = m.end()
        chars = out + chars[i:]
    # '_' marks the join of a bound form to the next written word
    chars = [(JOIN, c) if ch == '_' else (ch, c) for ch, c in chars]
    toks = tokens_of(chars)
    kinds = [('H' if 'h' in c else 'R' if 'r' in c else 'L' if 'l' in c else 'F' if 'f' in c else 'T') for _, c in toks]
    text_like = [k for k in kinds if k in ('T', 'L', 'F')]
    has_heading = any(k in ('H', 'R') for k in kinds)
    info = {'inline_heading': False, 'split': False}
    if not toks:
        reason = sorted(raw['fw'])[0] if raw['fw'] else 'blank'
        return C.make_line(raw['n'], [], excluded=reason), info
    if not text_like:
        reason = 'heading' if 'H' in kinds else 'rubric'
        tl = [C.T(form_of(t.replace(JOIN, ''))) for t, _ in toks]
        CNT[f'line_{reason}'] += 1
        return C.make_line(raw['n'], tl, excluded=reason), info
    out = []
    pending_join = False
    interior = False
    for (t, cats), k in zip(toks, kinds):
        if k in ('H', 'R'):
            CNT['inline_heading_tokens_dropped'] += 1
            continue
        join_next = t.endswith(JOIN)
        t = t.replace(JOIN, '')
        if k == 'F' or (t and set(t) <= {'﬩'}):
            f = t.replace('?', '')
            out.append(C.T(f, filler=True))
            CNT['fillers'] += 1
            if k != 'F':
                CNT['fillers_fb29_untagged'] += 1
            pending_join = False
            continue
        if k == 'L' and not KEEP_LABELS:
            CNT['label_tokens_dropped'] += 1
            continue
        if re.search('[A-Za-z]', t):
            CNT['latin_letter_token_dropped'] += 1
            continue
        f = form_of(t)
        tok = C.T(f, uncertain=('u' in cats))
        if 'g' in cats and set(t) <= {GAP}:
            interior = True
            CNT['free_standing_gap'] += 1
        if pending_join and out and out[-1].form is not None and f is not None and not out[-1].filler:
            out[-1] = C.T(out[-1].form + f, uncertain=out[-1].uncertain or tok.uncertain)
            CNT['underscore_joined_in_line'] += 1
        else:
            out.append(tok)
        if k == 'L':
            CNT['label_tokens_kept'] += 1
        pending_join = join_next
    if pending_join:
        info['split'] = True
    first_label = LABEL_OPENS_UNIT and kinds[[i for i, k in enumerate(kinds) if k not in ('H', 'R')][0]] == 'L'
    info['inline_heading'] = has_heading
    if has_heading:
        CNT['lines_with_inline_heading'] += 1
    ln = C.make_line(raw['n'], out, interrupted=has_heading, interior_gap=interior, split=info['split'],
                     opens_unit=first_label and not has_heading)
    if first_label and not has_heading:
        CNT['unit_open_label_first'] += 1
    return ln, info


def main():
    root = ET.parse(SRC).getroot()
    body = root.find(f'.//{TEI}body')
    L = Lines()
    walk(body, L, 't')
    pages = []
    flat = []
    for k, (pid, raws) in enumerate(L.pages):
        lines = []
        for raw in raws:
            ln, info = build_line(raw)
            lines.append(ln)
            flat.append((ln, info))
        pages.append(C.page(pid, lines, continues=(k > 0)))
    # the first text line after a line with inline heading material opens a unit
    want_open = False
    for ln, info in flat:
        ex = ln['flags']['excluded']
        if ex is not None and ex not in C.EXCLUDE_BOUNDARY:
            continue
        if ex is None and want_open:
            ln['_open'] = True
            CNT['unit_open_after_inline_heading'] += 1
        want_open = info['inline_heading'] if ex is None else False
    counts = C.finalize(pages)
    nt = sum(1 for pg in pages for ln in pg['lines'] for t in ln['tokens'] if t is None)
    meta = {
        'status': 'decisive', 'panel_no': 21, 'alt_rank': None, 'work': 'Mishnah',
        'hand_cluster': 'Budapest MTA Kaufmann A 50',
        'genre': 'legal compilation (Mishnah, six orders)', 'genre_class': 'legal/learned compilation',
        'compilation': True, 'date': '11th-13th c. (header handNote 1000-1300)', 'in_period': False,
        'script': 'Hebrew, Italian square', 'shelfmark': 'Budapest, Library of the Hungarian Academy of Sciences, '
                                                          'Kaufmann A 50',
        'inclusion': {'manuscript_lines': True, 'splits_recoverable': True, 'abbr_unexpanded_or_marked': True,
                      'hand_corrected': True, 'word_division_not_editorial': True},
        'case_policy': 'folded: no case distinction in the script (case_kept False)',
        'abbr_policy': "sign shapes kept as transcribed: plain-text stroke \"'\" and <am> sign U+05F3 (its @rend "
                       "overdot/overmark/geresh collapsed); <abbr> kept, <expan> dropped",
        'notes': 'Version 0.9 preliminary release; transcription by hand from images (Stoekl Ben Ezra, Lapin, Siegel; '
                 'Krupp edition consulted); "not all project tagging reflecting damage or scribal intervention has '
                 'been implemented" (header). Mishnah numbers (<label>) kept as scribal numerals. Second-hand '
                 'pointing removed.'}
    build = {'script': Path(__file__).name, 'source_files': [C.rel(SRC)],
             'counts': {'splits': counts, 'null_tokens': nt, **dict(sorted(CNT.items()))}}
    p, h = C.write_text('dm_kaufmann', 'Mishnah (Kaufmann A 50)', 'Hebrew', 'N', 'Digital Mishnah (umd-mith/'
                        'mishnah-data, S07326, v0.9)', 'TEI transcription, main column (first hand); abbreviations '
                        'unexpanded; second-hand pointing removed', False, meta, build, pages)
    print(C.summary('dm_kaufmann', pages, counts))
    ex = Counter(ln['flags']['excluded'] for pg in pages for ln in pg['lines'] if ln['flags']['excluded'])
    uf = sum(ln['flags']['unit_first'] for pg in pages for ln in pg['lines'])
    fl = sum(len(ln['filler_idx']) for pg in pages for ln in pg['lines'])
    print('excluded:', dict(ex), 'unit starts:', uf, 'fillers:', fl, 'null tokens:', nt)
    print(dict(sorted(CNT.items())))
    print(p, h[:16])


if __name__ == '__main__':
    main()
