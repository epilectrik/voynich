"""PHASE_821 build: MVN (Middeleeuwse Verzamelhandschriften uit de Nederlanden, Huygens ING; TEI P5).

Texts: mvn_bs (Blauwe Schuit, KB 75 H 57, panel 14), mvn_vds (Vanden Stock, KBR II 116, panel 15), descriptive
mvn_serrure (KBR II 144, hand A ff. 1r-113v) and mvn_hbsr (Heber-Serrure, Gent UB 1374).
Run: python -I build821_mvn.py   (reads data_scout/mvn_huygens/*.xml and data/raw/mvn/charDecl.xml)

Rules (PRE_REGISTRATION §1-§3; CORPUS_SPEC 'MVN'):
- manuscript lines = <lb/>; pages = <pb/>; lines with no content = 'blank' (a §3 boundary).
- diplomatic layer: <abbr> of <choice> (expan dropped), <orig>, <sic>; <del> dropped, <add> kept; <note type="pc">
  (editor) and untyped editor notes dropped; <head type="assigned"> (editor titles) dropped; <supplied> text dropped
  (Serrure: ditto words the scribe did not write), but a supplied <c type="shy"> is an editor-marked split.
- abbreviation signs: <g ref> mapped through the series charDecl.xml (shape kept); superscript letters as combining
  letters (shape kept); an <ex> outside <choice> (inline expansion, Serrure) becomes common821.ABBR.
- case kept (MVN guidelines prescribe imitating the manuscript's majuscule and minuscule forms; VDS §15.8 deviates for
  word-initial majuscule i, rendered I at verse start and j mid-verse: here every token-initial j is restored to I).
- punctuation (incl. <c type="verse">, ⸫, ¶ in text) removed; <num> kept as written.
- line-end splits: <c type="shy"> before <lb/> (scribal), <supplied><c type="shy"/></supplied> (editor), or no
  whitespace on either side of <lb/> (the guidelines' encoding of an unhyphenated split) -> rejoined.
- units (§3): <hi rend="capitalsizeN"> (initial / lombard), a paraph (<note type="ms"> holding ¶, #para or the paraph
  representant //), or a horizontal <space> (space left for an initial) as the line's first content; the first line
  after a heading, rubric or blank line. Metrical stanzas (<lg>) are not units.
- excluded: <head> lines 'heading'; lines wholly in red ink 'rubric'; <fw type="header"> 'running_head', <fw
  type="footer"> 'catchword'; lines wholly inside <closer> 'colophon'; Serrure lines wholly Latin/German/French
  'other_language'; marginal <note type="ms"> text becomes separate 'margin' lines after its line.
- <gap/>: inside a word -> that token is unreadable (None); free-standing -> None token + interior_gap.
"""
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common821 as C  # noqa: E402

TEI = '{http://www.tei-c.org/ns/1.0}'
XMLNS = '{http://www.w3.org/XML/1998/namespace}'
SRC = C.SCOUT / 'mvn_huygens'
CHARDECL = C.RAW / 'mvn' / 'charDecl.xml'
SCRIPT = 'scripts/build/build821_mvn.py'

COMBINING = {'a': 'ͣ', 'e': 'ͤ', 'i': 'ͥ', 'o': 'ͦ', 'u': 'ͧ', 'c': 'ͨ', 'd': 'ͩ',
             'h': 'ͪ', 'm': 'ͫ', 'r': 'ͬ', 't': 'ͭ', 'v': 'ͮ', 'x': 'ͯ',
             'g': 'ᷚ', 'k': 'ᷜ', 'l': 'ᷝ', 'n': 'ᷠ', 's': 'ᷤ', 'z': 'ᷦ',
             'b': 'ᷨ', 'w': 'ᷱ', 'f': 'ᷫ'}
PARA_REFS = {'#para', '#00B6', '#pilcrow', '#dblsol'}
# charDecl notes: 'cflourish ... Vertaal nu naar #ccurl in PUA'; 'ddes ... Vertaal nu naar #dtail'; rrot = r rotunda
EXTRA_REFS = {'#ccurl': '', '#dtail': 'ɖ', '#rrot': 'ꝛ'}


def local(t):
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else ''


def load_chardecl():
    r = ET.parse(CHARDECL).getroot()
    out = {}
    for c in r.iter(TEI + 'char'):
        cid = c.get(XMLNS + 'id')
        maps = {m.get('type'): m.text for m in c.findall(TEI + 'mapping')}
        for k in ('standard', 'mufi', 'junicode', 'temp'):
            if maps.get(k):
                out['#' + cid] = maps[k]
                break
    out.update(EXTRA_REFS)
    return out


# ---------------------------------------------------------------- linearisation into events
class Ev:
    __slots__ = ('kind', 'val', 'ctx')

    def __init__(self, kind, val=None, ctx=None):
        self.kind, self.val, self.ctx = kind, val, ctx


BLOCK = {'l', 'p', 'lg', 'body', 'text', 'group', 'head', 'closer', 'ab', 'div', 'cb'}


class Linearizer:
    def __init__(self, chars, counts):
        self.chars, self.counts, self.ev = chars, counts, []

    def text(self, s, ctx):
        if not s:
            return
        for ch in s:
            if ch.isspace():
                self.ev.append(Ev('ws'))
            else:
                if ctx.get('sup'):
                    low = ch.lower()
                    if low in COMBINING:
                        ch = COMBINING[low]
                    else:
                        self.counts['superscript_without_combining_form'] += 1
                self.ev.append(Ev('ch', ch, ctx))

    def walk(self, el, ctx):
        tag = local(el.tag)
        lang = el.get(XMLNS + 'lang')
        if lang:
            ctx = dict(ctx, lang=lang)
        if tag == 'note':
            if el.get('type') == 'ms':
                refs = [g.get('ref') for g in el.iter(TEI + 'g')] + [c.get('ref') for c in el.iter(TEI + 'c')
                                                                      if c.get('ref')]
                txt = ''.join(el.itertext()).strip()
                if (txt in ('', '¶', '//') and (txt or any(r in PARA_REFS for r in refs))) and \
                        all(r in PARA_REFS for r in refs if r):
                    self.ev.append(Ev('para'))
                else:
                    self.ev.append(Ev('margin', ' '.join(self.flat(el))))
            else:
                self.counts['editor_notes_dropped'] += 1
            return
        if tag == 'head' and el.get('type') == 'assigned':
            self.counts['assigned_heads_dropped'] += 1
            return
        if tag in ('expan', 'reg', 'corr', 'del', 'metamark', 'figDesc'):
            return
        if tag == 'choice':
            kids = [k for k in el if local(k.tag) in ('abbr', 'orig', 'sic')]
            for k in (kids[:1] or list(el)[:1]):
                self.walk(k, ctx)
                self.text(k.tail, ctx)
            return
        if tag == 'ex':
            content = ''.join(el.itertext())
            if content.strip() == '':
                self.counts['ex_whitespace_ignored'] += 1
            else:
                self.ev.append(Ev('ch', C.ABBR, ctx))
                self.counts['generic_abbr_marks'] += 1
            return
        if tag == 'g':
            ref = el.get('ref') or ''
            if ref in PARA_REFS:
                self.ev.append(Ev('para_inline'))
            elif ref in self.chars:
                for ch in self.chars[ref]:
                    self.ev.append(Ev('ch', ch, ctx))
                self.counts['abbr_signs_shape_kept'] += 1
            else:
                self.ev.append(Ev('ch', C.ABBR, ctx))
                self.counts['abbr_signs_unknown_ref'] += 1
            return
        if tag == 'c':
            t = el.get('type')
            if t == 'shy':
                self.ev.append(Ev('shy', 'editor' if ctx.get('supplied') else 'scribal'))
                return
            if t in ('guide', 'verse'):
                self.counts[f'c_{t}_dropped'] += 1
                return
        if tag == 'supplied':
            if any(local(k.tag) == 'c' and k.get('type') == 'shy' for k in el.iter()):
                ctx = dict(ctx, supplied=True)
            else:
                self.counts['supplied_text_dropped'] += 1
                return
        if tag == 'gap':
            self.ev.append(Ev('gap'))
            return
        if tag == 'lb':
            self.ev.append(Ev('lb', (el.get('n') or '', el.get(XMLNS + 'id') or '')))
            return
        if tag == 'pb':
            self.ev.append(Ev('pb', el.get('n') or ''))
            return
        if tag == 'space':
            if el.get('dim') == 'vertical':
                self.ev.append(Ev('space_v'))
            else:
                self.ev.append(Ev('space_h'))
            return
        if tag == 'figure':
            self.ev.append(Ev('interrupt'))
            return
        if tag == 'fw':
            self.ev.append(Ev('fw_start', el.get('type') or ''))
            ctx = dict(ctx, fw=True)
        if tag == 'hi':
            rend = (el.get('rend') or '').split()
            if any(r.startswith('capitalsize') for r in rend):
                self.ev.append(Ev('initial'))
            if 'rubric' in rend:
                ctx = dict(ctx, rubric=True)
            if 'superscript' in rend:
                ctx = dict(ctx, sup=True)
        if tag == 'unclear':
            ctx = dict(ctx, uncertain=True)
        if tag == 'head':
            ctx = dict(ctx, head=True)
        if tag == 'closer':
            ctx = dict(ctx, closer=True)
        if tag in BLOCK:
            self.ev.append(Ev('bound'))
        self.text(el.text, ctx)
        for k in el:
            self.walk(k, ctx)
            self.text(k.tail, ctx)
        if tag in BLOCK:
            self.ev.append(Ev('bound'))
        if tag == 'fw':
            self.ev.append(Ev('fw_end'))

    def flat(self, el):
        """Margin-note text in its diplomatic form (abbr over expan, g mapped)."""
        out = []

        def rec(e):
            t = local(e.tag)
            if t in ('expan', 'reg', 'corr', 'del', 'note'):
                return
            if t == 'g':
                out.append(self.chars.get(e.get('ref') or '', C.ABBR))
            elif t == 'ex':
                if ''.join(e.itertext()).strip():
                    out.append(C.ABBR)
            else:
                out.append(e.text or '')
                for k in e:
                    rec(k)
                    out.append(k.tail or '')
        out.append(el.text or '')
        for k in el:
            rec(k)
            out.append(k.tail or '')
        return ''.join(out).split()


# ---------------------------------------------------------------- events -> lines
class Builder:
    def __init__(self, counts):
        self.counts = counts
        self.pages = []      # [{'id', 'lines': [line]}]
        self.page = None
        self.line = None
        self.tok = None
        self.ws_since_char = True
        self.shy_since_char = None
        self.pending = None   # {'line', 'ws_before', 'shy', 'ws_after'}
        self.in_fw = False

    # -- structures
    def new_tok(self):
        return {'chars': [], 'gap': False}

    def new_line(self, n, xid):
        if not n and not xid:
            n = (self.line['n'] if self.line is not None else 'x') + '+'
        ln = {'n': n, 'xid': xid, 'toks': [], 'open': False, 'gapint': False, 'margins': [], 'fw': None,
              'split': None, 'content': False, 'interrupted': False}
        if self.page is None:
            self.new_page('?')
        self.page['lines'].append(ln)
        self.line = ln
        self.tok = self.new_tok()
        return ln

    def new_page(self, pid):
        self.page = {'id': pid, 'lines': []}
        self.pages.append(self.page)
        self.line = None

    def ensure_line(self):
        if self.line is None:
            self.new_line('pre', '')

    def commit(self):
        if self.line is None or self.tok is None:
            return
        t = self.tok
        if t['chars'] or t['gap']:
            self.line['toks'].append(t)
            if t['gap'] and not t['chars']:
                self.line['gapint'] = True
        self.tok = self.new_tok()

    def at_line_start(self):
        return self.line is not None and not self.line['toks'] and not self.tok['chars'] and not self.tok['gap']

    # -- event loop
    def run(self, events):
        for e in events:
            k = e.kind
            if k == 'ch':
                self.ensure_line()
                if not self.in_fw and self.pending is not None:
                    p = self.pending
                    if p['shy'] or (not p['ws_before'] and not p['ws_after']):
                        p['line']['split'] = p['shy'] or 'no_whitespace'
                    self.pending = None
                self.tok['chars'].append((e.val, e.ctx))
                self.line['content'] = True
                if not self.in_fw:
                    self.ws_since_char = False
                    self.shy_since_char = None
            elif k in ('ws', 'bound'):
                self.commit()
                if not self.in_fw:
                    self.ws_since_char = True
                    if self.pending is not None:
                        self.pending['ws_after'] = True
            elif k == 'shy':
                self.shy_since_char = e.val
            elif k == 'lb':
                self.commit()
                if self.line is not None and self.line['toks'] and not self.shy_since_char and not self.in_fw:
                    last = self.line['toks'][-1]
                    cs = [ch for ch, _ in last['chars']]
                    # a scribal hyphen written as plain text ('-', '=', '¬', '⸗') attached to a word at line end
                    if not last['gap'] and len(cs) > 1 and cs[-1] in '-=¬⸗' and cs[-2].isalpha():
                        self.shy_since_char = 'scribal_text'
                if self.pending is None and self.line is not None and self.line['toks'] and \
                        (self.shy_since_char or not self.ws_since_char) and not self.in_fw:
                    self.pending = {'line': self.line, 'ws_before': self.ws_since_char,
                                    'shy': self.shy_since_char, 'ws_after': False}
                self.new_line(*e.val)
                self.shy_since_char = None
            elif k == 'pb':
                self.commit()
                self.new_page(e.val)
            elif k == 'gap':
                self.ensure_line()
                self.tok['gap'] = True
                self.line['content'] = True
            elif k in ('para', 'initial', 'space_h'):
                self.ensure_line()
                if self.at_line_start():
                    self.line['open'] = True
                    self.counts[f'{k}_line_start'] += 1
                else:
                    self.counts[f'{k}_mid_line'] += 1
            elif k == 'para_inline':
                self.ensure_line()
                if self.at_line_start():
                    self.line['open'] = True
                    self.counts['para_line_start'] += 1
                else:
                    self.counts['para_mid_line'] += 1
            elif k == 'space_v':
                self.commit()
                self.counts['vertical_space'] += 1
            elif k == 'margin':
                self.ensure_line()
                self.line['margins'].append(e.val)
            elif k == 'interrupt':
                self.ensure_line()
                self.line['interrupted'] = True
            elif k == 'fw_start':
                self.commit()
                if self.line is None or self.line['toks']:
                    self.new_line((self.line['n'] if self.line else '') + 'fw', '')
                self.line['fw'] = e.val
                self.in_fw = True
            elif k == 'fw_end':
                self.commit()
                self.in_fw = False
        self.commit()


# ---------------------------------------------------------------- lines -> common schema
def tok_form(t):
    form = ''.join(ch for ch, _ in t['chars'])
    form = C.strip_punct(form, keep=C.KEEP_WITH_ABBR)
    return form


def convert(pages_b, counts, *, other_lang=None, restore_j=False, page_filter=None, continues_false=(),
            other_hand_pages=()):
    out_pages = []
    first = True
    for pg in pages_b:
        if page_filter is not None and not page_filter(pg['id']):
            continue
        lines = []
        oh = pg['id'] in other_hand_pages
        for ln in pg['lines']:
            toks, meta = [], []
            for t in ln['toks']:
                if t['gap']:
                    toks.append(C.T(None))
                    meta.append(t)
                    continue
                f = tok_form(t)
                if f == '':
                    continue
                if restore_j and f.startswith('j'):
                    f = 'I' + f[1:]
                    counts['vds_initial_j_restored_to_I'] += 1
                unc = any(c.get('uncertain') for _, c in t['chars'])
                toks.append(C.T(f, uncertain=unc))
                meta.append(t)
            ctxs = [[c for _, c in t['chars']] for t in meta if t['chars']]
            excluded = None
            if oh:
                excluded = 'other_hand' if (toks or ln['content']) else 'blank'
            elif ln['fw'] == 'header':
                excluded = 'running_head'
            elif ln['fw']:
                excluded = 'catchword'
            elif any(c.get('head') for cs in ctxs for c in cs):
                excluded = 'heading'
                if not all(c.get('head') for cs in ctxs for c in cs):
                    counts['mixed_heading_text_lines_excluded'] += 1
            elif ctxs and all(all(c.get('rubric') for c in cs) for cs in ctxs):
                excluded = 'rubric'
            elif ctxs and all(all(c.get('closer') for c in cs) for cs in ctxs):
                excluded = 'colophon'
            elif other_lang and ctxs and all(all(c.get('lang') in other_lang for c in cs) for cs in ctxs):
                excluded = 'other_language'
            elif not toks and not ln['content']:
                excluded = 'blank'
            lines.append(C.make_line(ln['n'] or ln['xid'], toks, excluded=excluded, interior_gap=ln['gapint'],
                                     interrupted=ln['interrupted'], split=bool(ln['split']) and excluded is None,
                                     opens_unit=ln['open']))
            if ln['split']:
                counts[f"split_marked_{ln['split']}"] += 1
            for i, m in enumerate(ln['margins']):
                mt = [C.T(C.strip_punct(w, keep=C.KEEP_WITH_ABBR)) for w in m]
                lines.append(C.make_line(f"{ln['n']}m{i + 1}", mt, excluded='margin'))
                counts['margin_lines'] += 1
        if not lines:
            continue
        seen = Counter()
        for ln in lines:                      # make line ids unique within the page (source lb/@n repeats)
            seen[ln['n']] += 1
            if seen[ln['n']] > 1:
                ln['n'] = f"{ln['n']}~{seen[ln['n']]}"
                counts['duplicate_line_ids_suffixed'] += 1
        cont = not first and pg['id'] not in continues_false and not oh
        out_pages.append(C.page(pg['id'], lines, cont))
        first = False
    return out_pages


def build(fname, counts):
    chars = load_chardecl()
    root = ET.parse(SRC / fname).getroot()
    text = root.find(TEI + 'text')
    lin = Linearizer(chars, counts)
    lin.walk(text, {'lang': None})
    b = Builder(counts)
    b.run(lin.ev)
    return b.pages


def folio_num(pid):
    m = re.match(r'(\d+)', pid)
    return int(m.group(1)) if m else None


INCL_OK = {'manuscript_lines': True, 'splits_recoverable': True, 'abbr_unexpanded_or_marked': True,
           'hand_corrected': True, 'word_division_not_editorial': True}


def excl_counts(pages):
    c = Counter()
    for pg in pages:
        for ln in pg['lines']:
            if ln['flags']['excluded']:
                c[ln['flags']['excluded']] += 1
    return dict(sorted(c.items()))


def run_text(text_id, fname, title, cls, meta, layer, extra=None):
    counts = Counter()
    extra = extra or {}
    pages_b = build(fname, counts)
    pages = convert(pages_b, counts, **extra)
    # verse-line check (VDS layout evidence): <l> starts per manuscript line
    sp = C.finalize(pages)
    units = sum(1 for pg in pages for ln in pg['lines'] if ln['flags']['unit_first'])
    allc = dict(sorted(counts.items()))
    allc.update({'splits': sp, 'excluded_lines': excl_counts(pages), 'unit_starts': units})
    build_info = {'script': SCRIPT, 'source_files': [C.rel(SRC / fname), C.rel(CHARDECL)], 'counts': allc}
    p, h = C.write_text(text_id, title, 'Middle Dutch', cls, 'MVN (Huygens ING, github.com/HuygensING/mvn-xml)',
                        layer, True, meta, build_info, pages)
    print(C.summary(text_id, pages, sp), '| units', units, '|', h[:12])
    print('   ', allc)
    return pages


def verse_line_check(fname):
    """Count manuscript lines (<lb/>) on which a verse (<l>) starts, and <l> elements spanning an <lb/> (layout
    evidence for VDS; counts only)."""
    root = ET.parse(SRC / fname).getroot()
    n_l = n_span = 0
    for l in root.iter(TEI + 'l'):
        n_l += 1
        if any(local(k.tag) == 'lb' for k in l.iter()):
            n_span += 1
    n_lb = sum(1 for _ in root.iter(TEI + 'lb'))
    n_p = sum(1 for _ in root.iter(TEI + 'p'))
    return {'l_elements': n_l, 'l_spanning_lb': n_span, 'lb_elements': n_lb, 'p_elements': n_p}


def main():
    layer = 'TEI <abbr>/<orig>/<sic> (diplomatic); <expan>, <reg>, <corr>, editor notes and assigned heads dropped'
    common = {'case_policy': 'kept: MVN guidelines prescribe imitating majuscule/minuscule forms (VDS §15.8)',
              'abbr_policy': 'sign shapes kept (<g ref> via charDecl.xml; superscripts as combining letters)',
              'script': 'Latin (Gothic cursiva / textualis)'}

    # 14 Blauwe Schuit
    run_text('mvn_bs', 'bs.xml', 'Het Blauwe Schuit-handschrift (Den Haag, KB 75 H 57)', 'L', dict(
        status='decisive', panel_no=14, alt_rank=None, work='blauwe_schuit_ms', hand_cluster='KB_75_H_57',
        genre='verse miscellany (satire, love poetry, didactic verse)', genre_class='literary verse',
        compilation=True, date='c. 1442 (watermarks)', in_period=True, shelfmark='Den Haag, KB, 75 H 57',
        inclusion=dict(INCL_OK), notes='Two collaborating hands (A ff. 1r1-27r1, B 27r2-67v20; A also rubricator and '
        'writer of closing formulas in B\'s part): one codex, one hand cluster (Q2). One verse per line.', **common),
        layer)

    # 15 Vanden Stock
    vc = verse_line_check('vds.xml')
    print('VDS verse-line check:', vc)
    vds_meta = dict(
        status='decisive', panel_no=15, alt_rank=None, work='vanden_stock_ms', hand_cluster='KBR_II_116',
        genre='verse miscellany (rhymed proverbs, short narrative and devotional verse)', genre_class='literary verse',
        compilation=True, date='mid-15th c., region of Ghent', in_period=True, shelfmark='Brussel, KBR, II 116',
        inclusion=dict(INCL_OK),
        notes=('Layout verified from the edition introduction: verse texts only ("rijmspreuken en enkele korte '
               'verhalende versteksten"), one verse per manuscript line ("tweeregelige spreuken"; extra verses '
               'written as extra lines in the lower margin; a capital column beside the verses in quire E); '
               f'TEI check {vc}. Abbreviations few in the manuscript ("weinig afkortingen"; "slechts enkele '
               'tientallen tildes"). Word division: edition §17 states that at several places it is unclear '
               'whether the scribe joined words, and that the editor separated words where joining gave odd '
               'compounds. Main-session ruling: this is a local rule for ambiguous spaces (the same kind of fallback the '
               'CATMuS guidelines give every CATMuS-guideline source), not a statement that word division is '
               'editorial or generally unclear (contrast Serrure: "vaak onduidelijk"; RASAM: segmentation by '
               'the transcribers), so the §2 rule passes; flagged in the report. Edition §15.8: word-initial majuscule i rendered I at '
               'verse start and j mid-verse (a position-dependent editorial rendering); every token-initial j is '
               'restored to I here.'), **common)
    vds_meta['case_policy'] = ('kept: edition follows the scribe\'s majuscule/minuscule forms except §15.8 (I/j), '
                               'which is undone (token-initial j -> I)')
    run_text('mvn_vds', 'vds.xml', 'Het handschrift Vanden Stock (Brussel, KBR, II 116)', 'L', vds_meta, layer,
             extra={'restore_j': True, 'continues_false': ('7r',), 'other_hand_pages': ('39v', 'iir', 'ir')})

    # descriptive: Serrure hand A (ff. 1r-113v), Dutch
    sm = dict(status='descriptive', panel_no=None, alt_rank=None, work='serrure_ms', hand_cluster='KBR_II_144',
              genre='miscellany (proverbs, riddles, prayers, verse and prose)', genre_class='literary verse',
              compilation=True, date='16th c. (hand A c. 1555)', in_period=False, shelfmark='Brussel, KBR, II 144',
              inclusion=dict(INCL_OK, word_division_not_editorial=False),
              notes=('Hand A, ff. 1r-113v only; Latin/German/French lines excluded as other_language. Edition: '
                     '"woordscheiding en aaneenschrijving vaak onduidelijk" (descriptive per PRE_REGISTRATION §2). '
                     'Abbreviations as inline <ex> (sign shape lost): generic mark.'),
              case_policy='kept: MVN guidelines (imitate majuscule/minuscule forms)',
              abbr_policy='generic mark U+2058 per inline <ex> (shape lost); <g ref> shapes kept where present',
              script='Latin (16th-c. cursive)')
    run_text('mvn_serrure', 'serrure.xml', 'Het handschrift-Serrure (Brussel, KBR, II 144), hand A', None, sm, layer,
             extra={'other_lang': {'la', 'de', 'fr'},
                    'page_filter': lambda pid: folio_num(pid) is not None and folio_num(pid) <= 113})

    # descriptive: Heber-Serrure (high split)
    hm = dict(status='descriptive', panel_no=None, alt_rank=None, work='heber_serrure_ms', hand_cluster='Gent_UB_1374',
              genre='verse compilation written run-on (Spiegel historiael excerpts, Rinclus, Martijn)',
              genre_class='literary verse', compilation=True, date='2nd half 14th c.', in_period=True,
              shelfmark='Gent, UB, 1374', inclusion=dict(INCL_OK),
              notes=('One copyist (the Tweede Partie-kopiist / Speculum scribe). Verse written run-on; split rate about '
                     '0.20 (scribal <c type="shy"> plus editor-supplied hyphens): descriptive split class.'),
              **common)
    run_text('mvn_hbsr', 'hbsr.xml', 'De Heber-Serrurecodex (Gent, UB, 1374)', 'N', hm, layer,
             extra={'page_filter': lambda pid: not pid.startswith('x')})


if __name__ == '__main__':
    main()
