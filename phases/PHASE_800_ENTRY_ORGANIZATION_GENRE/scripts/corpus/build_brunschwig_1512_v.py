# -*- coding: utf-8 -*-
"""PHASE_800 corpus builder: Brunschwig, Liber de arte distillandi de compositis (Strasbourg 1512), Book V
(Thesaurus pauperum / Micarium), from the project's agent-corrected page transcription.

Usage: python -I build_brunschwig_1512_v.py <brunschwig_1512_assembled.txt> <out.json> [debug.txt]

Range: from the first chapter heading of Book V ('Das erst Capitel diss funfften buchs ...') to the
epilogue ('Nun das funffte buch volendt ist ...'). The book's preface, prayer and the introductory
paragraph before chapter I, the epilogue, the following Composita list and the errata register
('Register der Irrung') are outside the range.

The assembled file is a concatenation of overlapping transcription chunks, so some pages occur twice.
Paragraph blocks (blank-line separated) are therefore de-duplicated: a non-heading block whose
normalised word 5-grams are at least half contained in the text already kept is dropped (with short
blocks inside a dropped run). Chapter headings are recognised by 'Das <n> Capitel/Cap. ... diss buchs ...
leren/sagen ...'; bare 'Das XX. Capitel', 'Des fünfften buchs', folio numerals and '[running header]'
lines are running heads. Transcriber notes in brackets ([?], [WOODCUT ...], [Text begins mid-passage],
supplied words) are removed. A block that starts in lower case or follows a hyphenated block-end continues
the previous block (page breaks). A block ending in ':' (a recipe title line) is joined to the next.
Entry = paragraph (recipe); group = chapter; the chapter heading is the heading of its first paragraph.
"""
import json
import re
import sys
import unicodedata

PAGE = re.compile(r'^--- Page \d+')
LABEL = re.compile(r'^(Das\s+(?:erst|ander|\[?[IVXLl]+\.?\]?)?\s*(?:\[\?\]\s*)?(?:Capitel|Capittel|capitel|Capi\.|Cap\.|cap\.)\.?'
                   r'(?:\s+(?:di(?:ss|s|ß))\s+(?:(?:f[uüů]nf+ten?|f[uüů]nf+te|vierden|fuenfften)\s+)?(?:b[uüů]ch(?:ss|s)?|buechs|Buchs)\.?)?)'
                   r'\s*(.*)$', re.S)
TITLE_WORDS = re.compile(r'^(?:/\s*)?(?:dir|dich|sagt|sagen|würt|wurt|wuert|leren|in welchem|darin|ist|vnd|von|wie)\b', re.I)
RUNHEAD = [re.compile(p) for p in (
    r'^(?:Des|Das)\s+f(?:ue|[uüů])nf+te?n?\s+[Bb](?:ue|[uüů])ch(?:ss|s)?\.?(?:\s+[CXLVI.]+)?$',
    r'^Das\s+f(?:ue|[uüů])nf+te\s+Buch$',
    r'^[CXLVI]+\.?$',
    r'^Das\s+\[?[IVXLl]+\.?\]?\s*(?:\[\?\]\s*)?Capitel\.?$',
    r'^Das\s+Capitel\.?$',
)]


def norm(t):
    t = unicodedata.normalize('NFKD', t.lower())
    t = ''.join(ch for ch in t if not unicodedata.combining(ch))
    t = t.replace('ß', 'ss')
    t = re.sub(r'[^a-z ]', ' ', t)
    t = t.replace('v', 'u').replace('y', 'i').replace('j', 'i').replace('w', 'u')
    t = re.sub(r'(.)\1+', r'\1', t)
    t = re.sub(r'(?<=[^aeiou ])h', '', t)
    return t.split()


def shingles(toks, k=5):
    return {' '.join(toks[i:i + k]) for i in range(len(toks) - k + 1)}


def clean_block(lines):
    out = ''
    for l in lines:
        l = l.strip()
        if out.endswith('-') and not out.endswith(' -'):
            out = out[:-1] + l
        else:
            out = (out + ' ' + l) if out else l
    out = re.sub(r'\[[^\]]*\]:?', ' ', out)           # transcriber's notes and supplied words
    out = re.sub(r'(\w)=\s+(\w)', r'\1\2', out)        # Fraktur double hyphen at line end ('Vigo= len')
    out = re.sub(r'(\w)-\s+([a-zäöüß])', r'\1\2', out)  # hyphen left inside a joined line ('verfeuu- lung')
    return re.sub(r'\s{2,}', ' ', out).strip()


def heading_of(text):
    m = LABEL.match(text)
    if not m:
        return None
    label, rest = m.group(1).strip(), m.group(2).strip()
    if rest and TITLE_WORDS.match(rest) and ('Capitel' in label or 'Cap' in label or 'cap' in label):
        return label, rest.lstrip('/ ').strip()
    return None


def main():
    src, outp = sys.argv[1], sys.argv[2]
    dbg = open(sys.argv[3], 'w', encoding='utf-8') if len(sys.argv) > 3 else None
    L = open(src, encoding='utf-8').read().splitlines()
    a = next(i for i, l in enumerate(L) if l.startswith('Das erst Capitel diss funfften buchs'))
    b = next(i for i, l in enumerate(L) if l.startswith('Nun das funffte buch volendt ist'))
    # 1. blocks with page-break flags
    raw, cur, after_page = [], [], False
    for i in range(a, b):
        l = L[i]
        if PAGE.match(l):
            if cur:
                raw.append((after_page, cur))
                cur = []
            after_page = True
            continue
        if not l.strip():
            if cur:
                raw.append((after_page, cur))
                cur, after_page = [], False
            continue
        cur.append(l)
    if cur:
        raw.append((after_page, cur))
    # 2. clean, classify
    items = []      # (kind, text, after_page)  kind: H heading, P paragraph
    n_run = 0
    for ap, lines in raw:
        t = clean_block(lines)
        if not t:
            continue
        if any(rx.match(t) for rx in RUNHEAD):
            n_run += 1
            continue
        h = heading_of(t)
        if h:
            items.append(('H', h, ap))
            continue
        # running head fused to a paragraph: 'Das XXIIII. Capitel. Wer aber ...'
        m = re.match(r'^Das\s+[IVXL]+\.\s+Capitel\.?\s+(?=\S)', t)
        if m:
            t = t[m.end():]
            n_run += 1
        items.append(('P', t, ap))
    # 3. de-duplicate (overlapping transcription chunks)
    seen, kept, dropped = set(), [], []
    for idx, (k, t, ap) in enumerate(items):
        if k == 'H':
            kept.append([k, t, ap])
            continue
        s = shingles(norm(t))
        c = len(s & seen) / len(s) if s else 0.0
        if s and c >= 0.5 and len(norm(t)) >= 8:
            dropped.append(t)
            kept.append(['D', t, ap])
        else:
            kept.append([k, t, ap])
        seen |= s
    # short blocks between two dropped blocks are dropped too
    for i in range(1, len(kept) - 1):
        if kept[i][0] == 'P' and len(norm(kept[i][1])) < 8 and kept[i - 1][0] == 'D' and kept[i + 1][0] == 'D':
            kept[i][0] = 'D'
            dropped.append(kept[i][1])
    seq = [x for x in kept if x[0] != 'D']
    # two consecutive headings with the same title (heading transcribed on both sides of a page break)
    seq2 = []
    for x in seq:
        if x[0] == 'H' and seq2 and seq2[-1][0] == 'H':
            prev = set(norm(seq2[-1][1][1]))
            curw = set(norm(x[1][1]))
            if prev and len(prev & curw) / len(prev | curw) > 0.6:
                dropped.append('HEADING ' + ' '.join(seq2[-1][1]))
                seq2[-1] = x
                continue
        seq2.append(x)
    # a truncated heading repeated a few paragraphs before the full heading of the same chapter
    # (one page transcribed twice): drop the earlier one when its content words recur in the later one
    STOP = set('dich dir leren leren wurt wirt wuert sagen sagt dis diss buchs buch funften funfften capitel '
               'wie man einem eim menschen mensch helfen sol ist von der die das dem den vnd und zum zu ein'.split())

    def content(t):
        return {w for w in norm(t) if len(w) >= 4 and w not in STOP}
    heads = [i for i, x in enumerate(seq2) if x[0] == 'H']
    drop_h = set()
    for h1, h2 in zip(heads, heads[1:]):
        if h2 - h1 <= 7:
            c1, c2 = content(seq2[h1][1][1]), content(seq2[h2][1][1])
            if c1 and len(c1 & c2) / len(c1) >= 0.6:
                drop_h.add(h1)
                dropped.append('HEADING ' + ' '.join(seq2[h1][1]))
    seq2 = [x for i, x in enumerate(seq2) if i not in drop_h]
    # 4. join continuations, list lines and title lines
    paras = []      # [chapter_index, [subentry strings], attested]
    chapters = []
    stats = {'page_join': 0, 'list_lines': 0, 'title_lines': 0, 'head_cont': 0, 'fragments': 0}
    pending_title = None
    TITLE_LIKE = re.compile(r'^(?:(?:Ein|Eyn|Item ein|Ein ander[es]?)\b.*\b(?:f[uü]e?r|wider|zu)\b|F[uü]e?r\b|Wider\b)', re.I)
    for k, t, ap in seq2:
        if k == 'H':
            chapters.append(list(t))
            pending_title = None
            continue
        if not chapters:
            continue
        ch = len(chapters) - 1
        prev = paras[-1] if paras and paras[-1][0] == ch else None
        ntok = len(re.findall(r'[^\W\d_]+', t))
        if prev is None and t[:1].islower() and ntok <= 4 and not re.search(r'[.:!?]$', chapters[ch][1]):
            chapters[ch][1] = chapters[ch][1] + ' ' + t          # heading run on to the next block ('... wie man yme' + 'helffen sol.')
            stats['head_cont'] += 1
            continue
        if prev is not None and pending_title is None:
            last = prev[1][-1]
            hy = re.search(r'\w[-=]$', last) is not None          # hyphen or Fraktur double hyphen at the page end
            if t[:1].islower() or hy:
                prev[1][-1] = (last[:-1] + t) if hy else last + ' ' + t
                stats['page_join'] += 1
                if dbg:
                    why = 'hyph' if hy else 'lower'
                    dbg.write(f'JOIN[{why}] ...{last[-60:]} || {t[:60]}\n')
                continue
        if pending_title is not None:
            t_subs = [pending_title, t]
            pending_title = None
        else:
            t_subs = [t]
        if ntok <= 6 and len(t_subs) == 1:
            if t.rstrip().endswith(':') or TITLE_LIKE.match(t):
                pending_title = t                                  # recipe title line: goes with the next block
                stats['title_lines'] += 1
                continue
            if prev is not None:                                   # a line of an ingredient list set apart
                if prev[3]:
                    prev[1][-1] += ' / ' + t
                else:
                    prev[1].append(t)
                prev[3] = True
                stats['list_lines'] += 1
                continue
        attested = not t_subs[0][:1].islower()
        if not attested:
            stats['fragments'] += 1
        paras.append([ch, t_subs, attested, False])
        if t.rstrip().endswith(':'):
            pending_title = None
    # a paragraph that announces a preparation ('... vnd mach im diss pflaster.', '... disen tranck trincken:')
    # and the paragraph with its ingredients ('Nym ...') are one recipe: the second becomes a subentry
    ANN = re.compile(r'(?::|\b(?:diss|dis|dise|disen|disse|dissen|disem|ein|einen|also|nachgeschriben|ander)\s+(?:\w+\s+)?'
                     r'(?:pflaster|plaster|criestierung|cristierung|cristier|tranck|trank|bad|salb|puluer|latwerg|'
                     r'artzeny|artzney|syrup|sirup|wasser|confect|zepflin|pillule|pillulen|krüttern|krutern)\s*[.:]?)\s*$')
    # likewise the method paragraph that refers back to the ingredients ('Das thu in ein pfan ...',
    # 'Dis soltu sieden ...', 'Das misch vnder einander ...')
    METHOD = re.compile(r'^(?:Das|Dis|Diss|Diß|Dise|Disse)\s+(?:alles\s+|stuck\s+)?(?:thu|thů|seud|seüd|süd|sud|sied|sieds|'
                        r'misch|mische|stoss|soltu|sol\s+man|zerstoss|zerschneid|mach|temperier|puluer|leg)\b')
    merged = []
    for p in paras:
        if merged and merged[-1][0] == p[0] and (
                (re.match(r'^(?:Nym|Nim|Recipe)\b', p[1][0]) and ANN.search(merged[-1][1][-1][-60:]))
                or METHOD.match(p[1][0])):
            merged[-1][1].extend(p[1])
            stats['announce_merge'] = stats.get('announce_merge', 0) + 1
            if dbg:
                dbg.write(f'MERGE ...{merged[-1][1][-2][-50:]} || {p[1][0][:50]}\n')
            continue
        merged.append(p)
    paras = merged
    entries, last_ch = [], None
    for i, (ch, subs, attested, _) in enumerate(paras, 1):
        label, title = chapters[ch]
        first = ch != last_ch
        last_ch = ch
        entries.append({'id': f'e{i:04d}', 'heading': title if first else '',
                        'heading_label': label if first else '', 'heading_verse': '',
                        'group': f'c{ch + 1:02d}: {label} {title}'.strip(),
                        'heading_basis': 'original' if first else 'none',
                        'break_attested': attested, 'subentries': subs})
    print(stats)
    if dbg:
        for c in chapters:
            dbg.write('CHAPTER ' + ' || '.join(c) + '\n')
        for t in dropped:
            dbg.write('DROPPED ' + t[:150] + '\n')
    doc = {
        'work_id': 'brunschwig_1512_v',
        'family_id': 'brunschwig_thesaurus',
        'title': 'Liber de arte distillandi de compositis, Book V: Thesaurus pauperum (Micarium medicine)',
        'author': 'Hieronymus Brunschwig',
        'language': 'de',
        'date': '1512',
        'genre': 'RECIPE',
        'genre_basis': 'catalogue subject: medicine, popular remedies by ailment, head to foot',
        'source': ('sources/brunschwig_1512/brunschwig_1512_assembled.txt (agent-corrected transcription of the NLM copy, '
                   'Strasbourg: Grüninger 1512, assembled from chunk files), Book V'),
        'licence_class': 'open',
        'entry_level': 'recipe',
        'break_basis': 'printer',
        'subentry_basis': 'printer',
        'entries': entries,
        'removed': ('Books I-IV; Book V preface, prayer and the introductory paragraph before chapter I; the epilogue, '
                    'the Composita list that follows Book V and the errata register (Register der Irrung); page markers '
                    'and their modern annotations; running heads (Des fünfften buchs, Das XX. Capitel, folio numerals); '
                    '[WOODCUT] notes; transcriber\'s bracketed notes and supplied words ([?], [sic], [man], [Text begins '
                    f'mid-passage]); {len(dropped)} duplicated blocks from overlapping transcription chunks; chapter '
                    'labels moved to heading_label.'),
        'notes': NOTES.format(n=len(entries), c=len(chapters), d=len(dropped)),
    }
    json.dump(doc, open(outp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('entries', len(entries), 'chapters', len(chapters), 'dropped', len(dropped), 'running heads', n_run)


NOTES = (
    'Source quality: the text is the project\'s agent-corrected transcription of the NLM copy, not a scholarly '
    'edition; spelling is partly normalised by the transcribers (umlauts and u/ü vary between pages), some page tops '
    'and woodcut-initial openings are missing, and the assembled file repeats some pages because its transcription '
    'chunks overlap. Repairs: {d} duplicated blocks dropped (the possession/madness pages of chapter IX occur twice; '
    'two chapter headings transcribed twice); paragraphs split at page breaks rejoined (lower-case or hyphenated '
    'continuation); Fraktur double hyphen "=" at line ends joined; ingredient-list lines set apart as separate lines '
    'joined to their paragraph; a paragraph that announces a preparation ("... mach im diss pflaster.") and its '
    'ingredient or method paragraph ("Nym ...", "Das thu in ein pfan ...") joined as subentries of one entry. '
    'Entries: {n} paragraphs in {c} chapters (group = "cNN: <chapter label and title>", as printed, including the '
    'print\'s erratic chapter numbers: X for XX, VI for XXVI, XXV for XXXV, two XXIII, two XXXIIII, one unnumbered). '
    'Each chapter heading is the heading of its first paragraph (label "Das XV. Capitel diss fuenfften buchs" in '
    'heading_label; the rest of the rubric, "dich leren ist von allen kranckheiten der zen ...", in heading). '
    'Entry = paragraph: most paragraphs are single remedies ("Oder nym ...", "Item ...", "Wer ..."), but about a '
    'fifth are definitions, causes, signs or regimen within a chapter. Three entries begin mid-sentence because the '
    'transcription lost the start of the chapter\'s first paragraph (break_attested false). The chapter headings were '
    'all recovered from their own text; no heading was invented. "Item" opening a paragraph is the text\'s own word '
    '(17 entries, kept); "fol" at edges is the word voll (full), "capitel" at edges are in-text cross references, and '
    'edge numerals are quantities. break check (recipe paragraph): 20/20 correct, seed 800 (all true paragraph '
    'starts; 4 of the 20 are diagnostic or regimen paragraphs rather than recipes). break check (group = chapter): '
    '20/20 correct, seed 800 (of 45 chapter breaks; chapter V\'s opening paragraph under its woodcut initial is '
    'missing in the transcription). Family brunschwig_thesaurus per the spec table (Book V names Petrus Hispanus\' '
    'Thesaurus pauperum as its model).')


if __name__ == '__main__':
    main()
