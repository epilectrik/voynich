# -*- coding: utf-8 -*-
"""PHASE_800 corpus helpers shared by the ASTRO build_<work_id>.py scripts (spec v2).

- EEBO-TCP TEI is parsed with xml.etree only after checking that the file declares no DOCTYPE or entities, so no
  DTD processing or external entity loading can happen. Input files are untrusted data; nothing is executed.
- Inline rendering: notes, tables, figure descriptions and page breaks dropped; TCP end-of-line hyphen / word-break
  markers joined; superscripts rejoined; decorated initials rejoined to their word; gaps never add text: an
  illegible-letter gap produces nothing, a gap for a word or more (or a symbol, a missing page) a word break.
- Cleaning: long s -> s, NFC normalization, whitespace collapse. Spelling and abbreviations kept as written.
No PHASE_800 feature is computed here.
"""
import json
import os
import random
import re
import unicodedata
import xml.etree.ElementTree as ET

NS = '{http://www.tei-c.org/ns/1.0}'
JOIN = '\x01'      # end-of-line hyphen / unhyphenated word break: join neighbours
DROPCAP = '\x02'   # decorated initial: join to the following word
DROP_TAGS = {'note', 'figDesc', 'table', 'fw', 'teiHeader', 'bibl', 'figure'}   # figures: labels and captions
GAPLOG = []        # one item per gap: 'letters' (rendered as nothing) or 'reason|extent' (rendered as a space)


def load_tei(path):
    raw = open(path, encoding='utf-8').read()
    if '<!DOCTYPE' in raw or '<!ENTITY' in raw:
        raise SystemExit('refusing: file declares a DOCTYPE or entities')
    return ET.fromstring(raw)


def tag(e):
    return e.tag.replace(NS, '') if isinstance(e.tag, str) else ''


def _content(x, parts):
    parts.append(x.text or '')
    for c in x:
        _emit(c, parts)
        parts.append(c.tail or '')


def _emit(c, parts):
    t = tag(c)
    if t in DROP_TAGS:
        return
    if t == 'g':
        ref = c.get('ref', '')
        if ref in ('char:EOLhyphen', 'char:EOLunhyphen'):
            parts.append(JOIN)
        elif ref == 'char:leaf':
            parts.append(' ')           # printer's fleuron: ornament
        else:
            parts.append(c.text or '')  # abbreviation strokes, punctuation glyphs: as written
    elif t == 'gap':
        # gaps never put text into the output: illegible letters -> nothing (the rest of the word joins);
        # a gap standing for a whole word or more, a printed symbol, a missing page, foreign script -> word break
        reason, extent = c.get('reason', ''), c.get('extent', '')
        if 'letter' in extent and not reason.startswith('symbol'):
            parts.append('')
            GAPLOG.append('letters')
        else:
            parts.append(' ')
            GAPLOG.append(f'{reason}|{extent}')
    elif t in ('pb', 'lb', 'cb', 'milestone'):
        parts.append(' ')
    elif t == 'seg' and c.get('rend') == 'decorInit':
        parts.append(''.join(c.itertext()).strip() + DROPCAP)
    elif t in ('l', 'item', 'label', 'p', 'head', 'lg'):
        parts.append(' ')
        _content(c, parts)
        parts.append(' ')
    else:
        _content(c, parts)


def inline(e):
    """Rendered text of element e (its content, not its tail), cleaned."""
    parts = [e.text or '']
    for c in e:
        _emit(c, parts)
        parts.append(c.tail or '')
    return clean(''.join(parts))


def clean(s):
    s = re.sub(r'\s*' + JOIN + r'\s*', '', s)
    s = re.sub(DROPCAP + r'(\w)', lambda m: m.group(1).lower(), s)
    s = s.replace(DROPCAP, ' ')
    s = s.replace('ſ', 's')
    s = s.replace('☞', ' ').replace('☜', ' ')    # printed manicules (pointing hands): signs, not text
    s = s.replace('•', '')                        # TCP illegible-letter mark written in the text (e.g. superscripts)
    s = re.sub(r'〈[^〉]*〉', ' ', s)              # TCP illegible-word / span marks written in the text
    s = unicodedata.normalize('NFC', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s


def split_pilcrow(s):
    """Split a paragraph at run-in paragraph marks (printer's divisions); drop the marks."""
    return [p.strip() for p in re.split(r'\s*¶\s*', s) if p.strip() and re.search(r'[^\W\d_]', p)]


def strip_pilcrow(s):
    return re.sub(r'\s+', ' ', s.replace('¶', ' ')).strip()


def tidy(h):
    h = strip_pilcrow(h)
    h = re.sub(r'\s+([.,;:])(?=\s|$)', r'\1', h)
    return re.sub(r'\s+', ' ', h).strip(' /')


# chapter-number formula at the end of English TCP headings: "Capitulo .xiii.", "Cap. .v." (with abbreviation
# stroke), "Ca .x.", "Captulo .ii.", "Captiulo. Primo."
MACRON = '̄'
CHAPNUM_EN = re.compile(r'[\s/,;:]*\b((?:Cap[\w' + MACRON + r']*|Ca|Chap)\s*\.?\s*[\.,]?\s*'
                        r'(?:[ivxlcdmj]+|primo|secundo|tercio)\s*[.,]?)\s*$', re.I)


def split_chapnum_en(h):
    """-> (title, label) for an English TCP heading ending in a chapter-number formula."""
    h = tidy(h)
    m = CHAPNUM_EN.search(h)
    if m:
        return tidy(h[:m.start()]), tidy(m.group(1))
    return h, ''


def entry(i, heading, label, attested, subs, group='', verse='', heading_basis='original', **extra):
    subs = [re.sub(r'\s+', ' ', s).strip() for s in subs]
    subs = [s for s in subs if s and re.search(r'[^\W\d_]', s)]
    d = {'id': f'e{i:04d}', 'heading': heading, 'heading_label': label, 'heading_verse': verse, 'group': group,
         'heading_basis': heading_basis if (heading or label) else 'none',
         'break_attested': bool(attested), 'subentries': subs}
    d.update(extra)
    return d


ORDER = ['work_id', 'family_id', 'title', 'author', 'language', 'date', 'genre', 'subtype', 'genre_basis', 'source',
         'licence_class', 'entry_level', 'break_basis', 'subentry_basis', 'entries', 'removed', 'notes']


def write(path, meta, entries):
    for i, e in enumerate(entries, 1):
        e['id'] = f'e{i:04d}'
    d = dict(meta)
    d['entries'] = entries
    out = {k: d[k] for k in ORDER if k in d}
    out.update({k: v for k, v in d.items() if k not in out})
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print(f'wrote {path}: {len(entries)} entries')


def repo_root():
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.abspath(os.path.join(here, '..', '..', '..', '..'))


def clean_path(work_id):
    return os.path.join(repo_root(), 'external', 'phase800_corpora', '_clean', work_id + '.json')


def raw_path(*parts):
    return os.path.join(repo_root(), 'external', 'phase800_corpora', *parts)


def break_sample(entries, k=20, seed=800):
    """Fixed-seed sample of entry breaks (entry index > 0) for the by-eye break check."""
    idx = list(range(1, len(entries)))
    rng = random.Random(seed)
    return sorted(rng.sample(idx, min(k, len(idx))))


# ---------------------------------------------------------------- generic TEI div walker
class Walker:
    """Turn a TEI div tree into entries.

    kind(div) -> 'entry' | 'sub' | 'drop' | 'transparent'
      entry:       the div's own text plus its 'sub' children form one entry; 'entry' children become entries
      sub:         merged into the parent entry; its head is kept as the first words of its first sub-entry
      drop:        removed (reported in self.dropped)
      transparent: no entry of its own (own text is reported in self.warn)
    split_heading(head_text, div) -> (heading, label)
    group_id(div) -> str or None: if a string, this div and its descendants get that group
    block_filter(elem, div) -> True to drop a block (recorded in self.dropped_blocks)
    """

    def __init__(self, kind, split_heading, group_id=None, para_split=split_pilcrow, block_filter=None,
                 attested=None, drop_trailers=True):
        self.kind = kind
        self.drop_trailers = drop_trailers   # <trailer>: closing formulas ("Finis", "Thus endeth ...")
        self.split_heading = split_heading
        self.group_id = group_id or (lambda div: None)
        self.para_split = para_split
        self.block_filter = block_filter or (lambda b, div: False)
        self.attested = attested or (lambda div, head: True)
        self.entries = []
        self.dropped = []
        self.dropped_blocks = []
        self.warn = []

    SKIP = ('note', 'pb', 'fw', 'milestone', 'figDesc', 'lb')

    def leading_heads(self, div):
        """The div's first head and any heads that follow it directly (sub-titles: <head type="sub">)."""
        hs = []
        for c in div:
            t = tag(c)
            if t in self.SKIP:
                continue
            if t == 'head':
                hs.append(c)
                continue
            if hs or t not in ('figure',):
                break
        return hs

    def head_of(self, div):
        return ' '.join(inline(h) for h in self.leading_heads(div)).strip()

    def label(self, div):
        return f"{div.get('type', '')}|{div.get('n', '')}|{self.head_of(div)[:50]}"

    def blocks(self, div):
        """Own blocks of the div, in order: ('head0'|'head'|'text', str) or ('div', elem)."""
        out = []
        lead = self.leading_heads(div)
        in_verse = False
        for c in div:
            t = tag(c)
            if t.startswith('div'):
                out.append(('div', c))
                continue
            if t in self.SKIP:
                continue
            if t == 'table':
                self.dropped_blocks.append(('table', self.label(div), ''))
                continue
            if self.block_filter(c, div):
                self.dropped_blocks.append((t, self.label(div), inline(c)[:70]))
                continue
            if t == 'trailer' and self.drop_trailers:
                self.dropped_blocks.append(('trailer', self.label(div), inline(c)[:70]))
                continue
            if t != 'l':
                in_verse = False
            if t == 'head':
                out.append(('head0' if c in lead else 'head', inline(c)))
            elif t == 'figure':
                # figure labels and captions (TCP <head> inside <figure>) are not running text
                txt = ' '.join(inline(fc) for fc in c if tag(fc) not in ('figDesc',)).strip()
                if txt:
                    self.dropped_blocks.append(('figure', self.label(div), txt[:70]))
            elif t == 'l':
                # bare verse lines outside <lg>: one block per run of lines
                txt = inline(c)
                if txt:
                    if in_verse and out and out[-1][0] == 'text':
                        out[-1] = ('text', out[-1][1] + ' ' + txt)
                    else:
                        out.append(('text', txt))
                    in_verse = True
            elif t == 'list':
                for it in c:
                    if tag(it) in ('item', 'head'):
                        txt = inline(it)
                        if txt:
                            out.append(('text', txt))
            else:
                txt = inline(c)
                if txt:
                    out.append(('text', txt))
        return out

    def sub_texts(self, div):
        res, pending = [], ''
        for kind, val in self.blocks(div):
            if kind in ('head0', 'head'):
                pending = (pending + ' ' + strip_pilcrow(val)).strip()
            elif kind == 'text':
                parts = self.para_split(val)
                if pending and parts:
                    parts[0] = pending + ' ' + parts[0]
                    pending = ''
                res.extend(parts)
            elif kind == 'div':
                k = self.kind(val)
                if k == 'drop':
                    self.dropped.append(self.label(val))
                    continue
                if k != 'sub':
                    self.warn.append(f'non-sub div inside sub div: {self.label(val)}')
                st = self.sub_texts(val)
                if pending and st:
                    st[0] = pending + ' ' + st[0]
                    pending = ''
                res.extend(st)
        if pending:
            res.append(pending)
        return res

    def walk(self, div, group=''):
        k = self.kind(div)
        if k == 'drop':
            self.dropped.append(self.label(div))
            return
        g = self.group_id(div) or group
        if k == 'transparent':
            for kind, val in self.blocks(div):
                if kind == 'div':
                    self.walk(val, g)
                elif kind == 'text':
                    self.warn.append(f'transparent div has own text (dropped): {self.label(div)}: {val[:60]}')
            return
        head_raw = self.head_of(div)
        heading, label = self.split_heading(head_raw, div) if head_raw else ('', '')
        subs, pending, emitted = [], '', False

        def flush():
            nonlocal subs, emitted
            if subs:
                if emitted:
                    self.warn.append(f'own text after child entries in {self.label(div)}: {subs[0][:60]}')
                    self.entries.append(entry(0, '', '', False, subs, group=g))
                else:
                    self.entries.append(entry(0, heading, label, self.attested(div, head_raw), subs, group=g))
                emitted = True
                subs = []

        for kind, val in self.blocks(div):
            if kind == 'head0':
                continue
            if kind == 'head':
                pending = (pending + ' ' + strip_pilcrow(val)).strip()
            elif kind == 'text':
                parts = self.para_split(val)
                if pending and parts:
                    parts[0] = pending + ' ' + parts[0]
                    pending = ''
                subs.extend(parts)
            elif kind == 'div':
                ck = self.kind(val)
                if ck == 'sub':
                    st = self.sub_texts(val)
                    if pending and st:
                        st[0] = pending + ' ' + st[0]
                        pending = ''
                    subs.extend(st)
                else:
                    if not emitted and not subs and ck != 'drop':
                        self.warn.append(f'head-only div (no own entry): {self.label(div)}')
                        emitted = True   # its head survives only as the group of its children
                    flush()
                    self.walk(val, g)
        if pending:
            subs.append(pending)
        flush()
