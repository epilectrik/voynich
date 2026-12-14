#!/usr/bin/env python3
"""PHASE_821 build: ReF (Referenzkorpus Fruehneuhochdeutsch v1.0.2, CorA-XML) -> data/built/<text_id>.json.

Run: python -I scripts/build/build821_ref.py   (members already extracted to data/raw/ref/ from
data_scout/ref/ReF-v1.0.2.tar.gz). Counts only: no statistic conditions on a token's position in its line.

Written form (PRE_REGISTRATION §1): the diplomatic segment (tok_dipl) in its rendered form (`utf`), which keeps the
abbreviation signs' shapes (nasal stroke, r-hook, superscripts, text-specific signs \\&n rendered as circled digits);
segments of one token written apart by the scribe ('#' joins of the pre-editing) are separate words; segments of one
token on different lines are a line-end split and are rejoined onto the line where the word begins. Case as
transcribed (ReF documents manuscript case, Doc. II.2.7). Punctuation (. %. / , ! ? and the alinea), '=' and the
zero-width joiner of '_' ligatures removed. Letters supplied in brackets ([x] from the edition, [[x]] by the editor)
make the token uncertain; brackets of dots (unknown letters) make it unreadable (null). Hard-to-read letters <x> make
it uncertain. Wholly deleted segments *[..*] are dropped.
Units (§3): decorative initials *{X*n}, multi-line majuscules/Lombards *(X*n) / *<X*n> with n >= 2, and the alinea
*C at the start of a line open a unit; title (heading) and rub (rubric) shifttag lines are excluded and close/open
units; K-comments recording a blank (AbsLZ, Leerzeile, 'Rest der Seite leer') open the next line. One-line Lombards,
Versalien and rubricated line-initial letters are NOT unit openers (in Wittenwiler and the Maerterbuch every line
begins with one by convention).
"""
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common821 as C  # noqa: E402
import cora821 as CR   # noqa: E402

RAW = C.RAW / 'ref'
TARBALL = C.SCOUT / 'ref' / 'ReF-v1.0.2.tar.gz'
DOCS = [C.SCOUT / 'ref' / 'dokumentation.pdf', C.SCOUT / 'ref' / 'LICENSE', C.SCOUT / 'ref' / 'README.md']

DEL_WHOLE = re.compile(r'^\*\[.*\*\][^\w]*$')
HARD = re.compile(r'(?<!\*)<')
BRK = re.compile(r'\[\[(.*?)\]\]|(?<!\*)\[(.*?)\]')
LETTERS = re.compile(r'[A-Za-zÄÖÜäöüßſ]+')
ENLARGED = re.compile(r'^\*[(<](.+?)\*(\d+)[)>]')

INCL_ALL = {'manuscript_lines': True, 'splits_recoverable': True, 'abbr_unexpanded_or_marked': True,
            'hand_corrected': True, 'word_division_not_editorial': True}
CASE = ('kept: ReF transcribes majuscules as in the manuscript (Dokumentation II.2.7; in doubt the majuscule); '
        'Satzmajuskeln, Versalien and Lombards are capitals')
ABBR_POL = 'sign shapes kept (tok_dipl utf: nasal stroke, r-hook, superscripts, per-text signs \\&n as circled digits)'

TEXTS = {
    'F069': dict(text_id='ref_F069_ring', title='Heinrich Wittenwiler, Der Ring (Munich, BSB, cgm 9300)',
                 cls='L', status='decisive', panel_no=1, alt_rank=None, work='wittenwiler_ring',
                 hand_cluster='BSB_cgm9300', genre='verse narrative (satire)', genre_class='literary verse',
                 compilation=False, date='c. 1410-1420', in_period=True, shelfmark='Munich, BSB, cgm 9300',
                 notes='Two columns, one verse per line. Header: every line-initial letter is transcribed as a '
                       'capital (each has a red stroke); no initials or headings are encoded, so units come only '
                       'from text-zone ends.'),
    'F002': dict(text_id='ref_F002_runtinger', title="Runtingerbuch, Matthaeus Runtinger's entries (Regensburg, "
                                                     "Stadtarchiv, Histor. II,1)",
                 cls='N', status='decisive', panel_no=2, alt_rank=None, work='runtingerbuch',
                 hand_cluster='Regensburg_HistorII1_Runtinger', genre='account / trade book (entries)',
                 genre_class='documentary', compilation=False, date='1383-1407', in_period=True,
                 shelfmark='Regensburg, Stadtarchiv, Histor. II,1',
                 notes="Only Runtinger's entries are transcribed; other hands are noted in K-comments and are not "
                       "in the token stream. Pages and line runs between other hands' entries are text-zone breaks."),
    'F024': dict(text_id='ref_F024_maerterbuch', title='Maerterbuch (Klosterneuburg, Stiftsbibliothek, Cod. 713)',
                 cls='L', status='decisive', panel_no=3, alt_rank=None, work='maerterbuch',
                 hand_cluster='Klosterneuburg_Cod713', genre='verse legendary', genre_class='literary verse',
                 compilation=False, date='beginning of the 15th c.', in_period=True,
                 shelfmark='Klosterneuburg, Stiftsbibliothek, Cod. 713',
                 notes='Three excerpts (002ra-015va, 128va-144va, 249ra-263vb). Header: every verse begins with a '
                       'red-marked Lombard (not encoded); multi-line initials and headings are red.'),
    'F243': dict(text_id='ref_F243_erfurter_moralitaet', title='Erfurter Moralitaet (Coburg, Landesbibliothek, '
                                                              'Ms. Cas. 43)',
                 cls='L', status='alternate', panel_no=None, alt_rank=1, work='erfurter_moralitaet',
                 hand_cluster='Coburg_MsCas43', genre='verse drama (morality play)', genre_class='literary verse',
                 compilation=False, date='1450', in_period=True, shelfmark='Coburg, Landesbibliothek, Ms. Cas. 43',
                 notes='Three columns. Latin speaker names and stage directions are rubricated (shifttag lat): '
                       'excluded as rubric lines. Column-initial initials open units.'),
    'F219': dict(text_id='ref_F219_mondbuch', title='Mondwahrsagetext / Mondbuch (Heidelberg, UB, Cpg 3)',
                 cls='L', status='alternate', panel_no=None, alt_rank=2, work='mondbuch',
                 hand_cluster='Heidelberg_Cpg3', genre='verse prognostic text', genre_class='technical',
                 compilation=False, date='c. 1400-1420 (2nd half 14th c. per Palmer/Speckenbach)', in_period=True,
                 shelfmark='Heidelberg, UB, Cpg 3',
                 notes='Header: the first letter of each line is rubricated (not a unit opener).'),
    'F281': dict(text_id='ref_F281_sorau', title='Landregister Sorau (Bonn, UB, Lf 452/150 (8.1))',
                 cls='N', status='alternate', panel_no=None, alt_rank=3, work='landregister_sorau',
                 hand_cluster='Bonn_Lf452_150', genre='land register', genre_class='documentary',
                 compilation=False, date='1381', in_period=True, shelfmark='Bonn, UB, Lf 452/150 (8.1)',
                 notes='Frequent red ink (rub shifttags, 1,666 ranges): every line holding a rubricated token is '
                       'excluded as a rubric line (conservative).'),
    'F092': dict(text_id='ref_F092_appenwiler', title='Chronik Erhards von Appenwiler (Basel, UB, Cod. E VI 26)',
                 cls='N', status='alternate', panel_no=None, alt_rank=4, work='appenwiler_chronik',
                 hand_cluster='Basel_EVI26', genre='chronicle (prose)', genre_class='documentary',
                 compilation=False, date='1439-1471 (manuscript dated 1420/30 in the header)', in_period=True,
                 shelfmark='Basel, UB, Cod. E VI 26', notes='Excerpts; Latin pages (184r-v) not transcribed.'),
    'F262': dict(text_id='ref_F262_dresden', title='Aeltestes Stadtbuch Dresden, scribe Nicolaus Thirmann (Dresden, '
                                                   'Stadtarchiv, RA A.XXII.86)',
                 cls='N', status='alternate', panel_no=None, alt_rank=5, work='stadtbuch_dresden',
                 hand_cluster='Dresden_AXXII86_Thirmann', genre='town book (entries)', genre_class='documentary',
                 compilation=False, date='1413-1423', in_period=True, shelfmark='Dresden, Stadtarchiv, RA A.XXII.86',
                 notes='Faded pages: many letters supplied from the edition ([[..]]), which makes those tokens '
                       'uncertain.'),
    'F116': dict(text_id='ref_F116_iatromath', title='Iatromathematisches Hausbuch (Philadelphia, UPenn, LJS 463)',
                 cls='N', status='descriptive', panel_no=None, alt_rank=None, work='iatromath_hausbuch',
                 hand_cluster='UPenn_LJS463', genre='illustrated medical-astrological compilation',
                 genre_class='technical', compilation=True, date='1443', in_period=True,
                 shelfmark='Philadelphia, UPenn, LJS 463',
                 notes='High-split text (descriptive class). Red summaries (rub) and headings (title) excluded.'),
}


def member_path(sig):
    for p in sorted(RAW.glob(f'*__{sig}.xml')):
        return p
    raise FileNotFoundError(sig)


def dipl_form(tr, ut, cnt):
    """Written form of one diplomatic segment: (form | None, uncertain). '' = nothing written (deleted)."""
    if DEL_WHOLE.match(tr):
        cnt['deleted_segments'] += 1
        return '', False
    unc = False
    if '*[' in tr:
        unc = True
        cnt['partial_deletion_uncertain'] += 1
    if HARD.search(tr):
        unc = True
    groups = BRK.findall(tr)
    if groups or '[...]' in ut:
        unc = True
        conts = [a or b for a, b in groups]
        if ut.count('[...]') != len(conts):
            return None, True
        for c in conts:
            c2 = c.replace('$', 'ſ')
            if not LETTERS.fullmatch(c2):
                return None, True
            ut = ut.replace('[...]', c2, 1)
    return C.strip_punct(ut, keep=C.KEEP_PUNCT, remove='=‍'), unc


def opener_kind(tr):
    t = re.sub(r'^(\*f)+', '', tr)
    if t.startswith('*C'):
        return 'paraph'
    if t.startswith('*{'):
        return 'initial'
    m = ENLARGED.match(t)
    if m and int(m.group(2)) >= 2:
        return 'enlarged_majuscule'
    return None


BLANK = re.compile(r'AbsLZ|Leerzeile|Rest (der|des) (Seite|Blatt\w*|Spalte)[^.;]*leer|leere[n]? [^;]*(Linien|Zeilen)|'
                   r'Orientierungslinien|Lücke von|mehrzeilige Lücke|längere Lücke')


def build(sig):
    spec = TEXTS[sig]
    path = member_path(sig)
    d = CR.read(str(path), 'tok_dipl')
    lo = d['line_of']
    nlines = len(d['lines'])
    cnt = Counter()
    tags = CR.token_ranges(d['stream'], d['shift'])
    words, info = {}, {}

    def inf(li):
        return info.setdefault(li, {})

    last_tok_lines = None
    toks = [s for s in d['stream'] if s['kind'] == 'tok']
    next_first_line = {}
    for i, s in enumerate(toks):
        nxt = toks[i + 1]['dipls'][0]['id'] if i + 1 < len(toks) and toks[i + 1]['dipls'] else None
        next_first_line[s['id']] = lo.get(nxt) if nxt else None
    for s in d['stream']:
        if s['kind'] == 'com':
            if last_tok_lines is None:
                continue
            cl = last_tok_lines[1]
            t = s['text']
            if 'Hand' in t and re.search(r'restliche Zeile|üdZ|prüfen|versehentlich|Nachtrag', t):
                inf(cl)['excluded'] = 'other_hand'
                cnt['other_hand_lines_by_comment'] += 1
            if 'Hand' in t and re.search(r'folgende|Folgezeile|restliche Seite|restliche Zeile und', t):
                if cl + 1 < nlines:
                    inf(cl + 1)['zone'] = True
                    cnt['zone_breaks_other_hand_comment'] += 1
                    # if the following lines are in the stream after all (no line-number gap), exclude them
                    m = re.search(r'folgende (\d+|zwei|drei|beide) Zeilen', t)
                    nfol = ({'zwei': 2, 'drei': 3, 'beide': 2}.get(m.group(1)) or int(m.group(1))) if m else 0
                    for j in range(1, nfol + 1):
                        a, b = d['lines'][cl + j - 1], (d['lines'][cl + j] if cl + j < nlines else None)
                        if b is None or a['page'] != b['page'] or a['col'] != b['col'] or \
                                not (a['name'].isdigit() and b['name'].isdigit() and int(b['name']) == int(a['name']) + 1):
                            break
                        inf(cl + j)['excluded'] = 'other_hand'
                        cnt['other_hand_lines_following_no_gap'] += 1
            if BLANK.search(t):
                tgt = cl if 'davor' in t else cl + 1
                if tgt < nlines:
                    inf(tgt)['opens'] = True
                    cnt['openers_blank_comment'] += 1
            if re.search(r'Platz gelas+en', t):
                inf(cl)['opens'] = True
                cnt['openers_initial_space_left'] += 1
            if re.search(r'Lücke gelassen|nicht ausgefüllt', t):
                inf(cl)['interrupted'] = True
                cnt['interrupted_gap_left'] += 1
            if 'Geheimschrift' in t:
                inf(cl)['excluded'] = 'editorial'
                cnt['cipher_lines_from_edition'] += 1
            if 'als Marginalie' in t:
                inf(cl)['excluded'] = 'margin'
                cnt['margin_in_stream_lines'] += 1
            if re.search(r'(folgt|folgen)[^;]*(Bild|Zeichnung)', t) and cl + 1 < nlines:
                inf(cl + 1)['opens'] = True
                cnt['openers_after_picture'] += 1
            continue
        if not s['dipls']:
            continue
        ds = s['dipls']
        ls = [lo[x['id']] for x in ds]
        last_tok_lines = (ls[0], ls[-1])
        ttags = tags.get(s['id'], set())
        for li in set(ls):
            if 'title' in ttags:
                inf(li)['excluded'] = 'heading'
            elif 'rub' in ttags or ('lat' in ttags and sig == 'F243'):
                if inf(li).get('excluded') != 'heading':
                    inf(li)['excluded'] = 'rubric'
        # group segments into written words
        groups = []
        for x, li in zip(ds, ls):
            if groups and li != groups[-1][0][-1][1]:
                groups[-1][0].append((x, li))          # continuation on a later line: a split
                groups[-1][1].append(groups[-1][0][-2][0]['trans'])
            else:
                groups.append(([(x, li)], []))
        for parts, split_marks in groups:
            start = parts[0][1]
            forms, unc, none = [], False, False
            for x, _ in parts:
                f, u = dipl_form(x['trans'], x['utf'], cnt)
                if f is None:
                    none = True
                else:
                    forms.append(f)
                unc |= u
            if len(parts) > 1:
                inf(start)['rejoined'] = True
                for m in split_marks:
                    cnt['split_structural_' + ('unmarked_by_scribe' if m.endswith('(=)') else
                                               'scribal_hyphen' if m.rstrip('|').endswith('=') else 'other')] += 1
            wl = words.setdefault(start, [])
            if not wl:
                k = opener_kind(parts[0][0]['trans'])
                if k:
                    inf(start)['opens'] = True
                    cnt['openers_' + k] += 1
            if none:
                wl.append(C.T(None))
                cnt['tokens_unreadable'] += 1
            else:
                form = ''.join(forms)
                if form:
                    wl.append(C.T(form, uncertain=unc))
                    cnt['tokens_uncertain'] += int(unc)
        # a marked split not linked in the token structure
        lt = ds[-1]['trans']
        nfl = next_first_line.get(s['id'])
        if (lt.endswith('(=)') or (lt.endswith('=') and not lt.endswith('=|'))) and nfl is not None and \
                nfl > ls[-1]:
            inf(ls[-1])['split'] = True
            cnt['split_marked_unlinked'] += 1
    # text zones: first line, page jumps, line-number gaps
    inf(0)['zone'] = True
    li = 0
    prev_key = None
    for pg in d['pages']:
        k = CR.page_key(pg)
        first = li
        if prev_key is not None and k != CR.next_page_key(prev_key):
            inf(first)['zone'] = True
            cnt['zone_breaks_page_jump'] += 1
        prev_key = k
        li += sum(len(c['lines']) for c in pg['cols'])
    for g in CR.line_name_gaps(d):
        if not info.get(g, {}).get('zone'):
            inf(g)['zone'] = True
            cnt['zone_breaks_line_number_gap'] += 1

    def page_id(pg):
        return f"{pg['no']}{pg['side']}"

    def line_id(pg, c, ln):
        return f"{c['name']}{ln['name']}"

    pages = CR.assemble(C, d, words, info, page_id, line_id)
    counts = C.finalize(pages)
    excl = Counter(ln['flags']['excluded'] for pg in pages for ln in pg['lines'] if ln['flags']['excluded'])
    units = sum(ln['flags']['unit_first'] for pg in pages for ln in pg['lines'])
    cnt_all = dict(sorted(cnt.items()))
    cnt_all.update({'finalize_unlinked_splits': counts, 'excluded_lines': dict(excl), 'unit_first_lines': units,
                    'unassigned_segments': len(d['unassigned'])})
    meta = {k: spec[k] for k in ('status', 'panel_no', 'alt_rank', 'work', 'hand_cluster', 'genre', 'genre_class',
                                 'compilation', 'date', 'in_period', 'shelfmark', 'notes')}
    meta.update({'script': 'Latin script (German Gothic hands)', 'inclusion': dict(INCL_ALL), 'case_policy': CASE,
                 'abbr_policy': ABBR_POL})
    if sig == 'F116':
        meta['notes'] += ' Split rate above 0.03 per MANIFEST (0.147).'
    build_info = {'script': 'scripts/build/build821_ref.py',
                  'source_files': [C.rel(path), C.rel(TARBALL)] + [C.rel(p) for p in DOCS if p.exists()],
                  'archive_member': f'ReF-v1.0.2/{path.name.split("__")[0]}/{sig}.xml', 'counts': cnt_all}
    p, h = C.write_text(spec['text_id'], spec['title'], 'German', spec['cls'], 'ReF v1.0.2 (CorA-XML), Zenodo '
                        '10.5281/zenodo.5793616', 'diplomatic (tok_dipl utf)', True, meta, build_info, pages)
    print(C.summary(spec['text_id'], pages, counts), '| excluded', dict(excl), '| unit_first', units, '|', h[:12])
    print('   ', {k: v for k, v in cnt_all.items() if not isinstance(v, dict)})
    return spec['text_id']


if __name__ == '__main__':
    for sig in (sys.argv[1:] or list(TEXTS)):
        build(sig)
