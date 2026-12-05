# -*- coding: utf-8 -*-
"""PHASE_800 corpus builder: Johannes Tichtel, diary (Tagebuch) 1477-1494, Latin, RECORDS.

Source: sources/tichtel/tichtel_diary_1477_1495.txt (archive.org DjVu OCR of Karajan's edition,
        Fontes rerum Austriacarum I/1, Vienna 1855; public domain).
Run:    python -I build_tichtel_diary.py [--debug DIR]
Output: external/phase800_corpora/_clean/tichtel_diary.json

Two levels (CORPUS_SPEC v2): entries = diary days (dated records); group = the diarist's own year (annus
doctoratus, 16 Dec - 15 Dec, which he closes and opens in the text), labelled by the calendar year holding most
of it. Write the by-eye break-check sample with --debug DIR (DIR/breakcheck.txt; seed 800).

Cleaning (regex, on the diary part only, edition pp. 1-61; Karajan's introduction and postscript are cut):
- page heads ('6  1477  et  i478.', '1484.  27'), signature lines, stray page numbers, Karajan's year marks;
- footnote blocks (a line opening with a footnote mark '*)', '1)', "')", '^)' ... up to the next page head)
  and footnote reference marks in the text;
- Karajan's margin dates (German month abbreviations, at the line end on rectos and the line start on versos,
  or dumped by the OCR as a column of short lines); kept aside for heading_label and checks only;
- Karajan's parenthesised notes and supplied letters '( ... )'; manuscript page marks '(Pag. N.)';
  square brackets (text supplied from Rauch's copy) are dropped but their words are kept;
- line-end hyphens joined.
Long s read as f by the OCR is repaired only in a closed list of certain forms (FIX_F); the rest stays.

Segmentation (the diarist writes everything in one run; 'Item' and his own dates are the item markers):
- a record unit starts at 'Item' (the diarist's marker) or at a sentence start (Karajan's punctuation);
- a unit opens a new day if it carries the diarist's own date near its start (DATE_RX, FEAST_RX); same-day
  phrases ('eo die', 'eodem die', 'quo die', 'hodie' ...) do not open a new day;
- units that do not open a day join the current day; within a day each 'Item' starts a new subentry.
The 'Item' that opens a day goes to heading_label, with Karajan's margin date of that line in brackets.
Group: a closing tally ('usque ad 16 diem decembris', 'usque ad finem anni') or closing statement ('finitus est
annus') ends a year; an opening ('Incipit ... annus', 'a 16 die decembris', 'initium ... anni') starts one.
"""
import json
import os
import random
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
SRC = os.path.join(ROOT, 'sources', 'tichtel', 'tichtel_diary_1477_1495.txt')
OUT = os.path.join(ROOT, 'external', 'phase800_corpora', '_clean', 'tichtel_diary.json')
SEED = 800

# ---------------------------------------------------------------- line furniture
YEAR = r'[1iIlU]\s{0,2}[4]?[0-9SsOoiIlB]{2,3}'
HEAD = re.compile(r'^(?:\S{1,3}\s+)?' + YEAR + r'\.?(?:\s+et\s+[1iIl]\s{0,2}4[0-9SsOoiIl]{2}\.?)?(?:\s+[\S]{1,5}){0,2}$')
HEAD2 = re.compile(r'^(?:\S{1,3}\s+)?\S*[1iIl]4[0-9SsOoiIl]{2}\S*\s*et\s*\S*[1iIl]4[0-9SsOoiIl]{2}\S*(?:\s+\S{1,5})?$|'
                   r'^(?:\S{1,3}\s+)?[1iIl]4[0-9SsOoiIl]{2}et[1iIl]4[0-9SsOoiIl]{2}\.?$|^\d{1,2}\s+148\w*et\w*\.?$')
SIGN = re.compile(r'^\S*nte\S*\.?\s+VIII\b|^\d{1,2}\s*[»\*]$|^[A-Z]$|^im\.\s+\d+$')
FNSTART = re.compile(r'''^(?:\*|[0-9]|i|'|\^|»|!|"|•)\s?[\)\}]\s+\S''')
MON_ABBR = (r'(?:dee|aiig|sep[it]|spt|mait|j[aä]n|jau|jänner|fe[hb]r|fei\.?r|febr|m[aä]r[tz]?|m[aä]rz|inurt|a[pq]r(?:il|ii)?|\.ipr|'
            r'ma[jyi]|m[sa]y|niaj|m:&gt;j|jun|jim|j[uün][il]|jul|aug|«ug|»"?&amp;|sept|oct|nov|dec|«lec|\(lec|üec|'
            r'(?:J|j)an|(?:S|s)ept)')
DAYNUM = r'(?:\d{1,2}[\.,]?\s*et\s*\d{1,2}|[\dIilSsoeuaigzZBß]{1,2})'
MD_END = re.compile(r'(?:^|\s|(?<=\w-))((?:' + DAYNUM + r')[\.,;:\-]{0,2}\s*' + MON_ABBR + r'[\.,]{0,2}|' + MON_ABBR + r'\.|'
                    + YEAR + r'\.?)\s*$')
MD_START = re.compile(r'^\s*((?:' + DAYNUM + r')[\.,;:\-]{0,2}\s*' + MON_ABBR + r'[\.,]{0,2}|' + MON_ABBR + r'\.|'
                      + YEAR + r'\.)\s+(?=\S)')
MD_ALONE = re.compile(r'^(?:' + DAYNUM + r'[\.,]?|' + MON_ABBR + r'[\.,]?|' + DAYNUM + r'[\.,]?\s*' + MON_ABBR
                      + r'[\.,]?)$')
MD_MID = re.compile(r'(?<=\S)(-?)\s+((?:' + DAYNUM + r')[\.,;:\-]{0,2}\s*' + MON_ABBR + r'\.,?'
                    r'(?:\s+(?:' + DAYNUM + r')[\.,;:\-]{0,2}\s*' + MON_ABBR + r'\.,?)?)\s+(?=\S)')
MD_BARE = re.compile(r'(?<=\S)\s+([\dIilSsoeuaigzZB\u00df]{1,2}[\.,;:\-]{1,3}\s*'
                     r'(?:dec|jan|nov|oct|sept|aug|jun|jul|apr|mart|febr|maj))(?=\s)')
MON_TAIL = re.compile('(' + MON_ABBR + r')[\.,]?\s*$')
MONTH_IDX = [(re.compile(p), i) for p, i in [
    (r'^(?:j[aä]n|jau|Jan)', 1), (r'^fe[hbi]', 2), (r'^(?:m[aä]r|inurt|mait)', 3), (r'^(?:a[pq]r|\.ipr)', 4),
    (r'^(?:ma[jyi]|m[sa]y|niaj|m:)', 5), (r'^(?:jun|jim)', 6), (r'^(?:j[uün][il]|jul)', 7),
    (r'^(?:aug|«ug|»)', 8), (r'^(?:sept|Sept)', 9), (r'^oct', 10), (r'^nov', 11), (r'^(?:dec|«lec|\(lec|üec)', 12)]]

# ---------------------------------------------------------------- inline cleanup
PAGMARK = re.compile(r'[\(C]\s*[Pp]ag[\.\-]?\s*[\dIil\^\\_\.\s]{1,8}\)?\s*')
FNREF = re.compile(r'''(?<=\S)\s*(?:\*|[1-3]|i|'|\^'?|!|»)\)\s*[•»\.♦\-]?(?=[\s,;:\.]|$)''')
PAREN = re.compile(r'\s*\((?:[^(){}]{0,400})[\)\}]')
LM, RM = '⟦', '⟧'          # line markers inside the joined stream
LMARK = LM + r'\d+' + RM
# long s read as f: a closed list of forms that are certain (no Latin or German word of that spelling in context)
FIX_F = {'ufque': 'usque', 'Vfque': 'Vsque', 'vfque': 'vsque', 'Ufque': 'Usque', 'eft': 'est', 'Eft': 'Est',
         'fabatho': 'sabatho', 'Sabathö': 'Sabatho', 'fabato': 'sabato', 'fabathum': 'sabathum',
         'fanctorum': 'sanctorum', 'fancti': 'sancti', 'fancte': 'sancte', 'fanctum': 'sanctum',
         'fancto': 'sancto', 'fanctus': 'sanctus', 'fexta': 'sexta', 'fecunda': 'secunda', 'feptem': 'septem',
         'fex': 'sex', 'funt': 'sunt', 'fum': 'sum', 'fequenti': 'sequenti', 'feftum': 'festum', 'fefto': 'festo',
         'profefto': 'profesto', 'apoftoli': 'apostoli', 'poft': 'post', 'Poft': 'Post', 'poftridie': 'postridie',
         'Poftridie': 'Postridie', 'noftri': 'nostri', 'noftre': 'nostre', 'nofter': 'noster', 'noftra': 'nostra',
         'noftro': 'nostro', 'noftris': 'nostris', 'noftrum': 'nostrum', 'noftram': 'nostram',
         'chrifti': 'christi', 'chrifto': 'christo', 'chrifte': 'christe', 'chriftus': 'christus',
         'ihefu': 'ihesu', 'ihefus': 'ihesus', 'renenfem': 'renensem', 'renenfes': 'renenses',
         'renenfis': 'renensis', 'biennenfis': 'biennensis', 'ciuitatif': 'ciuitatis', 'hactenuf': 'hactenus',
         'libraf': 'libras', 'duaf': 'duas', 'duof': 'duos', 'tref': 'tres', 'florenof': 'florenos',
         'fpiritui': 'spiritui', 'fecula': 'secula', 'feculorum': 'seculorum', 'fanguine': 'sanguine',
         'Laudef': 'Laudes', 'Lauf': 'Laus', 'lauf': 'laus', 'monafterio': 'monasterio',
         'monafteriis': 'monasteriis', 'ftipendio': 'stipendio', 'fupra': 'supra', 'fuper': 'super',
         'fuis': 'suis', 'fuum': 'suum', 'fuam': 'suam', 'fua': 'sua', 'fuo': 'suo', 'fimiliter': 'similiter',
         'fimilagineum': 'similagineum', 'fimilaginea': 'similaginea', 'fimilagineo': 'similagineo',
         'fimilagineif': 'similagineis', 'magifter': 'magister', 'magiftro': 'magistro', 'magiftri': 'magistri',
         'feptembris': 'septembris', 'feptembrem': 'septembrem', 'folidos': 'solidos', 'folidis': 'solidis'}

# ---------------------------------------------------------------- day markers (the diarist's own dates)
# f/s and u/v variants are allowed because the OCR reads long s as f; matched on lower-case words
SAME_DAY = re.compile(r'^(?:item\s+)?(?:et\s+|vero\s+|autem\s+)?(?:in\s+)?(?:eo|eodem|eadem|eaque|eoque|eodie|quo|qua|'
                      r'predicto|prefato|'
                      r'hodie|isto|illo|ipso|ea|his|dictis|iisdem|eisdem|eiusdem|heri|nunc|circa)\b')
DATE_RX = re.compile(
    r'\b(?:[uv]?[sf]que|vsque)\b(?!\s+(?:ad\s+|in\s+)?(?:hodie|eum|eundem|hunc|istum|illum|predictum)\b)'  # usque ad X (not 'usque hodie', 'usque ad eum diem')
    r'|\bfer[iy]a[m]?\b'
    r'|\b[sf]ab+at[h]?[oiu]\w*|\b[sf]ab+ath\w*'
    r'|\bdomi[nu]ica\b'
    r'|\b(?:in|ad)?vigili\w*'
    r'|\b(?:pro)?fe[sf]t[oiu]m?\b'
    r'|\b(?:in|ad|infra|post|po[sf]t)\s+oct[au][uv]?a[mn]?\b'
    r'|\bpridie\b|\bpo[sf]tridie\b'
    r'|\b[sf]equenti\b'
    r'|\b(?:ad|in)\s+angari\w*|\bdormientium\b'
    r'|\banno\s+(?:\w+\s+){0,2}d(?:omi)?ni\s+14\d\d\b'
    r'|\b(?:jann?uar\w*|februar\w*|marci[ij]?|marcium|martii|aprilis|aprilem|mai[ji]|ma[iyj]um|[ij]unii|[ij]unij|'
    r'[ij]unium|[ij]ulii|[ij]ulij|[ij]ulium|augu[sf]ti|augu[sf]tum|[sf]eptembr\w*|octobr\w*|oetobr\w*|'
    r'no[uv]embr\w*|decembr\w*)\b')
FEAST_RX = re.compile(
    r'^(?:martin|margareth|[bß]artholome|thom|paul|a[sf]+cen[sf]|afeen[sf]|pa[sf][cf]|luc|vit|a?egid|[uv]rban|georg|goorg|'
    r'[sf]te[fp]+h?an|palmar|pen[ft]h?ec[oe][sf]t|penthee|nat[iu][uv]it|benedict|[ce]?h?olomann|eolomann|'
    r'lauren|[uv]dalric|[uv]r[sf]ul|nicola|antoni|letare|gregor|[ft]?[ft]orian|[ij]acob|[ij]acoh|kathedr|co[sf]m|'
    r'epi[fp]h?an|k[aä]th[ae]rin|andre|erhard|[vy]alentin|r[ei]mini[sf]c|augu[sf]tin|mi[hc]?h?a?el|micba|tiburt|'
    r'tiburc|cinerum|einerum|concep|era[sf]m|a[sf]+ump|afump|franci[sf]c|[ij]oann|iohann|vincen[ct]|petr|[sf]imon|'
    r'purif|puri[sßfli]+c|annunc|bonifac|helen|magdalen|barbar|mathi[ae]|eufemi|euphemi|gerdrud|gertrud|'
    r'vi[sf]itat|kilian|l[ae]n?pert|lampert|bric|circumci|eircumci|panthaleon|barnab|iheronim|[ij]eronim|'
    r'ambro[sf]|philipp|bapti[sf]t|di[uv]i[sf]ion|mathe|matha|matba|matlia|ma[fs]he|[sf]ilue[sf]t|[sf]ilve[sf]t|'
    r'pancrat|[sf]c?h?ola[sf]t|fcolaft|[ij]ulian|[sf]ophi|leonard|bla[sf]i|invoca|conver[sf]ion|clement|'
    r'wenc[sz]e|ottmar|otmar|leopold|ludo[wb]ic|elizabet|dyoni[sf]|crucis|decolla|ad[uv]ent|natal|'
    r'trinitat|corporis|quasimodo|[ij]udica|oculi|cantate|rogac|rogat|apoloni|affr|afr[ae]|dorothe|lini\b|'
    r'barnabe|iheron|briccij|colomann|[sf]colast|[sf]eueri|[sf]everi|[sf]ixt|oswald|[ij]acobi|anne\b|'
    r'cene\b|coene)\w*$')
SAME_PREV = {'eo', 'eodem', 'eadem', 'quo', 'qua', 'eoque', 'eaque', 'predicto', 'prefato', 'dicto', 'isto', 'illo',
             'ipso', 'ea', 'eiusdem', 'hodierno', 'eodie', 'quidem', 'quocunque', 'aliquo'}
MONTH_WORD = re.compile(r'^(?:januar|ianuar|februar|marc|marti|april|mai|maj|[ij]uni|[ij]uli|augu[sf]t|[sf]eptembr|'
                        r'octobr|no[uv]embr|decembr)')
# the diarist's own year (annus doctoratus, 16 Dec - 15 Dec): its opening and closing statements
YEAR_OPEN = re.compile(r'\b(?:incipit|incipiamus|initium|inicium|principium)\b(?:\s+\w+){0,10}?\s+'
                       r'(?:ann\w*|noni|decim\w*|nonage\w*|decembr\w*)\b'
                       r'|^(?:item\s+)?(?:a|ab)\s+(?:16|[sf]edecim\w*)\s+(?:\w+\s+){0,2}decembr')
CLOSE_TALLY = re.compile(r'^(?:item\s+)?(?:hactenus\s+)?(?:u[sf]que|vsque|ad)\s+(?:ad\s+)?(?:\w+\s+){0,3}'
                         r'(?:(?:16|[sf]edecim\w*)\s+(?:\w+\s+){0,2}decembr|finem\s+(?:\w+\s+){0,2}ann)')
YEAR_CLOSE = re.compile(r'\bfini(?:tus|ta|tur|tum)\b(?:\s+\w+){0,8}?\s+(?:ann\w*|lu[sf]tr\w*)\b'
                        r'|\bfinem\s+(?:\w+\s+){0,2}ann\w*|\bcomplet(?:us|i)\s+(?:est|sunt)\b'
                        r'|\bsumma\s+\w+\s+anni\s+mei\s+doctorat'
                        r'|\b(?:u[sf]que|vsque|ad)\s+(?:ad\s+)?(?:\w+\s+){0,2}(?:16|[sf]edecim\w*)\s+(?:\w+\s+){0,2}decembr'
                        r'|\b(?:incipit|initium|inicium|principium)\b(?:\s+\w+){0,8}?\s+(?:ann\w*|decim\w*)\b')
YEAR_WORDS = {'incipit', 'incipiamus', 'initium', 'inicium', 'principium'}
GEN_END = re.compile(r'(?:i|e|is|ij|j|ü|ae|ie)$')
LEAD = {'item', 'tandem', 'et', 'in', 'ad', 'vero', 'autem', 'in', 'tunc', 'deinde', 'sed', 'nam', 'enim'}


def month_of(md):
    m = MON_TAIL.search(md)
    if not m:
        return None
    for rx, i in MONTH_IDX:
        if rx.search(m.group(1)):
            return i
    return None


def read_region():
    lines = open(SRC, encoding='utf-8').read().splitlines()
    a = next(i for i, l in enumerate(lines) if re.match(r'^\s*DEN\s+JAHREN', l)) + 1
    b = next(i for i, l in enumerate(lines) if "KARAJAN'S POSTSCRIPT" in l) - 1
    return lines, a, b


def clean_lines(lines, a, b, log):
    """Kept text lines as (lineno, text, margins); margins = list of (side, raw). Also returns page years."""
    kept, in_fn, page_years, cur = [], False, {}, None
    for n in range(a, b):
        s = lines[n].strip()
        if not s or re.match(r'^-{4,}$', s):
            continue
        s_h = re.sub(r'&gt;|&lt;|&amp;|[\'\*\^"]', '', s).strip()
        if HEAD.match(s_h) or HEAD2.match(s_h) or SIGN.match(s) or re.match(r'^\d{1,3}$', s) or re.match(r'^[A-Z]\s*\d+$', s):
            in_fn = False
            log.append((n + 1, 'HEAD', s))
            yh = re.sub(r'(?<=\d)\s+(?=\d)', '', s_h.replace('i', '1').replace('S', '5').replace('U', '14'))
            ys = [int(y) for y in re.findall(r'14[789]\d', yh)]
            if ys and re.search(r'\d', s_h):
                cur = set(range(min(ys), max(ys) + 1))
            continue
        if MD_ALONE.match(s):
            log.append((n + 1, 'MCOL', s))
            kept.append((n + 1, '', [('C', s)]))
            page_years[n + 1] = cur
            continue
        if FNSTART.match(s):
            in_fn = True
        if in_fn:
            log.append((n + 1, 'FOOT', s))
            continue
        margins = []
        for _ in range(3):               # a line can carry two margin dates at its end
            m = MD_END.search(s)
            if not (m and len(s) - len(m.group(1)) > 3):
                break
            margins.insert(0, ('R', m.group(1)))
            s = s[:m.start(1)].rstrip()
        for _ in range(3):               # a line can also start with two margin dates
            m = MD_START.match(s)
            if not m:
                break
            margins.append(('L', m.group(1)))
            s = s[m.end():]
        for m in list(MD_MID.finditer(s)):
            margins.append(('M', m.group(2)))
        s = MD_MID.sub(lambda m: '' if m.group(1) else ' ', s)   # 'Vr- 1. jun. bani' -> 'Vrbani'
        for m in list(MD_BARE.finditer(s)):
            margins.append(('M', m.group(1)))
        s = MD_BARE.sub(' ', s)
        kept.append((n + 1, s, margins))
        page_years[n + 1] = cur
    return kept, page_years


def inline_clean(s):
    s = PAGMARK.sub(' ', s)
    s = PAREN.sub('', s)
    s = s.replace('[', '').replace(']', '')
    s = FNREF.sub('', s)
    s = s.replace('&amp;', '&').replace('&gt;', '').replace('&lt;', '')
    s = re.sub('[•\\^\\\\_|]', ' ', s)
    return s


def to_tokens(kept):
    """Token stream [(word, lineno)] with line-end hyphens joined (the joined word is put on the next line)."""
    joined = ' '.join(LM + str(ln) + RM + ' ' + s for ln, s, mg in kept if s.strip())
    joined = inline_clean(joined)          # parentheses may span lines: cleaned on the joined stream
    joined = re.sub('(' + LMARK + ')', r' \1 ', joined)   # keep markers free of glued punctuation
    toks, ln, crossed = [], 0, False
    for w in joined.split():
        m = re.fullmatch(LM + r'(\d+)' + RM, w)
        if m:
            ln, crossed = int(m.group(1)), True
            continue
        if (crossed and toks and toks[-1][0].endswith('-') and re.search(r'[a-zäöüA-Z]-$', toks[-1][0])
                and re.match(r'[a-zäöüA-Z]', w)):
            toks[-1][0] = toks[-1][0][:-1] + w        # line-end hyphen joined; word stays on its first line
        else:
            toks.append([w, ln])
        crossed = False
    return toks


def norm(w):
    return re.sub(r'[^0-9a-zäöüß]', '', w.lower())


def is_item(toks, i):
    w = toks[i][0]
    if re.fullmatch(r'[IJ]tem[,\.;]?', w):
        return True
    prev = toks[i - 1][0] if i else '.'
    return bool(re.fullmatch(r'tem', w) and prev.endswith(('.', '!', '?')))


def is_sentence_start(toks, i):
    prev = toks[i - 1][0] if i else '.'
    if toks[i][0] in ('Incipit', 'Incipiamus'):
        return True                      # the diarist's year opening, even after a comma
    if re.fullmatch(r'(?:\d{1,2}|[IVXivx]{1,6})\.', prev) and MONTH_WORD.match(norm(toks[i][0])):
        return False                     # '23. Januarii', 'XIX. Augusti': a date, not a sentence end
    if prev in ('S.', 's.', 'Sti.', 'B.', 'b.'):
        return False                     # 'S. Simonis': Sancti, not a sentence end
    return prev.endswith(('.', '!', '?')) and (toks[i][0][:1].isupper() or toks[i][0][:1] == 'ß')


def opens_day(toks, i, e, item):
    ws = [x for x in (norm(t[0]) for t in toks[i:e]) if x]
    if item:
        ws = ws[1:]
    if not ws:
        return False
    if SAME_DAY.match(' '.join(ws[:4])):
        return False
    ext = [x for x in (norm(t[0]) for t in toks[i:i + 14]) if x]     # the opening may run past the unit
    if YEAR_OPEN.search(' '.join(ext)) and (set(ws[:3]) & YEAR_WORDS          # the opener word is in the unit
                                            or ' '.join(ws[:3]).startswith(('a 16', 'ab 16'))):
        return True
    # window for the date: 7 words after 'Item', 4 at a sentence start; a 'Hactenus' record (the diarist's tally
    # formula) may name its day later in the record, so it gets 14 (always bounded by the unit)
    win = ws[:7 if item else (14 if ws[0] == 'hactenus' else 4)]
    if DATE_RX.search(' '.join(win)):
        return True
    for j, w in enumerate(win):          # 'die X' / 'in die X', unless the day is the same one ('eo die', ...)
        if w == 'die' and (j == 0 or win[j - 1] not in SAME_PREV):
            return True
    for j, w in enumerate(win):          # ante/post + a feast (or festum/diem + feast)
        if w in ('ante', 'post', 'poft') and j + 1 < len(ws):
            nxt = [x for x in ws[j + 1:j + 4] if x not in ('festum', 'feftum', 'diem', 'sancti', 'fancti', 'sancte',
                                                           'fancte', 'beate', 'beati', 'ad', 'in')]
            if nxt and (FEAST_RX.match(nxt[0]) or DATE_RX.search(nxt[0])):
                return True
    k = 0
    while k < len(ws) - 1 and ws[k] in LEAD:
        k += 1
    return bool(FEAST_RX.match(ws[k]) and GEN_END.search(ws[k]))


def fix_f(w):
    m = re.match(r'^(\w+)(\W*)$', w)
    if m and m.group(1) in FIX_F:
        return FIX_F[m.group(1)] + m.group(2)
    return w


def build():
    lines, a, b = read_region()
    log = []
    kept, page_years = clean_lines(lines, a, b, log)
    toks = to_tokens(kept)
    margins = {ln: mg for ln, s, mg in kept if mg}
    # boundaries
    cands = [i for i in range(len(toks)) if is_item(toks, i) or is_sentence_start(toks, i)]
    cands = sorted(set([0] + cands))
    ents, cur = [], None
    for k, i in enumerate(cands):
        e = cands[k + 1] if k + 1 < len(cands) else len(toks)
        item = is_item(toks, i)
        if cur is None or opens_day(toks, i, e, item):
            cur = {'start': i, 'subs': [i], 'item': item}
            ents.append(cur)
        elif item:
            cur['subs'].append(i)
    for k, en in enumerate(ents):
        en['end'] = ents[k + 1]['start'] if k + 1 < len(ents) else len(toks)
    # group = the diarist's own year (annus doctoratus, 16 Dec - 15 Dec), which he closes and opens in the text;
    # labelled by the calendar year that holds most of it (doctoral year n -> 1476 + n; the diary opens in year 1)
    # a closing tally ('usque ad 16 decembris', 'usque ad finem anni') ends a year; an opening statement
    # ('Incipit ... annus', 'a 16 decembris', 'initium ... anni') starts one; the cluster of closing and
    # opening sentences around 16 Dec counts once (no second increment within 3 entries)
    year, pending, last_inc = 1477, False, -99
    for k, en in enumerate(ents):
        ws = [x for x in (norm(t[0]) for t in toks[en['start']:en['end']]) if x]
        head = ' '.join(ws[:12])
        closing = bool(CLOSE_TALLY.search(head))
        opened = bool(YEAR_OPEN.search(head)) and not closing and k > 0
        en['year_why'] = ''
        if (opened or pending) and k - last_inc > 3:
            year += 1
            last_inc = k
            en['year_why'] = 'open' if opened else 'after close'
        pending = False
        en['year'] = year
        if closing or YEAR_CLOSE.search(' '.join(ws[12:] if opened else ws)):
            pending = k - last_inc > 3 or closing
    return toks, ents, margins, page_years, log


def margin_label(margins, ln):
    out = []
    for side, raw in margins.get(ln, []):
        if month_of(raw):
            out.append(re.sub(r'\s+', ' ', raw.replace('&gt;', '').replace('&amp;', '&')).strip())
    return out


def main():
    toks, ents, margins, page_years, log = build()
    entries, mism = [], []
    for n, en in enumerate(ents):
        subs = []
        bounds = en['subs'] + [en['end']]
        label = ''
        for j in range(len(bounds) - 1):
            ws = [fix_f(t[0]) for t in toks[bounds[j]:bounds[j + 1]]]
            if j == 0 and en['item']:
                label = 'Item'
                ws = ws[1:]
            txt = ' '.join(ws).strip()
            if txt:
                subs.append(txt)
        ln = toks[en['start']][1]
        md = margin_label(margins, ln)
        if md:
            label = (label + ' ' if label else '') + '[' + '; '.join(md) + ']'
        y = en['year']
        py = page_years.get(ln)
        if py and y not in py and y - 1 not in py:
            mism.append((n, ln, y, sorted(py)))
        entries.append({'id': f'e{len(entries) + 1:04d}', 'heading': '', 'heading_label': label, 'heading_verse': '',
                        'group': str(y), 'heading_basis': 'none', 'break_attested': bool(en['item']),
                        'subentries': subs or ['?'], '_line': ln})
    return toks, ents, entries, mism, margins, log


def write(entries, mism, nmargin, n_item):
    n = len(entries)
    att = sum(e['break_attested'] for e in entries)
    years = sorted({e['group'] for e in entries})
    out = {
        'work_id': 'tichtel_diary',
        'family_id': 'tichtel_diary',
        'title': 'Tagebuch (account diary) 1477-1494',
        'author': 'Johannes Tichtel',
        'language': 'la',
        'date': '1477-1494',
        'genre': 'RECORDS',
        'genre_basis': ("edition and catalogue description: a Vienna physician's private account diary (fees by "
                        "day or week, gifts, purchases, family and public events), written into the flyleaves of "
                        "a printed Avicenna; dated records"),
        'source': ('sources/tichtel/tichtel_diary_1477_1495.txt  (archive.org fontesrerumaustr01kaisuoft, DjVu OCR '
                   'of Th. G. v. Karajan ed., Fontes rerum Austriacarum I/1, Vienna 1855, pp. 1-61)'),
        'licence_class': 'open',
        'entry_level': 'day',
        'break_basis': 'author',
        'subentry_basis': 'author',
        'entries': [{k: v for k, v in e.items() if not k.startswith('_')} for e in entries],
        'removed': ("Karajan's introduction (pp. VII-XII) and postscript with appendices (pp. 61-66: his closing "
                    "note, the 1472 account fragment found under the binding, Tichtel's letter to Celtis); the "
                    "title lines; running heads with page numbers and years; signature lines; stray page numbers; "
                    "footnote blocks (Karajan's German notes) and footnote marks in the text; Karajan's margin dates "
                    "and margin year marks (the margin date on an entry's first line is kept in heading_label in "
                    "brackets); Karajan's parenthesised notes, date glosses and supplied letters; manuscript page "
                    "marks '(Pag. N.)'; square brackets (their words, supplied from Rauch's copy, are kept)."),
        'notes': '',
    }
    notes = [
        f'{n} day entries in {len(years)} groups ({years[0]}-{years[-1]}).',
        BREAK_CHECK_DAY,
        BREAK_CHECK_YEAR,
        ('Primary level: day (passes the 18/20 rule). group = the diarist\'s own year, his annus doctoratus '
         '(16 Dec - 15 Dec, counted from his doctorate on 16 Dec 1476), which he closes and opens in the text '
         '(\'usque ad 16 diem decembris exclusive\', \'finitus est annus\', \'Incipit annus doctoratus mei ...\'); '
         'it is labelled by the calendar year that holds most of it (\'1478\' = 16 Dec 1477 - 15 Dec 1478); the '
         'diary opens in January 1477 inside year 1 and ends in February 1494 inside year 18, so \'1477\' and '
         '\'1494\' are partial (the last has 4 entries). The calendar-year boundary was not used: it rests on '
         'Karajan\'s margin dates, which the OCR misplaces. 18 groups < 20: the year level alone fails the '
         'stocking rule.'),
        ("Entry level 'day': the diarist runs everything together (Karajan: the manuscript has no separation, "
         "Karajan added punctuation and capitals). A day opens at an 'Item' (the diarist's own record word) or at "
         "a sentence start (Karajan's punctuation) whose first words carry the diarist's own date: a date formula "
         "(usque ad X, in die X, vigilia, feria, sabbato, dominica, festo, octava, pridie, postridie, sequenti "
         "post, 'per' + month for the monthly tallies of the later years, a day number with a Latin month) or a "
         "feast name in the genitive. Same-day phrases (eo die, eodem die, quo die, hodie, his diebus) do not "
         "open a day. Undated items join the preceding day as further subentries. Many 'days' are the diarist's "
         "weekly tallies ('usque sabbato ante X': fees up to that Saturday), so a day entry is a dated record, "
         "not always one calendar day; two records with the same date are two entries."),
        (f'break_attested is true for the {att} days that open with the diarist\'s "Item" and false for the '
         f'{n - att} that open at a sentence start, where the cut before the date depends on Karajan\'s '
         'punctuation (the date itself is the diarist\'s).'),
        ("heading is empty (the diary has no headings). heading_label holds 'Item' when the day opens with it "
         "(removed from the text) and, in brackets, Karajan's editorial margin date if the OCR placed one on "
         "the entry's first line; that bracket is editorial and only approximately aligned (verso margins can be "
         "a line off, and the OCR dumped some margin columns at page ends). Later records of the same day keep "
         "their 'Item' in the text, so 'Item' appears inside entries and at entry edges by design."),
        ("Year transitions follow the diarist's statements, not the calendar: where he writes a record before "
         "his closing statement (e.g. a 21 Dec tally before 'usque ad finem anni precedentis'), it stays in the "
         "old year. His opening prayer for a new year ('Incipiamus ...', 'Incipit ... annus') is a short entry "
         "of its own or opens the year's first entry. "
         f"Check against the running heads: {len(mism)} entries fall outside the year(s) named by their page's "
         "running head (allowing for the 16 Dec start)."),
        ("Known misses (not counted by the break check, which samples breaks that were made): a dated record is "
         "missed when its date is a bare feast name the rules do not know or the OCR garbled ('AfTre', "
         "'Martirum sanctorum Cosme et damiani' inside a sentence, 'primam Julij' after a lower-case start), "
         "when its date comes late in a sentence, or when an 'eo die / his diebus' record is in fact a new day; "
         "such records stay inside the preceding day as text, so some entries hold two or three dated records. "
         "Retrospective dated notes (e.g. an event of 17 Nov placed among the August tallies) are entries of "
         "their own, in the diarist's order."),
        ("OCR (archive.org DjVu, 1855 roman type): long s read as f throughout. Repaired only in a closed list "
         "of about 90 certain forms (ufque, eft, fabatho, fancti, poft, noftri, renenfes, ...); residual f/s "
         "confusion remains in most other words (e.g. 'fuit' is left, 'fine' and 'fe' are left as ambiguous). "
         "The solidus sign is read 'fz', the talent sign 'S\"'; amounts and Arabic/Roman numerals are kept as "
         "printed. Some words split at a line end without a hyphen stay split; some OCR garbage remains."),
        ("The diarist's German phrases and verses (e.g. on the siege of 1484-85 and the vineyard records) are "
         "part of the text and kept. Very formulaic: most days are fee lists ('Item usque sabbato ante X ... "
         "libras d., ... d. Laus deo'). The siege years 1484-85 are long narrative days."),
        (f'{nmargin} margin dates of Karajan carry a month; the diary has about {n_item} "Item" records.'),
        ("Edge tokens: entries end in numerals (amounts) and pious formulas by nature; 'Item' and numerals at "
         "entry edges are the diarist's text, not residue."),
        'Family: tichtel_diary is its own family (no shared text with any other PHASE_800 work).',
    ]
    out['notes'] = ' '.join(x for x in notes if x)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    return out


def breakcheck_dump(toks, ents, entries, path):
    """Write 20 random day breaks and all year breaks (fixed seed) with context, for the by-eye check."""
    rnd = random.Random(SEED)
    idx = sorted(rnd.sample(range(1, len(entries)), 20))
    ybreaks = [i for i in range(1, len(entries)) if entries[i]['group'] != entries[i - 1]['group']]
    ysamp = ybreaks if len(ybreaks) <= 20 else sorted(random.Random(SEED).sample(ybreaks, 20))
    with open(path, 'w', encoding='utf-8') as fh:
        for title, sample in (('DAY', idx), ('YEAR', ysamp)):
            fh.write(f'===== {title} breaks (seed {SEED}): {len(sample)}\n')
            for i in sample:
                s = ents[i]['start']
                before = ' '.join(t[0] for t in toks[max(0, s - 30):s])
                after = ' '.join(t[0] for t in toks[s:s + 35])
                fh.write(f"--- {entries[i]['id']} group {entries[i]['group']} (prev {entries[i - 1]['group']}) "
                         f"line {toks[s][1]} label {entries[i]['heading_label']!r}\n  ...{before}\n  >>> {after}\n")
    return idx, ysamp


# filled in after the by-eye check of the breaks written by --debug DIR (DIR/breakcheck.txt, seed 800)
BREAK_CHECK_DAY = ('break check (day): 20/20 correct, seed 800. Third draw with the same seed (the sample is by '
                   'entry index, so each rebuild changes it): the first draw gave 19/20, its one false break a '
                   'same-day tally opening \'Vsque ad eum diem\' (up to that day), after which \'usque ad '
                   'eum/hunc/istum diem\' was excluded from the date rule; the second gave 20/20; a one-token entry '
                   '\'IHC.\' found when reading short entries was then merged by a rule fix, which shifted 14 of the '
                   '20 sampled breaks; the third draw gave 20/20. A break counts as correct if a record with its '
                   'own date starts there.')
BREAK_CHECK_YEAR = ('break check (year): 17/17 correct, seed 800 (the work has only 17 year breaks; all were '
                    'checked). Correct means every record of the new year lies after the break and none of the '
                    'old year\'s; the new year\'s opening prayer sometimes stays at the end of the old year\'s '
                    'last entry. An earlier calendar-year grouping built from Karajan\'s margin dates failed this '
                    'check (about 6 of 17 breaks one or two records off) and was replaced by the diarist\'s own '
                    'year.')


def run(argv):
    toks, ents, entries, mism, margins, log = main()
    nmargin = sum(1 for mg in margins.values() for side, raw in mg if month_of(raw))
    n_item = sum(1 for i in range(len(toks)) if is_item(toks, i))
    out = write(entries, mism, nmargin, n_item)
    print(f"wrote {OUT}: {len(out['entries'])} entries; year mismatches vs running heads: {len(mism)}")
    if len(argv) > 2 and argv[1] == '--debug':
        d = argv[2]
        lines, a, b = read_region()
        lg = []
        kept, _ = clean_lines(lines, a, b, lg)
        with open(os.path.join(d, 'removed.txt'), 'w', encoding='utf-8') as fh:
            fh.writelines(f'{r[0]}\t{r[1]}\t{r[2]}\n' for r in lg)
        with open(os.path.join(d, 'kept.txt'), 'w', encoding='utf-8') as fh:
            fh.writelines(f'{ln}\t{mg}\t{s}\n' for ln, s, mg in kept)
        with open(os.path.join(d, 'entries.txt'), 'w', encoding='utf-8') as fh:
            for e in entries:
                fh.write(f"## {e['id']} L{e['_line']} {e['group']} {e['heading_label']} | "
                         + ' || '.join(e['subentries']) + '\n')
        with open(os.path.join(d, 'mismatch.txt'), 'w', encoding='utf-8') as fh:
            fh.writelines(f'{m}\n' for m in mism)
        breakcheck_dump(toks, ents, entries, os.path.join(d, 'breakcheck.txt'))


if __name__ == '__main__':
    run(sys.argv)
