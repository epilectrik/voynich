# -*- coding: utf-8 -*-
"""PHASE_800 corpus builder: Acta facultatis medicae universitatis Vindobonensis I-III (RECORDS, la).

Source: sources/vienna_medical_faculty/acta_facultatis_medicae_1436_1501.txt (Google Books OCR of Schrauf's
edition, vols I 1894, II 1899, III 1904, bound in one scan). Despite the file name it holds all three volumes.
Output: external/phase800_corpora/_clean/acta_facultatis_medicae.json (git-ignored; research_only).

Two levels (CORPUS_SPEC v2): entries = meetings / dated items; group = the dean's term (editor's semester bracket).
Run from the repository root:  python -I phases/PHASE_800_ENTRY_ORGANIZATION_GENRE/scripts/corpus/build_acta_facultatis_medicae.py [--debug]
Regex and logic only; no source text is quoted here beyond short anchors.
"""
import difflib
import json
import re
import sys

SRC = 'sources/vienna_medical_faculty/acta_facultatis_medicae_1436_1501.txt'
OUT = 'external/phase800_corpora/_clean/acta_facultatis_medicae.json'
DEBUG = '--debug' in sys.argv

# ---------------------------------------------------------------- anchors (region cuts)
VOL_TITLE = re.compile(r'^\s*ACTA\s+FACVLTATIS\s+MEDICAE\.?\s*$')
VOL1_END = re.compile(r'^\s*\[Appendix\.\]')                  # vol I: appended contract, then registers
VOL2_END = re.compile(r'^\s*\.\s+\.\s+\.\s+A\S*\s+domino')     # vol II: back-leaf notes (Fol. 141) follow
VOL3_END = re.compile(r'Rotula\s+domin')                        # vol III: roll of doctors, then lists, Anhang
REG_START = re.compile(r'^\s*Regist\w*\s+domin\w*\s+do\w*')      # vol II: registers inside the book, to next bracket

# editor's semester bracket, e.g. "[1452 n.]" (OCR-damaged: "[1418 n.J", "[IBOO I.]", "[14:92 n.]", "[1603 L]")
LABEL = re.compile(r'^\s*(?:F\S{0,3}\.?\s*\S{1,6}\s+)?\[\s*([1lI][\dlIBOSd:]{3,4})\s+([IiLlnNuUTt1!•J|][^\]\n]{0,16})'
                   r'(?:\]|J|j|\))?\S{0,3}\s*(?:Fol\.?.*)?$')

# ---------------------------------------------------------------- line-level apparatus
FOOT_START = re.compile(r'^\s*(?:(?:[\^*\'"`»«■•°>!,.’‘]{1,2}|1|[a-z])\s?[)};]\s*\S|'   # '2)', '3)' start text lists
                        r'\S{0,3}\s*(?:Im\s+Orig|Vgl\.|Am\s+(?:unteren\s+|oberen\s+)?Rande|Von\s+(?:anderer|späterer)\s+Hand|'
                        r'Hand\s+de\S|Ursprünglich|Getilgt|Nachgetragen|Eigenhändig|Undeutlich)(?=\W|$))')  # German apparatus
FOL = re.compile(r"(?:\b(?:Fol|Foi|Fo1|FoI|Pol|FoL|Fd)\b|J'ol)\s{0,3}\.?\s{0,3}[0-9IlOoUSQi]{1,4}\S{0,5}(?:\s{1,3}[abt*»<>^']{1,2}(?=\s|$))?(?:\s+bis\s+\S+(?:\s{1,3}\S{1,2}(?=\s|$))?)?")
FOL_GARBLED = re.compile(r'\bFol[.\-*]{0,2}\s{0,3}\S{1,3}(?=\s|$)|\bFoL\S{0,5}|\bfo1\.\S{0,6}')  # 'Fol. s*', 'FoLUl*', 'fo1.i47i)'
MONTH_DE = (r'(?:Jan|Jän|Jau|Febr|Feb|Fehr|März|Marz|Mär|Mftrz|Apr|April|Äpr|Mai|Juni|Jnni|Jani|Juli|Jnli|Jali|'
            r'Aug|Ang|Sept|Sep|Oct|Oet|Okt|Nov|NoY|Noy|Not|Nor|Dec|Dee|Dez|Mal|juni|jani|juli|jnni)')  # editor's
# German margin dates in their OCR forms
MDATE = re.compile(r'(?<![\w.])[\dilISTO]{1,2}\s{0,3}[.,]\s{0,4}' + MONTH_DE + r'\b\.?')
YEARTOK = r'[1liI][3456][\dOoIlS]{2}'
YEAR_START = re.compile(r'^\s*' + YEARTOK + r'(?:\s{3,}|\s+(?=[A-Z]))')
YEAR_END_WIDE = re.compile(r'\s{3,}' + YEARTOK + r'\s*$')
YEAR_END_AFTER = re.compile(r'(?<=[-.,;:])\s+' + YEARTOK + r'\s*$')
FNREF = re.compile(r'(?<=[\w.,;:)\]])[\^*\'"»«■•°>!’‘]{1,3}\)')
CARET_TOKEN = re.compile(r'(?:(?<=\s)|^)\S*\^\S*(?=\s|$)')
OCR_YEAR_JUNK = re.compile(r'(?<!\S)(?=(?:\S*\d){2})(?=\S*[ilIUSO)!|])[\dilIUSO)!|]{3,5}(?!\S)')  # 'U03', 'i3i)9'
EDIT_INS = re.compile(r'\[[^\[\]\n]{0,60}\]')
BROKEN_INS = re.compile(r'^\s*\[[^\]\n]{0,40}$')
TEXT_ANNO = re.compile(r'\b(?:anno|Anno|domini|Domini|salutis|Christi|hec|etc\.?|millesimo)\s*$')

ABBR_END = re.compile(r'(?:^|\s)(?:Mag|Magr|D|Dr|Doct|den|flor|sol|gross|lib|libr|tal|Ung|Ungar|Ren|cruc|crucif|'
                      r'S|St|fol|Fol|etc|Item|[A-Z])\.$')
WORD = re.compile(r'[^\W\d_]+|\d+', re.U)
LETTERS = re.compile(r'[^\W\d_]', re.U)


HEAD_SHAPE = re.compile(r'^(?:[^\sA▲]\S{0,2}\s+)?[A-Z▲^(][^\s)]{1,4}\s+\S{1,14}\s+\S{3,11}(?:\s+\S{1,4}){0,3}$')


def head_ratio(s):
    toks = s.split()
    if toks and len(toks[0]) <= 3 and not toks[0][:1] in 'A▲Ä':   # page number, OCR-damaged
        toks = toks[1:]
    if len(toks) < 2:
        return 0.0
    cand = re.sub(r'[^a-z]', '', ''.join(toks[:3]).lower())
    return max(difflib.SequenceMatcher(None, cand, t).ratio()
               for t in ('actafacmedicae', 'actafacultatismedicae', 'actahcmedicae'))


def running_heads(raw):
    """Flags for running-head lines ('Acta fac. medicae II. 59' in many OCR forms). A line is a head if it is
    close to the head text, or if it is isolated between blank lines, has the head's shape and is fairly close."""
    flags = [False] * len(raw)
    for i, l in enumerate(raw):
        s = l.strip()
        if not s or len(s) > 46 or FOOT_START.match(l):
            continue
        r = head_ratio(s)
        iso = (i == 0 or not raw[i - 1].strip()) and (i + 1 >= len(raw) or not raw[i + 1].strip())
        if r >= 0.62 or (iso and HEAD_SHAPE.match(s) and r >= 0.38):
            flags[i] = True
            continue
        # badly read head: isolated, a page number at one end and the volume numeral at the other
        toks = s.split()
        if iso and len(s) <= 40 and 3 <= len(toks) <= 6 and (
                (re.fullmatch(r'\d{1,3}', toks[0]) and re.fullmatch(r'[IlLHUuTtmnMOD]{1,4}[.,]?', toks[-1])) or
                (re.fullmatch(r'\d{1,3}', toks[-1]) and re.fullmatch(r'[IlLHUuTtmnMOD]{1,4}[.,]?', toks[-2]))):
            flags[i] = True
    return flags


HEAD_RELAX = re.compile(r'^(?:\S{1,6}\s+){0,2}[A▲Ä]\S{1,4}\s+\S{1,14}\s+\S{2,11}(?:\s+\S{1,4}){0,3}$')
HEAD_LOOSE = re.compile(r'^(?:\S{1,6}\s+){0,2}\S{3,5}\s+\S{1,14}\s+\S{2,11}(?:\s+\S{1,4}){0,3}$')
ROMANISH = re.compile(r'^[IlLHUuTtmnMODü\d][IlLHUuTtmnMODü\d.,\-»\'&]{0,4}$')


def _ends_roman(s):
    toks = s.split()
    return bool(ROMANISH.match(toks[-1]) or (len(toks) > 1 and ROMANISH.match(toks[-2])))


def relaxed_head(raw, i, loose=False):
    """Used only inside a footnote zone, where the next page's head is due: a short line after a blank line,
    with an A-word among its first three tokens (any short word if loose) and a volume numeral or page
    number at its end."""
    s = raw[i].strip()
    if not s or len(s) > 50 or FOOT_START.match(raw[i]) or (i > 0 and raw[i - 1].strip()):
        return False
    rx = HEAD_LOOSE if loose else HEAD_RELAX
    return bool(rx.match(s) and _ends_roman(s))


def clean_line(raw, prev_clean):
    s = raw.replace('\t', ' ')
    s = FOL.sub('   ', s)
    s = MDATE.sub('   ', s)
    if YEAR_START.match(s) and not TEXT_ANNO.search(prev_clean or ''):
        s = YEAR_START.sub('', s, count=1)
    s = YEAR_END_WIDE.sub('', s)
    s = YEAR_END_AFTER.sub('', s)
    s = FNREF.sub('', s)
    # caret tokens: OCR of margin notes or superscripts; drop if they carry < 3 letters, else drop the carets
    s = CARET_TOKEN.sub(lambda m: '' if len(LETTERS.findall(m.group(0))) < 3 else m.group(0).replace('^', ''), s)
    s = OCR_YEAR_JUNK.sub(' ', s)
    s = EDIT_INS.sub('', s)
    if BROKEN_INS.match(s):
        s = ''
    s = FOL_GARBLED.sub('   ', s)
    s = re.sub(r'\((?:!|sic!?|sie!?|sio!?)\)', '', s)   # editor's '(!)', '(sic)'
    s = re.sub(r'[■•»«♦]', '', s)
    s = re.sub(r'\s+', ' ', s).strip()
    # a word broken by the line-end hyphen with a margin note printed after it ('per- [Fol. 5a] ceptioni')
    s = re.sub(r'(\w)-\s+(?=[a-zäöü])', r'\1', s)
    if len(LETTERS.findall(s)) < 2:
        return ''
    return s


def norm_label(y, h):
    y = y.replace('l', '1').replace('I', '1').replace('B', '5').replace('O', '0').replace('S', '5').replace(':', '')
    y = y.replace('d', '3')
    h = h.strip()
    parts = re.split(r',\s*', h)
    halves = []
    for p in parts:
        p = p.strip()
        if not p:
            continue
        if re.match(r'1[3-6]\d\d', p):  # "[1444 n., 1445 I.]"
            halves.append(re.sub(r'\W', '', p))
            continue
        if re.match(r'(?:n|u|IL|II|TL|Il|lI|H|It|lt|ll|ü|U|Tl)', p):
            halves.append('II')
        else:
            halves.append('I')
    return y, '+'.join(halves) or '?'


CONF = {'8': '396', '3': '85', '6': '58', '5': '683', '0': '96', '9': '08', '1': '7', '7': '1', '2': '7', '4': '1'}


def fix_years(labels):
    """Correct OCR-misread label years (labels and group ids only; the text is untouched).
    The edition stops at 1558, so a 16xx year is a misread 15xx. Otherwise a year is kept if it lies within
    two years after the previous label; else a one-digit OCR confusion that lands there is used; else the raw
    year is kept when it is later than the previous one (real gaps, late-entered semesters)."""
    out = []
    for i, (y, h) in enumerate(labels):
        if not (y.isdigit() and len(y) == 4):
            out.append((out[-1][0] if out else 0, h))
            continue
        if y[1] == '6':
            y = y[0] + '5' + y[2:]
        yi = int(y)
        p = out[-1][0] if out else None
        if p is not None and not (p <= yi <= p + 2):
            cands = []
            for k in (1, 2, 3):                      # one misread digit
                for c in CONF.get(y[k], ''):
                    v = int(y[:k] + c + y[k + 1:])
                    if p <= v <= p + 2:
                        cands.append(v)
            if not cands:                            # two misread digits
                for k1, k2 in ((2, 3), (1, 3), (1, 2)):
                    for c1 in CONF.get(y[k1], ''):
                        for c2 in CONF.get(y[k2], ''):
                            yy = list(y)
                            yy[k1], yy[k2] = c1, c2
                            v = int(''.join(yy))
                            if p <= v <= p + 2:
                                cands.append(v)
            if cands:
                yi = min(cands, key=lambda v: abs(v - p))
        out.append((yi, h))
    return out


# ---------------------------------------------------------------- meeting / dated-item detection
DATE_RX = re.compile(
    r'\b(?:die|diem|dies|feria|festum|festo|dominica|vigilia|crastino|profesto|kalend\w*|nonas|idus|ydus|'
    r'octa[uv]a\s+(?:die|sanct\w*|beat\w*|epiph\w*|pasc\w*|pentec\w*|corporis|assump\w*|nati[uv]\w*|omnium)|'
    r'mensis|[lij]anuar\w*|februar\w*|mar[ct]i[ij]?|ap+ril\w*|mai[ij]|[lij]uni[ij]|[lij]uli[ij]|august\w*|septemb\w*|'
    r'octob\w*|no[uv]emb\w*|decemb\w*|quadragesim\w*|pasc\w*|pentecost\w*|ascensionis|epiphani\w*|natiuitat\w*|'
    r'nativitat\w*|purificac\w*|annunciac\w*|assumpc\w*)\b', re.I)
ANNO_RX = re.compile(r'^(?:item\s+)?(?:anno|annoque)\s+(?:domini|christi|salutis|salutifer\w*|nostr\w*|igitur|\d|m\b|m\.|'
                     r'millesimo|eodem|prefato|quo|currente|1)', re.I)
# continuation of the item before: same day / same congregation / 'then' within the first four words, or a
# sentence that opens with a connective (applied to the punctuation-free opening words)
CONT_RX = re.compile(r'^(?:\w+\s+){0,3}?(?:e\w{0,3}\s?dem\s+die|die\s+eadem|eadem\s+die|ipsa\s+die|eodem\s+tempore|'
                     r'eadem\s+hora|ibidem|tunc|(?:in\s+)?(?:eadem|hac|ista|qua|illa|prefata|predicta)\s+congrega)\b|'
                     r'^(?:et|sed|ac|atque|que|qui|quo|quod|cui|cuius|ubi|unde|quare|ideo)\b', re.I)
# an item that starts inside an OCR paragraph (the blank line before it was lost): split there
STRONG_START = re.compile(r'(?<=[.;:])\s+(?=Item\s+(?:\d{1,2}\.\s+die\s+(?:mensis\s+)?[A-Za-z]|die\s+\d{1,2}\.?\s+'
                          r'(?:mensis\s+)?[A-Za-z])|Die\s+\d{1,2}\.?\s+(?:mensis\s+[A-Za-z]|[A-Z])|'
                          r'(?:Prima|Secunda|Tercia|Tertia|Quarta|Quinta|Sexta|Septima|Octaua|'
                          r'Octava|Nona|Decima|Ultima|Altera|Alteram|Primam)\s+(?:\w+\s+)?congregat|Item\s+(?:in\s+)?'
                          r'(?:die|feria|vigilia|crastino|octaua|octava|festo|profesto)\b[^.]{0,80}?\bcongrega\w*\s+'
                          r'(?:fuit|est|erat))')
YEAR_ONLY = re.compile(r'^(?:Item\s+)?Anno\s+(?:domini|Domini)?\s*(?:etc\.\s*)?[\w.,°*]{1,14}[.;:]?\s*$')
# a congregation reported as an event (not a mere mention of 'the congregation')
CONGR_RX = re.compile(r'\bcongrega\w*\s+(?:fuit|est|erat|fuerunt|sunt)\b|\b(?:fuit|erat|est)\s+congrega|'
                      r'\b(?:facta|habita|celebrata|instituta|conuocata|convocata)\s+(?:est\s+|fuit\s+)?congrega|'
                      r'\bcongrega\w*\s+(?:facta|habita|celebrata|instituta|facultate)\b|'
                      r'\bcelebra\w*\s+(?:\w+\s+)?congrega|'
                      r'\b(?:prima|primam|secunda|tercia|tertia|quarta|quinta|sexta|septima|octaua|octava|nona|decima|'
                      r'undecima|duodecima|ultima|altera|alteram)\s+(?:\w+\s+)?congregatio(?:nem)?\b(?!\s+(?:pro|exposui))|'
                      r'\b(?:celebravi|habui|habuimus|celebravimus)\s+(?:\w+\s+)?congregationem|'
                      r'\b(?:conuocat|convocat)\w*\s+(?:fuit|est)', re.I)
CONGR_CONT = re.compile(r'\b(?:eadem|hac|ista|prefata|predicta|qua|illa)\s+congreg', re.I)


def opening(par, n=12):
    return ' '.join(WORD.findall(par)[:n])


def is_dated_start(par):
    op = opening(par)
    if CONT_RX.match(op):
        return False
    if ANNO_RX.match(op):
        return True
    if DATE_RX.search(op):
        # "eodem anno" with no day word is not a date of its own
        return True
    if CONGR_RX.search(op) and not CONGR_CONT.search(op):
        return True
    return False


_ORD = (r'(?:(?:prim|secund|seeund|secnnd|seennd|terci|terti|tercin|quart|quint|sext|septim|octa[uv]|non|decim|'
        r'undecim|duodecim)[un]s|alter)')   # ordinals, with the OCR's n for u
HEAD_LABEL = re.compile(r'(?i)\b(?:' + _ORD + r'\s+de[co]anat\w*|de[co]anat\w*(?:\s+' + _ORD + r')?)\b')
LEAD_JUNK = re.compile(r'^((?:[^\sA-Za-z]*[A-Za-z]{0,3}[^\sA-Za-z]*\s+){1,2}|\d{1,2}\.?\s+\S{2,6}\.?\s+)'
                       r'(?=(?:Item|Anno|Die|In|Eodem|Feria)\b)')   # a misread margin date before the item
INLINE_RUBRIC = re.compile(r'^(.{4,160}?\.)\s+(?=(?:Anno|Anuo|In|Die|Item|Ego|Feria|Eodem)\b)')
NAME_START = re.compile(r'^\(?(?:Mag|Magister|Magistri|Doctor|Doctoris|Dr|D|Domini|Dominus|Decanatus|\w+\s+decanatus)\b')
VERB_RX = re.compile(r'(?i)\b(?:elect\w*|congreg\w*|fuit|est|sunt|percepi|exposui|dedit)\b')


def heading_of(par):
    """Return (label, heading) if a short first paragraph is the term's rubric (dean's name / 'Decanatus ...')."""
    toks = WORD.findall(par)
    if len(toks) > 16 or not (NAME_START.match(par) or HEAD_LABEL.search(par)) or VERB_RX.search(par):
        return None
    m = HEAD_LABEL.search(par)
    label = m.group(0) if m else ''
    head = (par[:m.start()] + ' ' + par[m.end():]) if m else par
    head = re.sub(r'\s+', ' ', head).strip(' .,;:')
    head = re.sub(r'^\((.*)\)$', r'\1', head).strip(' .')
    return label, head


REMOVED = (
    "Google Books notices; the editor's title pages, dedication and German introductions of vols I-III; "
    "vol I: the owner's note and 'Registrum essenciale conclusionum' before the first term, the appended contract "
    "('[Appendix.]') and the book's registers of doctors and bachelors after the acts; vol II: front-leaf formularies "
    "and a certificate before the first term, the book's registers of doctors, bachelors and scholars (Fol. 120 ff., "
    "between the 1490 I and 1496 II terms), the back-leaf notes (Fol. 141 ff.), the Anhang (documents) and the index; "
    "vol III: the list of doctors before the first term, the 'Rotula dominorum doctorum' and later lists after the "
    "acts, the Anhang, index and corrigenda; all footnotes (German apparatus) and footnote marks; running heads "
    "('Acta fac. medicae II. 59') and signature lines; the editor's margin notes (folio marks 'Fol. 25b', German "
    "margin dates '19. Dec.', margin years); the editor's semester brackets '[1452 II.]' (kept only inside group ids); "
    "the editor's square-bracket insertions and '(!)', '(sic)'; OCR double spacing; line-end hyphens joined.")

NOTES = (
    "SCOPE: despite its name the source file holds all three volumes of Schrauf's edition (I 1399-1435, II 1436-1501, "
    "III 1490-1558); all are used, in book order. Vols II and III overlap in dates, not in text: the semesters "
    "1496 II, 1497 I and 1498 II-1501 I were entered in vol II while vol III was in use (editor's note), so no period "
    "is counted twice. The last vol I term (1435 II) continues at the head of vol II; both parts share one group id. "
    "The vol I part of 1435 II is struck through in the manuscript (editor's note) but kept. "
    "TWO LEVELS (spec v2): entries = meetings, i.e. dated items: each item the dean opens with a date of its own "
    "(mostly faculty meetings; also elections, examinations, promotions, inscriptions and dated payments). Paragraphs "
    "without a date of their own (further articles of the same meeting, 'eodem die', 'in eadem congregacione', "
    "connective-led sentences, undated accounts) are subentries of the item before. The dean's election paragraph is an "
    "entry of its own, the first entry of its term. group = the dean's term (the editor's semester bracket), id form "
    "'II-098_1452_II' (volume, running number, year and half from the bracket; bracket years misread by the OCR were "
    "repaired from the order of the semesters and may be off by one in a few places). 296 terms. "
    "break check (meeting): 20/20 correct, seed 805 (final build). break check (term): 20/20 correct, seed 804. "
    "Both levels pass; the meeting level is the primary level. Development history of the meeting check, for the "
    "record: earlier builds scored 18/20 (seed 800), 17/20 (seed 801) and 18/20 (seed 802, one doubtful break counted "
    "wrong); the errors found (same-day continuations, lines of the book's register of scholars, a dean's rubric split "
    "from its item, an accounts paragraph, a connective-led sentence) were fixed by rule, and an intermediate build "
    "scored 20/20 (seed 803). The check measures precision only. Recall: in the ~100 sampled contexts read, about 7 "
    "entries held a second dated item that was not split off (the OCR lost the paragraph break and the item did not "
    "open with a strong date formula), so a minority of entries hold two items. The late reports (from c. 1520, "
    "especially the 1540s-1550s) are narrative and split less consistently; some long entries hold a whole report "
    "(largest 1500 tokens: 1492 I, with an inserted statute on apothecaries). In account lists, dated payments that "
    "begin a paragraph become entries while those inside a paragraph stay in it, so the level is uneven there. "
    "HEADINGS: a dean's rubric heading a term ('Decanatus secundus doctoris ...', 'Mag. Johannes Zeller.') is the heading "
    "of the term's first entry (heading_basis original), with 'Decanatus' and its ordinal in heading_label; rubrics "
    "written into the first sentence stay in the text. Bare dean's-name lines in vol II (c. 1452-1474) are treated as "
    "the scribes' rubrics; the edition does not say whether the editor supplied any of them. A leading 'Item' is moved "
    "to heading_label; the day number after it ('Item 19. die mensis ...') is part of the date and stays in the text. "
    "SUBENTRIES: the edition's paragraphs, recovered from the OCR's blank lines and joined across page breaks unless a "
    "sentence ends and a capital follows; a few paragraphs were split where an item visibly starts inside them "
    "('Item 19. die mensis ...', 'Die 5. ...', 'Secunda congregatio ...'). Round brackets of the edition (words struck "
    "or added in the manuscript) are kept as written. "
    "LANGUAGE: Latin; some entries contain early New High German documents copied into the acts by the deans (ducal "
    "and royal letters, petitions, account lists; e.g. 1421, 1454, 1503-1504, 1513, 1550-1551). Kept as part of the "
    "record. "
    "OCR: Google OCR of the Harvard copy, readable but with many misread letters in names and numerals ('lohannes', "
    "'facnltatis'); a few badly scanned pages are garbled (e.g. 1542, 1552). The editor's margin notes were merged "
    "into the lines by the OCR; folio marks, German margin dates and margin years were removed by pattern, but some "
    "residue remains (stray day numbers, garbled margin tokens). "
    "VALIDATOR WARNs left: 'page/folio marker left' (3 entries) and 'chapter number left' (1) are the scribes' own "
    "citations ('ut supra expressum est fol. 61', 'Galeni cap. VIII'), kept. Marker-like tokens at entry edges are the "
    "numerals of each item's own date line at the start and sums of money at the end ('... 24 den.'), plus 'Item' "
    "inside account lists near entry ends; they are text, not apparatus. "
    "FAMILY: own family (no other edition or translation in the corpus). LICENCE: research_only because the text is "
    "Google Books OCR (usage guidelines ask for non-commercial use); the edition itself (1894-1904) is public domain.")


# ---------------------------------------------------------------- main
def main():
    raw = open(SRC, encoding='utf-8').read().replace('\r\n', '\n').split('\n')
    titles = [i for i, l in enumerate(raw) if VOL_TITLE.match(l)]
    # titles: vol I 'ACTA FACVLTATIS MEDICAE.' then vol II, vol III (the half-titles are spaced differently)
    assert len(titles) >= 3, titles
    v1s, v2s, v3s = titles[0], titles[1], titles[2]

    def first_label(a, b):
        for i in range(a, b):
            if LABEL.match(raw[i]):
                return i
        raise SystemExit('no label')

    def first_match(rx, a, b):
        for i in range(a, b):
            if rx.search(raw[i]):
                return i
        raise SystemExit(f'anchor not found {rx.pattern}')

    v1a = first_label(v1s, v2s)
    v1b = first_match(VOL1_END, v1a, v2s)
    v2a = first_label(v2s, v3s)
    v2b = first_match(VOL2_END, v2a, v3s)
    v3a = first_label(v3s, len(raw))
    v3b = first_match(VOL3_END, v3a, len(raw))
    regions = [('I', v1a, v1b), ('II', v2a, v2b), ('III', v3a, v3b)]
    heads = running_heads(raw)
    if DEBUG:
        print('regions (1-based):', [(v, a + 1, b + 1) for v, a, b in regions])

    # ---- pass 1: per region, a stream of blocks: ('LABEL', y, h) | ('BLOCK', [lines]) | ('PAGE',)
    stream = []
    nheads = {}
    foot_zones = []
    gap_ends = []
    reg_cuts = []
    for vol, a, b in regions:
        stream.append(('VOL', vol))
        in_register = False
        in_foot = False
        foot_start = None
        block = []
        prev_blank = True
        prev_clean = ''
        nheads[vol] = 0
        for i in range(a, b):
            l = raw[i]
            # a footnote zone also ends after two blank lines followed by a line that is not a footnote
            # (the next page's head was lost in the OCR); a head-like line there is dropped as the head
            gap2 = in_foot and i >= 2 and not raw[i - 1].strip() and not raw[i - 2].strip() and l.strip() \
                and not FOOT_START.match(l)
            if heads[i] or (in_foot and relaxed_head(raw, i)) or (gap2 and relaxed_head(raw, i, loose=True)):
                if in_foot:
                    foot_zones.append((foot_start + 1, i - foot_start))
                in_foot = False
                if block:
                    stream.append(('BLOCK', block))
                    block = []
                stream.append(('PAGE',))
                nheads[vol] += 1
                prev_blank = True
                continue
            if in_foot and not (LABEL.match(l) and len(l.strip()) < 40) and not gap2:
                continue
            if in_foot:   # a semester bracket or a two-line gap ends a footnote zone whose head was lost
                foot_zones.append((foot_start + 1, i - foot_start))
                in_foot = False
                gap_ends.append(i + 1)
                if block:
                    stream.append(('BLOCK', block))
                    block = []
                stream.append(('PAGE',))
            if not l.strip():
                if block:
                    stream.append(('BLOCK', block))
                    block = []
                prev_blank = True
                continue
            if prev_blank and FOOT_START.match(l):
                in_foot = True
                foot_start = i
                if block:
                    stream.append(('BLOCK', block))
                    block = []
                continue
            m = LABEL.match(l)
            if m and len(l.strip()) < 40:
                if block:
                    stream.append(('BLOCK', block))
                    block = []
                y, h = norm_label(m.group(1), m.group(2))
                stream.append(('LABEL', y, h, vol, i + 1))
                prev_blank = True
                in_register = False
                continue
            if REG_START.match(l):        # the book's registers of doctors, bachelors and scholars (vol II)
                in_register = True
                reg_cuts.append(i + 1)
            if in_register:
                continue
            prev_blank = False
            c = clean_line(l, prev_clean)
            if c:
                block.append(c)
                prev_clean = c
        if block:
            stream.append(('BLOCK', block))
        if in_foot:
            foot_zones.append((foot_start + 1, b - foot_start))
    if DEBUG:
        print('running heads per volume:', nheads)
        long_f = [z for z in foot_zones if z[1] > 45]
        print('footnote zones:', len(foot_zones), 'longest:', sorted(foot_zones, key=lambda z: -z[1])[:8])
        print('footnote zones > 45 lines:', long_f)
        print('zones ended by a gap or bracket (line of next text):', gap_ends)
        print('register cuts start at lines:', reg_cuts)

    # ---- pass 2: join lines into paragraphs (hyphenation; OCR blank lines inside sentences)
    def join_lines(lines):
        out = ''
        for ln in lines:
            if not out:
                out = ln
            elif re.search(r'\w[-¬]$', out):
                out = out[:-1] + ln
            else:
                out = out + ' ' + ln
        return out

    terms = []   # list of dicts: label, vol, line, paragraphs
    cur = None
    for item in stream:
        if item[0] == 'VOL':
            continue
        if item[0] == 'LABEL':
            _, y, h, vol, ln = item
            cur = {'y': y, 'h': h, 'vol': vol, 'line': ln, 'pars': []}
            terms.append(cur)
            continue
        if item[0] == 'PAGE' or cur is None:
            continue
        text = join_lines(item[1])
        if not text:
            continue
        if cur['pars']:
            prev = cur['pars'][-1]
            ends = re.search(r'[.!?:]["\'’)]*$', prev) and (
                not ABBR_END.search(prev) or re.match(r'(?:Item|Anno|Die|Eodem|Feria)\b', text))
            starts = re.match(r'["„(]?(?:[A-ZÄÖÜ]|\d{1,3}\.\s+[A-Z])', text)
            if re.search(r'\w[-¬]$', prev):
                cur['pars'][-1] = prev[:-1] + text
                continue
            if not (ends and starts):
                cur['pars'][-1] = prev + ' ' + text
                continue
        cur['pars'].append(text)

    # ---- merge: vol II opens with the continuation of the last vol I term (1435 II; editor's note)
    for k in range(1, len(terms)):
        if terms[k]['vol'] == 'II' and terms[k - 1]['vol'] == 'I':
            terms[k]['continues'] = True
            break

    # ---- labels: fix OCR-misread years per volume (labels only)
    for vol in ('I', 'II', 'III'):
        idx = [k for k, t in enumerate(terms) if t['vol'] == vol]
        fixed = fix_years([(t['y'], t['h']) for t in (terms[k] for k in idx)])
        for k, (yy, hh) in zip(idx, fixed):
            terms[k]['yfix'] = yy

    # ---- entries
    entries = []
    gid = None
    n_term = 0
    term_ids = []
    for t in terms:
        if not t.get('continues'):
            n_term += 1
            gid = f"{t['vol']}-{n_term:03d}_{t['yfix']}_{t['h']}"
        term_ids.append(gid)
        # margin residue in front of an item's first word ('28. Item 28. die ...', '5 Nor Item ...')
        pars = [LEAD_JUNK.sub('', x) for p in t['pars'] for x in STRONG_START.split(p) if x.strip()]
        # a bare year line ('Anno domini 1419.') is the scribe's year rubric: join it to the item that follows
        k = 0
        while k < len(pars) - 1:
            if YEAR_ONLY.match(pars[k]):
                pars[k:k + 2] = [pars[k] + ' ' + pars[k + 1]]
            else:
                k += 1
        head_label, head, verse, hbasis = '', '', '', 'none'
        # a dean's-name rubric printed on the first line of the first paragraph: split it off
        if pars and not t.get('continues'):
            m = INLINE_RUBRIC.match(pars[0])
            if m and heading_of(m.group(1)):
                pars[0:1] = [m.group(1), pars[0][m.end():]]
        if pars and len(WORD.findall(pars[0])) <= 3 and pars[0].upper() == pars[0] and len(pars) > 1:
            verse = pars.pop(0)
        if pars:
            ho = heading_of(pars[0])
            if ho and len(pars) > 1:
                head_label, head = ho
                hbasis = 'original'
                pars.pop(0)
        if not pars:
            continue
        cur_e = None
        for j, p in enumerate(pars):
            new = (j == 0 and not t.get('continues')) or is_dated_start(p) or (j == 0 and t.get('continues'))
            if new or cur_e is None:
                lab = ''
                m = re.match(r'(Item)\b[\s,]*', p)
                if m:
                    lab = m.group(1)
                    p = p[m.end():]
                att = bool(is_dated_start(pars[j]) or (j == 0 and (head or re.search(r'(?i)elect|decan', opening(pars[j], 24)))))
                cur_e = {'heading': '', 'heading_label': lab, 'heading_verse': '', 'group': gid,
                         'heading_basis': 'none', 'break_attested': att, 'subentries': [p],
                         '_src_line': t['line'], '_term_first': j == 0 and not t.get('continues')}
                if j == 0 and not t.get('continues'):
                    cur_e['heading'] = head
                    cur_e['heading_basis'] = hbasis if head else 'none'
                    if head_label:
                        cur_e['heading_label'] = (head_label + (' / ' + lab if lab else '')).strip()
                    cur_e['heading_verse'] = verse
                entries.append(cur_e)
            else:
                cur_e['subentries'].append(p)

    # drop empty subentries / entries without words
    final = []
    for e in entries:
        e['subentries'] = [s.strip() for s in e['subentries'] if WORD.search(s)]
        if e['subentries']:
            final.append(e)
    for k, e in enumerate(final, 1):
        e['id'] = f'e{k:04d}'

    if DEBUG:
        print('terms (label lines):', len(terms), 'groups:', len(set(term_ids)), 'entries:', len(final))
        print('labels:', ' '.join(f"{t['vol']}:{t['yfix']}{t['h']}" + ('*' if str(t['yfix']) != t['y'] else '') for t in terms))
        dbg = [{k: v for k, v in e.items()} for e in final]
        json.dump(dbg, open(OUT.replace('.json', '_debug.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    for e in final:
        e.pop('_src_line', None)
        e.pop('_term_first', None)
    order = ['id', 'heading', 'heading_label', 'heading_verse', 'group', 'heading_basis', 'break_attested', 'subentries']
    final = [{k: e[k] for k in order} for e in final]

    doc = {
        'work_id': 'acta_facultatis_medicae',
        'family_id': 'acta_facultatis_medicae',
        'title': 'Acta facultatis medicae universitatis Vindobonensis I-III (dean\'s minutes, 1399-1558)',
        'author': 'Deans of the Vienna medical faculty (ed. Karl Schrauf, Wien 1894, 1899, 1904)',
        'language': 'la',
        'date': '1399-1558',
        'genre': 'RECORDS',
        'genre_basis': 'institutional minutes: the deans\' acts of a university faculty, one report per semester '
                       'term, made of dated items (meetings, elections, promotions, accounts)',
        'source': SRC + '  (Google Books OCR of the Harvard copy of Schrauf\'s edition, archive.org '
                        'actafacultatism00fakugoog; all three volumes are in the file)',
        'licence_class': 'research_only',
        'entry_level': 'meeting (dated item); group = dean\'s term',
        'break_basis': 'author',
        'subentry_basis': 'editor',
        'entries': final,
        'removed': REMOVED,
        'notes': NOTES,
    }
    json.dump(doc, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('wrote', OUT, len(final), 'entries,', len(set(term_ids)), 'terms')


if __name__ == '__main__':
    main()
