#!/usr/bin/env python3
"""PHASE_821 build: ReN (Referenzkorpus Mittelniederdeutsch/Niederrheinisch v1.1, CorA-XML) -> data/built/*.json.

Run: python -I scripts/build/build821_ren.py   (extracts the needed members of data_scout/ren/CorAXML_1.1.zip to
data/raw/ren/ first if missing). Counts only: no statistic conditions on a token's position in its line.

Written form (PRE_REGISTRATION §1), from the diplomatic segment's transcription (`dipl/@trans`; ReN's `utf` expands
abbreviations, so it is not used):
- {R_x} / {L_x} (a diacritic abbreviation sign resolved to the right / left), {X_x} (resolved without sight of the
  original) and {A_x} (a sign or complex abbreviation replaced in full) each become one generic mark U+2058 at the
  expansion's position; the base letters on the line stay (Transkriptionshandbuch 14). {E_x} (an extension of a short
  form, no sign written) is editorial and dropped.
- case as transcribed: 'Die Gross- und Kleinschreibung erfolgt entsprechend der Vorlage' (Handbuch 3).
- segments of one token written apart ('#') are separate words; '§' (written together) joins; segments of one token on
  different lines are a line-end split, rejoined onto the line where the word begins.
- struck text (ǂ..ǂ) dropped; notes (*IN_ *LN_ *RN_ *ON_ *UN_ *TN_) dropped; interlinear / in-text corrections and
  additions (*IK_ *TK_ *IE_ *TE_) kept; marginal ones (*LK_ *RK_ *OK_ *UK_ *LE_ *RE_ *OE_ *UE_) dropped and their
  line flagged interrupted; continuations written on the line above / below (\\FO_..\\, \\FU_..\\) keep their text and
  flag both lines interrupted.
- [x] hard to read -> uncertain; [...] wholly unreadable -> null; $Luecke$ (damage) -> null and an interior gap.
- punctuation (. , ? : / | || ( ) - =) and the alinea removed; numerals kept; $Zeilenfuellmaterial$ -> a filler token.
Units (§3): the alinea (in the text or in the left/right margin) at the start of a line opens a unit; ReN encodes no
headings, initials or blank lines in these texts except in editorial notes, which are used where present ('freie
Zeile', 'Blatt .. ist leer', drawings between lines, 'Beginn ..' of a new text).
"""
import re
import sys
import zipfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common821 as C  # noqa: E402
import cora821 as CR   # noqa: E402

RAW = C.RAW / 'ren'
ZIP = C.SCOUT / 'ren' / 'CorAXML_1.1.zip'
DOCS = [C.SCOUT / 'ren' / 'Transkriptionshandbuch_2021-02-01.pdf', C.SCOUT / 'ren' / 'fdr_9195.json']

INCL_ALL = {'manuscript_lines': True, 'splits_recoverable': True, 'abbr_unexpanded_or_marked': True,
            'hand_corrected': True, 'word_division_not_editorial': True}
CASE = ("kept: 'Die Gross- und Kleinschreibung erfolgt entsprechend der Vorlage. Im Zweifelsfall wird der Buchstabe "
        "klein geschrieben' (Transkriptionshandbuch 3); initials, Lombards and majuscules are capitals")
ABBR_POL = ('generic mark U+2058 per expansion ({R_}/{L_}/{X_}/{A_}); sign shape not recoverable (ReN transcribes '
            'letter-faithfully, not sign-faithfully; s/z and r variants not distinguished)')

TEXTS = {
    'Hartebok': dict(member='ReN_trans_2021-01-06/Hartebok.xml', text_id='ren_hartebok',
                     title='Hartebok (Hamburg, SUB, Cod. in scrin. 102c)', cls='L', status='decisive', panel_no=4,
                     alt_rank=None, work='hartebok', hand_cluster='Hamburg_SUB_102c',
                     genre='verse compilation (religious and moral verse)', genre_class='literary verse',
                     compilation=True, date='1476 or a few years later', in_period=True,
                     shelfmark='Hamburg, SUB, Cod. in scrin. 102c',
                     notes='Two verses per manuscript line (paired). Hand 2 (ff. 30r, 74v) excluded; its scope is '
                           'taken to the end of the page where it is noted (header: Hand 2 appears on ff. 30r and '
                           '74v only).'),
    'Sp._Leyen_Ms_1444': dict(member='ReN_trans_2021-01-06/Sp._Leyen_Ms_1444.xml', text_id='ren_spieghel',
                              title='Spieghel der leyen (Muenster, Dioezesanbibliothek, Ms. G4 57)', cls='N',
                              status='decisive', panel_no=5, alt_rank=None, work='spieghel_der_leyen',
                              hand_cluster='Muenster_G4_57', genre='religious instruction (prose)',
                              genre_class='religious/didactic prose', compilation=False, date='1444',
                              in_period=True, shelfmark='Muenster, Dioezesanbibliothek, Ms. G4 57',
                              notes='Run-on prose; alinea signs open units.'),
    'Hild._Veck._Briefe': dict(member='ReN_anno_2021-01-06/Hild._Veck._Briefe.xml', text_id='ren_veckinchusen',
                               title='Hildebrand Veckinchusen, letters (Tallinn, Stadtarchiv, Bh 81 i-ii)', cls='N',
                               status='decisive', panel_no=6, alt_rank=None, work='veckinchusen_letters',
                               hand_cluster='Tallinn_Bh81_Veckinchusen', genre='letters and accounts (autographs)',
                               genre_class='documentary', compilation=False, date='1413-1423', in_period=True,
                               shelfmark='Tallinn, Stadtarchiv, Bh 81 i-ii',
                               notes='27 letters; each letter is a text zone. Letters 9-11 (Stieda Nr. 215 '
                                     'exemplars II-III and Nr. 216 = exemplar IV of Nr. 215) are duplicate exemplars '
                                     'of letter 8 and are excluded (other_text); letter 26 (a bond of Jories '
                                     'Waterloos) excluded as other_hand; address superscriptions excluded (label).'),
    'Val._u._Nam._Stockh._Hs.': dict(member='ReN_anno_2021-01-06/Val._u._Nam._Stockh._Hs..xml',
                                     text_id='ren_valentin', title='Valentin vnde Namelos (Stockholm, KB, Vu 73)',
                                     cls='L', status='alternate', panel_no=None, alt_rank=1,
                                     work='valentin_namelos', hand_cluster='Stockholm_Vu73',
                                     genre='verse romance', genre_class='literary verse', compilation=False,
                                     date='c. 1420', in_period=True, shelfmark='Stockholm, KB, Cod. Holm. Vu 73',
                                     notes='The codex Vu 73 holds three other ReN texts (one hand cluster).'),
    'Livl._Sammlung_1431': dict(member='ReN_trans_2021-01-06/Livl._Sammlung_1431.xml', text_id='ren_livlaendische',
                                title='Livlaendische Sammlung (Berlin, SBB, mgo 186)', cls='L', status='alternate',
                                panel_no=None, alt_rank=2, work='livlaendische_sammlung',
                                hand_cluster='Berlin_mgo186', genre='verse miscellany (Minnereden, Maeren)',
                                genre_class='literary verse', compilation=True, date='1431', in_period=True,
                                shelfmark='Berlin, SBB, Ms. germ. oct. 186',
                                notes='Several hands; the majority hand is kept, other hands excluded. Lines '
                                      'written wholly as in-text notes (*TN_) are excluded as heading lines.'),
    'Gand._Reimchr.': dict(member='ReN_anno_2021-01-06/Gand._Reimchr..xml', text_id='ren_gandersheim',
                           title='Gandersheimer Reimchronik (Wolfenbuettel, HAB, Cod. 503 Helmst.)', cls='L',
                           status='alternate', panel_no=None, alt_rank=3, work='gandersheimer_reimchronik',
                           hand_cluster='Wolfenbuettel_503Helmst', genre='verse chronicle',
                           genre_class='literary verse', compilation=False, date='before 1484', in_period=True,
                           shelfmark='Wolfenbuettel, HAB, Cod. 503 Helmst.',
                           notes='Marginal alinea signs (*LN_¶*) open units.'),
    'Meister_Stephan': dict(member='ReN_trans_2021-01-06/Meister_Stephan.xml', text_id='ren_meister_stephan',
                            title="Meister Stephan, Disticha Catonis (verse; Gdansk, PAN, Ms. 2416)", cls='L',
                            status='alternate', panel_no=None, alt_rank=4, work='meister_stephan_cato',
                            hand_cluster='Gdansk_PAN_2416', genre='didactic verse', genre_class='literary verse',
                            compilation=False, date='mid-14th c.', in_period=True,
                            shelfmark='Gdansk, Biblioteka Gdanska PAN, Ms. 2416',
                            notes="MANIFEST lists it as 'Schachbuch'; the ReN file is Meister Stephan's rhymed "
                                  "Disticha Catonis. Header: the Latin verses are set off in red; ReN does not mark "
                                  "them, so they cannot be excluded as rubrics (known problem)."),
}

NOTE = re.compile(r'\*([ILRTOU])([NKE])_(.*?)\*')
CONT = re.compile(r'\\F([OU])_(.*?)\\')
BRACE = re.compile(r'\{([RLAEX])_([^{}]*)\}')
BRACKET = re.compile(r'\[([^\[\]]*)\]')


OPEN_NOTE = re.compile(r'\*[ILRTOU][NKE]_')
OPEN_CONT = re.compile(r'\\F[OU]_')
BS = '\\'


def balance(parts):
    """Close and reopen notes (*XY_..*), continuations (backslash-FO_..backslash) and struck text (ǂ..ǂ) that span
    the diplomatic segments of one token, so that each segment can be converted on its own."""
    out, stack = [], []
    for p in parts:
        start = list(stack)
        i = 0
        while i < len(p):
            m = OPEN_NOTE.match(p, i) or OPEN_CONT.match(p, i)
            if m:
                stack.append(m.group(0))
                i = m.end()
                continue
            ch = p[i]
            if ch == 'ǂ':
                if stack and stack[-1] == 'ǂ':
                    stack.pop()
                else:
                    stack.append('ǂ')
            elif ch == '*' and stack and stack[-1].startswith('*'):
                stack.pop()
            elif ch == BS and stack and stack[-1].startswith(BS):
                stack.pop()
            i += 1
        close = ''.join('*' if o.startswith('*') else BS if o.startswith(BS) else 'ǂ' for o in reversed(stack))
        out.append(''.join(start) + p + close)
    return out


def ensure_members():
    RAW.mkdir(parents=True, exist_ok=True)
    z = None
    for spec in TEXTS.values():
        p = RAW / spec['member'].replace('/', '__')
        if not p.exists():
            z = z or zipfile.ZipFile(ZIP)
            p.write_bytes(z.read('CorAXML_1.1/' + spec['member']))


def ren_form(tr, cnt):
    """Written form of one ReN diplomatic segment. Returns dict(form | None, unc, flags)."""
    fl = set()
    s = re.sub('ǂ[^ǂ]*ǂ', '', tr)
    if s != tr:
        cnt['struck_removed'] += 1
    paraph_note = False
    tn = False

    def note(m):
        nonlocal paraph_note, tn
        pos, kind, body = m.group(1), m.group(2), m.group(3)
        if kind == 'N':
            if body.strip() == '¶':
                paraph_note = True
            if pos == 'T' and C.strip_punct(body):
                tn = True
                return body
            return ''
        if pos in 'IT':
            return body
        fl.add('margin_text')
        return ''
    s = NOTE.sub(note, s)

    def cont(m):
        fl.add('F' + m.group(1))
        return m.group(2)
    s = CONT.sub(cont, s)
    if '$Lücke$' in s:
        return {'form': None, 'unc': True, 'flags': fl | {'gap'}, 'paraph': False, 'tn': tn}
    if '$Symbol' in s:
        fl.add('symbol')
    s = re.sub(r'\$[^$]*\$', '', s)

    def brace(m):
        cnt['abbr_' + m.group(1)] += 1
        return '' if m.group(1) == 'E' else C.ABBR
    s = BRACE.sub(brace, s)
    unc = False
    if '[…]' in s or '[...]' in s:
        return {'form': None, 'unc': True, 'flags': fl, 'paraph': False, 'tn': tn}
    if BRACKET.search(s):
        unc = True
        s = BRACKET.sub(lambda m: m.group(1), s)
    paraph = s.lstrip().startswith('¶') or paraph_note
    s = s.replace('§', '').replace('#', '')
    f = C.strip_punct(s, keep=C.KEEP_WITH_ABBR, remove='=|$§#\\*')
    return {'form': f, 'unc': unc, 'flags': fl, 'paraph': paraph, 'tn': tn}


def build(key):
    spec = TEXTS[key]
    path = RAW / spec['member'].replace('/', '__')
    d = CR.read(str(path), 'dipl')
    lo = d['line_of']
    L = d['lines']
    nlines = len(L)
    cnt = Counter()
    words, info = {}, {}
    line_hands = {}
    line_tn = Counter()
    line_nonempty = Counter()
    opener_done = set()
    veck = spec['text_id'] == 'ren_veckinchusen'

    def inf(li):
        return info.setdefault(li, {})

    stream = d['stream']
    next_line = [None] * len(stream)
    nxt = None
    for i in range(len(stream) - 1, -1, -1):
        next_line[i] = nxt
        s = stream[i]
        if s['kind'] == 'tok' and s['dipls']:
            nxt = lo[s['dipls'][0]['id']]
    hand = '1'            # before any hand note: the first hand
    hand_page = None
    letter = 0
    block = None          # Veckinchusen: 'label' (address) | 'struck' (struck addendum) until the next marker
    block_page = None
    letter_of_line = {}
    last_line = None
    for i, s in enumerate(stream):
        nl = next_line[i]
        if s['kind'] == 'com':
            if s['type'] != 'K':
                continue
            t = s['text']
            m = re.match(r'^Hand\s*(\d+)$', t)
            if m:
                hand = m.group(1)
                hand_page = L[nl]['page'] if nl is not None else None
                continue
            if veck:
                m = re.match(r'^Brief (\d+)$', t)
                if m:
                    letter = int(m.group(1))
                    block = None
                    if nl is not None:
                        inf(nl)['zone'] = True
                        cnt['zone_breaks_letter'] += 1
                    continue
                if re.search(r'Adressaufschrift|Querstehend auf der Siegeltektur', t):
                    block, block_page = 'label', (L[nl]['page'] if nl is not None else None)
                    continue
                if 'Auf dem Kopf' in t:
                    block, block_page = 'struck', (L[nl]['page'] if nl is not None else None)
                    continue
                if re.search(r'Nachtrag|Teile nach Faltung|^Zettel', t):
                    block = None
                    if nl is not None:
                        inf(nl)['opens'] = True
                        cnt['openers_addendum'] += 1
                    continue
            if 'Zeilenfüllmaterial' in t and last_line is not None:
                words.setdefault(last_line, []).append(C.T(C.FILLER_GENERIC, filler=True))
                cnt['fillers'] += 1
            if re.search(r'(freie|leere) Zeile|ist leer|ohne Text', t) and nl is not None:
                inf(nl)['opens'] = True
                cnt['openers_blank_note'] += 1
            if re.search(r'fehl(t|en)|enthält|^Fortsetzung', t) and nl is not None:
                inf(nl)['zone'] = True
                cnt['zone_breaks_note'] += 1
            if t.startswith('Beginn') and nl is not None:
                inf(nl)['opens'] = True
                cnt['openers_text_begins'] += 1
            if re.search(r'Zeichnung|Zeichung|Verzierungselement|Kaufmannszeichen|^Zeichen$|^Siegel$', t):
                if last_line is not None and nl is not None and nl > last_line:
                    inf(nl)['opens'] = True
                    cnt['openers_after_drawing'] += 1
                elif last_line is not None:
                    inf(last_line)['interrupted'] = True
                    cnt['interrupted_drawing_midline'] += 1
            continue
        if not s['dipls']:
            continue
        ds = s['dipls']
        ls = [lo[x['id']] for x in ds]
        if spec['text_id'] == 'ren_hartebok' and hand == '2' and hand_page is not None and L[ls[0]]['page'] != hand_page:
            hand = '1'                    # Hand 2 only on the page where it is noted (header)
        if block and block_page is not None and L[ls[0]]['page'] != block_page:
            block = None
        for li in set(ls):
            line_hands.setdefault(li, Counter())[hand] += 1
            if veck:
                letter_of_line[li] = letter
                if block == 'label':
                    inf(li)['excluded'] = 'label'
                elif block == 'struck':
                    inf(li)['excluded'] = 'other_text'
        groups = []
        for x, li in zip(ds, ls):
            if groups and li != groups[-1][0][-1][1]:
                groups[-1][0].append((x, li))
                groups[-1][1].append(groups[-1][0][-2][0]['trans'])
            else:
                groups.append(([(x, li)], []))
        bal = dict(zip((x['id'] for x in ds), balance([x['trans'] for x in ds])))
        for parts, marks in groups:
            start = parts[0][1]
            forms, unc, none, para, tnw = [], False, False, False, False
            for k, (x, li) in enumerate(parts):
                r = ren_form(bal[x['id']], cnt)
                if r['form'] is None:
                    none = True
                    if 'gap' in r['flags']:
                        inf(li)['interior_gap'] = True
                        cnt['damage_gaps'] += 1
                else:
                    forms.append(r['form'])
                unc |= r['unc']
                para |= r['paraph'] and k == 0
                tnw |= r['tn']
                if 'margin_text' in r['flags'] or 'symbol' in r['flags']:
                    inf(li)['interrupted'] = True
                    cnt['interrupted_margin_or_symbol'] += 1
                if 'FO' in r['flags'] or 'FU' in r['flags']:
                    inf(li)['interrupted'] = True
                    nb = li - 1 if 'FO' in r['flags'] else li + 1
                    if 0 <= nb < nlines:
                        inf(nb)['interrupted'] = True
                    cnt['interrupted_continuation'] += 1
            if len(parts) > 1:
                inf(start)['rejoined'] = True
                for m in marks:
                    cnt['split_structural_' + ('scribal_hyphen' if m.rstrip().endswith(('-', '=')) else
                                               'unmarked_by_scribe')] += 1
            form = None if none else ''.join(forms)
            if start not in opener_done:
                if para:
                    inf(start)['opens'] = True
                    cnt['openers_paraph'] += 1
                    opener_done.add(start)
                elif form:
                    opener_done.add(start)
            wl = words.setdefault(start, [])
            if none:
                wl.append(C.T(None))
                cnt['tokens_unreadable'] += 1
                line_nonempty[start] += 1
            elif form:
                wl.append(C.T(form, uncertain=unc))
                cnt['tokens_uncertain'] += int(unc)
                line_nonempty[start] += 1
                if tnw:
                    line_tn[start] += 1
        lt = ds[-1]['trans'].rstrip()
        if lt.endswith(('=', '-')) and nl is not None and nl > ls[-1]:
            inf(ls[-1])['split'] = True
            cnt['split_marked_unlinked'] += 1
        last_line = ls[-1]
    # in-text note lines (*TN_: chapter headings, speaker lines) -> heading lines; partial -> interrupted
    for li, n in line_tn.items():
        if n == line_nonempty[li]:
            inf(li)['excluded'] = 'heading'
            cnt['tn_note_lines_heading'] += 1
        else:
            inf(li)['interrupted'] = True
            cnt['tn_note_lines_partial'] += 1
    # hands: keep the majority hand
    tot = Counter()
    for c in line_hands.values():
        tot.update(c)
    main = tot.most_common(1)[0][0] if tot else None
    for li, c in line_hands.items():
        if any(h != main for h in c) and not info.get(li, {}).get('excluded'):
            inf(li)['excluded'] = 'other_hand'
            cnt['other_hand_lines'] += 1
    if veck:
        for li, lt_ in letter_of_line.items():
            if lt_ in (9, 10, 11):
                inf(li)['excluded'] = 'other_text'
            elif lt_ == 26:
                inf(li)['excluded'] = 'other_hand'
    # text zones
    inf(0)['zone'] = True
    li = 0
    prev = None
    for pg in d['pages']:
        k = CR.page_key(pg)
        if prev is not None and k != CR.next_page_key(prev) and not info.get(li, {}).get('zone'):
            inf(li)['zone'] = True
            cnt['zone_breaks_page_jump'] += 1
        prev = k
        li += sum(len(c['lines']) for c in pg['cols'])
    for g in CR.line_name_gaps(d):
        if not info.get(g, {}).get('zone'):
            inf(g)['zone'] = True
            cnt['zone_breaks_line_number_gap'] += 1
    page_letter = {}
    li = 0
    for pg in d['pages']:
        page_letter[pg['id']] = letter_of_line.get(li, 0)
        li += sum(len(c['lines']) for c in pg['cols'])

    def page_id(pg):
        base = f"{pg['no']}{pg['side']}"
        return f"B{page_letter[pg['id']]:02d}-{base}" if veck else base

    def line_id(pg, c, ln):
        return f"{c['name']}{ln['name']}"

    pages = CR.assemble(C, d, words, info, page_id, line_id)
    counts = C.finalize(pages)
    excl = Counter(ln['flags']['excluded'] for pg in pages for ln in pg['lines'] if ln['flags']['excluded'])
    units = sum(ln['flags']['unit_first'] for pg in pages for ln in pg['lines'])
    cnt_all = dict(sorted(cnt.items()))
    cnt_all.update({'finalize_unlinked_splits': counts, 'excluded_lines': dict(excl), 'unit_first_lines': units,
                    'unassigned_segments': len(d['unassigned']), 'main_hand': main,
                    'generic_abbr_marks': sum(cnt['abbr_' + k] for k in 'RLAX')})
    meta = {k: spec[k] for k in ('status', 'panel_no', 'alt_rank', 'work', 'hand_cluster', 'genre', 'genre_class',
                                 'compilation', 'date', 'in_period', 'shelfmark', 'notes')}
    meta.update({'script': 'Latin script (Low German Bastarda / cursive hands)', 'inclusion': dict(INCL_ALL),
                 'case_policy': CASE, 'abbr_policy': ABBR_POL})
    build_info = {'script': 'scripts/build/build821_ren.py',
                  'source_files': [C.rel(path), C.rel(ZIP)] + [C.rel(p) for p in DOCS if p.exists()],
                  'archive_member': 'CorAXML_1.1/' + spec['member'], 'counts': cnt_all}
    p, h = C.write_text(spec['text_id'], spec['title'], 'Middle Low German', spec['cls'],
                        'ReN v1.1 (CorA-XML), Hamburg FDR doi 10.25592/uhhfdm.9195', 'diplomatic (dipl trans)', True,
                        meta, build_info, pages)
    print(C.summary(spec['text_id'], pages, counts), '| excluded', dict(excl), '| unit_first', units, '|', h[:12])
    print('   ', {k: v for k, v in cnt_all.items() if not isinstance(v, dict)})
    return spec['text_id']


if __name__ == '__main__':
    ensure_members()
    for key in (sys.argv[1:] or list(TEXTS)):
        build(key)
