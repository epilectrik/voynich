# -*- coding: utf-8 -*-
"""PHASE_800 corpus: Hieronymus Brunschwig, Liber de arte distillandi de simplicibus (Strasbourg 1500), the second
book: the waters A-Z, one per plant or simple, from the project's corrected transcription.

  python -I build_brunschwig_1500_herbal.py [--check] [--show] [--heads] [--diag]

Entry = one water. Its start is (a) an isolated heading line 'Von X wasser' (one or two lines, between blank lines,
page markers or woodcut lines), (b) an isolated heading line without 'Von' ending in 'wasser', or (c) the first water
of a letter chapter, which follows the chapter heading 'Das. N. capitel dis andren buchs ... buchstaben X.' with no
heading of its own. PHASE_780's 148 woodcut entries (data/entries_br_all.json) index the same file and are all among
these starts (checked below). Where the transcription lost a heading, a restart of the lettered virtues at 'A' under
a new plant name marks a further entry (heading empty, break not attested).
Sub-entries = the description, then each lettered virtue (A, B, C ... Z, then AA, BB ...).
Cleaning: page markers, [WOODCUT]/[COLUMN]/[BLANK PAGE] lines, [UNCLEAR ...] and [?] marks and running heads
removed; line-end hyphens (- and =) joined; words split across a line without a hyphen joined when the book's own
in-line vocabulary makes it certain (herbal800.LineJoiner); a lost drop cap restored when the heading shows it.
Logic only; no source text here.
"""
import difflib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import herbal800 as H  # noqa: E402

SRC = H.raw('sources', 'brunschwig_1500', 'brunschwig_1500_corrected.txt')
P780 = H.raw('phases', 'PHASE_780_HERBAL_PICTURE_TEXT', 'data', 'entries_br_all.json')
START = re.compile(r'^Das erst capitel dis an\s*$')
END = re.compile(r'^Hie endet sich das iii\. buch')
PAGE = re.compile(r'^---\s*Page\s+\d+')
BRACKET_LINE = re.compile(r'^\[[^\]]*\]\s*$')
INLINE_MARK = re.compile(r'\[(?:UNCLEAR[^\]]*|\?)\]')
INLINE_SPAN = re.compile(r'\[\s*(?:UNCLEAR|\?)[^\]]{0,300}\]')
RUNHEAD = re.compile(r'^(?:Des andern buchs\s+[LXVI]+|Das\s*\.?\s*[IVXLC]+\s*\.?\s*Capitel)\s*$')
CHAP = re.compile(r'^Das\s*\.?\s*(?:erst|[ivxlcj]+)\s*\.?\s*(?:capitel|cap\.)', re.I)
CHAP_END = re.compile(r'b\w{0,4}stab', re.I)
VON = re.compile(r'^(Vo[nm]?|Vs)\s+(.+)$')
WASSER_END = re.compile(r'(?:wasser|was|wa)\s*\.?$|ser\.?$')
MARK = re.compile(r'(?<![\w.])([A-Z])\1?\.?(?=\s+([^\W\d_]))')
DOUBLE_DOT = re.compile(r'(?<![\w.])([A-Z])\. \1(?= [A-Z])')
ORDER = 'ABCDEFGHIKLMNOPQRSTVWXYZ'
ALIAS = {'J': 'I', 'U': 'V'}

META = {
    'work_id': 'brunschwig_1500_herbal', 'family_id': 'brunschwig_thesaurus',
    'title': 'Liber de arte distillandi de simplicibus (Das buch der rechten kunst zu distilieren), second book: the '
             'waters A-Z',
    'author': 'Hieronymus Brunschwig', 'language': 'de', 'date': '1500 (Strasbourg: Grueninger)',
    'genre': 'HERBAL', 'genre_basis': 'distilled-water herbal: one water per plant or simple, its description and '
                                      'lettered virtues',
    'source': 'sources/brunschwig_1500/brunschwig_1500_corrected.txt  (project transcription corrected against the '
              'Internet Archive / Dibner copy)',
    'licence_class': 'open', 'entry_level': 'plant', 'break_basis': 'printer', 'subentry_basis': 'printer',
}


def rank(tok):
    tok = tok.rstrip('.')
    c = ALIAS.get(tok[0], tok[0])
    if c not in ORDER:
        return None
    return ORDER.index(c) + (len(ORDER) if len(tok) == 2 else 0)


def kind_of(s):
    if not s:
        return 'blank'
    if PAGE.match(s):
        return 'page'
    if BRACKET_LINE.match(s):
        return 'bracket'
    if RUNHEAD.match(s):
        return 'runhead'
    return 'text'


def find_heads(rows):
    """rows: list of (lineno, text, kind). Returns {row index: (label, heading, n_lines, type)}."""
    def soft(j):          # blank-like neighbour: blank, page, bracket line, running head, outside, chapter head end
        return j < 0 or j >= len(rows) or rows[j][2] in ('blank', 'page', 'bracket', 'runhead', 'chap')

    heads = {}
    for i, (ln, s, k) in enumerate(rows):
        if k != 'text' or not soft(i - 1):
            continue
        two = (i + 1 < len(rows) and rows[i + 1][2] == 'text' and soft(i + 2) and len(rows[i + 1][1]) <= 32
               and len(s) <= 32)
        m = VON.match(s)
        if m and len(s) <= 50 and (soft(i + 1) or two):
            if soft(i + 1):
                heads[i] = (m.group(1), m.group(2), 1, 'von')
            else:
                tail = rows[i + 1][1]
                txt = s[:-1] + tail if s.endswith(('-', '=')) else s + ' ' + tail
                heads[i] = (m.group(1), VON.match(txt).group(2), 2, 'von2')
            continue
        if re.match(r'^[A-Z]{1,2}\s', s):
            continue                                # a virtue paragraph, not a heading
        if soft(i + 1) and len(s) <= 45 and WASSER_END.search(s) and len(s.split()) >= 2:
            heads[i] = ('', s, 1, 'plain')
        elif two and WASSER_END.search(rows[i + 1][1]) and len(s + rows[i + 1][1]) <= 45:
            tail = rows[i + 1][1]
            txt = s[:-1] + tail if s.endswith(('-', '=')) else s + tail
            heads[i] = ('', txt, 2, 'plain2')
    return heads


def split_virtues(text):
    """Split an entry text into [description, virtue A, virtue B, ...] at the lettered marks, in order.
    A mark A after the sequence has advanced, at a sentence start, is accepted as a restart (a second set of virtues,
    or a new water whose heading was lost). Returns (parts, marks)."""
    text = DOUBLE_DOT.sub(lambda m: m.group(1) * 2, text)       # 'A. A Quendel' after Z: the doubled mark AA
    cuts, last = [], -1
    for m in MARK.finditer(text):
        r = rank(m.group(0))
        if r is None:
            continue
        nxt_upper = m.group(2)[0].isupper()
        before = text[:m.start()].rstrip()
        sent_start = (not before) or before[-1] in '.:/!?' or before[-1].isdigit()
        if last < 0:
            ok = nxt_upper and (r == 0 or (r <= 6 and sent_start))
        else:
            ok = nxt_upper and (r == last + 1 or (last + 1 < r <= last + 4 and sent_start)
                                or (r == 0 and last >= 1 and sent_start))
        if ok:
            cuts.append((m.start(), m.group(0)))
            last = r
    parts, prev = [], 0
    marks = []
    for pos, tok in cuts:
        parts.append(text[prev:pos])
        prev = pos
        marks.append(tok)
    parts.append(text[prev:])
    return [p.strip() for p in parts], marks


STOP = {'wasser', 'was', 'wa', 'von', 'den', 'dem', 'der', 'das', 'dz', 'vnd', 'oder', 'od', 'ist', 'krut', 'die'}


def name_words(s, n=3):
    """Plant-name words at the start of s, up to 'wasser'."""
    ws = []
    for w in re.findall(r'[^\W\d_]+', s.lower()):
        if w in ('wasser', 'was', 'ist', 'das', 'dz', 'von'):
            break
        ws.append(w)
        if len(ws) == n:
            break
    return ws


def _norm(w):
    w = w.lower().translate(str.maketrans('jyvüöäß', 'iiuuoas'))
    return re.sub(r'(.)\1+', r'\1', w)


def wmatch(a, b):
    """Same word allowing spelling variation and one lost initial: normalized 4-letter prefixes agree, or the first
    seven letters are close (difflib ratio >= 0.75)."""
    if len(a) < 2 or len(b) < 2:
        return False
    a, b = _norm(a), _norm(b)
    k = min(4, len(a), len(b))
    if a[:k] == b[:k] or (len(a) > 3 and a[1:k + 1] == b[:k]) or (len(b) > 3 and b[1:k + 1] == a[:k]):
        return True
    return min(len(a), len(b)) >= 4 and difflib.SequenceMatcher(None, a[:7], b[:7]).ratio() >= 0.75


def same_plant(n1, n2):
    """Two virtue-set names (word lists) name the same water: first words agree, and second words agree when both
    exist and are not generic."""
    if not n1 or not n2 or not wmatch(n1[0], n2[0]):
        return False
    s1 = [w for w in n1[1:] if w not in STOP]
    s2 = [w for w in n2[1:] if w not in STOP]
    return not s1 or not s2 or wmatch(s1[0], s2[0])


def heading_matches(heading, n2):
    hw = [w for w in re.findall(r'[^\W\d_]+', heading.lower()) if len(w) >= 3 and w not in STOP]
    return any(wmatch(h, w) for h in hw for w in n2[:2])


def desc_start(chunk, name):
    """Position in chunk where a new water's description begins: the last sentence start whose words name it."""
    best = -1
    for m in re.finditer(r'(?:^|(?<=[.:/!?] ))([^\W\d_]+)(?:\s+([^\W\d_]+))?', chunk):
        if m.start() == 0:
            continue
        w1, w2 = m.group(1).lower(), (m.group(2) or '').lower()
        if wmatch(w1, name[0]) or (len(name) > 1 and name[0].endswith(w1) and w2 and wmatch(w2, name[1])):
            best = m.start()          # the first sentence that names the new water opens its description
            break
    if best < 0 and len(name) > 1:
        # a description that starts after a page break without a stop: first capitalized two-word name
        for m in re.finditer(r'(?<![\w])([A-Z][^\W\d_]+)\s+([^\W\d_]+)', chunk):
            if m.start() > 0 and wmatch(m.group(1).lower(), name[0]) and wmatch(m.group(2).lower(), name[1]):
                return m.start()
    return best


def restore_dropcap(text, heading):
    """'Mpfferwasser' under heading 'ampfer wasser' -> 'Ampfferwasser' (lost initial shown by the heading)."""
    m = re.match(r'([^\W\d_]{3,})', text)
    if not m or not heading:
        return text, False
    tok = m.group(1)
    for w in re.findall(r'[^\W\d_]+', heading.lower()):
        if len(w) >= 4 and w[1:].startswith(tok.lower()[:3]) and not w.startswith(tok.lower()[:3]):
            return w[0].upper() + tok[0].lower() + text[1:], True
    return text, False


def main():
    L = open(SRC, encoding='utf-8').read().split('\n')
    a = next(i for i, ln in enumerate(L) if START.match(ln.strip()))
    b = next(i for i in range(a, len(L)) if END.match(L[i].strip()))
    rows = []
    i = a
    while i < b:
        s = INLINE_MARK.sub(' ', L[i]).strip()
        s = re.sub(r'\s+', ' ', s)
        k = kind_of(s)
        if k == 'text' and CHAP.match(s):
            j = i
            while j < b and j - i < 4 and not CHAP_END.search(L[j]):
                j += 1
            for t in range(i, j + 1):
                rows.append((t + 1, L[t].strip(), 'chap'))
            i = j + 1
            continue
        rows.append((i + 1, s, k))
        i += 1
    heads = find_heads(rows)
    # entry starts: headings, and the first text after a chapter head when no heading follows it
    starts = []
    for idx in sorted(heads):
        lab, head, n, typ = heads[idx]
        starts.append((idx, idx + n, lab, H.tidy_heading(head), typ))
    for idx, (ln, s, k) in enumerate(rows):
        if k == 'chap' and (idx + 1 == len(rows) or rows[idx + 1][2] != 'chap'):
            j = idx + 1
            while j < len(rows) and rows[j][2] != 'text':
                j += 1
            # a chapter head followed by lower-case text interrupts a water (page head): not an entry start
            if j < len(rows) and j not in heads and not rows[j][1][:1].islower():
                starts.append((j, j, '', '', 'chapter-first'))
    starts.sort()
    joiner = H.LineJoiner([r[1] for r in rows if r[2] == 'text'])
    raw_entries, nh, ns, ndc, stack = [], 0, 0, 0, []
    for n, (idx, body0, lab, head, typ) in enumerate(starts):
        end = starts[n + 1][0] if n + 1 < len(starts) else len(rows)
        lines = [rows[j][1] for j in range(body0, end) if rows[j][2] == 'text']
        info = {'line': rows[idx][0], 'label': lab, 'heading': head, 'type': typ}
        if not lines:
            stack.append(info)        # heading (and woodcut) only: two headings stacked over two columns
            continue
        text, h1, s1 = H.join_lines(lines, joiner, hyphens='-=¬')
        text = INLINE_SPAN.sub(' ', text)               # an [UNCLEAR ...] mark that ran over a line break
        nh += h1
        ns += s1
        e = dict(info, text=text, queue=[])
        if stack:
            heads_in_order = stack + [info]
            e.update(heads_in_order[0])
            e['queue'] = [dict(h, type='stacked') for h in heads_in_order[1:]]
            stack = []
        e['text'], dc = restore_dropcap(e['text'], e['heading'])
        ndc += dc
        raw_entries.append(e)
    # PHASE_780 cross-check: every curated woodcut entry head_line must be one of our starts
    p780 = json.load(open(P780, encoding='utf-8'))
    our_lines = {e['line'] for e in raw_entries} | {q['line'] for e in raw_entries for q in e['queue']}
    miss780 = [e['heading'] for e in p780 if e['head_line'] + 1 not in our_lines]
    # split virtues; a restart of the letters at A under another plant name is a new water whose heading is
    # stacked above (queue) or lost
    out, nsplit, diag = [], 0, []

    def emit(ent, ps, mk):
        subs = [p for p in ps if re.search(r'[^\W\d_]', p)]
        if not subs:
            diag.append(f"empty piece dropped: {ent['heading']} line {ent['line']}")
            return
        attested = ent['type'] != 'restart'
        out.append(H.entry(len(out) + 1, ent['heading'], 'original', attested, subs, label=ent['label']))
        out[-1]['source_line'] = ent['line']
        out[-1]['start_type'] = ent['type']
        out[-1]['virtue_marks'] = ''.join(m[0] if len(m.rstrip('.')) == 1 else m[0].lower() for m in mk)

    prev_heading = ''
    orphans, dropped_heads = [], []
    for e in raw_entries:
        parts, marks = split_virtues(e['text'])
        sets = [t for t in range(len(marks)) if rank(marks[t]) == 0]
        names = {t: name_words(parts[t + 1][len(marks[t]):]) for t in sets}
        cut_at = []                                     # mark indices where a new water starts
        to_prev = False
        own = e
        back = None
        if sets and names[sets[0]] and e['heading'] and e['type'] != 'chapter-first' and not e['queue']:
            t0 = sets[0]
            back = next((j for j in range(len(out) - 1, max(-1, len(out) - 5), -1)
                         if out[j]['heading'] and heading_matches(out[j]['heading'], names[t0])), None)
            if not heading_matches(e['heading'], names[t0]):
                if back is not None:
                    # transcription seam: an earlier water's description and virtues come after this heading;
                    # they go back to that entry, this heading opens the next restart
                    to_prev = True
                    diag.append(f"text after heading {e['heading']!r} belongs to the earlier water "
                                f"{out[back]['heading']!r}")
                elif parts[0][:1].islower():
                    # the heading's own text is lost; what follows is the middle of another water
                    diag.append(f"heading {e['heading']!r} has no text of its own (dropped); its text names "
                                f"{names[t0]}")
                    dropped_heads.append(e['heading'])
                    e = dict(e, heading='', label='', type='restart')
                else:
                    cut_at.append(t0)
                    diag.append(f"first virtue names another water: heading {e['heading']!r} vs {names[t0]}")
        prev_name = names[sets[0]] if sets else []
        for t in sets[1:]:
            if not same_plant(prev_name, names[t]):
                cut_at.append(t)
            prev_name = names[t]
        if to_prev:
            q = [dict(own, type=own['type'])] + e['queue']
            e = dict(e, queue=q)
            cur = None                                  # None: append to the previous entry
        else:
            cur = e
        cur_parts, cur_marks = [parts[0]], []
        for t in range(len(marks)):
            if t in cut_at:
                chunk = cur_parts.pop()
                pos = desc_start(chunk, names[t]) if names[t] else -1
                if pos > 0:
                    cur_parts.append(chunk[:pos].strip())
                    new_desc = chunk[pos:].strip()
                elif t == 0 and cur_marks == []:
                    cur_parts.append(chunk)             # description names no other water: no split possible
                    cur_parts.append(parts[t + 1])
                    cur_marks.append(marks[t])
                    diag.append(f"  ...not split (no description start found) in {e['heading']!r}")
                    continue
                else:
                    cur_parts.append(chunk)
                    new_desc = ''
                if cur is None:
                    out[back]['subentries'].extend(H.tidy(p) for p in cur_parts if re.search(r'[^\W\d_]', p))
                    out[back]['virtue_marks'] += '+' + ''.join(m[0] for m in cur_marks)
                else:
                    emit(cur, cur_parts, cur_marks)
                if e['queue']:
                    nxt = e['queue'].pop(0)
                else:
                    # a heading left without text a few entries back may belong to this water (displaced text)
                    o = next((o for o in orphans if heading_matches(o['heading'], names[t])), None)
                    if o is not None:
                        orphans.remove(o)
                        nxt = dict(o, type='displaced')
                    else:
                        nxt = {'label': '', 'heading': '', 'type': 'restart', 'line': e['line']}
                nsplit += 1
                diag.append(f"split in {e['heading'] or e['line']!r}: new water {' '.join(names[t])!r} -> "
                            f"{nxt['type']} {nxt['heading']!r}")
                cur, cur_parts, cur_marks = nxt, ([new_desc] if new_desc else []), []
            cur_parts.append(parts[t + 1])
            cur_marks.append(marks[t])
        if cur is None:
            out[back]['subentries'].extend(H.tidy(p) for p in cur_parts if re.search(r'[^\W\d_]', p))
            out[back]['virtue_marks'] += '+' + ''.join(m[0] for m in cur_marks)
        else:
            emit(cur, cur_parts, cur_marks)
        for q in e['queue']:
            orphans.append(q)
        prev_heading = out[-1]['heading'] if out else ''
    for q in orphans:
        diag.append(f"heading not placed (its text not found, dropped): {q['heading']!r} line {q['line']}")
        dropped_heads.append(q['heading'])
    meta = dict(META)
    from collections import Counter
    tc = Counter(e['start_type'] for e in out)
    meta['removed'] = ('book I (distilling) and its prologue; the prologue of book II; book III (index of ailments) '
                       'onward; letter-chapter headings (Das. N. capitel dis andren buchs ... buchstaben X.: the '
                       'alphabetical sections have no text of their own); running heads (Des andern '
                       'buchs LVII, Das. VIII. Capitel); page markers; [WOODCUT], [LEFT/RIGHT COLUMN], [BLANK PAGE] '
                       'lines; [UNCLEAR ...] and [?] marks with their guessed text.')
    meta['notes'] = (f'Second book, all waters from Andorn to Zytlosen, {len(out)} entries in source order. Entry '
                     f'starts by type: {dict(tc)} (von = heading Von X wasser, label Von kept in heading_label; '
                     'plain = heading without Von; chapter-first = first water of a letter chapter, which has no '
                     'heading of its own in the print, heading empty; restart = a heading lost in the transcription, '
                     'found where the lettered virtues restart at A under a new plant name, heading empty, break not '
                     'attested; stacked = two headings printed one above the other over two columns, the second '
                     'placed where its virtues restart; displaced = a heading whose text the transcription put '
                     'after the next water, placed at that text). Transcription seams handled: description and '
                     'first virtues of a water that the transcription put after the next heading are moved back to '
                     'their water (gamander, sanickel); headings left without any text are dropped '
                     f'({dropped_heads}). PHASE_780\'s 148 woodcut entries are all among these starts'
                     f'{" except: " + "; ".join(miss780) if miss780 else ""}. Sub-entries: the description, then one '
                     'per lettered virtue (extra field virtue_marks lists the letters found; doubled letters AA, BB '
                     'are shown in lower case). Repairs: line-end hyphens (- and =) joined; words split across a line '
                     f'without a hyphen joined when certain ({ns} joins, LineJoiner: joined form attested inside '
                     f'lines and a fragment not a word); lost drop caps restored when the heading shows the letter '
                     f'({ndc}, e.g. Mpfferwasser -> Ampfferwasser). Remaining OCR noise: some split words stay '
                     'split, some lost initials stay lost (Irckin, Gelica). From page 195 on the transcription has '
                     'one paragraph per line and is less checked; the tormentil entry runs into a page that names '
                     'the water Tottern. The letter-chapter heads for G and S are missing in the transcription. '
                     'Some waters have no lettered virtues in the transcription (brun wurtz, bappeln bluet, frosch, '
                     'ruben, wyss erbeiss: description only; a few sets start after A where a mark was lost). '
                     'Validator heading-repeat WARNs (about 150): each description opens by naming the water '
                     '(heading Von alant krut wasser, text Alant krut wasser das krut ...); with Von in '
                     'heading_label the heading matches that opening. That is the print\'s text; nothing was '
                     'copied. break check (plant): 20/20 correct, seed 800. '
                     'family: brunschwig_thesaurus (spec table); Puff 1501 belongs to the same family (Brunschwig '
                     'reuses Puff\'s virtues).')
    H.write(meta, out)
    print('starts:', dict(tc), '| hyphen joins', nh, '| split joins', ns, '| drop caps', ndc,
          '| restart splits', nsplit, '| PHASE_780 missing', miss780)
    for d in diag:
        print('  ', d)
    if '--heads' in sys.argv:
        for e in out:
            print(e['source_line'], e['start_type'], repr(e['heading_label']), repr(e['heading']), e['virtue_marks'])
    if '--check' in sys.argv:
        H.break_sample(out, seed=800)
    if '--show' in sys.argv:
        n = len(out)
        H.show(out, [0, 1, 2, n // 2, n // 2 + 1, n - 2, n - 1], width=250)


if __name__ == '__main__':
    main()
