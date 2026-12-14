"""PHASE_821 build: the Petrarchive diplomatic edition of Petrarch, Rerum vulgarium fragmenta, Vat. lat. 3195,
PRE_REGISTRATION §1-§3.

Usage: python -I build821_petrarchive.py

Source: data_scout/petrarchive/content/c*.xml (GitHub Petrarchive/The-Petrarchive, one TEI file per charta or charta
range; c026r_donna.xml and c026r_test.xml are test files and are skipped). Documentation: data/raw/petrarchive/
encodingDesc.xml (glyph declarations), glossary.xml (rubrication: "in addition to the rubricated initial of the first
verse, the individual stanzas of sestine, canzoni and ballate are signaled by a red or a blue paragraph marker").
Licence: CC BY 4.0 (site footer; the repository LICENSE file is TEI Boilerplate's CC BY 3.0).

Lines: Petrarch's ruled 31-line canvas. Each <lg type="dblvrs|trplvrs|single"> is one manuscript line (2, 3 or 1
verses); each <l> outside such a group is one line (sestine and some canzoni in columns, in column order); <head> is a
heading line (excluded); <space> is a blank canvas line or blank area (excluded 'blank', a unit boundary); stand-alone
<fw type="catch"> is a catchword (excluded); stand-alone <fw> is numbering (excluded); <fw> inside a line (Petrarch's
marginal renumbering) is dropped; everything inside <del> (erasures, palimpsests) is dropped; <note> dropped.
Written form: the diplomatic layer = <orig> and <abbr> (and <sic>); <reg>, <expan>, <corr>, <supplied> dropped.
Abbreviation signs are kept as the edition gives them (combining macrons and tildes, ꝑ, ⁊, MUFI letters): no generic
mark is added. Glyphs: qbardes -> ꝗ, pflour -> ꝓ, visigz -> ꝣ (letters / abbreviation signs); punctus elevatus,
virgula suspensiva, punctus interrogativus, broken and vertical bars, paragraphus -> removed (punctuation).
Case kept: the orig layer is the edition's diplomatic form and preserves the manuscript's letter case (the reg layer
regularises it, e.g. orig 'tauro' / reg 'Tauro'). Punctuation (virgula, punctus, the edition's period/colon marks)
removed. No line fillers are encoded. <add> (Petrarch's corrections and insertions) kept. <gap> outside an erasure:
the token is unreadable (None) and the line has an interior gap of unknown length; <unclear>: the token is uncertain.
Units (§3): a line opens a unit when it begins with an encoded enlarged or rubricated initial (<hi> with rendition
fs24pt, or #red / #blue at the line start), a rubricated paragraph marker (pilcrow in such a <hi>), a pilcrow-shaped
stanza guide mark (¶ or §), or a paragraphus glyph; the first line after a heading or a blank also opens one. The
small guide marks for the rubricator at sestet and stanza starts ('·', '~', '⸝', '⫽', '⸗', '=': renditions
#sestet_marker / #stanza_marker) are instructional punctuation, not executed openings, and do not open units (counted).
"""
import os
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common821 as C  # noqa: E402

SRC = C.SCOUT / 'petrarchive' / 'content'
DOCS = [C.RAW / 'petrarchive' / 'encodingDesc.xml', C.RAW / 'petrarchive' / 'glossary.xml']
SCRIPT = Path(__file__).name
TEI = '{http://www.tei-c.org/ns/1.0}'
GROUPS = {'dblvrs', 'trplvrs', 'single'}
SKIP = {'expan', 'reg', 'corr', 'supplied', 'note', 'del', 'teiHeader', 'fw'}
GLYPH = {'qbardes': 'ꝗ', 'pflour': 'ꝓ', 'visigz': 'ꝣ'}
GLYPH_PUNCT = {'punctelevhiback', 'virgsusp', 'punctinter', 'brvbar', 'verbar', 'parag'}
PUA_PUNCT = '\uf160' + ''.join(chr(c) for c in range(0xF1E0, 0xF200))   # MUFI punctuation block
REMOVE = '|\u00a6~=\u2afd+<>`\u223c\u2044' + chr(92) + PUA_PUNCT
WORD_SEP = '\u254e'   # the edition's dashed vertical line: the scribe's word-separating stroke
GAP, UNC = '\x00', '\x01'


def local(t):
    return t.split('}')[-1] if isinstance(t, str) else ''


def is_marker(r):
    return bool(r) and ('sestet_ma' in r or 'stanza_ma' in r)


def is_initial(r):
    return bool(r) and ('fs24pt' in r or re.search(r'#(red|blue)\b', r) is not None) and 'small-caps' not in r


class LineText:
    def __init__(self):
        self.parts, self.opens, self.seen = [], False, False
        self.cnt = Counter()

    def add(self, s):
        if s:
            self.parts.append(s)
            if re.search(r'\w', s.replace(GAP, '').replace(UNC, '')):
                self.seen = True


def collect(e, lt, uncertain=False):
    """Append the diplomatic text of element e (its children and text, not its tail) to lt."""
    nm = local(e.tag)
    if nm in SKIP:
        if nm == 'fw':
            lt.cnt['fw_in_line_dropped'] += 1
        return
    if nm == 'add' and 'margin' in (e.get('place') or ''):
        lt.cnt['margin_add_dropped'] += 1          # marginal additions (Petrarch's renumbering) are not line text
        return
    if nm == 'choice':
        kids = [k for k in e if local(k.tag) in ('orig', 'abbr', 'sic')]
        if not kids:
            kids = [k for k in e if local(k.tag) not in ('reg', 'expan', 'corr')]
        for k in kids:
            collect(k, lt, uncertain)
        return
    if nm == 'g':
        ref = (e.get('ref') or '').lstrip('#')
        if ref in GLYPH:
            lt.add(GLYPH[ref])
        elif ref == 'parag':
            if not lt.seen:
                lt.opens = True
                lt.cnt['open_paragraphus'] += 1
        elif ref not in GLYPH_PUNCT:
            lt.cnt['glyph_unknown:' + ref] += 1
        return
    if nm == 'gap':
        lt.add(GAP)
        lt.cnt['gap_outside_erasure'] += 1
        return
    if nm == 'space':
        lt.cnt['space_inside_line'] += 1
        lt.add(' ')
        return
    if nm == 'hi':
        r = e.get('rendition') or e.get('rend') or ''
        if is_marker(r):
            txt = ''.join(e.itertext())
            if not lt.seen and ('¶' in txt or '§' in txt):
                lt.opens = True
                lt.cnt['open_pilcrow_guide'] += 1
            else:
                lt.cnt['guide_mark_not_unit'] += 1
            return
        if is_initial(r) and not lt.seen:
            lt.opens = True
            lt.cnt['open_initial_or_pilcrow'] += 1
    unc = uncertain or nm == 'unclear'
    if e.text:
        lt.add(e.text + (UNC if unc else ''))
    for k in e:
        collect(k, lt, unc)
        if k.tail:
            lt.add(k.tail + (UNC if unc else ''))


def wholly_erased(e):
    """True if every non-blank character of e lies inside a <del> and e holds at least one <del>."""
    has_del = [False]

    def outside(x):
        out = []
        if local(x.tag) == 'del':
            has_del[0] = True
            return ''
        if x.text:
            out.append(x.text)
        for k in x:
            out.append(outside(k))
            if k.tail:
                out.append(k.tail)
        return ''.join(out)
    return outside(e).strip() == '' and has_del[0]


def tokens_from(lt):
    s = ''.join(lt.parts)
    s = s.replace('/̣', ' ').replace('.̒', ' ')
    lt.cnt['word_separator_strokes'] += s.count(WORD_SEP)
    s = s.replace(WORD_SEP, ' ')
    toks, gap = [], False
    for w in s.split():
        if GAP in w:
            toks.append(C.T(None))
            gap = True
            continue
        unc = UNC in w
        f = C.strip_punct(w.replace(UNC, ''), keep=C.KEEP_PUNCT, remove=REMOVE)
        if f and all(unicodedata.category(c)[0] == 'M' for c in f):
            lt.cnt['bare_combining_mark_dropped'] += 1
            continue
        if f:
            toks.append(C.T(f, uncertain=unc))
    return toks, gap


def charta_id(n):
    m = re.search(r'charta\s+(\d+)\s+(recto|verso)', n or '', flags=re.I)
    if not m:
        return None
    return int(m.group(1)), m.group(2)[0]


def build():
    files = sorted(f for f in os.listdir(SRC) if re.match(r'c\d{3}[rv].*\.xml$', f) and '_' not in f)
    pages, counts = [], Counter()
    state = {'page': None, 'prev': None, 'n': 0}

    def new_page(cid, label):
        if state['prev'] is None:
            cont = False
        else:
            pf, ps = state['prev']
            f, sd = cid
            cont = (f == pf and ps == 'r' and sd == 'v') or (f == pf + 1 and ps == 'v' and sd == 'r')
            if not cont:
                counts['page_discontinuities'] += 1
        pg = C.page(f'{cid[0]:03d}{cid[1]}', [], cont)
        pages.append(pg)
        state['page'], state['prev'], state['n'] = pg, cid, 0

    def emit(lt, excluded=None, elem=None):
        toks, gap = tokens_from(lt)
        counts.update(lt.cnt)
        if excluded is None and not toks:
            if elem is not None and wholly_erased(elem):
                excluded = 'blank'                     # a canvas line whose text is wholly erased
                counts['erased_lines_as_blank'] += 1
            elif lt.cnt.get('margin_add_dropped'):
                excluded = 'margin'                    # a line element holding only a marginal note
                toks = [C.T(w) for w in ''.join(elem.itertext()).split()]
                counts['margin_note_lines'] += 1
            else:
                counts['empty_line_elements_skipped'] += 1
                return
        state['n'] += 1
        ln = C.make_line(state['n'], toks, excluded=excluded, interior_gap=(excluded is None and gap),
                         opens_unit=(excluded is None and lt.opens))
        if excluded:
            counts['excluded_' + excluded] += 1
        state['page']['lines'].append(ln)

    def walk(e):
        nm = local(e.tag)
        if nm in ('del', 'note', 'teiHeader'):
            if nm == 'del':
                counts['del_blocks_dropped'] += 1
            return
        if nm == 'pb':
            cid = charta_id(e.get('n'))
            if state.get('single') and cid != state['single']:
                counts['pb_label_overridden_by_file_name'] += 1   # c046r.xml labels its page 'charta 64 recto'
                cid = state['single']
            if cid is None:
                counts['pb_unparsed'] += 1
                return
            if state['prev'] != cid:
                new_page(cid, e.get('n'))
            return
        if nm == 'lg' and e.get('type') in GROUPS:
            lt = LineText()
            for k, l in enumerate(e.iter(f'{TEI}l')):
                if k:
                    lt.add(' ')
                collect(l, lt)
            counts['line_' + e.get('type')] += 1
            emit(lt, elem=e)
            return
        if nm == 'l':
            lt = LineText()
            collect(e, lt)
            counts['line_l_alone'] += 1
            emit(lt, elem=e)
            return
        if nm == 'head':
            lt = LineText()
            collect(e, lt)
            emit(lt, 'heading')
            return
        if nm == 'fw':
            lt = LineText()
            lt.add(''.join(e.itertext()))
            emit(lt, 'catchword' if e.get('type') == 'catch' else 'numbering')
            return
        if nm == 'space':
            state['n'] += 1
            state['page']['lines'].append(C.make_line(state['n'], [], excluded='blank'))
            counts['excluded_blank'] += 1
            return
        if nm == 'p':
            segs = [LineText()]

            def prec(x):
                if local(x.tag) == 'lb':
                    segs.append(LineText())
                    if x.tail:
                        segs[-1].add(x.tail)
                    return
                collect(x, segs[-1])
                if x.tail:
                    segs[-1].add(x.tail)
            if e.text:
                segs[0].add(e.text)
            for x in e:
                prec(x)
            for s in segs:
                counts['line_p'] += 1
                emit(s)
            return
        for k in e:
            walk(k)

    srcs = []
    for f in files:
        p = SRC / f
        srcs.append(C.rel(p))
        root = ET.parse(p).getroot()
        body = root.find(f'.//{TEI}body')
        if body is None:
            counts['files_without_body'] += 1
            continue
        counts['files'] += 1
        m = re.fullmatch(r'c(\d{3})([rv])\.xml', f)
        state['single'] = (int(m.group(1)), m.group(2)) if m else None
        walk(body)
    sc = C.finalize(pages)
    counts.update({'splits_marked': sc['marked'], 'splits_rejoined': sc['rejoined'],
                   'splits_unrejoinable': sc['unrejoinable'], 'fillers': 0, 'generic_marks': 0})
    meta = {
        'status': 'decisive', 'panel_no': 10, 'alt_rank': None, 'work': 'Rerum vulgarium fragmenta',
        'hand_cluster': 'Vat. lat. 3195 (Giovanni Malpaghini and Petrarch)', 'genre': 'lyric verse (sonnets, '
        'canzoni, sestine, ballate, madrigals)', 'genre_class': 'literary verse', 'compilation': True,
        'date': '1366-1374', 'in_period': True, 'script': 'Latin (semigothic book hand; Petrarch autograph)',
        'shelfmark': 'Città del Vaticano, BAV, Vat. lat. 3195',
        'inclusion': {'manuscript_lines': True, 'splits_recoverable': True, 'abbr_unexpanded_or_marked': True,
                      'hand_corrected': True, 'word_division_not_editorial': True},
        'case_policy': 'kept: the orig layer is the diplomatic form and keeps manuscript case (reg regularises it)',
        'abbr_policy': 'sign shapes kept as encoded in <abbr> (combining macron/tilde, MUFI letters); no generic '
                       'mark',
        'notes': ('Lines = canvas lines (lg dblvrs/trplvrs/single, lone l). The orig layer keeps the manuscript word '
                  'division (orig chel / reg ch’el). No word straddles two line units in the encoding; one '
                  'line ends in a hyphen in the scouting count. Erased first versions (del) dropped. The '
                  'collection is an anthology of the author’s poems (compilation = True).')}
    build_info = {'script': SCRIPT, 'source_files': srcs + [C.rel(p) for p in DOCS],
                  'counts': dict(sorted(counts.items()))}
    p, h = C.write_text('petrarchive_rvf', 'Petrarch, Rerum vulgarium fragmenta (Vat. lat. 3195)', 'Italian', 'L',
                        'The Petrarchive (Petrarchive/The-Petrarchive, content/)',
                        'diplomatic: orig + abbr (+ sic); reg, expan, corr, supplied dropped', True, meta, build_info,
                        pages)
    print(C.summary('petrarchive_rvf', pages, sc), '| sha', h[:12])
    print(dict(sorted(counts.items())))


if __name__ == '__main__':
    build()
