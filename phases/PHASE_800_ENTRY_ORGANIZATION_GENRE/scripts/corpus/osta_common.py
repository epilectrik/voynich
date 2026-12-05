# -*- coding: utf-8 -*-
"""PHASE_800 corpus helpers for the OSTA / HSMS semi-paleographic transcriptions (ASTRO set). Regex only; the
transcription files are untrusted data and nothing in them is executed.

Brace codes are resolved innermost-first into marker lines:
  @@ITEM <HSMS id>   item boundary from a {RMK: HSMS-nnnn-nnnn: ...} remark (catalogue item)
  @@RUB <text>       rubric
  @@TABLE            a dropped table, diagram or multi-column table block (DIAG, chosen CB columns)
  @@BIGINIT          a large initial (IN6 and above): a major division
  @@PARA             paragraph mark (% in the transcription)
Dropped codes: remarks, running heads, signatures, catchwords, miniatures, illustrations, blanks, symbols.
Kept inline (code removed): columns, initials, Latin / Greek words of the text.
Bracket conventions (HSMS): (x)[y] = print/manuscript reading x corrected to y by the transcriber -> x kept;
[y] alone = supplied by the transcriber -> dropped; [+] joiner -> dropped; ((x)) = the source's own parentheses;
<<x>> = superscript letters -> rejoined; <x> = abbreviation expanded by the transcriber -> NOT expanded: the
supplied letters are removed and a combining macron (U+0304) on the preceding letter marks the abbreviation.
c' -> ç, n~ -> ñ. End-of-line and mid-word hyphens are joined.
"""
import re
import unicodedata

INNER = re.compile(r'\{([^{}]*)\}')
CODE = re.compile(r'^\s*(=?[A-Z]+=?)(\d*)\s*[.:]?\s?')
MACRON = '̄'
DROPCAP = '\x02'


class Converter:
    """drop: codes removed with their content; table: codes that become @@TABLE; heads: running heads kept as
    @@HEAD markers (for book groups) instead of being dropped."""

    def __init__(self, drop=('HD', 'SG', 'CW', 'MIN', 'ILL', 'BLNK', 'SYMB', 'GL', 'AD'), table=('DIAG',),
                 table_columns=(), inline=('LAT', 'GRK', 'GER', 'CB'), big_initial=6, heads=False,
                 initial_para=False):
        self.drop, self.table, self.table_columns = set(drop), set(table), set(table_columns)
        self.inline, self.big_initial, self.heads = set(inline), big_initial, heads
        self.initial_para = initial_para     # manuscripts: every painted initial opens a paragraph
        self.log = {}

    def _count(self, k):
        self.log[k] = self.log.get(k, 0) + 1

    def _handle(self, m):
        body = m.group(1)
        cm = CODE.match(body)
        if not cm:
            self._count('uncoded brace')
            return body
        code, num = cm.group(1).strip('='), cm.group(2)
        rest = body[cm.end():]
        self._count(code)
        if code == 'RMK':
            mm = re.match(r'\s*(HSMS-\d+-\d+)', rest)
            return f'\n@@ITEM {mm.group(1)}\n' if mm else ' '
        if code == 'RUB':
            rest = rest.replace('\n@@BIGINIT\n', ' ').replace('\n@@PARA\n', ' ').replace('%', ' ')
            return '\n@@RUB ' + rest.replace('\n', ' ') + '\n'
        if code == 'HD' and self.heads:
            return '\n@@HEAD ' + rest.replace('\n', ' ') + '\n'
        if code == 'IN':
            if num and int(num) >= self.big_initial:
                return '\n@@BIGINIT\n' + DROPCAP
            return ('\n@@PARA\n' if self.initial_para else ' ') + DROPCAP
        if code == 'CB' and num in self.table_columns:
            return '\n@@TABLE\n'
        if code in self.table:
            return '\n@@TABLE\n'
        if code in self.drop:
            return ' '
        if code in self.inline:
            return '\n' + rest + '\n' if code == 'CB' else rest
        self._count('unknown:' + code)
        return rest

    def convert(self, t):
        t = re.sub(r'\[fol\.[^\]]*\]', '\n', t)
        self.log['%n code'] = len(re.findall(r'%\d+', t))
        t = re.sub(r'\[?%\d+\]?', ' ', t)                       # "%2": a space/omission code, not a paragraph
        for _ in range(20):
            t2 = INNER.sub(self._handle, t)
            if t2 == t:
                break
            t = t2
        if '{' in t or '}' in t:
            self._count('unbalanced brace')
            t = t.replace('{', ' ').replace('}', ' ')
        t = t.replace('((', '\x05').replace('))', '\x06')       # the source's own parentheses
        t = t.replace('[+]', '')
        t = t.replace('[...]', '\n@@LACUNA\n')                   # lost text (missing leaves)
        # manuscripts: (^x) = deleted by the scribe -> dropped; [^y] = the scribe's own insertion -> kept
        t = re.sub(r'\(\^[^()]*\)', '', t)
        t = re.sub(r'\[\^([^\[\]]*)\]', r'\1', t)
        t = t.replace("&'", '&')                                 # Tironian et
        # guide letter for the rubricator before an initial: "(e)Enel", "E(E)t" -> the initial only
        t = re.sub(DROPCAP + r'(\s*)\(([^\W\d_])\)(?=[^\W\d_])', DROPCAP + r'\1', t)
        t = re.sub(DROPCAP + r'(\s*)([^\W\d_])\(([^\W\d_])\)',
                   lambda m: DROPCAP + m.group(1) + m.group(2) if m.group(2).lower() == m.group(3).lower()
                   else m.group(0), t)
        # an initial never painted, supplied by the transcriber right after the initial code: kept ("[E]l")
        t = re.sub(DROPCAP + r'(\s*)\[([A-ZÇ])\]', DROPCAP + r'\1\2', t)
        t = re.sub(r'\(([^()\[\]]*)\)\[([^\[\]]*)\]', r'\1', t)  # (reading)[correction] -> reading
        for _ in range(5):   # supplied text (innermost first), then scribal insertions that contained it
            t2 = re.sub(r'\[(?!\^)[^\[\]]*\]', '', t)
            t2 = re.sub(r'\[\^([^\[\]]*)\]', r'\1', t2)
            if t2 == t:
                break
            t = t2
        t = re.sub(r'\(([^()]*)\)', r'\1', t)                    # reading marked erroneous, kept
        t = t.replace('\x05', '(').replace('\x06', ')')
        t = re.sub(r'<<([^<>]*)>>', r'\1', t)                    # superscript letters
        t = re.sub(r'([^\W\d_])<[^<>]*>', lambda m: m.group(1) + MACRON, t)   # abbreviation, not expanded
        t = re.sub(r'<[^<>]*>', '', t)
        t = t.replace("c'", 'ç').replace("C'", 'Ç').replace('n~', 'ñ').replace('N~', 'Ñ')
        t = t.replace('%', '\n@@PARA\n').replace('$', '')       # '$': damaged-letter mark (2 in REP)
        t = re.sub(DROPCAP + r'\s*([^\W\d_])([^\W\d_])',
                   lambda m: m.group(1) + (m.group(2).lower() if m.group(2).isupper() else m.group(2)), t)
        t = t.replace(DROPCAP, '')
        t = re.sub(r'(?<=[^\W\d_]|' + MACRON + r')-[ \t]*(?:\n[ \t]*)*(?=[a-zçñ])', '', t)   # hyphenation
        t = unicodedata.normalize('NFC', t)
        return t


def sections(t, split_after_table=True, no_merge=None):
    """Marker stream -> list of sections: {'item','rub','paras':[(marked, text)],'start','head'} in order.
    start: 'rub' | 'item' | 'biginit' | 'table' | 'begin'. A rubric ending in '+' absorbs the next rubric
    fragment (an empty {RUB.} marks the continuation space), unless no_merge matches that fragment."""
    out = []
    item, head, lacuna = None, None, False
    cur = {'item': item, 'rub': None, 'paras': [], 'start': 'begin', 'head': head, 'after_lacuna': False}
    buf, marked, after_table = [], False, False

    def end_para():
        nonlocal buf, marked
        txt = re.sub(r'\s+', ' ', ' '.join(buf)).strip()
        if re.search(r'[^\W\d_]', txt):
            cur['paras'].append((marked, txt))
        buf, marked = [], False

    def new(start, rub=None):
        nonlocal cur, after_table, lacuna
        end_para()
        out.append(cur)
        cur = {'item': item, 'rub': rub, 'paras': [], 'start': start, 'head': head, 'after_lacuna': lacuna}
        after_table, lacuna = False, False

    for ln in t.split('\n'):
        s = ln.strip()
        if not s:
            continue
        if s.startswith('@@ITEM '):
            item = s[7:].strip()
            new('item')
        elif s.startswith('@@HEAD '):
            head = re.sub(r'\s+', ' ', s[7:]).strip()
            if not cur['paras'] and not buf:
                cur['head'] = head
        elif s.startswith('@@RUB'):
            r = re.sub(r'\s+', ' ', s[5:]).strip()
            if not r.strip(' +'):
                continue        # empty rubric space or a bare "+" (continuation marks of a "+" rubric)
            if cur['rub'] and cur['rub'].endswith('+') and not (no_merge and no_merge.search(r)):
                cur['rub'] = cur['rub'][:-1].rstrip() + ' ' + r      # rubric continued ("+")
                cur.setdefault('merged', 0)
                cur['merged'] += 1
            else:
                new('rub', r)
        elif s == '@@BIGINIT':
            if cur['paras'] or buf:
                new('biginit')
        elif s == '@@LACUNA':
            end_para()
            lacuna = True
            cur['lacunae'] = cur.get('lacunae', 0) + 1
        elif s == '@@TABLE':
            end_para()
            if cur['paras']:
                after_table = True
        elif s == '@@PARA':
            end_para()
            marked = True
        else:
            if after_table and split_after_table:
                new('table')
            buf.append(s)
    end_para()
    out.append(cur)
    for x in out:
        if x['rub']:
            x['rub'] = x['rub'].rstrip(' +')
    return [x for x in out if x['paras'] or x['rub']]


def tidy(s):
    s = re.sub(r'\s+([.,;:])(?=\s|$)', r'\1', s)
    return re.sub(r'\s+', ' ', s).strip()
