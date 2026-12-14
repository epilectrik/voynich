"""PHASE_821 build: HSMS / OSTA semi-paleographic transcriptions (Old Spanish), PRE_REGISTRATION §1-§3.

Usage: python -I build821_hsms.py

Source: data_scout/hsms_osta/TEXT.<ABBR>.txt (GitHub hispanicseminary/OSTA, Unicode version 2026; CC BY-NC-SA 4.0),
metadata codices.tsv / obras.tsv, and the transcription manual (Mackenzie & Buelow, A Manual of Manuscript
Transcription for the Dictionary of the Old Spanish Language, 5th ed.; data/raw/hsms/HSMS-manual.pdf, fetched from
hispanicseminary.org/docs/HSMS-manual.pdf, no robots.txt on that host).

Written form (manual sections cited):
- one physical transcription line = one manuscript line ("transcribed line by line, respecting the layout"); folio
  sides are pages ([fol. Nr]); column blocks {CB1./CB2. ...} in transcription order;
- < > = editorial expansion of a scribal abbreviation (3.222): the expansion is replaced by one generic mark
  (common821.ABBR); the sign's shape is not recorded by the source;
- << >> = superscript letters written by the scribe (3.213, 3.222b): kept as letters;
- [ ] = editorial insertion (letters, punctuation, spaces): dropped, so the manuscript's own spacing returns
  (3.221b); ( ) = editorial deletion of material present in the manuscript: kept (including a deleted space);
- [^ ] scribal insertion: kept; (^ ) scribal deletion: dropped; [^2# ] / [^#2 ] insertion by a non-original hand:
  dropped; (^2# ) deletion by a non-original hand: kept (the original hand wrote it);
- [* ] editorial reconstruction of illegible text, [??] illegible (part of) word: the token is unreadable (None);
  [???] illegible phrase of unknown length: an unreadable token plus interior_gap;
- line-end '-' is the transcriber's split marker (3.214c, 3.221c; never a scribal mark): a marked split, rejoined onto
  the line where the word begins; a '-' inside a token joins a segment the transcriber already brought back
  (3.221c-d): the hyphen is removed;
- case kept: the manual reproduces the manuscript's letter forms, capitals included (3.211: capital R and M graphs
  are upper case wherever they stand);
- line fillers are not transcribed by the source (3.214b), so none are kept;
- punctuation ( . : ; /. ./ ? / virgule, calderón ¶, %2, %3, ≺ ≻ ) removed; Roman numerals kept as letters;
  '&' (Tironian note) and the capital Tironian note kept;
- language tags ({LAT. ...}, {GAL. ...}, ...) keep their content.
Units (§3): a text line opening with a calderón (¶, scribal [^¶], or editorial [¶] = space left for one, 3.214f) or
an initial {IN#.} opens a unit; the first text line after a rubric line {RUB.} or a blank line {BLNK.} (or a
stand-alone miniature/illumination/diagram, treated as a blank) opens a unit.
Excluded lines: rubric (any line holding rubric text, mixed lines included) 'rubric'; {HD.} 'running_head';
{CW.} 'catchword'; {SG.} 'quire_mark'; {GL.} 'gloss'; {AD.} 'other_text' (addenda); {BLNK.} lines 'blank'.
Inline glosses, addenda, catchwords, running heads and editorial remarks {RMK: } inside a text line are removed.
Interrupted: a line holding a calderón two (%2: what follows completes the previous line) or three (%3: what follows
belongs to the next line), and the displaced neighbour line; a line with an inline miniature/illumination/diagram.
Interior gap: [???] or an inline {BLNK.}.
"""
import csv
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common821 as C  # noqa: E402

SRC = C.SCOUT / 'hsms_osta'
MANUAL = C.RAW / 'hsms' / 'HSMS-manual.pdf'
SCRIPT = Path(__file__).name

TEXTS = {
    # abbr: (text_id, status, panel_no, alt_rank, title, work, hand_cluster, genre, compilation, date, in_period)
    'RIM': ('hsms_RIM', 'decisive', 7, None, 'Pero López de Ayala, Rimado de palacio (BNE MSS/4055)',
            'Rimado de palacio', 'Madrid BNE MSS/4055', 'moral and devotional verse (cuaderna via and lyric)', False,
            'c. 1426-1450', True),
    'ALX': ('hsms_ALX', 'decisive', 8, None, 'Libro de Alexandre (BNE VITR/5/10)', 'Libro de Alexandre',
            'Madrid BNE VITR/5/10 (Juan Lorenzo de Astorga)', 'verse narrative (cuaderna via)', False,
            '14th c. (1301-1400)', True),
    'BAE': ('hsms_BAE', 'decisive', 9, None, 'Cancionero de Baena (BnF esp. 37)', 'Cancionero de Baena',
            'Paris BnF esp. 37', 'verse anthology with prose rubrics', True, 'c. 1445-1450', True),
    'BAS': ('hsms_BAS', 'alternate', None, 1, 'Juan Ruiz, Libro de buen amor, MS S (Salamanca BGH 2663)',
            'Libro de buen amor', 'Salamanca BGH 2663 (Alfonso de Paradinas)', 'verse narrative and lyric', False,
            'c. 1421-1440', True),
    'BAG': ('hsms_BAG', 'alternate', None, 2, 'Juan Ruiz, Libro de buen amor, MS G (RAE 19)', 'Libro de buen amor',
            'Madrid RAE 19', 'verse narrative and lyric', False, '1389', True),
    'BAT': ('hsms_BAT', 'alternate', None, 3, 'Juan Ruiz, Libro de buen amor, MS T (BNE VITR/6/1)',
            'Libro de buen amor', 'Madrid BNE VITR/6/1', 'verse narrative and lyric', False, '1330-1400', True),
    'BER': ('hsms_BER', 'alternate', None, 4, 'Gonzalo de Berceo, works (RAE 4)', 'Obras de Gonzalo de Berceo (RAE 4)',
            'Madrid RAE 4', 'hagiographic and Marian verse (cuaderna via)', True, 'c. 1325', True),
    'CID': ('hsms_CID', 'alternate', None, 5, 'Cantar de mio Cid (BNE VITR/7/17)', 'Cantar de mio Cid',
            'Madrid BNE VITR/7/17', 'epic verse', False, '1301-1350', True),
    'APO': ('hsms_APO', 'alternate', None, 6, 'Libro de Apolonio (Escorial K-III-4)', 'Libro de Apolonio',
            'Escorial K-III-4', 'verse narrative (cuaderna via)', False, '14th c. (1301-1400)', True),
}

FOL = re.compile(r'^\[fol\. ?(\d+)([rv])\]\s*$')
TAG = re.compile(r'\{(=?[A-Z]+\d*=?)([.:])')
POINT_FIG = {'MIN', '=MIN', 'MIN=', '=MIN=', 'ILL', '=ILL', 'ILL=', '=ILL=', 'DIAG', '=DIAG', 'DIAG=', '=DIAG='}
CHANNELS = ('RMK', 'AD', 'GL', 'RUB', 'HD', 'CW', 'SG')   # priority order; anything else is the text channel
DROP_BR = {'ins_ed', 'del_scribe', 'ins_other'}
REMOVE = '⇒|+$≺≻'   # arrow, bar, plus, dollar, the double-parenthesis signs
CONV = [("&'", '⅋'), ("c'", 'ç'), ("C'", 'Ç'), ("z'", 'ƽ'), ("Z'", 'Ƽ'), ("s'", 'σ'), ("S'", 'Σ'),
        ("e'", 'ȩ'), ("E'", 'Ȩ'), ("t'", 'ţ'), ('n~', 'ñ'), ('N~', 'Ñ'), ('h~', 'ħ'), ('x~', 'ẍ'), ('y~', 'ỹ'),
        ('s~', 'ſ')]


class Atom:
    __slots__ = ('kind', 'ch', 'recon')

    def __init__(self, kind, ch='', recon=False):
        self.kind, self.ch, self.recon = kind, ch, recon


def parse_file(path):
    """Yield (folio, side, physical line index, {channel: [Atom]}, markers) for every physical line, keeping the
    mnemonic and bracket stacks across lines."""
    mstack, bstack = [], []
    folio = None
    stats = Counter()
    out = []
    for li, raw in enumerate(path.read_text(encoding='utf-8').splitlines()):
        m = FOL.match(raw)
        if m:
            folio = (int(m.group(1)), m.group(2))
            continue
        chans = {}
        order = []
        i, s = 0, raw
        while i < len(s):
            ch = s[i]
            chan = next((c for c in CHANNELS if c in mstack), 'TEXT')
            drop = any(b in DROP_BR for b in bstack) or chan == 'RMK'
            recon = 'recon' in bstack

            ed_only = (chan != 'RMK' and 'ins_ed' in bstack and 'del_scribe' not in bstack
                       and 'ins_other' not in bstack)

            def emit(kind, c=''):
                if drop and ed_only and kind == 'CH' and c.isalnum():
                    a = Atom('EDINS', c, recon)          # editorially supplied letter: dropped, position kept
                    chans.setdefault(chan, []).append(a)
                    order.append((chan, a))
                    return
                if not drop:
                    a = Atom(kind, c, recon)
                    chans.setdefault(chan, []).append(a)
                    order.append((chan, a))
            if ch == '{':
                t = TAG.match(s, i)
                if t:
                    name = t.group(1)
                    j = t.end()
                    if j < len(s) and s[j] == '}':          # point marker {X.}
                        base = re.sub(r'\d+$', '', name)
                        if base == 'IN':
                            emit('IN')
                        elif name == 'BLNK':
                            emit('BLNK')
                        elif name in POINT_FIG:
                            emit('FIG')
                        elif name == 'SYMB':
                            emit('SYMB')
                        else:
                            stats['point_other:' + name] += 1
                        i = j + 1
                        continue
                    if t.group(2) == ':' and name != 'RMK':      # remark-style tag, e.g. {BLNK: 2 lines left blank.}
                        if name == 'BLNK':
                            emit('BLNK')
                        stats['colon_tag:' + name] += 1
                        name = 'RMK'
                    mstack.append(re.sub(r'\d+$', '', name) if name.startswith(('CB', 'IN')) else name)
                    i = j
                    continue
                emit('CH', ch)
                i += 1
                continue
            if ch == '}':
                if mstack:
                    mstack.pop()
                else:
                    stats['unmatched_close_brace'] += 1
                i += 1
                continue
            if ch == '[':
                for lit, kind in (('[???]', 'ILLP'), ('[??]', 'ILLW'), ('[%2]', 'CAL2'), ('[%3]', 'CAL3'),
                                  ('[%]', 'PAR'), ('[¶]', 'PAR')):
                    if s.startswith(lit, i):
                        emit(kind)
                        i += len(lit)
                        break
                else:
                    mo = re.match(r'\[\^(?:\d#|#\d)', s[i:])
                    if mo:
                        bstack.append('ins_other')
                        i += mo.end()
                    elif s.startswith('[^', i):
                        bstack.append('ins_scribe')
                        i += 2
                    elif s.startswith('[*', i):
                        bstack.append('recon')
                        i += 2
                    else:
                        bstack.append('ins_ed')
                        i += 1
                continue
            if ch == '(':
                mo = re.match(r'\(\^(?:\d#|#\d)', s[i:])
                if mo:
                    bstack.append('del_other')
                    i += mo.end()
                elif s.startswith('(^', i):
                    bstack.append('del_scribe')
                    i += 2
                else:
                    bstack.append('del_ed')
                    i += 1
                continue
            if ch in '])':
                want = {'ins_ed', 'ins_scribe', 'ins_other', 'recon'} if ch == ']' else {'del_ed', 'del_scribe',
                                                                                        'del_other'}
                k = len(bstack) - 1
                while k >= 0 and bstack[k] not in want:
                    k -= 1
                if k >= 0:
                    if len(bstack) - 1 > k:
                        stats['unclosed_inner_bracket_closed'] += len(bstack) - 1 - k
                    del bstack[k:]
                else:
                    stats['unmatched_' + ch] += 1
                i += 1
                continue
            if s.startswith('<<', i):
                bstack.append('sup')
                i += 2
                continue
            if s.startswith('>>', i) and 'sup' in bstack:
                k = len(bstack) - 1 - bstack[::-1].index('sup')
                del bstack[k]
                i += 2
                continue
            if ch == '<':
                emit('ABBR')
                bstack.append('expan')
                i += 1
                continue
            if ch == '>':
                if 'expan' in bstack:
                    k = len(bstack) - 1 - bstack[::-1].index('expan')
                    del bstack[k]
                else:
                    stats['unmatched_>'] += 1
                i += 1
                continue
            if 'expan' in bstack:          # expansion letters are editorial: replaced by the one ABBR atom
                i += 1
                continue
            if ch == '%':
                if i + 1 < len(s) and s[i + 1] in '23':
                    emit('CAL' + s[i + 1])
                    i += 2
                else:
                    emit('PAR')
                    i += 1
                continue
            if ch == '¶':
                emit('PAR')
                i += 1
                continue
            if ch.isspace():
                emit('SP')
                i += 1
                continue
            emit('CH', ch)
            i += 1
        for b in ('expan', 'sup'):          # expansions and superscripts never span lines
            while b in bstack:
                stats[f'unclosed_{b}_at_line_end'] += 1
                bstack.remove(b)
        out.append((folio, li, chans, order))
    return out, stats, mstack, bstack


def tokens_of(atoms):
    """Tokenise one channel's atoms. Returns (list of T, info dict)."""
    toks, info = [], Counter()
    cur, taint, gap = [], False, False
    first_mark = None          # 'PAR' / 'IN' before the first token
    seen_tok = False
    last_char = None           # last kept CH atom of the line (for the split test)

    def flush():
        nonlocal cur, taint, gap, seen_tok
        if cur or taint:
            s = ''.join(cur)
            if '-' in s.rstrip('-'):
                info['inline_hyphen_join'] += 1
            for a, b in CONV:
                s = s.replace(a, b)
            s = re.sub(r'(?<=\S)~', '̃', s)
            form = C.strip_punct(s, keep=C.KEEP_WITH_ABBR, remove=REMOVE)
            if taint:
                toks.append(C.T(None))
                info['tokens_unreadable'] += 1
                seen_tok = True
            elif form:
                toks.append(C.T(form))
                info['generic_marks'] += form.count(C.ABBR)
                seen_tok = True
        cur, taint = [], False

    first_ch = next((i for i, a in enumerate(atoms) if a.kind in ('CH', 'ABBR')), None)
    last_ch = max((i for i, a in enumerate(atoms) if a.kind in ('CH', 'ABBR')), default=None)
    edins = [i for i, a in enumerate(atoms) if a.kind == 'EDINS']
    edge_ed = bool(edins) and (first_ch is None or edins[0] < first_ch or edins[-1] > last_ch)
    for a in atoms:
        k = a.kind
        if k == 'EDINS':
            continue
        if k == 'CH':
            cur.append(a.ch)
            last_char = a.ch
            if a.recon:
                taint = True
                info['reconstructed_chars'] += 1
        elif k == 'ABBR':
            cur.append(C.ABBR)
            last_char = C.ABBR
        elif k == 'SP':
            flush()
        elif k in ('ILLW',):
            cur.append('?')
            taint = True
        elif k == 'ILLP':
            flush()
            toks.append(C.T(None))
            info['tokens_unreadable'] += 1
            seen_tok = True
            gap = True
            last_char = None
        elif k == 'SYMB':
            flush()
            toks.append(C.T(None))
            info['symbols_unreadable'] += 1
            seen_tok = True
        else:                       # PAR, IN, CAL2, CAL3, BLNK, FIG: separators and markers
            flush()
            info['mark_' + k] += 1
            if not seen_tok and first_mark is None and k in ('PAR', 'IN'):
                first_mark = k
            if k == 'BLNK':
                gap = True
            if k in ('CAL2', 'CAL3', 'FIG', 'BLNK'):
                last_char = None if k in ('BLNK', 'FIG') else last_char
    flush()
    split = last_char == '-'
    if edge_ed and toks:
        info['lines_edge_supplied_by_editor'] += 1
    return toks, {'info': info, 'first_mark': first_mark, 'gap': gap, 'split': split, 'edge_ed': edge_ed}


def build(abbr):
    tid, status, panel, alt, title, work, hand, genre, comp, date, inper = TEXTS[abbr]
    path = SRC / f'TEXT.{abbr}.txt'
    head = path.read_text(encoding='utf-8').splitlines()[:6]
    hsms_id = re.search(r'HSMS-\d+', head[0]).group(0)
    with open(SRC / 'codices.tsv', encoding='utf-8') as f:
        codex = next(r for r in csv.DictReader(f, delimiter='\t') if r['HSMS_ID'] == hsms_id)
    if codex['formato'] != 'manuscrito':
        raise SystemExit(f'{abbr}: not a manuscript ({codex["formato"]})')
    parsed, pstats, mleft, bleft = parse_file(path)
    pages, cur_page, prev_fol = [], None, None
    counts = Counter()
    for k, v in pstats.items():
        counts['parse_' + k] = v
    counts['unclosed_mnemonics_at_end'] = len(mleft)
    counts['unclosed_brackets_at_end'] = len(bleft)
    seq = []    # (line dict, cal2, cal3, has_fig) for text lines, in order
    lineno = Counter()
    for folio, li, chans, order in parsed:
        if folio is None:
            continue
        if cur_page is None or cur_page['_fol'] != folio:
            if prev_fol is None:
                cont = False
            else:
                pf, ps = prev_fol
                f, sd = folio
                cont = (f == pf and ps == 'r' and sd == 'v') or (f == pf + 1 and ps == 'v' and sd == 'r')
                if not cont:
                    counts['page_discontinuities'] += 1
            cur_page = C.page(f'{folio[0]}{folio[1]}', [], cont)
            cur_page['_fol'] = folio
            pages.append(cur_page)
            prev_fol = folio
        text_atoms = chans.get('TEXT', [])
        ttoks, tinfo = tokens_of(text_atoms)
        kinds = {a.kind for a in text_atoms}
        other = {c: tokens_of(chans[c])[0] for c in CHANNELS if c in chans and c != 'RMK'}
        other_has = {c: bool(v) for c, v in other.items()}
        has_text = bool(ttoks)
        fig = 'FIG' in kinds
        blnk = 'BLNK' in kinds
        if not has_text and not any(other_has.values()) and not fig and not blnk:
            continue          # structural line (column opener, closing brace, remark only)
        lineno[cur_page['page']] += 1
        n = str(lineno[cur_page['page']])
        for k, v in tinfo['info'].items():
            counts[k] += v
        excluded = None
        toks = ttoks
        if has_text:
            if other_has.get('RUB'):
                excluded = 'rubric'
                merged, prev = [], None
                for c, a in order:
                    if c in ('TEXT', 'RUB'):
                        if prev is not None and c != prev:
                            merged.append(Atom('SP'))
                        merged.append(a)
                        prev = c
                toks = tokens_of(merged)[0]
                counts['mixed_rubric_text_lines'] += 1
            else:
                for c in ('AD', 'GL', 'HD', 'CW', 'SG'):
                    if other_has.get(c):
                        counts[f'inline_{c}_removed'] += 1
        else:
            for c, reason in (('RUB', 'rubric'), ('HD', 'running_head'), ('CW', 'catchword'), ('SG', 'quire_mark'),
                              ('GL', 'gloss'), ('AD', 'other_text')):
                if other_has.get(c):
                    excluded, toks = reason, other[c]
                    break
            else:
                excluded, toks = 'blank', []
                counts['figure_lines_as_blank' if fig else 'blank_lines'] += 1
        ln = C.make_line(n, toks, excluded=excluded, unreadable_edge=(excluded is None and tinfo['edge_ed']),
                         interrupted=(has_text and excluded is None and fig),
                         interior_gap=(excluded is None and tinfo['gap']),
                         split=(excluded is None and tinfo['split']),
                         opens_unit=(excluded is None and tinfo['first_mark'] is not None))
        if excluded is None:
            if tinfo['first_mark'] == 'PAR':
                counts['unit_open_paraph'] += 1
            elif tinfo['first_mark'] == 'IN':
                counts['unit_open_initial'] += 1
            seq.append((ln, 'CAL2' in kinds, 'CAL3' in kinds))
        else:
            counts['excluded_' + excluded] += 1
        cur_page['lines'].append(ln)
    # calderón two / three: the line and its displaced neighbour are interrupted
    for idx, (ln, c2, c3) in enumerate(seq):
        if c2 or c3:
            ln['flags']['interrupted'] = True
            counts['calderon2_3_lines'] += 1
        if c2 and idx > 0:
            seq[idx - 1][0]['flags']['interrupted'] = True
        if c3 and idx + 1 < len(seq):
            seq[idx + 1][0]['flags']['interrupted'] = True
    for pg in pages:
        pg.pop('_fol')
    sc = C.finalize(pages)
    counts.update({'splits_marked': sc['marked'], 'splits_rejoined': sc['rejoined'],
                   'splits_unrejoinable': sc['unrejoinable'], 'fillers': 0})
    meta = {
        'status': status, 'panel_no': panel, 'alt_rank': alt, 'work': work, 'hand_cluster': hand, 'genre': genre,
        'genre_class': 'literary verse', 'compilation': comp, 'date': date, 'in_period': inper,
        'script': 'Latin (Castilian gothic book hands)',
        'shelfmark': f"{codex['Biblioteca']}, {codex['Signatura']}",
        'inclusion': {'manuscript_lines': True, 'splits_recoverable': True, 'abbr_unexpanded_or_marked': True,
                      'hand_corrected': True, 'word_division_not_editorial': True},
        'case_policy': 'kept: the HSMS manual (3.211) reproduces the manuscript letter forms, capitals included',
        'abbr_policy': 'generic mark U+2058 per editorial expansion <...>; superscript letters kept; the source '
                       'does not record sign shapes',
        'notes': (f"HSMS {hsms_id}; transcriber(s): {head[5][6:-2].strip()}; codex format {codex['formato']}; "
                  f"production {codex['SPDT_inicio']} - {codex['SPDT_fin']}. Line-end hyphens are the transcriber's "
                  "(complete marking of splits, manual 3.221c); line fillers are not transcribed (3.214b). Prose "
                  "sections inside the codex (if any) are kept as text lines.")}
    build_info = {'script': SCRIPT, 'source_files': [C.rel(path), C.rel(SRC / 'codices.tsv'),
                                                     C.rel(SRC / 'obras.tsv'), C.rel(MANUAL)],
                  'counts': dict(sorted(counts.items()))}
    p, h = C.write_text(tid, title, 'Castilian', 'L', 'HSMS / OSTA (hispanicseminary/OSTA, Zenodo 10.5281/zenodo.'
                        '18931375)', 'semi-paleographic transcription, expansions and editorial changes reverted to '
                        'the written form', True, meta, build_info, pages)
    print(C.summary(tid, pages, sc), '| unit opens', counts['unit_open_paraph'] + counts['unit_open_initial'],
          '| sha', h[:12])
    return tid, counts


if __name__ == '__main__':
    for a in (sys.argv[1:] or list(TEXTS)):
        build(a)
