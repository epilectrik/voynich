# -*- coding: utf-8 -*-
"""PHASE_800 corpus builder: Henslow, Medical Works of the Fourteenth Century (1899), recipe transcripts.

Usage: python -I build_henslow_1899.py <henslow_1899_djvu.txt> <out.json> [<debug.txt>]

Source: archive.org DjVu OCR (medicalworksoffo00hens). Used: Henslow's transcripts of four Middle English
recipe books, MS. [A] (his own MS), [B] Harl. 2378, [C] Sloane 2584, [D] Sloane 521 (group = MS).
Left out: preface, Skeat's introductions and remarks, editor's descriptions of each MS, the plant list
and index, and the non-recipe passages named in EXCLUDE.

Steps (regex and logic only):
  1. cut each MS transcript between its title line and the next section, from its first recipe;
  2. split into printed pages at the running heads ('MS. [A] 3', '12 MS. [A]'); on each page drop the
     footnote block (from the first blank-preceded line that starts with a footnote number 1-4, 6-9,
     11-14 or OCR 'i'/'l', to the page end) and a trailing signature line;
  3. drop margin line numbers (5, 10, 15, 20, 25 at line start or end) and Henslow's MS page references
     ('P. 160.', 'P. 200a.'), keeping a break mark where a page reference is followed directly by a dash;
  4. join lines (line-end hyphens joined) and cut entries at the heading terminator ' — ': the heading
     runs back to the start of the line that opens it (a line after one ending in sentence punctuation);
  5. clean text: OCR digraphs for thorn -> þ, '3' inside or opening a word -> ȝ, editor's brackets removed,
     italic-expansion debris repaired where the mapping is fixed, footnote reference numerals removed.
"""
import json
import re
import sys

SECTIONS = [
    ('A', "MS. [A] (Henslow's MS.)", r'^\s*MS\.\s+\[A\]\s*$', r'EARLY\s+MEDICAL\s+WORKS\s+IN\s+THE\s+LIBRARY',
     r'P\.\s+26\.\s+Here'),
    ('B', 'MS. [B] Harl. 2378', r'^\s*MS\.\s+\[B\]\s*$', r'^\s*Sloane,\s+2584\.', r'P\.\s+25\.\s+For\s+to\s+make\s+pelot'),
    ('C', 'MS. [C] Sloane 2584', r'^\s*MS\.\s+\[C\]\s*$', r'^\s*Sloane,\s+521\.', r'P\.\s+5\.\s+Here\s+may'),
    ('D', 'MS. [D] Sloane 521', r'^\s*MS\.\s*\[D\]\s*$', r'MEDICINAL\s+AND\s+OTHER\s+PLANTS', r'P\.\s+200a\.\s+Ad\s+confortandum'),
]
# non-recipe passages inside the transcripts: (section, start, end or None = section end, end inclusive)
EXCLUDE = [
    ('B', r'P\.\s+229-296', r'\[Then\s+follow\s+169\s+headings', True),            # section rubric + editor's note
    ('B', r'\[This\s+is\s+followed\s+by\s+various\s+receipts', r'\[The\s+remainder\s+is\s+in\s+Latin', True),
    ('C', r'P\.\s+25\.\s+A\s+preface\s+of\s+this\s+booke', r'P\.\s+25\.\s+For\s+to\s+make\s+saue', False),  # verse preface
    ('C', r'P\.\s+27\.\s+Here\s+by\S*nneth\s+medycyns', r'Then\s+come\s+other\s+medical\s+receipts', True),  # journey signs
    ('C', r'P\.\s+174\.\s+Medicynes\s+ben\s+don', None, True),                     # herb gathering times, symbols
    ('A', r'P\.\s+200\.\s+Here\s+techi', r'Goud\s+entret\s+for\s+to\s+sery', False),  # Galen's diet by months
    ('D', r'P\.\s+226b\.\s+For\s+a\s+drynk', r'p\.\s+90\.\]', True),                    # heading only, text omitted
    ('D', r'P\.\s+225b\.\s+For\s+wormys', r'Teeth,\s+worms\s+in\.\]', True),            # headings only, text omitted
    ('D', r'\d{3}[\dab]\.\s+The\s+doctryne\s+of\s+galien', r'following-?\s+charm\.\]', True),  # diet by months, omitted
]
PAGEHEAD = re.compile(r'^\s*(?:\S{1,4}(?:\s\d)?\s+)?MS\.\s*\[\s*[A-D]\s*\]\s*(?:\S{1,4})?\s*$'
                      r'|^\s*\S{0,3}\s*Early\s+Medical\s+Works\s*\d*\s*$')
FN_START = re.compile(r'^\s*(?:(?:[1-46-9]|1[1-4]|[il])\s+[A-Z\'"‘\[(*]|I\.\s?e\.,)')
FN_ONE = re.compile(r'^\s*1\s+[A-Z\'"‘\[(]')     # footnote 1 set directly under the text (no blank line)
SIG = re.compile(r'^\s*[A-Za-z]{1,2}(?:\s+\d)?\s*$')
MARGIN_L = re.compile(r'^\s*(?:5|10|15|20|25|1\s5|2\s0|2\s5|i5|l5|io|lo|2o|1o)\s+(?=\S)')
MARGIN_R = re.compile(r'\s+(?:5|10|15|20|25|i5|io|2o)\s*$')
PREF = re.compile(r'(?:^|(?<=\s))P\.\s*\d{1,3}\s*(?:[a-z#&£]{1,2}|\d)?(?:\s*-\s*\d+)?\s*[.,](?:\d(?=\s*[—–]))?'
                  r'|^\s*p\.\s*\d{1,3}\.(?=\s)'                # one reference set in lower case at a line start
                  r'|^\s*\d{3}[\dab&£#]\.(?=\s+[A-Z])')        # 'P.' lost by the OCR: '2046. For ...'
UNITS = set('pound pund pounde vnce vnces ounce ounces vnc dayes daies dayis day ny3tes nyghtes galoun galouns '
            'galon galyn handful handfull sponful sponfull spone-ful tymes tyme sythes peny peny-wy3t peny-wyȝt '
            'cornes cornys croppes croppys leuys leues quarter quartroun pyntes pynt ellyn ellys yerdys 3erdys '
            'ȝerdys dragmes dragme scrupul potell pottel'.split())


def find(lines, rx, start=0):
    r = re.compile(rx)
    for i in range(start, len(lines)):
        if r.search(lines[i]):
            return i
    raise ValueError(rx)


def page_bodies(lines):
    pages, cur = [], []
    for l in lines:
        if PAGEHEAD.match(l):
            pages.append(cur)
            cur = []
        else:
            cur.append(l)
    pages.append(cur)
    out = []
    for pg in pages:
        cut = len(pg)
        seen_body = False
        for k, l in enumerate(pg):
            if l.strip():
                if seen_body and k > 0 and not pg[k - 1].strip() and FN_START.match(l):
                    cut = k
                    break
                if seen_body and FN_ONE.match(l) and k >= len(pg) - 10:
                    cut = k
                    break
                seen_body = True
        body = pg[:cut]
        while body and (not body[-1].strip() or SIG.match(body[-1])):
            body.pop()
        out.extend(body)
    return out


def clean_line(l):
    l = l.replace(' ', ' ')
    l = re.sub(r'^\s*[!|■]\s+', '', l)
    l = MARGIN_L.sub('', l)
    l = MARGIN_R.sub('', l)
    l = PREF.sub(' §P ', l)            # MS page reference -> break mark
    return l.strip()


def join(lines):
    out = []
    for l in lines:
        if not l:
            continue
        if out and re.search(r'[A-Za-z]-$', out[-1]) and re.match(r'^[A-Za-zþȝ3]', l):
            out[-1] = out[-1][:-1] + l
        else:
            out.append(l)
    return out


THORN = re.compile(r'[\]\)\}|J\\j]\s?[>?»]|f\?(?=[a-z])')
YOGH_WORDS = re.compile(r'\b3\s+(if|yf|e|et|it|our|ou)\b')


def clean_text(t):
    t = t.replace('e\\o]>', 'cloþ').replace('e\\o\\>', 'cloþ')
    t = re.sub(r'\b6(?=[\]\)\\J]\s?[>?])', 'o', t)               # '6\\>er' = oþer
    t = THORN.sub('þ', t)                                     # ]? ]> J? J> }> |? )> \\> j> J» -> þ
    t = re.sub(r'\\(?=[a-z])', 'þ', t)                        # '\\at' -> þat, 'o\\er' -> oþer
    t = re.sub(r'\bIp(?=(?:ou|e|en|er|at|is|ei|ere|us)\b|er-)', 'þ', t)   # 'Ipou' -> þou
    t = re.sub(r'(?<=[a-z])lp(?=er\b)', 'þ', t)              # 'oulper' -> ouþer
    t = re.sub(r'\[[^\[\]]{0,600}\]', '', t)                       # editor's insertions and notes (inner first)
    t = re.sub(r'\[[^\[\]]{0,600}\]', '', t)
    t = re.sub(r'[\[\]]', '', t)
    t = t.replace("?'", 'r')                                       # italic expansions read by the OCR
    t = re.sub(r'(?<=[a-z])\?i', 'n', t)
    t = re.sub(r'(?<=[a-z])[/7][it]', 'h', t)
    t = t.replace('vv', 'w')
    t = YOGH_WORDS.sub(lambda m: 'ȝ' + m.group(1), t)
    t = re.sub(r'(?<=[A-Za-zþȝ])3(?=[A-Za-zþȝ])', 'ȝ', t)
    t = re.sub(r'(?<![\w])3(?=[a-zþ])', 'ȝ', t)
    t = re.sub(r'(?<=[ouwOUW])3\b', 'ȝ', t)
    t = re.sub(r'(?<=[A-Za-z])\}(?=[A-Za-z])', 'ȝ', t)
    t = re.sub(r'(?<![\w])\}(?=[a-z])', 'ȝ', t)
    t = re.sub(r'(?<![\w])5(?=(?:yf|if|ef)\b)', 'ȝ', t)
    t = re.sub(r'(?<=[a-z])5(?=[a-z])', 'ȝ', t)
    # footnote reference numerals: glued to a word, or after a word's final point ('ape.4')
    t = re.sub(r'(?<=[A-Za-zþȝ,;:\')])\d{1,2}(?!\d)', '', t)
    t = re.sub(r'(?<=[A-Za-zþȝ]\.)\d{1,2}(?![\d.])', '', t)
    # free-standing reference numerals; figures before a measure or count word are kept
    def free(m):
        nxt = m.group(2)
        return m.group(0) if nxt.lower().strip('.,;:') in UNITS else ' ' + nxt
    t = re.sub(r'(?<=\s)(\d{1,2})\s+(\S+)', free, t)
    t = re.sub(r'(?<=\s)\d{1,2}(?=\s*[.,;:]?\s*$)', '', t)
    t = re.sub(r'\s[*»■|]+(?=\s)|(?<=\w)\*', ' ', t)
    t = re.sub(r'\s+([.,;:])', r'\1', t)
    return re.sub(r'\s+', ' ', t).strip()


def segment(sec_lines):
    lines = join([clean_line(l) for l in sec_lines])
    # 'P. 195. — For ...': the dash only separates Henslow's page reference from the text
    lines = [re.sub('§P\\s*[—–]\\s*', '§P ', l) for l in lines]
    text = '\n'.join(lines)
    # positions of heading terminators
    dashes = [m for m in re.finditer(r'[—–]', text)]
    starts = []      # (heading_start, dash_start, dash_end)
    line_starts = [0] + [m.end() for m in re.finditer('\n', text)]

    def line_of(pos):
        lo, hi = 0, len(line_starts) - 1
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if line_starts[mid] <= pos:
                lo = mid
            else:
                hi = mid - 1
        return lo

    def para_start(k):
        if k == 0:
            return True
        prev = lines[k - 1].rstrip()
        return bool(re.search(r'[.!?:;\]—][\s\d*\'"]*$', prev)) or lines[k].startswith('§P')

    prev_line = -1
    for m in dashes:
        d = line_of(m.start())
        before = text[line_starts[d]:m.start()]
        floor = max(0, d - 3, prev_line + 1)
        if d <= prev_line:
            # a second heading on the line of the previous one: it opens after the last sentence end
            seg = text[starts[-1][2]:m.start()].rstrip(' .;:,\n')
            k = max(seg.rfind('. '), seg.rfind('; '))
            hs = starts[-1][2] + k + 2 if k >= 0 else starts[-1][2]
        else:
            # the last line holding heading words: this one, or the one before if the dash opens the line
            e = d if (before.strip() or d == floor) else max(d - 1, floor)
            s = e
            while s > floor and not para_start(s):
                s -= 1
            if not para_start(s):
                s = e
            hs = line_starts[s]
        if starts and hs < starts[-1][2]:
            hs = starts[-1][2]
        starts.append((hs, m.start(), m.end()))
        prev_line = d
    # Henslow's MS page reference opens a paragraph: a break even where the MS has no rubric
    for m in re.finditer('§P', text):
        p = m.start()
        if any(hs <= p + 3 and ds >= p for hs, ds, de in starts):
            continue
        if any(hs <= p < ds for hs, ds, de in starts):
            continue
        starts.append((p, p, m.end()))
    starts.sort()
    entries = []
    for i, (hs, ds, de) in enumerate(starts):
        nxt = starts[i + 1][0] if i + 1 < len(starts) else len(text)
        raw_head = text[hs:ds].replace('\n', ' ')
        body = text[de:nxt].replace('\n', ' ')
        entries.append((raw_head, body))
    pre = text[:starts[0][0]] if starts else text
    return entries, pre


def main():
    src, outp = sys.argv[1], sys.argv[2]
    L = open(src, encoding='utf-8').read().splitlines()
    out, log, dropped = [], [], []
    pos = 0
    for code, gname, rx_start, rx_end, rx_anchor in SECTIONS:
        a = find(L, rx_start, pos)
        b = find(L, rx_end, a + 1)
        pos = b
        sec = L[a + 1:b]
        anc = find(sec, rx_anchor)
        sec = sec[anc:]
        for scode, rs, re_, incl in EXCLUDE:
            if scode != code:
                continue
            i = find(sec, rs)
            j = len(sec) if re_ is None else find(sec, re_, i)
            if re_ is not None and incl:
                j += 1
            log.append(f'{code}: excluded {j - i} lines from "{sec[i].strip()[:40]}"')
            sec = sec[:i] + sec[j:]
        body = page_bodies(sec)
        ents, pre = segment(body)
        if pre.strip():
            log.append(f'{code}: text before first heading: {pre.strip()[:80]!r}')
        carry = ''       # a rubric whose recipe text is empty belongs to the next heading ('Anoþer. — To make ...')
        for k, (raw_head, raw_body) in enumerate(ents):
            h2 = THORN.sub('þ', raw_head)
            editorial = bool(re.match(r'^\s*(?:§P\s*)?\[[^\]]*\]?[\s\d.^~]*$', h2)) or 'Heading omitted' in h2
            head = clean_text(raw_head.replace('§P', ' '))
            head = head.strip(' .,;:').strip()
            body = clean_text(raw_body.replace('§P', ' ')).lstrip('—– ').strip()
            if editorial:
                head = ''
            rubric_split = False
            if not head and not editorial:
                # a rubric whose dash the OCR lost: 'Si quis habet ... fetentem. Take ...'
                mr = re.match(r'^([A-Zȝ][^.:]{2,110}?)[.:]\s+((?:Take|Tak|Nym|Nyme|Make|Furst)\b.*)$', body)
                if mr and len(mr.group(1).split()) <= 18:
                    head, body, rubric_split = mr.group(1).strip(), mr.group(2), True
            if carry:
                head = (carry + '. ' + head) if head else carry
                carry = ''
            if not re.search(r'[A-Za-zþȝ]{2}', body):
                if head and k + 1 < len(ents) and not raw_body.strip(' \n.'):
                    carry = head
                    log.append(f'{code}: rubric "{head[:40]}" joined to the next heading')
                else:
                    dropped.append(f'{code}: "{head[:50]}" (no MS text left)')
                continue
            if rubric_split:
                log.append(f'{code}: rubric without dash split off: "{head[:40]}"')
            out.append({'head': head, 'basis': 'original' if head else 'none',
                        'att': bool(head) or editorial, 'group': gname, 'text': body})
    entries = [{'id': f'e{i:04d}', 'heading': e['head'], 'heading_label': '', 'heading_verse': '',
                'group': e['group'], 'heading_basis': e['basis'], 'break_attested': e['att'],
                'subentries': [e['text']]} for i, e in enumerate(out, 1)]
    doc = {
        'work_id': 'henslow_1899',
        'family_id': 'henslow_1899',
        'title': 'Medical Works of the Fourteenth Century (recipe transcripts of MSS. A-D)',
        'author': 'anonymous (ed. J. Henslow)',
        'language': 'enm',
        'date': '14th c. (MSS. c. 1400); ed. 1899',
        'genre': 'RECIPE',
        'genre_basis': 'catalogue subject: medical recipe books (receipts with rubric headings), with some dye '
                       'and colour recipes and charms',
        'source': ('external/phase800_corpora/henslow_1899/henslow_1899_djvu.txt (archive.org '
                   'medicalworksoffo00hens, DjVu OCR of G. Henslow, Medical Works of the Fourteenth Century, London: '
                   'Chapman and Hall 1899)'),
        'licence_class': 'open',
        'entry_level': 'recipe',
        'break_basis': 'author',
        'subentry_basis': 'none',
        'entries': entries,
        'removed': REMOVED + ' Log: ' + ' | '.join(log) + '. Entries dropped with no MS text: ' + '; '.join(dropped),
        'notes': NOTES.replace('{n}', str(len(entries))),
    }
    json.dump(doc, open(outp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('entries', len(entries))
    for l in log + dropped:
        print('  ', l)


REMOVED = (
    'title pages, preface, Skeat\'s explanatory introduction and remarks, the editor\'s description of each '
    'manuscript, the list of plants (pp. 147-) and the index; running heads (MS. [A] 3), signatures, margin line '
    'numbers, Henslow\'s MS page references (P. 160.), all footnotes and footnote reference numerals, the '
    'editor\'s square-bracket insertions, emendations and summaries ([sic], [o]lyf, [Heading omitted.], [Then '
    'follow ...]); in MS. [B] the Book of Ypocras on the moon (before p. 25), a section rubric with the editor\'s '
    'note of 169 omitted headings, and the editor\'s closing list of further headings; in MS. [C] the verse '
    'preface, the rubric with the journey prognostics by sun-sign (Sol in Aquario ...) and the closing passages on '
    'gathering times of herbs and pharmacy symbols (not recipes); in MS. [A] Galen\'s diet and bleeding by months '
    '(P. 200-201, a regimen, not recipes); in MS. [D] the same regimen\'s heading and three recipe headings whose '
    'text Henslow omitted as repeats of other MSS; one MS. [A] item whose text Henslow replaced by a bracketed '
    'summary (Pro lapide).')
NOTES = (
    'Entries: {n} recipes (with some dye and colour recipes at the start of MS. [A] and some charms), cut at the '
    'rubric heading that ends with " — " in Henslow\'s print; group = manuscript (A: Henslow\'s own MS, complete '
    'English part; B, C, D: Henslow\'s selections, which he says avoid recipes already in A). Henslow\'s order is '
    'kept. Headings are the MS rubrics (English or Latin: "For the dryȝe couȝ", "Alia", "Item"); where Henslow '
    'supplied a heading in brackets or noted it omitted, heading is empty (basis none). Subentries: one string per '
    'recipe (the OCR\'s line breaks do not give reliable paragraphs). Breaks: the " — " rubric (break_attested '
    'true); where a recipe has no rubric but Henslow sets his MS page reference before it (P. 189. A playstre ...), '
    'that paragraph start is also a break (heading empty, break_attested false); one rubric whose dash the OCR lost '
    'was split off by rule (Si quis habet anelitum ...). Recipes with neither a rubric nor a page reference cannot '
    'be found in the OCR (indentation is lost) and stay inside the recipe before them (e.g. "Goud tret y-preuyd" '
    'inside "For stretnisse of þy brest"), so a few entries hold two recipes; the longest entries (300-500 words) '
    'are of this kind or are long wound-salve recipes. OCR QUALITY IS POOR: thorn is printed in the '
    'source but read by the OCR as b, p, ]?, ]>, J?, J>, }>, |?, )> and others; the bracket-type digraphs were '
    'mapped to þ (fixed rule), but word-initial b/p for þ (be, pe, bat, pat = þe, þat) cannot be told from real '
    'b/p and were left, so the same word appears in up to three spellings. Yogh is read as 3 (and } or 5): 3 inside '
    'a word or opening a word before a letter -> ȝ; word-final 3 only after o/u/w. Italic letters of Henslow\'s '
    'expansions are often garbled ("porciomi", "vppow"); fixed mappings repaired (?\' -> r, ?i -> n, t/i -> th, '
    'vv -> w), the rest left. Footnote reference numerals were removed by rule (glued to a word, or free-standing '
    'unless followed by a measure word), so a few genuine figures in the MS text are lost and a few markers may '
    'remain. Remaining OCR debris (b<-r-to, remenau??t, 1103 for no3t, $i£) is left as read. Line-end hyphens '
    'joined (compounds such as fynel-rotes lose the hyphen when split at a line end). Validator edge flags (3, 2, '
    '4, 7, 9, 12, fol) are figures of the MS text (3 dayes, .12. leuys, cop-fol), not apparatus; one footnote '
    'marker "2" before "leuys" (e0149) survived the rule and "2" in the OCR form "sta»2pe" (e0143) is debris. '
    'Family: none fixed; dependence inside the work: Henslow '
    'notes that many recipes are common to several MSS (A and B from a common source; Gratia dei, Saue, the drink of '
    'Antioch recur across A-D), and C opens with the same verse preface as Sloane 1314. No verbatim overlap with the '
    'Treasure of pore men was noticed while reading (not checked systematically). break check (recipe): 20/20 '
    'correct, seed 800 (all 20 at MS rubrics). break check (group = MS): 3/3 group breaks correct (all there '
    'are; the group level has only 4 units).')


if __name__ == '__main__':
    main()
