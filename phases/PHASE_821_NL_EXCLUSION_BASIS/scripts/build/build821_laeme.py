"""PHASE_821 build: LAEME (Linguistic Atlas of Early Middle English, Angus McIntosh Centre; per-text TEI).

Texts: laeme_havelok (Havelok, Oxford, Bodl. Laud Misc 108, fols. 204r-219va; panel 13) and descriptive
laeme_ayenbite (Dan Michel, Ayenbite of Inwyt, BL Arundel 57; tagged sample; high split).
Run: python -I build821_laeme.py   (reads data_scout/laeme/havelokt.xml, ayenbitet.xml)

Rules (PRE_REGISTRATION §1-§3; CORPUS_SPEC 'LAEME'):
- manuscript lines: <locus> opens a column (page = folio side, line ids '<col>.<n>'), each <lb/> opens a line.
- written forms: the manuscript's word division. LAEME tokenises lexical words (<w>); a <space/> inside a <w> is a
  manuscript space (two written forms), and join="right"/"left"/"both" marks lexical words written together (one
  written form). Morph segmentation (<m>) is ignored.
- abbreviations: <abbr><am>sign</am><ex/></abbr>: a superscript letter in <am> becomes the combining letter (shape
  kept), <am rend="~"/> or <g rend=X/> gives that sign; an empty <am/> becomes common821.ABBR; <ex> is dropped.
- case kept (transcriber: "only capitalise where the manuscript has capitals or littorae notabiliores").
- punctuation (<pc>) removed; numerals kept as written; no filler markup (two "line fillers" notes cannot be
  delimited and are counted only).
- line-end splits: a <w> containing <lb/> (the encoding marks the split) -> rejoined.
- units (§3): a note recording an enlarged/illuminated initial ("Two-line blue initial ...", "Large illuminated initial
  capital") on that line; a paragraph mark (<pc type="paragraph">) as the line's first content; the first line after
  a heading. <head> lines 'heading'; lines wholly in a non-English <seg> 'other_language'.
- dropped content: <del>; <seg type="conjectured"> (editor's modern-English supply for scribal omissions); additions
  in the margin, as headings, folio numbers, sigla or in other hands become separate excluded lines ('margin' /
  'other_hand'); interlinear or on-erasure additions by the scribe are kept in place.
- <gap/>: inside a word -> that token unreadable (None); free-standing -> None + interior_gap.
"""
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common821 as C  # noqa: E402

TEI = '{http://www.tei-c.org/ns/1.0}'
XMLNS = '{http://www.w3.org/XML/1998/namespace}'
SRC = C.SCOUT / 'laeme'
SCRIPT = 'scripts/build/build821_laeme.py'
COMBINING = {'a': 'ͣ', 'e': 'ͤ', 'i': 'ͥ', 'o': 'ͦ', 'u': 'ͧ', 'c': 'ͨ', 'd': 'ͩ',
             'h': 'ͪ', 'm': 'ͫ', 'r': 'ͬ', 't': 'ͭ', 'v': 'ͮ', 'x': 'ͯ',
             'g': 'ᷚ', 'k': 'ᷜ', 'l': 'ᷝ', 'n': 'ᷠ', 's': 'ᷤ', 'z': 'ᷦ',
             'b': 'ᷨ', 'w': 'ᷱ', 'f': 'ᷫ'}
ASIDE_NOTE = re.compile(r'margin|heading|folio number|siglum|later hand|press mark|header', re.I)
INITIAL_NOTE = re.compile(r'initial', re.I)


def local(t):
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else ''


class Ev:
    __slots__ = ('kind', 'val', 'ctx')

    def __init__(self, kind, val=None, ctx=None):
        self.kind, self.val, self.ctx = kind, val, ctx


def sign_chars(el, counts):
    """Written sign for <g>: superscript letter -> combining letter; rend -> the rend character."""
    style = el.get('style') or ''
    txt = ''.join(el.itertext())
    if 'super' in style and txt:
        out = ''
        for ch in txt:
            if ch.lower() in COMBINING:
                out += COMBINING[ch.lower()]
            else:
                out += ch
                counts['superscript_without_combining_form'] += 1
        counts['abbr_signs_shape_kept'] += 1
        return out
    if el.get('rend'):
        counts['abbr_signs_shape_kept'] += 1
        return el.get('rend')
    return txt


class Linearizer:
    def __init__(self, root, counts):
        self.counts, self.ev = counts, []
        self.addnote = {}
        for a in root.iter(TEI + 'add'):
            inner = [k for k in a if local(k.tag) == 'note' and k.get('type') == 'add']
            if inner:
                self.addnote[a] = ''.join(inner[0].itertext())
        for par in root.iter():
            kids = list(par)
            for i, k in enumerate(kids):
                if local(k.tag) == 'add' and k not in self.addnote:
                    for j in range(i + 1, min(i + 3, len(kids))):
                        if local(kids[j].tag) == 'note' and kids[j].get('type') == 'add':
                            self.addnote[k] = ''.join(kids[j].itertext())
                            break
                        if local(kids[j].tag) != 'note':
                            break

    def text(self, s, ctx):
        if not s:
            return
        for ch in s:
            if ch.isspace():
                if ctx.get('raw') and not ctx.get('in_w'):
                    self.ev.append(Ev('ws'))
            else:
                if not ctx.get('in_w') and not ctx.get('raw'):
                    self.counts['loose_chars_outside_w'] += 1
                self.ev.append(Ev('ch', ch, ctx))

    def aside_tokens(self, el):
        """Written forms of excluded content (margin / other hand), simple extraction."""
        out = []
        sub = Linearizer.__new__(Linearizer)
        sub.counts, sub.ev, sub.addnote, sub.in_aside = Counter(), [], self.addnote, True
        sub.walk_children(el, {'raw': True})
        cur = ''
        for e in sub.ev:
            if e.kind == 'ch':
                cur += e.val
            elif e.kind == 'ws' and cur:
                out.append(cur)
                cur = ''
        if cur:
            out.append(cur)
        return out

    def walk_children(self, el, ctx):
        self.text(el.text, ctx)
        for k in el:
            self.walk(k, ctx)
            self.text(k.tail, ctx)

    def walk(self, el, ctx):
        tag = local(el.tag)
        if tag == 'note':
            if el.get('type') == 'general':
                t = ''.join(el.itertext())
                if INITIAL_NOTE.search(t) and re.search(r'blue|illuminated|capital|decorated|enlarged', t, re.I)                         and len(t) < 300 and not re.match(r'\s*(Status|Note that|Script)', t):
                    self.ev.append(Ev('initial'))
                if re.search(r'line fillers', t, re.I):
                    self.counts['line_filler_notes_undelimited'] += 1
            return
        if tag in ('locus',):
            t = ''.join(el.itertext())
            f = dict(kv.split(':', 1) for kv in [x.strip() for x in t.split(',')] if ':' in kv)
            self.ev.append(Ev('locus', (f.get('n', '?').strip(), f.get('side', '').strip(),
                                        f.get('col', '').strip())))
            return
        if tag == 'lb':
            self.ev.append(Ev('lb'))
            return
        if tag == 'milestone':
            self.ev.append(Ev('milestone'))
            return
        if tag in ('del', 'ex', 'teiHeader'):
            return
        if tag == 'seg':
            st = el.get('type')
            if st == 'conjectured':
                self.counts['conjectured_segs_dropped'] += 1
                return
            if st == 'different-hand' and not getattr(self, 'in_aside', False):
                self.ev.append(Ev('aside', ('other_hand', self.aside_tokens(el))))
                return
            ctx = dict(ctx, raw=True)
            if el.get(XMLNS + 'lang') and el.get(XMLNS + 'lang') != 'english':
                ctx = dict(ctx, lang=el.get(XMLNS + 'lang'))
            self.ev.append(Ev('ws'))
            self.walk_children(el, ctx)
            self.ev.append(Ev('ws'))
            return
        if tag == 'add' and getattr(self, 'in_aside', False):
            self.walk_children(el, ctx)
            return
        if tag == 'add':
            note = self.addnote.get(el, '')
            if ASIDE_NOTE.search(note) or any(local(k.tag) == 'seg' and k.get('type') == 'different-hand'
                                              for k in el.iter()):
                reason = 'other_hand' if re.search(r'later hand|different', note, re.I) or \
                    any(local(k.tag) == 'seg' and k.get('type') == 'different-hand' for k in el.iter()) else 'margin'
                self.ev.append(Ev('aside', (reason, self.aside_tokens(el))))
                self.counts[f'additions_excluded_{reason}'] += 1
                return
            self.counts['additions_kept_in_line'] += 1
            self.walk_children(el, ctx)
            return
        if tag == 'w':
            j = el.get('join') or 'no'
            if j not in ('left', 'both'):
                self.ev.append(Ev('ws'))
            else:
                self.counts['joined_word_boundaries'] += 1
            self.walk_children(el, dict(ctx, in_w=True))
            if j not in ('right', 'both'):
                self.ev.append(Ev('ws'))
            return
        if tag == 'space':
            self.ev.append(Ev('ws'))
            self.counts['manuscript_spaces_inside_w'] += 1
            return
        if tag == 'pc':
            if el.get('type') == 'paragraph':
                self.ev.append(Ev('para'))
            return
        if tag == 'abbr':
            ams = [k for k in el if local(k.tag) == 'am']
            for am in ams:
                gs = [g for g in am if local(g.tag) == 'g']
                if gs:
                    for g in gs:
                        for ch in sign_chars(g, self.counts):
                            self.ev.append(Ev('ch', ch, ctx))
                elif am.get('rend'):
                    r = '̃' if am.get('rend') == '~' else am.get('rend')
                    self.ev.append(Ev('ch', r, ctx))
                    self.counts['abbr_signs_shape_kept'] += 1
                elif ''.join(am.itertext()).strip():
                    for ch in ''.join(am.itertext()).strip():
                        self.ev.append(Ev('ch', ch, ctx))
                    self.counts['abbr_signs_shape_kept'] += 1
                else:
                    self.ev.append(Ev('ch', C.ABBR, ctx))
                    self.counts['generic_abbr_marks'] += 1
            # nested <abbr> structures (rare): any non-am, non-ex children
            for k in el:
                if local(k.tag) not in ('am', 'ex'):
                    self.walk(k, ctx)
            return
        if tag == 'g':
            for ch in sign_chars(el, self.counts):
                self.ev.append(Ev('ch', ch, ctx))
            return
        if tag == 'gap':
            self.ev.append(Ev('gap'))
            return
        if tag == 'unclear':
            ctx = dict(ctx, uncertain=True)
        if tag == 'head':
            ctx = dict(ctx, head=True)
            self.ev.append(Ev('ws'))
            self.walk_children(el, ctx)
            self.ev.append(Ev('ws'))
            return
        self.walk_children(el, ctx)


class Builder:
    def __init__(self, counts):
        self.counts = counts
        self.pages = []
        self.page = None
        self.line = None
        self.tok = {'chars': [], 'gap': False}
        self.col = ''
        self.num = 0
        self.ws_since_char = True
        self.pending = None
        self.prev_key = None

    def new_line(self):
        self.num += 1
        ln = {'n': f'{self.col}{"." if self.col else ""}{self.num}', 'toks': [], 'open': False, 'gapint': False,
              'asides': [], 'content': False, 'split': None}
        self.page['lines'].append(ln)
        self.line = ln

    def commit(self):
        t = self.tok
        if self.line is not None and (t['chars'] or t['gap']):
            self.line['toks'].append(t)
            if t['gap'] and not t['chars']:
                self.line['gapint'] = True
        self.tok = {'chars': [], 'gap': False}

    def at_line_start(self):
        return self.line is not None and not self.line['toks'] and not self.tok['chars'] and not self.tok['gap']

    def run(self, events):
        for e in events:
            k = e.kind
            if k == 'locus':
                self.commit()
                folio, side, col = e.val
                key = (folio, side)
                if self.page is None or key != self.prev_key:
                    cont = False
                    if self.prev_key is not None:
                        pf, ps = self.prev_key
                        try:
                            cont = (pf == folio and ps == 'r' and side == 'v') or \
                                   (int(folio) == int(pf) + 1 and ps == 'v' and side == 'r')
                        except ValueError:
                            cont = False
                    if self.page is not None and self.line is not None and not self.line['toks'] and \
                            not self.line['content'] and not self.line['asides']:
                        self.page['lines'].pop()
                    self.page = {'id': f'{folio}{side}', 'continues': cont, 'lines': []}
                    self.pages.append(self.page)
                    self.prev_key = key
                elif self.line is not None and not self.line['toks'] and not self.line['content'] and \
                        not self.line['asides']:
                    self.page['lines'].pop()
                self.col, self.num = col, 0
                self.new_line()
            elif k == 'ch':
                if self.pending is not None:
                    p = self.pending
                    if not p['ws_before'] and not p['ws_after']:
                        p['line']['split'] = 'w_straddles_lb'
                    self.pending = None
                self.tok['chars'].append((e.val, e.ctx))
                self.line['content'] = True
                self.ws_since_char = False
            elif k == 'ws':
                self.commit()
                self.ws_since_char = True
                if self.pending is not None:
                    self.pending['ws_after'] = True
            elif k == 'lb':
                self.commit()
                if self.pending is None and self.line['toks'] and not self.ws_since_char:
                    self.pending = {'line': self.line, 'ws_before': False, 'ws_after': False}
                self.new_line()
            elif k == 'gap':
                self.tok['gap'] = True
                self.line['content'] = True
            elif k == 'para':
                if self.at_line_start():
                    self.line['open'] = True
                    self.counts['para_line_start'] += 1
                else:
                    self.counts['para_mid_line'] += 1
            elif k == 'initial':
                if self.line is None:
                    self.counts['initial_notes_before_text'] += 1
                    continue
                self.line['open'] = True
                self.counts['initial_notes'] += 1
            elif k == 'aside':
                self.line['asides'].append(e.val)
            elif k == 'milestone':
                self.commit()
                self.counts['milestones'] += 1
        self.commit()
        if self.line is not None and not self.line['toks'] and not self.line['content'] and not self.line['asides']:
            self.page['lines'].pop()


def convert(pages_b, counts):
    out = []
    for pg in pages_b:
        lines = []
        for ln in pg['lines']:
            toks, ctxs = [], []
            for t in ln['toks']:
                if t['gap']:
                    toks.append(C.T(None))
                    continue
                f = C.strip_punct(''.join(ch for ch, _ in t['chars']), keep=C.KEEP_WITH_ABBR)
                if f == '':
                    continue
                toks.append(C.T(f, uncertain=any(c.get('uncertain') for _, c in t['chars'])))
                ctxs.append([c for _, c in t['chars']])
            excluded = None
            if any(c.get('head') for cs in ctxs for c in cs):
                excluded = 'heading'
                if not all(c.get('head') for cs in ctxs for c in cs):
                    counts['mixed_heading_text_lines_excluded'] += 1
            elif ctxs and all(all(c.get('lang') for c in cs) for cs in ctxs):
                excluded = 'other_language'
            elif not toks and not ln['content']:
                excluded = 'blank'
            lines.append(C.make_line(ln['n'], toks, excluded=excluded, interior_gap=ln['gapint'],
                                     split=bool(ln['split']) and excluded is None, opens_unit=ln['open']))
            if ln['split']:
                counts[f"split_marked_{ln['split']}"] += 1
            for i, (reason, ws) in enumerate(ln['asides']):
                lines.append(C.make_line(f"{ln['n']}x{i + 1}", [C.T(C.strip_punct(w, keep=C.KEEP_WITH_ABBR))
                                                                 for w in ws], excluded=reason))
        if lines:
            out.append(C.page(pg['id'], lines, pg['continues'] and bool(out)))
    return out


def excl_counts(pages):
    c = Counter()
    for pg in pages:
        for ln in pg['lines']:
            if ln['flags']['excluded']:
                c[ln['flags']['excluded']] += 1
    return dict(sorted(c.items()))


INCL_OK = {'manuscript_lines': True, 'splits_recoverable': True, 'abbr_unexpanded_or_marked': True,
           'hand_corrected': True, 'word_division_not_editorial': True}


def run_text(text_id, fname, title, cls, meta):
    counts = Counter()
    root = ET.parse(SRC / fname).getroot()
    lin = Linearizer(root, counts)
    lin.walk(root.find(TEI + 'text'), {})
    b = Builder(counts)
    b.run(lin.ev)
    pages = convert(b.pages, counts)
    sp = C.finalize(pages)
    units = sum(1 for pg in pages for ln in pg['lines'] if ln['flags']['unit_first'])
    allc = dict(sorted(counts.items()))
    allc.update({'splits': sp, 'excluded_lines': excl_counts(pages), 'unit_starts': units})
    layer = ('LAEME TEI <w> words re-segmented to manuscript word division (<space/> splits, join= merges); <am> signs '
             'kept, <ex> dropped; <del> and conjectured segs dropped')
    build = {'script': SCRIPT, 'source_files': [C.rel(SRC / fname)], 'counts': allc}
    p, h = C.write_text(text_id, title, 'Middle English', cls, 'LAEME (Angus McIntosh Centre, University of Edinburgh)',
                        layer, True, meta, build, pages)
    print(C.summary(text_id, pages, sp), '| units', units, '|', h[:12])
    print('   ', allc)


def main():
    common = {'case_policy': 'kept: "only capitalise where the manuscript has capitals or littorae notabiliores"',
              'abbr_policy': 'superscript-letter and tilde signs kept as combining characters; other marked '
                             'abbreviations (<am/> empty) as U+2058',
              'script': 'Latin (textura semiquadrata / textualis)'}
    run_text('laeme_havelok', 'havelokt.xml', 'Havelok the Dane (Oxford, Bodleian Library, Laud Misc 108, '
             'fols. 204r-219va)', 'L', dict(
                 status='decisive', panel_no=13, alt_rank=None, work='havelok', hand_cluster='Laud_Misc_108_hand_C',
                 genre='verse romance', genre_class='literary verse', compilation=False,
                 date='c. 1300-1325', in_period=True, shelfmark='Oxford, Bodleian Library, Laud Misc 108',
                 inclusion=dict(INCL_OK),
                 notes=('Whole text (fols. 204r-219va), hand C; two columns, one verse per line. No manuscript '
                        'punctuation. New sections marked by two-line blue initials decorated in red (noted in the '
                        'tagged text). Transcriber follows Smithers\' c/t "emendations" without marking them. Licence '
                        'not stated (citation requested).'), **common))
    run_text('laeme_ayenbite', 'ayenbitet.xml', 'Dan Michel, Ayenbite of Inwyt (London, BL, Arundel 57), LAEME '
             'tagged sample', 'N', dict(
                 status='descriptive', panel_no=None, alt_rank=None, work='ayenbite', hand_cluster='Arundel_57',
                 genre='religious prose (translation of the Somme le Roi)', genre_class='religious/didactic prose',
                 compilation=False, date='1340 (autograph)', in_period=True, shelfmark='London, BL, Arundel 57',
                 inclusion=dict(INCL_OK),
                 notes=('Author\'s autograph; LAEME tagged sample only (non-contiguous folio ranges). Run-on prose '
                        'with manuscript punctuation; split rate about 0.24: descriptive split class.'), **common))


if __name__ == '__main__':
    main()
