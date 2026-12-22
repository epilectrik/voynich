"""PHASE_825 library (PRE_REGISTRATION v0.1, sections 4-5): Markelov's material with boundary types, unit mapping,
pair tables masked by slot, and PHASE_823's frozen R engine.

- His code (external/markelov_v1.0) and PHASE_823's g823.py are imported read-only; g823's hash is checked against
  PHASE_823's freeze.
- parse_with_boundaries() repeats his Transcription.format() parse exactly, but also records what separates each kept
  word from the previous kept word in its line: '.' certain space, ',' uncertain space, '\\x01' other markup (a
  drawing break, which his parser turns into a word break), 'drop' a dropped unreadable ('?') word, 'empty' a part
  without letters. A pair is CERTAIN only if that set is exactly {'.'}. herbal_material() asserts that the words
  equal his format()/select_bifolia() output.
- No function here computes anything on its own: callers decide what is computed on which text.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PH = HERE.parent
ROOT = PH.parents[1]
EXT = PH / 'external' / 'markelov_v1.0' / 'amarcus-voynich-9cd78fb'
P823 = ROOT / 'phases' / 'PHASE_823_ENDING_ROUTING_PLACEMENT'


def _imp(name, path):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


G = _imp('g823', P823 / 'scripts' / 'g823.py')
sys.path.insert(0, str(EXT))
import voynich_scribe as S  # noqa: E402  (his module: classes only; main() is not called)

ZL_SHA = 'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'
FRONT = ('o', 'y', 'd', 's', 'q')


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def check_hashes():
    frozen = json.load(open(P823 / 'freeze823_hashes.json', encoding='utf-8'))
    key = 'phases/PHASE_823_ENDING_ROUTING_PLACEMENT/scripts/g823.py'
    want = frozen[key] if key in frozen else frozen['files'][key]
    got = sha256(P823 / 'scripts' / 'g823.py')
    assert got == want, ('g823.py differs from PHASE_823 freeze', got, want)
    assert sha256(S.TRANSCRIPTION) == ZL_SHA, 'ZL3b-n.txt differs from his README hash'
    return {'g823': got, 'zl': ZL_SHA}


# ================================================================================================ material
def parse_with_boundaries(raw_lines):
    """His Transcription.format(), plus per kept word the set of separators since the previous kept word."""
    out = []
    page_variables = {}
    for raw_line in raw_lines:
        if raw_line.startswith('#') or not raw_line.strip():
            continue
        ph = re.match(r"<(f\w+)>\s*<!(.*)>", raw_line)
        if ph:
            page_variables = dict(re.findall(r"\$(\w)=(\w+)", ph.group(2)))
            continue
        tl = re.match(r"<(f\w+)\.(\d+\w*),(.)(.)(.)>\s*(.*)", raw_line)
        if not tl or tl.group(4) != 'P':
            continue
        page, text = tl.group(1), tl.group(6)
        paragraph_start = '<%>' in text or tl.group(3) in '@*'
        text = re.sub(r"<![^>]*>", "", text)
        text = re.sub(r"<[^>]*>", "\x01", text)              # his '.', remembered as markup
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        words, kinds, carry = [], [], set()
        for tok in re.split(r"([.,\x01])", text):
            if tok in ('.', ',', '\x01'):
                carry.add(tok)
                continue
            if not tok:
                continue
            if '?' in tok:
                carry.add('drop')
                continue
            glyphs = re.findall(r"\{[^}]*\}|@\d+;|[A-Za-z]", tok)
            if not glyphs:
                carry.add('empty')
                continue
            words.append(S.Transcription.to_units(tuple(glyphs)))
            kinds.append(frozenset(carry))
            carry = set()
        if words:
            out.append(dict(page=page, variables=dict(page_variables), paragraph_start=paragraph_start,
                            words=words, kinds=kinds))
    return out


def herbal_material():
    """Exactly his selection and split, with per-line pair flags (True = certain-space pair).
    Returns dict: herbal (24 bifolia), train (11, without the exemplar), test (12), exemplar (1), flags (per bifolio key:
    per page: per line: list of bools), stock_lines (all parsed lines, for page stocks)."""
    raw = S.Transcription.load(S.TRANSCRIPTION)
    his = S.Transcription.format(raw)
    mine = parse_with_boundaries(raw)
    his_nonempty = [ln for ln in his if any(w for w in ln['words'])]
    assert len(his_nonempty) == len(mine), (len(his_nonempty), len(mine))
    for a, b in zip(his_nonempty, mine):
        assert [w for w in a['words'] if w] == b['words'] and a['page'] == b['page'], (a['page'], b['page'])
        assert a['paragraph_start'] == b['paragraph_start'] and a['variables'] == b['variables']
    herbal = S.Transcription.select_bifolia(his, language='A', scribe='1', section='H')
    # rebuild his selection with the flags, line by line in the same order
    pages_by_bifolio = {}
    for ln in mine:
        v = ln['variables']
        if (v.get('L'), v.get('H'), v.get('I')) != ('A', '1', 'H') or 'Q' not in v or 'B' not in v:
            continue
        pages = pages_by_bifolio.setdefault((v['Q'], v['B']), {})
        flags = [k == frozenset({'.'}) for k in ln['kinds'][1:]]
        pages.setdefault(ln['page'], []).append((ln['paragraph_start'], ln['words'], flags, ln['kinds'][1:]))
    mine_bf = [dict(key=key, pages=[dict(name=n, lines=pl) for n, pl in pages.items()])
               for key, pages in sorted(pages_by_bifolio.items())]
    assert len(mine_bf) == len(herbal)
    flags = {}
    for a, b in zip(herbal, mine_bf):
        assert a['key'] == b['key'] and [p['name'] for p in a['pages']] == [p['name'] for p in b['pages']]
        flags[a['key']] = []
        for pa, pb in zip(a['pages'], b['pages']):
            assert [(ps, w) for ps, w in pa['lines']] == [(ps, w) for ps, w, _, _ in pb['lines']], pa['name']
            flags[a['key']].append([f for _, _, f, _ in pb['lines']])
    kinds = {b['key']: [[k for _, _, _, k in pg['lines']] for pg in b['pages']] for b in mine_bf}
    train, test = herbal[0::2], herbal[1::2]
    return dict(herbal=herbal, exemplar=train[:1], train=train[1:], test=test, flags=flags, kinds=kinds,
                parsed=mine)


def boundary_counts(bifolia, kinds):
    from collections import Counter
    c = Counter()
    for bf in bifolia:
        for pg in kinds[bf['key']]:
            for ln in pg:
                for k in ln:
                    if k == frozenset({'.'}):
                        c['certain'] += 1
                    elif 'drop' in k:
                        c['dropped_word'] += 1
                    elif '\x01' in k:
                        c['markup_break'] += 1
                    elif ',' in k:
                        c['uncertain'] += 1
                    else:
                        c['other:' + ''.join(sorted(k))] += 1
    return dict(c)


# ================================================================================================ units, corpora
_WEIRD = {}


def unit_char(u):
    """A multi-character special unit ({..} or @nnn;) -> one private-use character (E7); other units unchanged."""
    if len(u) > 1 and u[0] in '{@':
        if u not in _WEIRD:
            _WEIRD[u] = chr(0xE000 + len(_WEIRD))
        return _WEIRD[u]
    return u


def word_str(w):
    return ''.join(unit_char(u) for u in w)


def leaf_of(page_name):
    m = re.match(r'(f\d+)', page_name)
    return m.group(1) if m else page_name


def layout_lines(bifolia):
    """(block names, paragraph flags, lines of word tuples) in manuscript order."""
    out = []
    for bf in bifolia:
        for pg in bf['pages']:
            for ps, ws in pg['lines']:
                out.append((str(bf['key']), pg['name'], bool(ps), [tuple(w) for w in ws]))
    return out


def corpus(bifolia, block='page', units='g823'):
    lines, page, ltype = [], [], []
    for bkey, pname, ps, ws in layout_lines(bifolia):
        blk = {'page': pname, 'leaf': leaf_of(pname), 'bifolio': bkey}[block]
        lines.append([word_str(w) for w in ws] if units == 'g823' else list(ws))
        page.append(blk)
        ltype.append(ps)
    fn = G.units_glyph if units == 'g823' else (lambda w: tuple(w))
    return G.corpus_from_lines(lines, page, ltype, fn)


def slot_mask(bifolia, flags):
    """Certain-space flags in pair_table order (lines in order, positions 0..n-2)."""
    m = []
    for bf in bifolia:
        for pg_flags in flags[bf['key']]:
            for ln in pg_flags:
                m.extend(ln)
    return np.asarray(m, dtype=bool)


def same_layout(a, b):
    """True if two texts have the same bifolia, pages, line count, words per line and paragraph flags."""
    la, lb = layout_lines(a), layout_lines(b)
    return len(la) == len(lb) and all(x[:3] == y[:3] and len(x[3]) == len(y[3]) for x, y in zip(la, lb))


def table(text, mask, block='page', units='g823'):
    """Pair table on full lines (zones from full-line positions), then the slot mask (None = all pairs)."""
    T = G.pair_table(corpus(text, block, units))
    if mask is None:
        return T
    assert len(mask) == T['n'], ('mask length differs from pair count', len(mask), T['n'])
    return G.take(T, np.nonzero(mask)[0])


def text_sha(text):
    h = hashlib.sha256()
    for bkey, pname, ps, ws in layout_lines(text):
        h.update(f'{bkey}|{pname}|{int(ps)}|'.encode())
        h.update(' '.join('.'.join(w) for w in ws).encode('utf-8'))
        h.update(b'\n')
    return h.hexdigest()
