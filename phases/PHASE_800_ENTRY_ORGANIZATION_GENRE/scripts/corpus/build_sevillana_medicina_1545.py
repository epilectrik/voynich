# -*- coding: utf-8 -*-
"""PHASE_800 corpus builder (CORPUS_SPEC v2): Juan de Aviñón, Sevillana medicina (Seville 1545), HSMS transcription.

Regex / brace parsing only. Run with python -I. The raw .htm is untrusted data and is only read as text.
  python -I build_sevillana_medicina_1545.py [--dump]
Writes external/phase800_corpora/_clean/sevillana_medicina_1545.json. --dump prints the structural atoms only.

HSMS conventions handled (shared HSMS core, copied in each build_*.py of the four HSMS works):
  {HD.} running head, {CW.} catchword, {RMK} editor remark, {AD.} marginal addition, {ILL.} illustration,
  {DIAG.} diagram, {MIN.} miniature, {GL.} gloss, {BLNK.} blank -> dropped
  {INn.}/{INn:} printed initial (description dropped, a paragraph-start marker kept); {CBn.} column -> content kept
  {RUB.} rubric -> rubric atom; {LAT.} Latin quotation -> kept as plain text (author's text); [fol. ..] -> dropped
  <x> editorial expansion -> letters dropped (expand nothing); <<x>> superscript letter written -> letter kept
  (x)[y] emendation -> x kept (print as written); other [..] editorial supply / [???] -> dropped; ((x)) -> (x);
  (x) attached to a word (letters marked superfluous by the editor) -> letters kept, parentheses removed
  % paragraph sign -> paragraph-start marker; ~ tilde sign -> dropped; letter-hyphen-letter (print line end) -> joined
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
WORK = 'sevillana_medicina_1545'
SRC = ROOT / 'external/phase800_corpora/sevillana_medicina_1545/text-sev.htm'
OUT = ROOT / 'external/phase800_corpora/_clean' / (WORK + '.json')

# ---------------------------------------------------------------- shared HSMS core
DROP = {'HD', 'CW', 'RMK', 'AD', 'ILL', 'DIAG', 'MIN', 'GL', 'BLNK'}
R0, R1, INM, PAR = '\x01', '\x02', '\x03', '\x04'
WORDRX = re.compile(r'[^\W\d_]+|\d+')
NUMW = (r'(?:primero|primo|segundo|segudo|tercero|quarto|qrto|quinto|qnto|sexto|seys|seis|septimo|seteno|siete|'
        r'octauo|otauo|ocho|nueue|noueno|nono|diez|dezeno|decimo|onze|onzeno|doze|dozeno|treze|catorze|quatorze|'
        r'quinze|diezyseys|veynte|veinte|vno|dos|tres|quatro|cinco|quarenta|qrenta|quareta|cincuenta|sessenta)')
NUM = r'(?:\.?\s*[ivxlcj]+\s*\.|\.?\s*\d+\s*\.|' + NUMW + r'(?:\s+y\s+' + NUMW + r')*)'
CAPW = r'(?:Cap[a-z]{0,5}|Caqitulo|Caxitulo|Ca(?=\s*\.))'
LABEL = re.compile(r'^\s*(' + CAPW + r'\s*\.?\s*' + NUM + r'(?![a-z])(?:\s+y\s+[vu]ltimo)?'
                   r'(?:\s+de(?:l|\s+el)?\s+(?:' + NUMW + r'|\.?[IVX]+\.)\s+tra[c]?tado)?)\s*[,.:]?\s*', re.I)


def ntok(s):
    return len(WORDRX.findall(s))


def parse_braces(s):
    out, i, n = [], 0, len(s)
    while i < n:
        c = s[i]
        if c == '{':
            m = re.match(r'\{([A-Z]+)\d*[.:]?', s[i:])
            if not m:
                out.append(c)
                i += 1
                continue
            tag, depth, j = m.group(1), 1, i + 1
            while j < n and depth:
                if s[j] == '{':
                    depth += 1
                elif s[j] == '}':
                    depth -= 1
                j += 1
            inner = s[i + len(m.group(0)): j - 1] if depth == 0 else s[i + len(m.group(0)):]
            if tag in DROP:
                pass
            elif tag == 'IN':
                out.append(' ' + INM + ' ')
            elif tag == 'RUB':
                out.append(' ' + R0 + parse_braces(inner) + R1 + ' ')
            else:
                out.append(parse_braces(inner))
            i = j
        elif c == '}':
            i += 1  # stray closing brace (unbalanced source markup): dropped
        else:
            out.append(c)
            i += 1
    return ''.join(out)


def load_marked(path):
    s = open(path, encoding='utf-8', errors='replace').read()
    a = s.index('<DIV STYLE="height: 350px')
    b = s.index('</DIV> </DIV></TD>', a)
    s = s[s.index('>', a) + 1: b]  # transcription box only: site header, script, footer outside
    s = re.sub(r'<br\s*/?>', '\n', s, flags=re.I)
    s = re.sub(r'<[^>]+>', '', s)  # real HTML tags; transcription angle brackets are escaped entities
    s = html.unescape(s)
    s = re.sub(r'\[fol\.[^\]]*\]', ' ', s)
    s = parse_braces(s)
    s = s.replace('%', ' ' + PAR + ' ')
    s = re.sub(r'<<([^<>]*)>>', r'\1', s)
    s = re.sub(r'<[^<>]*>', '', s)
    s = s.replace('((', '\x05').replace('))', '\x06')  # HSMS ((x)): parentheses printed in the source
    s = re.sub(r'\(([^()\[\]]*)\)\[[^\[\]]*\]', r'\1', s)
    s = re.sub(r'\[[^\[\]]*\]', '', s)
    # single (x) attached to a word: letters the editor marks as superfluous (dittography, turned letter); they are
    # in the print, so the letters are kept and the editor's parentheses removed. Free-standing (..) are kept as is.
    s = re.sub(r'\(([^()\s]{1,12})\)(?=[^\W\d_])|(?<=[^\W\d_])\(([^()\s]{1,12})\)',
               lambda m: m.group(1) or m.group(2), s)
    s = s.replace('\x05', '(').replace('\x06', ')').replace('~', '')
    s = re.sub(r'(?<=[^\W\d_])-\s*(?=[^\W\d_])', '', s)
    return re.sub(r'\s+', ' ', s)


def norm(s):
    s = s.replace(INM, ' ').replace(PAR, ' ')
    return re.sub(r'\s+', ' ', s).strip()


def atoms_of(s):
    """('R', rubric) and ('P', piece, marked) atoms; pieces are text between paragraph markers (initial or %)."""
    out, pos = [], 0
    def add_text(t):
        parts = re.split('([' + INM + PAR + '])', t)
        marked = False
        for p in parts:
            if p in (INM, PAR):
                marked = True
            elif p.strip():
                out.append(['P', norm(p), marked])
                marked = False
    for m in re.finditer(R0 + '(.*?)' + R1, s, re.S):
        add_text(s[pos:m.start()])
        r = m.group(1)
        if INM in r:  # rubric brace closed late, after the initial of the text: give the text back
            r, tail = r.split(INM, 1)
            out.append(['R', norm(r)])
            add_text(INM + tail)
        else:
            out.append(['R', norm(r)])
        pos = m.end()
    add_text(s[pos:])
    return [a for a in out if a[0] == 'P' or a[1]]


def split_label(text):
    t = re.sub(r'^[\s.¶]+', '', text)
    m = LABEL.match(t)
    if not m:
        return '', t
    return m.group(1).strip(' ,:'), t[m.end():].strip()


def tidy_title(t):
    return re.sub(r'[\s.:;,+]+$', '', t).strip()


def fix_continuations(at):
    """Rubric title continuations: '+' joins the next rubric or runs to the first ':'/'.' of the next piece;
    a chapter rubric without final punctuation followed by an unmarked short piece takes that piece."""
    out, i = [], 0
    while i < len(at):
        a = at[i]
        if a[0] == 'R' and a[1].rstrip().endswith('+') and i + 1 < len(at):
            nxt = at[i + 1]
            base = a[1].rstrip()[:-1].rstrip()
            if nxt[0] == 'R':
                out.append(['R', base + ' ' + nxt[1]])
                i += 2
                continue
            if nxt[0] == 'P' and not nxt[2]:
                m = re.search(r'[:.]', nxt[1])
                cut = m.end() if m else len(nxt[1])
                out.append(['R', base + ' ' + nxt[1][:cut]])
                rest = nxt[1][cut:].strip()
                if rest:
                    out.append(['P', rest, True])
                i += 2
                continue
        if (a[0] == 'R' and split_label(a[1])[0] and not re.search(r'[.:]$', a[1].strip())
                and i + 1 < len(at) and at[i + 1][0] == 'P' and not at[i + 1][2] and ntok(at[i + 1][1]) <= 60):
            out.append(['R', a[1] + ' ' + at[i + 1][1]])
            i += 2
            continue
        out.append(a)
        i += 1
    return out


def merge_small(subs, k=6):
    """A piece of fewer than k words (a sub-heading line or a stray mark) is joined to the following piece."""
    out, carry = [], ''
    for s in subs:
        s = (carry + ' ' + s).strip() if carry else s
        carry = ''
        if ntok(s) < k:
            carry = s
        else:
            out.append(s)
    if carry:
        if out:
            out[-1] = out[-1] + ' ' + carry
        else:
            out.append(carry)
    return out


def find(at, kind, rx, start=0):
    for i in range(start, len(at)):
        if at[i][0] == kind and re.search(rx, at[i][1]):
            return i
    raise SystemExit('anchor not found: ' + rx)


def segment(at, group_rules=(), drop_rubric=None, runin_title=None, unlabelled_chapter=None, group0=''):
    """Entries from atoms. Chapter = rubric with a 'Capitulo' label, or an in-text piece starting with one, or a
    rubric matching unlabelled_chapter (a chapter rubric printed without its label). Other rubrics: group headings
    (group_rules), dropped (drop_rubric), else a rubric part opening a sub-entry."""
    entries, cur, group, pending = [], None, group0, ''
    for a in at:
        if a[0] == 'R':
            lab, title = split_label(a[1])
            hit = False
            for rx, g in (group_rules if not lab else ()):
                if re.search(rx, a[1]):
                    group, hit = g, True
                    break
            if hit or (drop_rubric and re.search(drop_rubric, a[1])):
                continue
            if not lab and unlabelled_chapter and re.search(unlabelled_chapter, a[1]):
                cur = {'label': '', 'title': tidy_title(title), 'group': group, 'subs': [], 'runin': False}
                entries.append(cur)
            elif lab:
                for rx, g in group_rules:
                    if re.search(rx, lab):
                        group = g
                cur = {'label': lab, 'title': tidy_title(title), 'group': group, 'subs': [], 'runin': False}
                entries.append(cur)
            else:
                pending = (pending + ' ' + a[1]).strip()
            continue
        text = a[1]
        if a[2] and re.match(r'^\s*Cap', text, re.I):
            lab, rest = split_label(text)
            if lab:
                for rx, g in group_rules:
                    if re.search(rx, lab):
                        group = g
                if ntok(rest) <= 45:
                    title, rest = rest, ''
                else:
                    title, rest = runin_title(lab, rest)
                cur = {'label': lab, 'title': tidy_title(title), 'group': group, 'subs': [], 'runin': True}
                entries.append(cur)
                if rest.strip():
                    cur['subs'].append(rest.strip())
                continue
        if cur is None:
            raise SystemExit('text before first chapter: ' + text[:60])
        if pending:
            text, pending = pending + ' ' + text, ''
            cur['subs'].append(text)
        elif a[2] or not cur['subs']:
            cur['subs'].append(text)
        else:
            cur['subs'][-1] += ' ' + text
    return entries


def to_json(entries):
    out = []
    for k, e in enumerate(entries, 1):
        subs = merge_small([s for s in e['subs'] if s.strip()])
        out.append({'id': 'e%04d' % k, 'heading': e['title'], 'heading_label': e['label'], 'heading_verse': '',
                    'group': e['group'], 'heading_basis': 'original' if e['title'] else 'none',
                    'break_attested': True, 'subentries': subs})
    return out


def dump(at):
    for i, a in enumerate(at):
        if a[0] == 'R':
            print(i, 'R |', a[1][:150])
        else:
            print(i, 'P' + ('*' if a[2] else ' '), ntok(a[1]), '|', a[1][:90])


# ---------------------------------------------------------------- work-specific part
# Run-in chapter titles (chapters 45-60: initial + 'CApitulo' in text type, title not set off). Default: the title
# ends at the first ':' or '.', or before 'parece/paresce q' (start of the quaestio's argument). Exceptions, checked
# by eye: titles spanning two colons, and two titles that end before a '/' (cut by word count).
RUNIN_CUT = re.compile(r'[:.]|\s(?=pa(?:r)?esce\s+q|parece\s+q)')
RUNIN_COLONS = {'cinco': 2, 'liiij': 2, 'sessenta': 2}
RUNIN_WORDS = {'liij': 11, 'lvij': 10}


def runin_title(lab, rest):
    word = lab.split()[-1].strip('.').lower()
    if word in RUNIN_WORDS:
        ws = list(WORDRX.finditer(rest))
        cut = ws[RUNIN_WORDS[word] - 1].end()
        return rest[:cut], rest[cut:].lstrip(' /:,.')
    need = RUNIN_COLONS.get(word, 1)
    pos = 0
    for _ in range(need):
        m = RUNIN_CUT.search(rest, pos)
        if not m:
            return rest, ''
        pos = m.end()
    return rest[:pos], rest[pos:]


def main():
    at = fix_continuations(atoms_of(load_marked(SRC)))
    if '--dump' in sys.argv:
        dump(at)
        return
    start = find(at, 'R', r'^Cap\w*\s+primero\s+del\s+ayre')
    end = find(at, 'P', r'^Laus deo', start)
    entries = to_json(segment(at[start:end], runin_title=runin_title))
    doc = {
        'work_id': WORK, 'family_id': WORK,
        'title': 'Sevillana medicina',
        'author': 'Juan de Aviñón',
        'language': 'es', 'date': '1545',
        'genre': 'REGIMEN', 'subtype': 'regimen',
        'genre_basis': 'catalogue subject: regimen of health for Seville (air, food and drink, evacuations, bath, '
                       'coitus, exercise, plague regimen); composed c.1380-1419, printed Seville 1545',
        'source': 'external/phase800_corpora/sevillana_medicina_1545/text-sev.htm  (HSMS, © Hispanic Seminary of '
                  'Medieval Studies, research use; transcription Eric W. Naylor, Madrid BN R/30652)',
        'licence_class': 'research_only',
        'entry_level': 'chapter',
        'break_basis': 'printer', 'subentry_basis': 'printer',
        'entries': entries,
        'removed': ('title page, table and front matter to the end of the author\'s prologue (incl. "Al lector" and '
                    '"Prologo del autor"); colophon ("Laus deo", printer\'s note); HSMS running heads {HD}, '
                    'catchwords {CW}, editor remarks {RMK}, illustration and initial descriptions, folio markers, '
                    'column markers, site header/footer; editorial abbreviation expansions <..>, editorial '
                    'emendations [..] (print reading kept), editorial supplies and [???]'),
        'notes': (
            'Entries: the print\'s chapters in print order (69). 53 are set as rubrics; 16 (the print\'s 45-60 and '
            '.lxj.) are run-in: a printed initial + "CApitulo n" in text type, title not set off. Run-in titles are '
            'cut by rule (first ":" or ".", or before "parece/paresce q", where the quaestio\'s argument starts), '
            'with five exceptions set by eye (titles running to the second colon: chapters 45, liiij, sessenta; '
            'titles ending before a "/": liij, lvij). The print\'s numbering is irregular (xviij twice, xix and xx '
            'repeated, xlviij for xxxviij, xij for xlj, xlvj for xlv, .iv. for lv, lx last); heading_label keeps it '
            'as printed, with editorial supplies dropped ("Capitu[lo]" -> "Capitu", "xx[x]j" -> "xxj"). Three '
            'rubric titles continue past the rubric markup: two ending in "+" (joined with the next rubric line, or '
            'up to the first ":" of the text) and xxxiiij, whose title runs on in the text up to the initial; these '
            'continuations are in heading, not in the text. The book is divided into "partidas" in the author\'s '
            'cross-references, but no part headings are printed or transcribed, so group is empty. Sub-entries: split '
            'at printed initials ({INn}) and paragraph signs (%); a piece under 6 words (a sub-heading line such as '
            '"Enlos mouimietos spuales del anima.") is joined to the following piece. Most chapters have one '
            'sub-entry; per-food parts in xiij (fruits), xiiij (herbs), xxij (fish), xx, xxiij, xxiiij. HSMS '
            'abbreviation expansions are dropped (expand nothing), so many function words appear as bare letters '
            '("q", "d", "co", "pa", "dla"); superscript letters (<<a>>) are kept; for emendations "(x)[y]" the '
            'print\'s reading x is kept. Latin quotations ({LAT.}) are the author\'s and are kept. The last chapter '
            'ends with the author\'s closing prayer; the colophon after "Laus deo" is removed. '
            'break check (chapter): 20/20 correct, seed 800 (random.Random(800).sample over entry indices; each '
            'checked against the raw rubric or initial line and the previous chapter\'s end). Edge residue: none; '
            '"capitulo" near the start of e0003 and e0026 is the author\'s cross-reference ("enl primero '
            'capitulo"), kept. Family: own family; no dependence on another PHASE_800 work found.'),
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    json.dump(doc, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('wrote', OUT, len(entries), 'entries')


if __name__ == '__main__':
    main()
