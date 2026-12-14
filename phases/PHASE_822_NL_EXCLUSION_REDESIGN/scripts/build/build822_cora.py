#!/usr/bin/env python3
"""PHASE_822 build, class S candidates from the CorA-XML reference corpora:
  ReF (Referenzkorpus Fruehneuhochdeutsch v1.0.2; language German) and
  ReN (Referenzkorpus Mittelniederdeutsch/Niederrheinisch v1.1; language Middle Low German).

Run:  python -I scripts/build/build822_cora.py [ref|ren] [SIG ...]
Counts only: no statistic conditions on a token's position in its line.

REUSE. The PHASE_821 builders build821_ref.py and build821_ren.py are imported UNCHANGED (s822 registers common822 as
common821), so the written form, the unit rule, the split rejoining (a CorA token whose diplomatic segments lie on
different layout lines is joined onto the line where it begins, flag split_end='rejoined') and every exclusion rule
are PHASE_821's (CORPUS_SPEC 2.1, 2.2). This wrapper only (a) selects the candidates from header metadata, (b) extracts
their archive members into PHASE_822's data/raw/, (c) fills the builders' TEXTS tables from the CorA headers, and
(d) sets class 'S' and the S metadata through common822.OVERRIDE.

Candidate rule (declared before any count was computed; header metadata only):
  ReF: subcorpus ref-mlu or ref-rub (ref-up holds TIGER duplicates of ReF.MLU texts and has no CorA header);
       medium 'Handschrift'; genre 'P' (prose); time 14th or 15th c.; reference counted by manuscript ('Hs.: ...');
       not a PHASE_821 decisive-panel work (F069, F002, F024).
  ReN: medium 'Handschrift'; genre 'P'; time 14th or 15th c.; not a PHASE_821 decisive-panel work (Hartebok,
       Spieghel der leyen, Veckinchusen letters).
  Split marking (both corpora, documentation): complete. ReF Dokumentation: '(=)' "nicht sichtbar realisierte Trennung
  am Zeilenende", '=' "sichtbar realisierte Trennung"; every split is a token with diplomatic segments on two lines.
  ReN Transkriptionshandbuch par. 18 and 20.1: scribal '-'/'=' transcribed; unmarked breaks joined with '#' in
  pre-editing, "Dies gilt auch am Ende einer Zeile".
  Manuscript lines: ReF reference by manuscript leaf and line; ReN "zeilengetreu" (Handbuch par. 9). A ReN text whose
  layout averages more than 60 tokens per layout line has no usable line information (PHASE_821 MANIFEST) and fails
  'manuscript_lines' (counted from the layout element counts, before the build).
"""
import re
import sys
import tarfile
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s822 as S  # noqa: E402

C = S.C
REF = S.builder('build821_ref')
REN = S.builder('build821_ren')

REF_TAR = C.SCOUT / 'ref' / 'ReF-v1.0.2.tar.gz'
REF_RAW = C.RAW / 'ref'
REN_ZIP = C.SCOUT / 'ren' / 'CorAXML_1.1.zip'
REN_RAW = C.RAW / 'ren'
REF_PANEL = {'F069', 'F002', 'F024'}
REN_PANEL = {'Hartebok', 'Sp._Leyen_Ms_1444', 'Hild._Veck._Briefe'}
MEMBER_RE = re.compile(r'^\./ReF-v1\.0\.2/(ref-mlu|ref-rub)/(F\d{3})\.xml$')
HDR_RE = re.compile(rb'<header>(.*?)</header>', re.S)
NAME_RE = re.compile(rb'<cora-header[^>]*\bname="([^"]*)"')

REF_MARKING = ('complete (CorA token segments on two layout lines; ReF pre-editing (=) unmarked by the scribe, = scribal '
               'hyphen; Dokumentation II.2.9)')
REN_MARKING = ('complete (CorA token segments on two layout lines; scribal -/= transcribed, unmarked breaks joined with # '
               '"auch am Ende einer Zeile", Transkriptionshandbuch 18, 20.1)')
# S1 layout failures found at build (layout inspection of texts reaching the S selection: corpus classification,
# header notes, the built line-length profile and one sample page; no line-position statistic). Recorded here so the
# rule is applied in the build, not after the selection.
REF_S1_FAIL = {
    'F008': ('catechetical compilation ("Zusammenstellung aller moeglichen Artikel", header): enumerations written one '
             'item per line (e.g. 129v, the twelve months one per line) mixed with run-on prose; not run-on prose '
             'layout'),
}
REN_S1_FAIL = {
    'Redent._Osp.': ('Easter play in rhymed verse (ReN genre P notwithstanding): 0 marked splits in 1,034 lines at 12.2 '
                     'tokens per line, consistent with verse pairs per line (line-unit), not run-on prose'),
    'Brandenb._Osp.': ('Easter play in rhymed verse: 0 marked splits in 641 lines at 5.4 tokens per line, consistent '
                       'with one verse per line (line-unit); also transcribed from an edition\'s diplomatic text '
                       'without images, Latin abbreviations silently expanded (header notes)'),
}
REN_ABBR_FAIL = {'Brandenb._Osp.'}
# one witness per work: ReN works transmitted in more than one ReN text (file stem prefix -> work key)
REN_WORKS = {'Buschm._Mirakel': 'buschmann_mirakel', 'Brem._StR': 'bremer_stadtrecht', 'Brem._Ssp.': 'sachsenspiegel',
             'Oldb._Ssp.': 'sachsenspiegel', 'Brs._Ssp.': 'sachsenspiegel', 'Ssp._Berlin': 'sachsenspiegel',
             'Lüb._Recht': 'luebisches_recht', 'Schwer._Stb.': 'schweriner_stadtbuch',
             'Nr._MoralB.': 'nederrijns_moraalboek', 'Brs._Ält._DegB': 'braunschweig_degedingbuch'}


def header_of(data):
    """CorA header (key: value lines) from the first bytes of a member; the same parsing as cora821.header_dict."""
    m = HDR_RE.search(data)
    out = {}
    if not m:
        return out
    key = None
    for line in m.group(1).decode('utf-8', 'replace').split('\n'):
        mm = re.match(r'^([A-Za-z_\-]+)\s*:(.*)$', line)
        if mm:
            key = mm.group(1).strip()
            out[key] = mm.group(2).strip()
        elif key:
            out[key] += '\n' + line
    n = NAME_RE.search(data)
    out['_name'] = n.group(1).decode('utf-8', 'replace') if n else ''
    return out


def century_ok(t):
    return bool(re.match(r'^\s*1[45]\b', t or '')) or bool(re.match(r'^\s*1[45][,/]', t or ''))


def genre_class(text_type, title, topic=''):
    tt, ti, to = text_type.upper(), title.lower(), topic.lower()
    if re.search(r'psalm|evangel|bibel|apokalyp|historienbibel', ti):
        return 'scripture'
    if tt.startswith(('KT', 'EB', '6', '7')) or 'religion' in to or re.search(r'predigt|legend|gebet|traktat', ti):
        return 'religious/didactic prose'
    if tt.startswith('CB') or 'chron' in ti or 'alltag' in to:
        return 'documentary'
    if tt.startswith('RG') or 'recht' in to:
        return 'legal/learned compilation'
    if tt.startswith('UN') or 'poesie' in to or tt.startswith('5'):
        return 'literary prose'
    return 'technical'


# ------------------------------------------------------------------------------------------------------------ ReF
def ref_candidates():
    """One streaming pass over the tarball: header-based candidate rule; extract candidates to data/raw/ref/."""
    REF_RAW.mkdir(parents=True, exist_ok=True)
    cands = {}
    with tarfile.open(REF_TAR, 'r|gz') as t:
        for m in t:
            mm = MEMBER_RE.match(m.name)
            if not (m.isfile() and mm):
                continue
            sub, sig = mm.group(1), mm.group(2)
            data = t.extractfile(m).read()
            h = header_of(data[:200000])
            ok = (h.get('medium', '').startswith('Handschrift') and h.get('genre', '') == 'P'
                  and century_ok(h.get('time', '')) and h.get('reference', '').startswith('Hs.')
                  and sig not in REF_PANEL)
            if not ok:
                continue
            out = REF_RAW / f'{sub}__{sig}.xml'
            if not out.exists():
                out.write_bytes(data)
            cands[sig] = h
    return cands


def ref_spec(sig, h):
    title = (h.get('text') or h.get('_name') or sig).replace('\n', ' ').strip()
    lib, shelf = h.get('library', '').strip(), h.get('library-shelfmark', '').strip()
    tid = f'ref_{sig}_{S.slug(title, 24).lower()}'
    return tid, dict(text_id=tid, title=f'{title} ({lib}, {shelf})', cls='S', status='alternate', panel_no=None,
                     alt_rank=None, work='ref_' + S.slug(title, 40).lower(),
                     hand_cluster='ReF:' + S.slug(f'{lib} {shelf}', 60),
                     genre=f"prose ({h.get('text-type', '').strip() or 'n/a'})",
                     genre_class=genre_class(h.get('text-type', ''), title),
                     compilation=False, date=h.get('date', '').strip(), in_period=century_ok(h.get('time', '')),
                     shelfmark=f'{lib}, {shelf}',
                     notes=(f"ReF {sig}; time {h.get('time', '')}; extent {h.get('extent', '')[:200]}; transcription "
                            f"notes: {h.get('notes-transcription', '')[:300]}"))


def run_ref(only=None):
    cands = ref_candidates()
    print(f'ReF candidates: {len(cands)}')
    REF.RAW = REF_RAW
    for sig in sorted(cands):
        if only and sig not in only:
            continue
        tid, spec = ref_spec(sig, cands[sig])
        REF.TEXTS[sig] = spec
        incl = dict(REF.INCL_ALL)
        s1 = REF_S1_FAIL.get(sig)
        sm = S.s_meta(tid, layout=('prose (ReF genre P), run-on' if s1 is None else 'FAIL: ' + s1),
                      layout_ok=s1 is None, marking=REF_MARKING, marking_ok=True, inclusion=incl)
        C.OVERRIDE[tid] = {'cls': 'S', 'meta': sm,
                           'build': {'script': S.script_note('build822_cora.py', 'build821_ref.py')}}
        REF.build(sig)


# ------------------------------------------------------------------------------------------------------------ ReN
def ren_candidates():
    REN_RAW.mkdir(parents=True, exist_ok=True)
    cands = {}
    with zipfile.ZipFile(REN_ZIP) as z:
        for n in z.namelist():
            mm = re.match(r'^CorAXML_1\.1/(ReN_(?:anno|trans)_2021-01-06)/([^/]+)\.xml$', n)
            if not mm:
                continue
            key = mm.group(2)
            data = z.read(n)
            h = header_of(data[:200000])
            ok = (h.get('medium', '').startswith('Handschrift') and h.get('genre', '') == 'P'
                  and century_ok(h.get('time', '')) and key not in REN_PANEL)
            if not ok:
                continue
            member = f'{mm.group(1)}/{key}.xml'
            out = REN_RAW / member.replace('/', '__')
            if not out.exists():
                out.write_bytes(data)
            h['_member'] = member
            h['_layout_lines'] = data.count(b'<line ')
            h['_tokens'] = data.count(b'<token ')
            h['_latin_placeholders'] = data.count('$Lateinische Passage$'.encode('utf-8'))
            cands[key] = h
    return cands


def ren_work(key, title):
    for pre, w in REN_WORKS.items():
        if key.startswith(pre):
            return w
    return 'ren_' + S.slug(title, 40).lower()


def ren_spec(key, h):
    title = (h.get('text_ReN') or h.get('_name') or key).replace('\n', ' ').strip()
    lib, shelf = h.get('library', '').strip(), h.get('library-shelfmark', '').strip()
    tid = f'ren_{S.slug(key, 30).lower()}'
    return tid, dict(member=h['_member'], text_id=tid, title=f'{title} ({lib}, {shelf})', cls='S', status='alternate',
                     panel_no=None, alt_rank=None, work=ren_work(key, title),
                     hand_cluster='ReN:' + S.slug(f'{lib} {re.split(r",? ?(fol|Bl)[.]", shelf)[0]}', 60),
                     genre=f"prose ({h.get('text-type', '').strip() or h.get('topic', '').strip() or 'n/a'})",
                     genre_class=genre_class(h.get('text-type', ''), title, h.get('topic', '')),
                     compilation=False, date=h.get('date_ReN', '').strip(), in_period=century_ok(h.get('time', '')),
                     shelfmark=f'{lib}, {shelf}',
                     notes=(f"ReN {key}; time {h.get('time', '')}; hands: {h.get('hands', '')[:200]}; transcription "
                            f"notes: {h.get('notes_transcription', '')[:400]}; layout "
                            f"{h['_tokens']} tokens / {h['_layout_lines']} layout lines"))


def run_ren(only=None):
    cands = ren_candidates()
    print(f'ReN candidates: {len(cands)}')
    REN.RAW = REN_RAW
    for key in sorted(cands):
        if only and key not in only:
            continue
        h = cands[key]
        tid, spec = ren_spec(key, h)
        REN.TEXTS[key] = spec
        tpl = h['_tokens'] / max(1, h['_layout_lines'])
        incl = dict(REN.INCL_ALL, manuscript_lines=tpl <= 60, abbr_unexpanded_or_marked=key not in REN_ABBR_FAIL)
        s1 = REN_S1_FAIL.get(key)
        sm = S.s_meta(tid, layout=('prose (ReN genre P), run-on' if s1 is None else 'FAIL: ' + s1),
                      layout_ok=s1 is None, marking=REN_MARKING, marking_ok=True, inclusion=incl,
                      extra_notes=('; '.join(x for x in (
                          '' if tpl <= 60 else f'no usable line information ({tpl:.0f} tokens per layout line)',
                          '' if not h['_latin_placeholders'] else
                          (f"{h['_latin_placeholders']} '$Lateinische Passage$' placeholder(s): a Latin passage not "
                           "transcribed; the PHASE_821 rule drops the placeholder silently, so the line holding it "
                           "may lack tokens (known problem)")) if x)))
        C.OVERRIDE[tid] = {'cls': 'S', 'meta': sm,
                           'build': {'script': S.script_note('build822_cora.py', 'build821_ren.py')}}
        REN.build(key)


if __name__ == '__main__':
    which = sys.argv[1] if len(sys.argv) > 1 else 'all'
    only = set(sys.argv[2:]) or None
    if which in ('ref', 'all'):
        run_ref(only)
    if which in ('ren', 'all'):
        run_ren(only)
