"""PHASE_822 build library for class S (prose with completely marked line-end splits).

COPY NOTE. This file is a copy of ../../../PHASE_821_NL_EXCLUSION_BASIS/scripts/build/common821.py (as frozen at tag
phase821-freeze), changed only where marked "PHASE_822 change":
  1. paths: PH is the PHASE_822 folder; SCOUT points to PHASE_821's data_scout (the PHASE_821 downloads, read only);
     RAW821 is PHASE_821's data/raw (read only); RAW is PHASE_822's data/raw (new extracts and downloads);
  2. rel() gives paths relative to the repository root (sources live in both phase folders);
  3. class 'S' is allowed, and 'literary prose' is added to the genre classes;
  4. write_text() applies OVERRIDE[text_id] (a dict set by the PHASE_822 wrapper scripts) to the class, language,
     meta and build fields before validation, so the PHASE_821 builders can be reused unchanged.
The PHASE_821 builders (build821_*.py) are imported unchanged by the PHASE_822 wrappers, with this module registered
under the name 'common821' (sys.modules), so their written-form, unit and split rules are exactly PHASE_821's.
Everything else below is PHASE_821's text.

PHASE_821 build library: the common schema, the written-form rules (PRE_REGISTRATION §1), the visual unit rule (§3),
marked-split rejoining, and the writer. No work at import. Counts only: nothing here conditions on a token's position
in its line except the bookkeeping that rejoins marked line-end splits.

Built text (data/built/<text_id>.json):
  {"text_id", "title", "language", "class" ("L" | "N" | "S" | null when descriptive and unclassified), "source", "layer",
   "case_kept": bool, "meta": {...}, "build": {...},
   "pages": [{"page": id, "continues": bool, "lines": [
       {"n": line id, "tokens": [written form | null], "filler_idx": [int],
        "flags": {"unit_first", "unit_last", "interrupted", "unreadable_edge", "interior_gap",
                  "excluded": null | reason, "split_end": null | "rejoined" | "unrejoined", "fragment_start"}}]}]}
- tokens: manuscript order; null = an unreadable token (counts toward L, never scored).
- filler_idx: indices (into tokens) of line fillers; fillers stay in tokens (coordinator addition, for §6 C4 / §7).
- page.continues: False when the page's text does not directly follow the previous page's text (first page, or a gap
  in a sampled page set). A text zone ends there (§3).
- excluded: a reason from EXCLUDE_BOUNDARY (also closes the current unit and opens the next, §3) or EXCLUDE_ASIDE
  (skipped: neither text nor a unit boundary). Excluded lines are kept in the file, never deleted.
- split_end: the line ended in a marked line-end split; "rejoined" = the word's continuation was moved onto this line
  (the line where the word begins); "unrejoined" = no continuation line could take it (counts in the split screen).
- fragment_start: the source marks the line's first token as the continuation of a word begun elsewhere that could
  not be rejoined (counts in the split screen).
"""
import hashlib
import json
import unicodedata
from pathlib import Path

# PHASE_822 change 1: paths
PH = Path(__file__).resolve().parents[2]                 # phases/PHASE_822_NL_EXCLUSION_REDESIGN
REPO = PH.parents[1]
PH821 = PH.parent / 'PHASE_821_NL_EXCLUSION_BASIS'
DATA = PH / 'data'
BUILT = DATA / 'built'
RAW = DATA / 'raw'
RAW821 = PH821 / 'data' / 'raw'                          # read only
SCOUT = PH821 / 'data_scout'                             # read only (PHASE_821 downloads)
BUILD821 = PH821 / 'scripts' / 'build'                   # PHASE_821 builders, imported unchanged
OVERRIDE = {}                                            # text_id -> {'cls', 'language', 'meta': {...}, 'build': {...}}

ABBR = '⁘'          # the one generic abbreviation mark (appended where a marked expansion stood)
FILLER_GENERIC = '―'  # written form for a line filler whose markup carries no written content
FLAG_KEYS = ('unit_first', 'unit_last', 'interrupted', 'unreadable_edge', 'interior_gap', 'excluded')
EXTRA_FLAG_KEYS = ('split_end', 'fragment_start')
EXCLUDE_BOUNDARY = frozenset({'heading', 'rubric', 'blank'})
EXCLUDE_ASIDE = frozenset({'margin', 'running_head', 'catchword', 'interlinear', 'label', 'other_hand', 'numbering',
                           'quire_mark', 'drop_capital', 'speaker', 'gloss', 'other_language', 'editorial',
                           'colophon', 'other_text', 'damaged', 'no_lines'})
EXCLUDE_REASONS = EXCLUDE_BOUNDARY | EXCLUDE_ASIDE
KEEP_PUNCT = frozenset('&⁊')          # '&' and the Tironian et are words, not punctuation
KEEP_WITH_ABBR = KEEP_PUNCT | {ABBR}
GENRE_CLASSES = ('literary verse', 'documentary', 'religious/didactic prose', 'legal/learned compilation',
                 'scripture', 'technical', 'literary prose')          # PHASE_822 change 3: 'literary prose' added
STATUS = ('decisive', 'alternate', 'descriptive')


# ---------------------------------------------------------------- written forms (§1)
def strip_punct(s, keep=KEEP_PUNCT, remove=''):
    """Remove punctuation and editorial marks: every Unicode punctuation character (category P*) except `keep`, plus
    the characters in `remove`, plus whitespace and control characters. Letters, combining marks (abbreviation signs),
    modifier letters, digits, symbols and private-use (MUFI) characters stay. NFC-normalised (canonical equivalence
    only)."""
    out = []
    for ch in s:
        if ch in keep:
            out.append(ch)
            continue
        if ch in remove:
            continue
        cat = unicodedata.category(ch)
        if cat[0] == 'P' or cat[0] == 'Z' or cat == 'Cc':
            continue
        out.append(ch)
    return unicodedata.normalize('NFC', ''.join(out))


class T:
    """One token as the builder sees it: written form (None = unreadable), filler, uncertain reading."""
    __slots__ = ('form', 'filler', 'uncertain')

    def __init__(self, form, filler=False, uncertain=False):
        self.form, self.filler, self.uncertain = form, filler, uncertain


def make_line(n, toks, *, excluded=None, interrupted=False, unreadable_edge=False, interior_gap=False,
              split=False, fragment_start=False, opens_unit=False):
    """A line record. `toks`: list of T. Empty forms are dropped (a token that was only punctuation); fillers keep
    their raw form (whitespace removed) or FILLER_GENERIC. unreadable_edge is set automatically when the first or last
    kept token is unreadable (None) or uncertain; pass True to force it. `split` = the line ends in a marked line-end
    split (resolved by rejoin_splits). `opens_unit` = the line opens a visually marked block (§3)."""
    if excluded is not None and excluded not in EXCLUDE_REASONS:
        raise ValueError(f'unknown exclusion reason {excluded!r}')
    kept = []
    for t in toks:
        if t.form is None:
            kept.append(t)
        elif t.filler:
            f = ''.join(t.form.split()) or FILLER_GENERIC
            kept.append(T(unicodedata.normalize('NFC', f), True, t.uncertain))
        elif t.form != '':
            kept.append(t)
    tokens = [t.form for t in kept]
    edge = bool(kept) and (kept[0].form is None or kept[0].uncertain or kept[-1].form is None or kept[-1].uncertain)
    return {'n': str(n), 'tokens': tokens, 'filler_idx': [i for i, t in enumerate(kept) if t.filler],
            'flags': {'unit_first': False, 'unit_last': False, 'interrupted': bool(interrupted),
                      'unreadable_edge': bool(unreadable_edge or edge), 'interior_gap': bool(interior_gap),
                      'excluded': excluded, 'split_end': None, 'fragment_start': bool(fragment_start)},
            '_split': bool(split), '_open': bool(opens_unit), '_uncertain': [i for i, t in enumerate(kept)
                                                                              if t.uncertain]}


def page(pid, lines, continues):
    return {'page': str(pid), 'continues': bool(continues), 'lines': lines}


# ---------------------------------------------------------------- text-line walking
def _walk(pages):
    """Yield (line, zone_start) for every line in order; zone_start = first line of a page that does not continue."""
    for pg in pages:
        first = True
        for ln in pg['lines']:
            yield ln, (first and not pg['continues'])
            first = False
        if first and not pg['continues']:
            yield None, True


def rejoin_splits(pages):
    """Rejoin marked line-end splits onto the line where the word begins (§1). A line with `_split` set gives its
    last token the first token of the next text line in the same text zone (aside-excluded lines skipped; a boundary
    line or a zone end blocks). A continuation line that is emptied and itself split passes the chain on. Returns
    counts {'marked', 'rejoined', 'unrejoinable'}."""
    seq = []           # text lines and blockers in order: ('text', ln) | ('block', None)
    for ln, zs in _walk(pages):
        if zs:
            seq.append(('block', None))
        if ln is None:
            continue
        ex = ln['flags']['excluded']
        if ex in EXCLUDE_BOUNDARY:
            seq.append(('block', None))
        elif ex is None:
            seq.append(('text', ln))
    marked = rejoined = unrej = 0
    i = 0
    while i < len(seq):
        kind, ln = seq[i]
        if kind != 'text' or not ln['_split']:
            i += 1
            continue
        marked += 1
        j = i + 1
        ok = False
        while j < len(seq) and seq[j][0] == 'text':
            nxt = seq[j][1]
            if not nxt['tokens']:
                j += 1
                continue
            if nxt['tokens'][0] is None or not ln['tokens'] or ln['tokens'][-1] is None:
                break
            ln['tokens'][-1] = ln['tokens'][-1] + nxt['tokens'][0]
            _drop_first(nxt)
            ok = True
            if not nxt['tokens'] and nxt['_split']:
                nxt['_split'] = False   # the chain continues onto the following line
                j += 1
                continue
            break
        if ok:
            ln['flags']['split_end'] = 'rejoined'
            rejoined += 1
        else:
            ln['flags']['split_end'] = 'unrejoined'
            unrej += 1
        i += 1
    return {'marked': marked, 'rejoined': rejoined, 'unrejoinable': unrej}


def _drop_first(ln):
    ln['tokens'].pop(0)
    ln['filler_idx'] = [k - 1 for k in ln['filler_idx'] if k != 0]
    ln['_uncertain'] = [k - 1 for k in ln['_uncertain'] if k != 0]
    _edge(ln)


def _edge(ln):
    t = ln['tokens']
    if t and (t[0] is None or t[-1] is None or 0 in ln['_uncertain'] or (len(t) - 1) in ln['_uncertain']):
        ln['flags']['unreadable_edge'] = True


# ---------------------------------------------------------------- the visual unit rule (§3)
def apply_units(pages):
    """unit_first on every text line that opens a unit (`_open`, or the first text line after a heading, rubric or
    blank); unit_last on the text line before each unit start, before a boundary line, and at the end of each text
    zone (a page that does not continue, or the end of the text). Aside-excluded lines are skipped. Metrical stanzas
    without a visual opening are not units (builders never set `_open` for them)."""
    prev = None
    pending = False
    for ln, zs in _walk(pages):
        if zs:
            if prev is not None:
                prev['flags']['unit_last'] = True
            prev, pending = None, False
        if ln is None:
            continue
        ex = ln['flags']['excluded']
        if ex in EXCLUDE_BOUNDARY:
            if prev is not None:
                prev['flags']['unit_last'] = True
            prev, pending = None, True
            continue
        if ex is not None:
            continue
        if ln['_open'] or pending:
            ln['flags']['unit_first'] = True
            if prev is not None:
                prev['flags']['unit_last'] = True
        pending = False
        prev = ln
    if prev is not None:
        prev['flags']['unit_last'] = True


# ---------------------------------------------------------------- hashing and writing
def sha256_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def rel(p):
    """Path relative to the repository root, forward slashes (PHASE_822 change 2: sources live in both phase
    folders)."""
    return Path(p).resolve().relative_to(REPO).as_posix()


META_KEYS = ('status', 'panel_no', 'alt_rank', 'work', 'hand_cluster', 'genre', 'genre_class', 'compilation',
             'date', 'in_period', 'script', 'shelfmark', 'inclusion', 'case_policy', 'abbr_policy', 'notes')
INCLUSION_KEYS = ('manuscript_lines', 'splits_recoverable', 'abbr_unexpanded_or_marked', 'hand_corrected',
                  'word_division_not_editorial')


def finalize(pages, rejoin=True, units=True):
    """Rejoin marked splits, apply the unit rule, drop builder-only keys. Returns the rejoin counts."""
    counts = rejoin_splits(pages) if rejoin else {'marked': 0, 'rejoined': 0, 'unrejoinable': 0}
    if units:
        apply_units(pages)
    for pg in pages:
        for ln in pg['lines']:
            if ln['_split'] and ln['flags']['split_end'] is None:
                ln['flags']['split_end'] = 'unrejoined'   # a marked split on an excluded line
            for k in ('_split', '_open', '_uncertain'):
                ln.pop(k, None)
    return counts


def write_text(text_id, title, language, cls, source, layer, case_kept, meta, build, pages):
    """Validate and write data/built/<text_id>.json. `build` must hold 'script', 'source_files' (paths relative to
    the phase folder, or 'archive::member' strings) and 'counts'. Returns (path, sha256)."""
    ov = OVERRIDE.get(text_id)                       # PHASE_822 change 4: wrapper overrides
    if ov is not None:
        cls = ov.get('cls', cls)
        language = ov.get('language', language)
        title = ov.get('title', title)
        source = ov.get('source', source)
        layer = ov.get('layer', layer)
        meta = dict(meta, **ov.get('meta', {}))
        build = dict(build, **ov.get('build', {}))
    if cls not in ('L', 'N', 'S', None):             # PHASE_822 change 3: class S
        raise ValueError('class must be L, N, S or None')
    missing = [k for k in META_KEYS if k not in meta]
    if missing:
        raise ValueError(f'{text_id}: meta lacks {missing}')
    if meta['status'] not in STATUS:
        raise ValueError(f"{text_id}: bad status {meta['status']}")
    if meta['genre_class'] not in GENRE_CLASSES:
        raise ValueError(f"{text_id}: bad genre_class {meta['genre_class']}")
    if set(meta['inclusion']) != set(INCLUSION_KEYS):
        raise ValueError(f'{text_id}: inclusion keys {sorted(meta["inclusion"])}')
    for k in ('script', 'source_files', 'counts'):
        if k not in build:
            raise ValueError(f'{text_id}: build lacks {k}')
    for pg in pages:
        if set(pg) != {'page', 'continues', 'lines'}:
            raise ValueError(f'{text_id}: page keys {sorted(pg)}')
        for ln in pg['lines']:
            if set(ln) != {'n', 'tokens', 'filler_idx', 'flags'}:
                raise ValueError(f'{text_id}: line keys {sorted(ln)} (call finalize first)')
            if set(ln['flags']) != set(FLAG_KEYS) | set(EXTRA_FLAG_KEYS):
                raise ValueError(f'{text_id}: flag keys {sorted(ln["flags"])}')
            if any(t is not None and (not isinstance(t, str) or t == '' or any(c.isspace() for c in t))
                   for t in ln['tokens']):
                raise ValueError(f'{text_id}: bad token in line {pg["page"]}/{ln["n"]}: {ln["tokens"]}')
            if any(not (0 <= k < len(ln['tokens'])) for k in ln['filler_idx']):
                raise ValueError(f'{text_id}: filler index out of range in {pg["page"]}/{ln["n"]}')
    doc = {'text_id': text_id, 'title': title, 'language': language, 'class': cls, 'source': source,
           'layer': layer, 'case_kept': bool(case_kept), 'meta': meta, 'build': build, 'pages': pages}
    BUILT.mkdir(parents=True, exist_ok=True)
    p = BUILT / f'{text_id}.json'
    b = (json.dumps(doc, ensure_ascii=False, separators=(',', ':')) + '\n').encode('utf-8')
    p.write_bytes(b)
    return p, sha256_bytes(b)


def summary(text_id, pages, counts):
    """One console line of counts (no position statistic)."""
    nl = sum(1 for pg in pages for ln in pg['lines'] if ln['flags']['excluded'] is None)
    nt = sum(len(ln['tokens']) for pg in pages for ln in pg['lines'] if ln['flags']['excluded'] is None)
    nx = sum(1 for pg in pages for ln in pg['lines'] if ln['flags']['excluded'] is not None)
    return f'{text_id}: pages {len(pages)}, text lines {nl}, tokens {nt}, excluded lines {nx}, splits {counts}'


# ================================================================ ALTO / TEI-sourceDoc pages (SegmOnto zones)
# Shared by build821_cremma.py, build821_htromance.py and build821_gallicorpora.py (CATMuS-guideline ground truth).
# Geometry is used only to put the manuscript's lines in reading order, to merge segments of one manuscript line,
# and to attach a drop capital or a marginal paraph to the line it opens. No word identity is used for that.
ZONE_ASIDE = {'MarginTextZone': 'margin', 'RunningTitleZone': 'running_head', 'NumberingZone': 'numbering',
              'QuireMarksZone': 'catchword', 'StampZone': 'other_text', 'DamageZone': 'damaged',
              'DropCapitalZone': 'drop_capital', 'GraphicZone': 'label', 'MusicZone': 'other_text',
              'SealZone': 'other_text', 'DigitizationArtefactZone': 'other_text'}
ZONE_HEADING = {'TitlePageZone': 'heading'}
SPLIT_MARKS = '-=\u00ac\u2e17'
PARAPHS = '\u00b6\u204b'


def _local(t):
    return t.rsplit('}', 1)[-1]


def read_alto(path):
    """ALTO page -> {'w': page width, 'blocks': [{'zone', 'box', 'lines': [{'type', 'text', 'x', 'y', 'w', 'h'}]}]}"""
    import xml.etree.ElementTree as ET
    root = ET.parse(path).getroot()
    tags = {t.get('ID'): t.get('LABEL') for t in root.iter() if _local(t.tag) in ('OtherTag', 'LayoutTag')}
    pw = 0.0
    for e in root.iter():
        if _local(e.tag) == 'Page':
            pw = float(e.get('WIDTH') or 0)
            break
    lab = lambda e: ' '.join(tags.get(x, x) for x in (e.get('TAGREFS') or '').split())
    g = lambda e, k: float(e.get(k) or 0)
    blocks = []
    for blk in root.iter():
        if _local(blk.tag) != 'TextBlock':
            continue
        lines = []
        for ln in blk:
            if _local(ln.tag) != 'TextLine':
                continue
            parts = []
            for s in ln:
                tg = _local(s.tag)
                if tg == 'String':
                    parts.append(s.get('CONTENT') or '')
                elif tg == 'SP':
                    parts.append(' ')
            lines.append({'type': lab(ln), 'text': ' '.join(parts), 'x': g(ln, 'HPOS'), 'y': g(ln, 'VPOS'),
                          'w': g(ln, 'WIDTH'), 'h': g(ln, 'HEIGHT')})
        blocks.append({'zone': lab(blk), 'box': (g(blk, 'HPOS'), g(blk, 'VPOS'), g(blk, 'WIDTH'), g(blk, 'HEIGHT')),
                       'lines': lines})
    return {'w': pw, 'blocks': blocks}


def read_sourcedoc(path):
    """TEI with <sourceDoc> (Gallicorpora): [(surface id, page dict as read_alto gives)] in document order."""
    import xml.etree.ElementTree as ET
    tei = '{http://www.tei-c.org/ns/1.0}'
    xid = '{http://www.w3.org/XML/1998/namespace}id'
    root = ET.parse(path).getroot()
    out = []
    f = lambda e, k: float(e.get(k) or 0)
    for s in root.find(f'{tei}sourceDoc').iter(f'{tei}surface'):
        blocks = []
        for z in s.findall(f'{tei}zone'):
            lines = []
            for lz in z.findall(f'{tei}zone'):
                for ln in lz.findall(f'{tei}line'):
                    lines.append({'type': lz.get('type') or '', 'text': ''.join(ln.itertext()),
                                  'x': f(lz, 'ulx'), 'y': f(lz, 'uly'), 'w': f(lz, 'lrx') - f(lz, 'ulx'),
                                  'h': f(lz, 'lry') - f(lz, 'uly')})
            blocks.append({'zone': z.get('type') or '', 'lines': lines,
                           'box': (f(z, 'ulx'), f(z, 'uly'), f(z, 'lrx') - f(z, 'ulx'), f(z, 'lry') - f(z, 'uly'))})
        out.append((s.get(xid), {'w': f(s, 'lrx'), 'blocks': blocks}))
    return out


def _median(v):
    v = sorted(v)
    n = len(v)
    return 0.0 if n == 0 else (v[n // 2] if n % 2 else 0.5 * (v[n // 2 - 1] + v[n // 2]))


def _quantile(v, q):
    v = sorted(v)
    return v[min(len(v) - 1, max(0, int(q * (len(v) - 1))))] if v else 0.0


def layout_page(pg, *, speaker_paraph=False):
    """Reading order for one page. Returns (columns, asides, dropcaps, margin_paraphs):
    columns = [[seg, ...] per column, left to right], each seg = {'kind': 'text'|'rubric'|'heading', 'parts': [line],
    'x', 'y', 'open': bool, 'interrupted': bool}; asides = [(reason, line)]; dropcaps = [box]."""
    mains = [b for b in pg['blocks'] if b['zone'].startswith('MainZone') or b['zone'] == '']
    asides, dropcaps, mparas = [], [], []
    clusters = []        # one list of segments per main block (mis-zoned lines form their own cluster)
    stray = []
    for b in pg['blocks']:
        z = b['zone'].split('#')[0]
        is_main = b['zone'].startswith('MainZone') or b['zone'] == ''
        here = []
        for l in b['lines']:
            t = l['type']
            if not is_main:
                # a full verse line filed inside a drop-capital zone is main text (mis-zoned)
                if z == 'DropCapitalZone' and 'DropCapital' not in t and len(l['text'].split()) >= 2:
                    stray.append({'kind': 'text', 'parts': [l], 'x': l['x'], 'y': l['y'], 'miszoned': True})
                continue
            if 'DropCapital' in t:
                dropcaps.append((l['x'], l['y'], l['w'], l['h']))
                asides.append(('drop_capital', l))
            elif 'Interlinear' in t:
                asides.append(('interlinear', l))
            elif 'Heading' in t:
                here.append({'kind': 'rubric', 'parts': [l], 'x': l['x'], 'y': l['y']})
            else:
                here.append({'kind': 'text', 'parts': [l], 'x': l['x'], 'y': l['y']})
        if here:
            clusters.append(here)
    if stray:
        clusters.append(stray)
    segs = [s for c in clusters for s in c]
    # columns, in three steps: (1) split each block where consecutive sorted left edges jump by more than half the
    # median line width (one block can hold two columns); (2) merge clusters whose median horizontal ranges overlap
    # by more than half of the narrower (blocks stacked in one column; an indented run beside a drop capital);
    # (3) small clusters (at most 5 lines and under 20% of the largest) join the column whose range holds their left
    # edge (half-lines and insertions written to the right) or else lie outside the text block (marginal asides)
    widths = [s['parts'][0]['w'] for s in segs if s['parts'][0]['w'] > 0]
    gap = 0.5 * (_median(widths) or 1.0)
    split = []
    for c in clusters:
        cur, last = [], None
        for s in sorted(c, key=lambda s: s['x']):
            if last is not None and s['x'] - last > gap:
                split.append(cur)
                cur = []
            cur.append(s)
            last = s['x']
        if cur:
            split.append(cur)
    core = lambda col: (_median([s['x'] for s in col]), _median([s['x'] + s['parts'][0]['w'] for s in col]))
    merged_any = True
    while merged_any:
        merged_any = False
        for i in range(len(split)):
            for j in range(i + 1, len(split)):
                (a0, a1), (b0, b1) = core(split[i]), core(split[j])
                ov = min(a1, b1) - max(a0, b0)
                if ov > 0.5 * max(1.0, min(a1 - a0, b1 - b0)):
                    split[i] = split[i] + split[j]
                    del split[j]
                    merged_any = True
                    break
            if merged_any:
                break
    columns = split
    most = max((len(col) for col in columns), default=0)
    rng = lambda col: (min(s['x'] for s in col), max(s['x'] + s['parts'][0]['w'] for s in col))
    bigs = [col for col in columns if len(col) > 5 or len(col) >= 0.2 * most]
    for col in [col for col in columns if not any(col is b for b in bigs)]:
        left = min(s['x'] for s in col)
        host = [b for b in bigs if rng(b)[0] <= left < rng(b)[1]]
        if host:
            host[0].extend(col)
        else:
            for s in col:
                for l in s['parts']:
                    asides.append(('margin', l))
    columns = [[rng(col)[0], rng(col)[1], sorted(col, key=lambda s: s['y'])]
               for col in sorted(bigs, key=lambda c: core(c)[0])]
    for b in pg['blocks']:
        if b['zone'].startswith('MainZone') or b['zone'] == '':
            continue
        z = b['zone'].split('#')[0]
        if z in ZONE_HEADING:
            for l in b['lines']:
                # a title zone goes into the column it sits over, in vertical order
                ci = min(range(len(columns)), key=lambda i: abs(columns[i][0] - l['x'])) if columns else None
                if ci is None:
                    asides.append(('heading', l))
                else:
                    columns[ci][2].append({'kind': 'heading', 'parts': [l], 'x': l['x'], 'y': l['y']})
                    columns[ci][2].sort(key=lambda s: s['y'])
            continue
        reason = ZONE_ASIDE.get(z, 'other_text')
        if z == 'DropCapitalZone':
            dl = [l for l in b['lines'] if 'DropCapital' in l['type'] or len(l['text'].split()) < 2]
            if dl:
                for l in dl:
                    dropcaps.append((l['x'], l['y'], l['w'], l['h']))
            else:
                dropcaps.append(b['box'])
        for l in b['lines']:
            txt = l['text'].strip()
            if z == 'DropCapitalZone' and 'DropCapital' not in l['type'] and len(txt.split()) >= 2:
                continue   # moved to the main text above
            if z == 'MarginTextZone' and speaker_paraph and txt[:1] in PARAPHS:
                asides.append(('speaker', l))
                mparas.append(l)
            else:
                asides.append((reason, l))
    # merge segments of one manuscript line (same row in a column): a gap inside the line -> interrupted
    out_cols = []
    for x0, x1, seq in columns:
        ys = [s['y'] for s in seq if s['kind'] == 'text']
        sp = _median([b - a for a, b in zip(ys, ys[1:]) if b - a > 0]) or 1.0
        merged = []

        def side_by_side(parts, l):
            # no substantial horizontal overlap with any part already on the row
            return all(min(p['x'] + p['w'], l['x'] + l['w']) - max(p['x'], l['x'])
                       < 0.2 * max(1.0, min(p['w'], l['w'])) for p in parts)

        for s in seq:
            if (merged and s['kind'] == 'text' and merged[-1]['kind'] == 'text'
                    and abs(s['y'] - merged[-1]['y']) < 0.35 * sp and side_by_side(merged[-1]['parts'], s['parts'][0])):
                merged[-1]['parts'].append(s['parts'][0])
                merged[-1]['parts'].sort(key=lambda l: l['x'])
                merged[-1]['x'] = merged[-1]['parts'][0]['x']
                if len(merged[-1]['parts']) == 2 and is_single_letter(merged[-1]['parts'][0]['text'].strip()):
                    merged[-1]['open'] = True          # an untyped initial letter standing left of its line
                    merged[-1]['initial_segment'] = True
                else:
                    merged[-1]['interrupted'] = True   # a gap inside the manuscript line
            else:
                s.setdefault('interrupted', False)
                s['open'] = False
                merged.append(s)
        out_cols.append({'x0': x0, 'x1': x1, 'segs': merged, 'sp': sp})
    # drop capitals: the unit opens at the first line of the strongly indented run nearest the capital's box
    seen = []
    for (dx, dy, dw, dh) in dropcaps:
        if any(abs(dx - a) < 0.5 * max(dw, 1) and abs(dy - b) < 0.5 * max(dh, 1) for a, b, _, _ in seen):
            continue
        seen.append((dx, dy, dw, dh))
        if not out_cols:
            continue
        txt_cols = [c for c in out_cols if any(s['kind'] == 'text' for s in c['segs'])]
        if not txt_cols:
            continue
        col = min(txt_cols, key=lambda c: abs(_quantile([s['x'] for s in c['segs'] if s['kind'] == 'text'], 0.25)
                                              - dx))
        texts = [s for s in col['segs'] if s['kind'] == 'text']
        normal = _quantile([s['x'] for s in texts], 0.25)
        thr = max(0.5 * dw, 0.25 * col['sp'])
        ind = [s['x'] - normal > thr for s in texts]
        runs, i = [], 0
        while i < len(texts):
            if ind[i]:
                j = i
                while j + 1 < len(texts) and ind[j + 1]:
                    j += 1
                runs.append((i, j))
                i = j + 1
            else:
                i += 1
        def dist(r):
            top, bot = texts[r[0]]['y'], texts[r[1]]['y'] + col['sp']
            return 0.0 if (top <= dy + dh and bot >= dy) else min(abs(top - (dy + dh)), abs(bot - dy))
        cand = [r for r in runs if dist(r) <= 2 * col['sp']]
        if cand:
            texts[min(cand, key=dist)[0]]['open'] = True
        else:
            k = min(range(len(texts)), key=lambda k: abs(texts[k]['y'] - dy))
            texts[k]['open'] = True
    # marginal paraphs (speaker labels): open the main line on the label's row
    for l in mparas:
        best = None
        for c in out_cols:
            hd = 0.0 if c['x0'] <= l['x'] <= c['x1'] else min(abs(l['x'] - c['x0']), abs(l['x'] + l['w'] - c['x1']))
            for s in c['segs']:
                if s['kind'] != 'text':
                    continue
                vd = abs(s['y'] - l['y'])
                if vd <= 1.0 * c['sp'] and (best is None or (hd, vd) < best[0]):
                    best = ((hd, vd), s)
        if best is not None:
            best[1]['open'] = True
    return out_cols, asides


def seg_text(seg):
    return ' '.join(l['text'] for l in seg['parts'])


def written_tokens(text, *, keep=KEEP_PUNCT, deleted_double_brackets=False):
    """Whitespace tokens of a line -> (list of T, split flag, paraph-at-start flag). A line-final split mark (a hyphen,
    '=', not-sign or double oblique hyphen directly after a letter or mark) is the marked line-end split."""
    import re as _re
    s = text.strip()
    if deleted_double_brackets:
        s = _re.sub(r'\[\[[^\]]*\]\]', '', s).strip()
    paraph = s[:1] in PARAPHS
    split = False
    if len(s) > 1 and s[-1] in SPLIT_MARKS and unicodedata.category(s[-2])[0] in 'LM':
        split = True
        s = s[:-1]
    toks = [T(strip_punct(w, keep=keep)) for w in s.split()]
    return [t for t in toks if t.form], split, paraph


def is_single_letter(w):
    """One base letter plus optional combining marks (a detached initial letter)."""
    if not w or unicodedata.category(w[0])[0] != 'L':
        return False
    return all(unicodedata.category(ch)[0] == 'M' for ch in w[1:])


def folio_key(fid):
    """'049r' / '49v' / 'f12' -> sortable key; (number, side) with side 0 = r, 1 = v, None when no side."""
    import re as _re
    m = _re.search(r'(\d+)\s*([rv])?', fid)
    return (int(m.group(1)), {'r': 0, 'v': 1}.get(m.group(2))) if m else (0, None)


def follows(prev, cur):
    """True when folio side `cur` directly follows `prev` (r -> v of the same leaf, v -> r of the next; or n -> n+1
    when there is no side)."""
    (a, s), (b, t) = folio_key(prev), folio_key(cur)
    if s is None or t is None:
        return b == a + 1
    return (a == b and s == 0 and t == 1) or (b == a + 1 and s == 1 and t == 0)


def alto_pages(specs, counts, *, speaker_paraph=False, detached_initial=False, deleted_double_brackets=False,
               heading_rule=None):
    """specs: [(page id, page dict from read_alto/read_sourcedoc, continues)] -> common pages. Text lines get ids
    <column letter><nn>; excluded aside lines get x<nn> and follow the page's text lines."""
    pages = []
    for pid, pg, cont in specs:
        cols, asides = layout_page(pg, speaker_paraph=speaker_paraph)
        lines = []
        for ci, col in enumerate(cols):
            letter = 'abcdefghij'[ci]
            for k, seg in enumerate(col['segs'], 1):
                n = f'{letter}{k:02d}'
                txt = seg_text(seg)
                toks, split, paraph = written_tokens(txt, deleted_double_brackets=deleted_double_brackets)
                if seg['kind'] in ('rubric', 'heading'):
                    lines.append(make_line(n, toks, excluded=seg['kind']))
                    counts[seg['kind'] + '_lines'] = counts.get(seg['kind'] + '_lines', 0) + 1
                    continue
                if heading_rule is not None and heading_rule(txt):
                    lines.append(make_line(n, toks, excluded='heading'))
                    counts['heading_lines_by_rule'] = counts.get('heading_lines_by_rule', 0) + 1
                    continue
                if seg.get('initial_segment') and len(toks) >= 2 and is_single_letter(toks[0].form):
                    toks = [T(toks[0].form + toks[1].form)] + toks[2:]
                    counts['untyped_initials_rejoined'] = counts.get('untyped_initials_rejoined', 0) + 1
                elif detached_initial and len(toks) >= 2 and is_single_letter(toks[0].form):
                    toks = [T(toks[0].form + toks[1].form)] + toks[2:]
                    counts['detached_initials_rejoined'] = counts.get('detached_initials_rejoined', 0) + 1
                if seg.get('miszoned'):
                    counts['text_lines_moved_from_dropcap_zone'] = counts.get('text_lines_moved_from_dropcap_zone',
                                                                              0) + 1
                if seg['interrupted']:
                    counts['lines_merged_from_segments'] = counts.get('lines_merged_from_segments', 0) + 1
                if seg['open']:
                    counts['opens_by_layout'] = counts.get('opens_by_layout', 0) + 1
                if paraph:
                    counts['opens_by_paraph'] = counts.get('opens_by_paraph', 0) + 1
                lines.append(make_line(n, toks, interrupted=seg['interrupted'], split=split,
                                       opens_unit=seg['open'] or paraph))
        for j, (reason, l) in enumerate(asides, 1):
            toks, _, _ = written_tokens(l['text'])
            lines.append(make_line(f'x{j:02d}', toks, excluded=reason))
            counts['aside_' + reason] = counts.get('aside_' + reason, 0) + 1
        pages.append(page(pid, lines, cont))
    return pages
