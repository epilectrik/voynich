# -*- coding: utf-8 -*-
"""PHASE_800 corpus helpers for the HERBAL build scripts (build_<work_id>.py, HERBAL set).

Logic only, no source text. Inputs are untrusted downloads: TEI is parsed with xml.etree only after checking that the
file declares no DOCTYPE or entities (no DTD processing, no external entities). No PHASE_800 feature is computed here.

- write(): writes a CORPUS_SPEC v2 file to external/phase800_corpora/_clean/<work_id>.json (git-ignored).
- tidy(): long s -> s, NFC, combining marks left over after NFC dropped (base letter kept), whitespace collapsed.
- tei_inline(): renders a TEI element as text (EEBO-TCP conventions: EOL hyphen joins, superscripts rejoined,
  decorated initials rejoined, abbreviation marks kept where Unicode has a precomposed letter, notes/figures dropped).
- LineJoiner: joins words split across a line break without a hyphen, using the work's own mid-line vocabulary.
- break_sample(): the fixed-seed sample of 20 entry breaks for the by-eye break check (spec v2).
"""
import json
import os
import random
import re
import unicodedata
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
CLEAN_DIR = os.path.join(ROOT, 'external', 'phase800_corpora', '_clean')
NS = '{http://www.tei-c.org/ns/1.0}'
WORD = re.compile(r'[^\W\d_]+|\d+', re.UNICODE)


def raw(*parts):
    return os.path.join(ROOT, *parts)


# ----------------------------------------------------------------------------------------------- text cleanup
def tidy(s):
    s = s.replace('ſ', 's').replace('­', '')
    s = unicodedata.normalize('NFC', s)
    s = ''.join(ch for ch in s if unicodedata.category(ch) != 'Mn')
    s = re.sub(r'\s+', ' ', s).strip()
    s = re.sub(r'\s+([,.;:!?])', r'\1', s)
    return s


def tidy_heading(h):
    h = tidy(h.replace('¶', ' ').replace('☞', ' '))
    h = re.sub(r'\s*/\s*', ' ', h)
    h = re.sub(r'\s+', ' ', h).strip()
    return h.strip(' .,:;')


# ----------------------------------------------------------------------------------------------- output
FIELDS = ['work_id', 'family_id', 'title', 'author', 'language', 'date', 'genre', 'genre_basis', 'source',
          'licence_class', 'entry_level', 'break_basis', 'subentry_basis', 'entries', 'removed', 'notes']


def entry(i, heading, heading_basis, attested, subs, label='', verse='', group=''):
    subs = [tidy(s) for s in subs]
    subs = [s for s in subs if s and re.search(r'[^\W\d_]', s)]
    return {'id': f'e{i:04d}', 'heading': heading, 'heading_label': label, 'heading_verse': verse, 'group': group,
            'heading_basis': heading_basis if heading else 'none', 'break_attested': bool(attested),
            'subentries': subs}


def write(meta, entries):
    d = dict(meta)
    d['entries'] = entries
    out = {k: d[k] for k in FIELDS}
    out.update({k: v for k, v in d.items() if k not in out})
    os.makedirs(CLEAN_DIR, exist_ok=True)
    path = os.path.join(CLEAN_DIR, meta['work_id'] + '.json')
    with open(path, 'w', encoding='utf-8') as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    ntok = sum(len(WORD.findall(' '.join(e['subentries']))) for e in entries)
    print(f'wrote {path}: {len(entries)} entries, {ntok} tokens')
    return path


def break_sample(entries, seed, k=20, width=160):
    """Print k randomly drawn entry breaks (fixed seed): end of the previous entry, then heading and opening."""
    idx = list(range(1, len(entries)))
    rng = random.Random(seed)
    pick = sorted(rng.sample(idx, min(k, len(idx))))
    for n, i in enumerate(pick, 1):
        prev, cur = entries[i - 1], entries[i]
        pt = ' | '.join(prev['subentries'])
        ct = ' | '.join(cur['subentries'])
        print(f'--- [{n}] {cur["id"]}  label={cur["heading_label"]!r} heading={cur["heading"]!r} '
              f'attested={cur["break_attested"]}')
        print('    prev ends : ...' + pt[-width:])
        print('    this opens: ' + ct[:width] + '...')
    return pick


def show(entries, which, width=500):
    for i in which:
        e = entries[i]
        print(f'=== {e["id"]} label={e["heading_label"]!r} heading={e["heading"]!r} subs={len(e["subentries"])}')
        for j, s in enumerate(e['subentries']):
            if j < 3 or j == len(e['subentries']) - 1:
                print(f'  [{j}] {s[:width]}')
            elif j == 3:
                print('  ...')


# ----------------------------------------------------------------------------------------------- TEI (EEBO-TCP)
def load_tei(path):
    import xml.etree.ElementTree as ET
    txt = open(path, encoding='utf-8').read()
    if '<!DOCTYPE' in txt or '<!ENTITY' in txt:
        raise SystemExit('refusing: file declares a DOCTYPE or entities')
    return ET.fromstring(txt)


def tag(e):
    return e.tag.replace(NS, '') if isinstance(e.tag, str) else ''


JOIN = '\x01'      # join neighbours (EOL hyphen, illegible letter inside a word, superscript)
DROPCAP = '\x02'   # decorated initial: join to the following word, lower-casing its first letter
DROP_TAGS = {'note', 'figure', 'figDesc', 'table', 'fw', 'teiHeader', 'bibl'}


def _emit(c, parts):
    t = tag(c)
    if t in DROP_TAGS:
        return
    if t == 'g':
        ref = c.get('ref', '')
        if ref in ('char:EOLhyphen', 'char:EOLunhyphen'):
            parts.append(JOIN)
        elif ref == 'char:leaf':
            parts.append(' ')
        elif ref == 'char:abque':
            parts.append('q')                 # abbreviation sign for -que: base letter kept, nothing expanded
        else:
            parts.append(c.text or '')        # combining abbreviation strokes and other glyphs, as written
    elif t == 'gap':
        ext = (c.get('extent') or '').lower()
        if c.get('reason') == 'illegible' and 'letter' in ext:
            parts.append(JOIN)                 # illegible letter(s) inside a word: join the remaining letters
        else:
            parts.append(' ')                  # foreign script, words, pages: dropped
    elif t == 'expan':
        am = c.find(NS + 'am')
        if am is not None:
            _content(am, parts)
    elif t in ('pb', 'lb', 'cb', 'milestone'):
        parts.append(' ')
    elif t == 'seg' and c.get('rend') == 'decorInit':
        parts.append(''.join(c.itertext()).strip() + DROPCAP)
    elif t == 'hi' and c.get('rend') == 'sup':
        parts.append(JOIN)
        _content(c, parts)
    elif t in ('l', 'item', 'label', 'p', 'head', 'q', 'lg', 'list'):
        parts.append(' ')
        _content(c, parts)
        parts.append(' ')
    else:
        _content(c, parts)


def _content(x, parts):
    parts.append(x.text or '')
    for c in x:
        _emit(c, parts)
        parts.append(c.tail or '')


def tei_inline(e):
    parts = [e.text or '']
    for c in e:
        _emit(c, parts)
        parts.append(c.tail or '')
    s = ''.join(parts).replace('•', JOIN)      # TCP bullet: an illegible letter keyed in place
    s = re.sub(r'\s*' + JOIN + r'\s*', '', s)
    # decorated initial + rest of the word: 'A'+'Bsinthium' -> 'Absinthium'; an all-capital rest ('T'+'HE') stays
    s = re.sub(DROPCAP + r'([^\W\d_])([^\W\d_]*)',
               lambda m: m.group(0)[1:] if (m.group(1) + m.group(2)).isupper() and len(m.group(2)) >= 1
               else m.group(1).lower() + m.group(2), s)
    s = s.replace(DROPCAP, ' ')
    return tidy(s)


# ----------------------------------------------------------------------------------------------- line joining
class LineJoiner:
    """Decide whether two fragments at a line break are one word split without a hyphen.

    Built from the work's own lines: counts of tokens that stand inside a line (not first or last on it) and of
    in-line token pairs. join(a, b) is True when the joined form occurs inside lines more often than the pair
    'a b' does and at least one fragment is not itself a known in-line word, or when the joined form is known and
    neither fragment is. Only lower-case continuations are joined. Conservative: anything else stays apart.
    """
    TOK = re.compile(r"[^\W\d_]+", re.UNICODE)

    def __init__(self, lines, min_count=1):
        self.w = Counter()
        self.pair = Counter()
        for ln in lines:
            toks = [t.lower() for t in self.TOK.findall(ln)]
            inner = toks[1:-1]
            self.w.update(inner)
            for x, y in zip(toks, toks[1:]):
                self.pair[(x, y)] += 1
        self.min = min_count

    def join(self, a, b):
        if not a or not b or not b[0].islower() or not a[-1].isalpha():
            return False
        al, bl = a.lower(), b.lower()
        ab = al + bl
        fab, fa, fb, fp = self.w[ab], self.w[al], self.w[bl], self.pair[(al, bl)]
        if fab >= self.min and fab > fp and (fa < self.min or fb < self.min):
            return True
        if fab >= 2 and fab > 2 * fp and len(al) <= 3 and len(bl) >= 2:
            return True     # short head fragment that also occurs alone ('ge' + 'legt'); joined form well attested
        return False


def join_lines(lines, joiner=None, hyphens='-¬'):
    """Join a list of text lines into one string: line-end hyphen -> join; unhyphenated split -> join when the
    joiner says so; otherwise a space. Returns (text, n_hyphen_joins, n_split_joins)."""
    out = ''
    nh = ns = 0
    for ln in lines:
        ln = ln.strip()
        if not ln:
            continue
        if not out:
            out = ln
            continue
        m = re.search(r'([^\W\d_]+)[' + re.escape(hyphens) + r']$', out)
        if m and re.match(r'[^\W\d_]', ln):
            out = out[:-1] + ln
            nh += 1
            continue
        ma = re.search(r'([^\W\d_]+)$', out)
        mb = re.match(r'([^\W\d_]+)', ln)
        if joiner and ma and mb and joiner.join(ma.group(1), mb.group(1)):
            out = out + ln
            ns += 1
        else:
            out = out + ' ' + ln
    return out, nh, ns
