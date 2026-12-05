# -*- coding: utf-8 -*-
"""PHASE_800 corpus builder: the three Pseudo-Lull works of sources/pseudo_lull_testamentum (TREATISE, family
pseudo_lull, entry = chapter). One script, three output files (the wrappers build_pseudo_lull_liber_mercuriorum.py
and build_pseudo_lull_practica_de_furnis.py call this script for their work).

Run:    python -I build_pseudo_lull_testamentum.py [--work testamentum|mercuriorum|furnis|all] [--debug]
Output: external/phase800_corpora/_clean/pseudo_lull_<work>.json

Source: testamentum_complete_latin.txt, a transcription made from page images of three prints (1566 Testamentum,
1567 Liber Mercuriorum, 1600 Basel). Only the text before '# APPENDIX' is used; the file's '# ====' headers
separate the works.

Page cleaning (all works): page-marker lines out; the running head (first line of a page, no lowercase letters)
out; at a page foot, signature marks, signature + catchword lines, indented catchwords and a one-word catchword
that repeats the next page's first word out; [DIAGRAM ...], [MARGINAL NOTE ...], [HEBREW TEXT ...] out; the
transcriber's '[?]' marks out and brackets around supplied letters removed. A page break never starts a
paragraph; a line-end hyphen is joined (also across pages); blank lines inside a page are the print's
paragraphs (subentries). A paragraph break is undone where the paragraph before ends without sentence
punctuation and the next starts in lowercase (breaks left by removed diagrams).

Chapters:
- testamentum (1566): 'CAP. N.' labels; the rubric is the paragraph just before the label. Theorica and Practica
  are the two parts (group). The prefatory epistle, letter tables, diagrams and the Praefatio are cut; incipit and
  'Finis ...' lines are cut.
- mercuriorum (1567): 'CAPVT <ordinal>.' labels (the ordinal may run onto the next line); the rubric follows the
  label (same block, or the next one-line paragraph).
- furnis (1600, 'Testamenti novissimi ... de practica liber secundus'): a chapter starts at a printed title block
  (short, set apart by blank lines) or at a 'Cap. N.' label; the label, where present, is kept in heading_label.
  The opening furnace section, which has no title, is the first entry. Cut: the end of book I on the first page,
  the book title, the printer's note on a gap in the exemplar, and everything from the Cantilena on (verse,
  letter tables and the separate Elucidatio Testamenti).
"""
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))
SRC = os.path.join(ROOT, 'sources', 'pseudo_lull_testamentum', 'testamentum_complete_latin.txt')
OUTDIR = os.path.join(ROOT, 'external', 'phase800_corpora', '_clean')

PAGE = re.compile(r'^--- Page .*$')
SIG = re.compile(r'^\s*[A-Z]{1,2}\s+[ivjxlIVX]+\.?\s*(?:\s{2,}\S+)?\s*$')
INDENTED_CATCH = re.compile(r'^\s{8,}\S+\s*$')
BRACKET_BLOCK = re.compile(r'\[(?:DIAGRAM|MARGINAL NOTE|HEBREW TEXT|CAPVT L\. \?)[^\]]*\]', re.S)
HY = re.compile(r'(?:\w|^)-\s*$')

T_LABEL = re.compile(r'^\s*CAP\.?\s+([IVXLC]+)\.?\s*$')
M_LABEL = re.compile(r'^\s*CAPVT\s+([A-Z ]+?(?:\s[a-z]+)?|[IVXLC]+)\.?\s*$')
M_ORD_CONT = re.compile(r'^\s*(primum|secundum|tertium|quartum|quintum|sextum|septimum|octauum|nonum)\.\s*(.*)$')
F_LABEL = re.compile(r'^\s*(.*?)\s*\b(Cap(?:ut)?\.?\s+[IVXLC]+\.)\s*$')
F_INLINE = re.compile(r'^([XVI]{2,5})\.\s+(?=Fili\b)')


def drop_inserts(lines):
    """Drop [DIAGRAM ...], [MARGINAL NOTE ...], [HEBREW TEXT ...] and the uncertain '[CAPVT L. ?]' insertions,
    which may run over several lines and contain nested brackets: drop lines until the brackets balance."""
    out, depth = [], 0
    for l in lines:
        if depth == 0 and re.match(r'^\s*\[(DIAGRAM|MARGINAL NOTE|HEBREW TEXT|CAPVT L\. \?)', l):
            depth = l.count('[') - l.count(']')
            continue
        if depth > 0:
            depth += l.count('[') - l.count(']')
            continue
        out.append(l)
    return out


def norm(s):
    s = re.sub(r'\s*\[\?\]\s*', ' ', s)
    s = re.sub(r'\[([^\[\]?]{1,20})\]', r'\1', s)      # supplied letters: keep them, drop the brackets
    s = re.sub(r'(\w)-\s*\n\s*(\w)', r'\1\2', s)
    return re.sub(r'\s+', ' ', s).strip()


def first_word(lines):
    for l in lines:
        w = re.findall(r'[A-Za-zÆæŒœ]+', l)
        if w:
            return w[0]
    return ''


def clean_pages(lines, log):
    """Return the text lines with page furniture removed; None marks a page break."""
    pages, cur = [], []
    for l in lines:
        if PAGE.match(l):
            pages.append(cur)
            cur = []
        else:
            cur.append(l.rstrip())
    pages.append(cur)
    for k, p in enumerate(pages):
        if k > 0:
            idx = next((i for i, l in enumerate(p) if l.strip()), None)
            if idx is not None:
                t = p[idx].strip()
                if not re.search(r'[a-zæœ]', t) and len(t) < 60 and not (T_LABEL.match(t) or M_LABEL.match(t)) \
                        and not t.startswith('['):
                    log.append(('HEAD', t))
                    p[idx] = ''
        nxt = first_word([l for l in pages[k + 1] if l.strip()][1:3]) if k + 1 < len(pages) else ''
        nxt0 = first_word([l for l in pages[k + 1] if l.strip()][:1]) if k + 1 < len(pages) else ''
        for _ in range(3):
            idx = max((i for i, l in enumerate(p) if l.strip()), default=None)
            if idx is None:
                break
            t = p[idx]
            if SIG.match(t) or INDENTED_CATCH.match(t):
                log.append(('FOOT', t.strip()))
                p[idx] = ''
                continue
            toks = t.split()
            if len(toks) == 1:
                w = re.sub(r'[^A-Za-zÆæŒœ]', '', toks[0]).lower()
                cands = [x.lower() for x in (nxt, nxt0) if x]
                if w and any(c.startswith(w) or w.startswith(c) for c in cands):
                    log.append(('CATCH', t.strip()))
                    p[idx] = ''
                    continue
            if len(toks) == 2 and k + 1 < len(pages):
                # two-token catchword ('De re-') that begins one of the next page's first lines
                w = re.sub(r'[^A-Za-zÆæŒœ]', '', t).lower()
                heads = [re.sub(r'[^A-Za-zÆæŒœ]', '', x).lower() for x in [l for l in pages[k + 1] if l.strip()][:3]]
                if len(w) >= 3 and any(h.startswith(w) for h in heads):
                    log.append(('CATCH', t.strip()))
                    p[idx] = ''
                    continue
            break
    out = []
    for p in pages:
        out.append(None)
        out.extend(p)
    return out


def paragraphs(seq, starts_own):
    """Group lines into paragraphs. None = page break (continuation); '' = paragraph break.
    starts_own(line) -> True for lines that always form their own paragraph (labels)."""
    paras, cur, last_blank = [], [], False
    for x in seq:
        if x is None:
            last_blank = False
            continue
        if not x.strip():
            last_blank = True
            continue
        if starts_own(x):
            if cur:
                paras.append(cur)
            paras.append([x])
            cur, last_blank = [], False
            continue
        if last_blank and cur and not HY.search(cur[-1]):
            paras.append(cur)
            cur = []
        last_blank = False
        cur.append(x)
    if cur:
        paras.append(cur)
    merged = []
    for p in paras:
        if merged and not starts_own(merged[-1][0]) and not starts_own(p[0]) and \
                not re.search(r'[.:;!?]\s*$', merged[-1][-1]) and re.match(r'\s*[a-zæœ&]', p[0]):
            merged[-1].extend(p)
        else:
            merged.append(p)
    return merged


def words(p):
    return len(' '.join(p).split())


def pop_unfinished(plist, maxw=40):
    """Pop the start of a title that runs onto the label line: the lines at the end of the last paragraph after
    its last sentence-final line, if that paragraph does not itself end a sentence."""
    if not plist or re.search(r'[.:?!]\s*$', plist[-1][-1]):
        return []
    p = plist[-1]
    k = max((i for i in range(len(p)) if re.search(r'[.:?!]\s*$', p[i])), default=-1)
    cand = p[k + 1:]
    if words(cand) > maxw:
        return []
    del p[k + 1:]
    if not p:
        plist.pop()
    return cand


# ---------------------------------------------------------------- testamentum
def build_testamentum(L, log):
    s = next(i for i, l in enumerate(L) if T_LABEL.match(l))           # CAP. I. of the Theorica
    e = next(i for i, l in enumerate(L) if l.startswith('# ====') and i > s)
    # back up to the page that holds the rubric of CAP. I.
    s = max(i for i in range(s) if PAGE.match(L[i]))
    seq = clean_pages(L[s:e], log)
    seq = [None if x is None else BRACKET_BLOCK.sub('', x) for x in seq]
    drop = re.compile(r'^\s*(Finis Theoric|Incipit\s*$|Finis secund|INCIPIT COMPENDIV|IAM s)')
    part, chapters, cur = 'Theorica', [], None
    paras = paragraphs(seq, lambda x: bool(T_LABEL.match(x) or re.match(r'^\s*(Finis |INCIPIT |Incipit\s*$)', x)))
    pending, held = [], ''

    def take_rubric(plist):
        """Pop the rubric from the end of the last paragraph of plist: the lines after the last line that ends a
        sentence (the whole paragraph if none), at most 60 words; else the last line alone (<= 30 words)."""
        if not plist:
            return ''
        p = plist[-1]
        if words(p) <= 60:          # the rubric is a paragraph of its own (it may hold several sentences)
            plist.pop()
            return norm('\n'.join(p))
        end = re.compile(r'(?<!\bar)(?<!\bvi)(?<!\bviui)(?<!&c)[.:?!]\s*$')   # 'ar. vi.' is an abbreviation
        k = max((i for i in range(len(p) - 1) if end.search(p[i])), default=-1)
        cand = p[k + 1:]
        if words(cand) > 60:
            cand = p[-1:] if words(p[-1:]) <= 30 else []
        if not cand:
            return ''
        del p[len(p) - len(cand):]
        if not p:
            plist.pop()
        return norm('\n'.join(cand))

    for p in paras:
        t0 = p[0].strip()
        if t0.startswith('Finis Theoric'):
            part = 'Practica'
            log.append(('PART', t0))
            continue
        if drop.match(t0):
            log.append(('DROP', t0[:60]))
            if t0.startswith('Finis secund'):
                break
            continue
        if t0.startswith('INCIPIT PRACTICA'):
            # incipit of the Practica + rubric of its cap. I: the incipit sentence is cut, the rest is the rubric
            held = re.sub(r'^INCIPIT PRACTICA [A-Z ]+\.\s*', '', norm('\n'.join(p)))
            log.append(('INCIPIT', t0[:60]))
            continue
        if T_LABEL.match(t0):
            if held:
                head, held = held, ''
            elif cur is not None:
                head = take_rubric(cur['paras'])
            else:
                head = take_rubric(pending)
            if not head:
                log.append(('NO-RUBRIC', part, t0))
            cur = {'group': part, 'label': re.sub(r'\s+', ' ', t0), 'heading': head, 'paras': []}
            chapters.append(cur)
            continue
        if cur is None:
            pending.append(p)
            continue
        cur['paras'].append(p)
    return chapters


# ---------------------------------------------------------------- mercuriorum
def build_mercuriorum(L, log):
    hs = [i for i, l in enumerate(L) if l.startswith('# ====')]
    a, b = hs[0], hs[2]           # the Liber Mercuriorum block
    seq = clean_pages(L[a:b], log)
    seq = [None if x is None else BRACKET_BLOCK.sub('', x) for x in seq]
    # join a label whose ordinal runs onto the next line
    out, i = [], 0
    while i < len(seq):
        x = seq[i]
        if x is not None and M_LABEL.match(x) and not x.rstrip().endswith('.') and i + 1 < len(seq) \
                and seq[i + 1] and M_ORD_CONT.match(seq[i + 1]):
            m = M_ORD_CONT.match(seq[i + 1])
            out.append(x.rstrip() + ' ' + m.group(1) + '.')
            if m.group(2).strip():
                out.append(m.group(2))
            i += 2
            continue
        out.append(x)
        i += 1
    seq = out
    chapters, cur, after_label = [], None, False
    for k, x in enumerate(seq):
        if x is not None and M_LABEL.match(x):
            cur = {'group': '', 'label': re.sub(r'\s+', ' ', x.strip()), 'heading': '', 'lines': []}
            chapters.append(cur)
            continue
        if cur is None or x is None and not cur['lines']:
            continue
        if x is not None and x.strip().startswith('FINIS MERCVRIO'):
            break
        cur['lines'].append(x)
    for c in chapters:
        paras = paragraphs(c['lines'], lambda x: False)
        first = c['lines'][0] if c['lines'] else None
        same_block = first is not None and first.strip() != ''
        # rubric: the lines right after the label in its own block, else a one-line first paragraph
        if same_block and len(paras) > 1 and words(paras[0]) <= 30:
            c['heading'] = norm('\n'.join(paras.pop(0)))
        elif len(paras) > 1 and len(paras[0]) == 1 and words(paras[0]) <= 25:
            c['heading'] = norm('\n'.join(paras.pop(0)))
        else:
            log.append(('NO-RUBRIC', c['label']))
        c['paras'] = paras
    return chapters


# ---------------------------------------------------------------- furnis
def build_furnis(L, log):
    hs = [i for i, l in enumerate(L) if l.startswith('# ====')]
    a, b = hs[2], hs[4]
    seq = clean_pages(L[a:b], log)
    seq = [None if x is None else BRACKET_BLOCK.sub('', x) for x in seq]
    # start after the book title 'Liber Secundus.'; stop at the printer's gap note / Cantilena
    st = next(i for i, x in enumerate(seq) if x and x.strip() == 'Liber Secundus.')
    en = next(i for i, x in enumerate(seq) if x and re.match(r'^\s*(Defiscit in exemplari|Incipit Cantilena)', x))
    seq = seq[st + 1:en]
    # an inline label ('XXI. Fili ...') starts a new paragraph
    tmp = []
    for x in seq:
        if x is not None and F_INLINE.match(x.strip()):
            tmp.append('')
        tmp.append(x)
    seq = tmp
    paras = paragraphs(seq, lambda x: bool(F_LABEL.match(x)))
    chapters = [{'group': '', 'label': '', 'heading': '', 'paras': []}]   # the untitled furnace section

    def is_title(p, nxt):
        t = norm('\n'.join(p))
        return (len(p) <= 3 and len(t.split()) <= 16 and t.endswith('.') and re.match(r'^[A-Z]', t)
                and not re.match(r'^(Fili|Et|Sed|Quare|Item)\b', t) and nxt is not None
                and re.match(r'^\s*[A-Z]', nxt[0]))

    for j, p in enumerate(paras):
        t0 = p[0].strip()
        nxt = paras[j + 1] if j + 1 < len(paras) else None
        m = F_LABEL.match(t0)
        if m and len(p) == 1:
            lab, pre = m.group(2), m.group(1).strip()
            cur = chapters[-1]
            if pre:                                   # 'Opus de plumbo.  Cap. XV.' or '... subiectis. Cap. XXVII.'
                lead = pop_unfinished(cur['paras'])
                head = norm('\n'.join(lead + [pre]))
                new = True
            elif cur['heading'] and not cur['paras'] and not cur['label']:
                cur['label'] = lab                    # title block followed by its label
                continue
            elif cur['paras'] and words(cur['paras'][-1]) <= 40:
                head = norm('\n'.join(cur['paras'].pop()))   # multi-line title before the label
                new = True
            else:
                head, new = '', True
            chapters.append({'group': '', 'label': lab, 'heading': norm(head), 'paras': []})
            continue
        mi = F_INLINE.match(t0)
        if mi:
            chapters.append({'group': '', 'label': mi.group(1) + '.', 'heading': '', 'paras': []})
            p = [t0[mi.end():]] + p[1:]
            chapters[-1]['paras'].append(p)
            continue
        if is_title(p, nxt):
            chapters.append({'group': '', 'label': '', 'heading': norm('\n'.join(p)), 'paras': []})
            continue
        chapters[-1]['paras'].append(p)
    return chapters


WORKS = {
    'testamentum': dict(
        builder=build_testamentum, work_id='pseudo_lull_testamentum',
        title='Testamentum (Theorica and Practica)', date='c. 1332; printed Cologne 1566 (Byrckmann)',
        print_='1566 Cologne print (Seville copy)', break_basis='printer',
        removed='the editor\'s epistle (Verdemannus 1566), the letter tables and diagrams of the front matter, the '
                'Praefatio of the Theorica (prologue), "Finis"/"Incipit" lines, the Compendium animae '
                'transmutationis and the index (appendix, a separate work); page markers, running heads, '
                'signatures, catchwords, [DIAGRAM]/[MARGINAL NOTE] insertions, chapter labels (kept in '
                'heading_label)'),
    'mercuriorum': dict(
        builder=build_mercuriorum, work_id='pseudo_lull_liber_mercuriorum',
        title='Liber Mercuriorum', date='14th century (pseudo-Lullian); printed Cologne 1567 (Byrckmann)',
        print_='1567 Cologne print (archive.org scan)', break_basis='printer',
        removed='the title line; page markers, running heads, signatures, catchwords; [DIAGRAM], [HEBREW TEXT] '
                'insertions and an uncertain bracketed label; the closing FINIS; chapter labels (kept in '
                'heading_label)'),
    'furnis': dict(
        builder=build_furnis, work_id='pseudo_lull_practica_de_furnis',
        title='Testamentum novissimum, liber secundus (de practica), called "Practica de furnis" in the '
              'transcription', date='14th-15th century (pseudo-Lullian); printed Basel 1600 (Libelli aliquot '
              'chemici, pp. 71-139)',
        print_='1600 Basel print (Wellcome copy)', break_basis='printer',
        removed='the last lines of book I on the first page; the book title; the printer\'s note on a gap in the '
                'exemplar; the Cantilena (verse), the letter tables (Gradus et affinitas, Literarum '
                'interpretatio) and the Elucidatio Testamenti (separate texts printed after it); page markers, '
                'running heads, signatures, catchwords, diagrams; chapter labels (kept in heading_label)'),
}


def main():
    want = sys.argv[sys.argv.index('--work') + 1] if '--work' in sys.argv else 'all'
    debug = '--debug' in sys.argv
    L = open(SRC, encoding='utf-8').read().replace('\r\n', '\n').split('\n')
    L = L[:next(i for i, l in enumerate(L) if l.startswith('# APPENDIX:'))]   # the section, not the header note
    n0 = len(L)
    L = drop_inserts(L)
    print('insertion lines dropped:', n0 - len(L))
    for key, cfg in WORKS.items():
        if want not in ('all', key):
            continue
        log = []
        chs = cfg['builder'](L, log)
        entries = []
        for c in chs:
            subs = [norm('\n'.join(x for x in p if x is not None)) for p in c['paras']]
            subs = [s for s in subs if re.search(r'[A-Za-z]', s)]
            if not subs:
                log.append(('EMPTY', c['label'], c['heading'][:50]))
                continue
            entries.append({'id': f'e{len(entries) + 1:04d}', 'heading': c['heading'],
                            'heading_label': c['label'], 'heading_verse': '', 'group': c['group'],
                            'heading_basis': 'original' if c['heading'] else 'none', 'break_attested': True,
                            'subentries': subs})
        if debug:
            for x in log:
                if x[0] not in ('HEAD',):
                    print('LOG', key, x)
            for en in entries:
                t = ' '.join(en['subentries'])
                print(key, en['id'], en['group'], repr(en['heading_label']), '|', en['heading'][:70], '|',
                      len(t.split()), len(en['subentries']), '|', t[:50], '...', t[-40:])
        d = {
            'work_id': cfg['work_id'], 'family_id': 'pseudo_lull', 'title': cfg['title'],
            'author': 'pseudo-Ramon Llull', 'language': 'la', 'date': cfg['date'], 'genre': 'TREATISE',
            'genre_basis': 'alchemical treatise in titled chapters',
            'source': 'sources/pseudo_lull_testamentum/testamentum_complete_latin.txt  (transcription by an agent '
                      'from page images of the ' + cfg['print_'] + '; not checked against an edition)',
            'licence_class': 'open', 'entry_level': 'chapter', 'break_basis': cfg['break_basis'],
            'subentry_basis': 'printer', 'entries': entries, 'removed': cfg['removed'],
            'notes': NOTES[key](entries, log),
        }
        out = os.path.join(OUTDIR, cfg['work_id'] + '.json')
        os.makedirs(OUTDIR, exist_ok=True)
        with open(out, 'w', encoding='utf-8') as fh:
            json.dump(d, fh, ensure_ascii=False, indent=1)
        print(cfg['work_id'], 'entries', len(entries),
              {g: sum(e['group'] == g for e in entries) for g in sorted({e['group'] for e in entries})})


def _common(entries, log):
    return ('The transcription was made by an agent from page images and has not been checked against an '
            'edition; it keeps the print\'s spelling, expands abbreviations (tildes, macrons) and reads long s '
            'as s. The transcriber\'s uncertainty marks "[?]" were removed and brackets around supplied letters '
            'dropped (letters kept). Subentries are the print\'s paragraphs as transcribed; a page break never '
            'starts a paragraph. The validator\'s edge flags are text, not residue: "capitulo" is the author\'s '
            '"in isto capitulo"; in the Testamentum "22." is a cross-reference and "3j." a weight (the '
            'transcription writes the dram sign as 3). Family pseudo_lull (the three works under one pseudonym '
            'are held out together). ')


NOTES = {
    'testamentum': lambda E, log: (
        f'{len(E)} chapters: Theorica {sum(e["group"] == "Theorica" for e in E)} (CAP. I-XCVI; the print, or '
        'the transcription, gives CAP. III twice) and Practica '
        f'{sum(e["group"] == "Practica" for e in E)} (CAP. I-XXXII); group = the part. Breaks: the 1566 '
        'print\'s chapter labels with their rubrics (break_basis printer). Heading = the rubric printed before '
        'the label; heading_label = "CAP. N.". The rubric of Practica cap. I follows the incipit line, which '
        'is cut. ' + _common(E, log) + BREAK_CHECK['testamentum']),
    'mercuriorum': lambda E, log: (
        f'{len(E)} chapters (CAPVT PRIMVM to CAPVT LII; the transcription has no label for XXXIV and XLI, so '
        'those chapters are merged with the one before, and gives XLV twice). Breaks: the 1567 print\'s '
        'labels (break_basis printer). Heading = the rubric printed after the label; chapter I has none. '
        'Pages M155-M160 (around chapters XLIX-L) are poorly transcribed (many "[?]"). Two lines of Hebrew '
        'were cut. SHARED TEXT: chapters XXVII-LII (from "De furno, & vasis"; about four fifths of the tokens) '
        'are another version of the '
        'Testamentum novissimum book II built as pseudo_lull_practica_de_furnis: rubrics and opening sentences '
        'match chapter for chapter (16 openings closely, most rubrics). The two files are not independent; use '
        'one of them, or cut this work at CAPVT XXVI. ' + _common(E, log) + BREAK_CHECK['mercuriorum']),
    'furnis': lambda E, log: (
        f'{len(E)} chapters. The 1600 print numbers only some chapters (Cap./Caput N., numbering irregular), '
        'but sets every chapter title apart; an entry starts at each printed title or label (break_basis '
        'printer); the label, where printed, is in heading_label. The first entry is the untitled furnace '
        'section that opens the book. The work in this print is "Testamenti novissimi ... de practica, liber '
        'secundus"; the transcription calls it Practica de furnis. SHARED TEXT: Liber Mercuriorum chapters '
        'XXVII-LII (pseudo_lull_liber_mercuriorum) are another version of this text, chapter for chapter; the '
        'two files are not independent. ' + _common(E, log)
        + BREAK_CHECK['furnis']),
}
BREAK_CHECK = {
    'testamentum': 'break check (chapter): 20/20 correct, seed 800 (after a fix that keeps multi-sentence rubrics '
                   'whole; the first run split one rubric at the abbreviation "ar. vi.").',
    'mercuriorum': 'break check (chapter): 20/20 correct, seed 800; the check cannot see the two chapters whose '
                   'labels are missing in the transcription (XXXIV, XLI), which stay merged with the chapter before.',
    'furnis': 'break check (chapter): 20/20 correct, seed 800. The print labels chapter XI as "Cap. II."; chapter '
              'III has no label or separate title and stays inside II; XXI is an inline label ("XXI. Fili ..."); '
              'four titled sections (the furnace section, De Vasis, De Medicina, Quomodo debes intelligere '
              'elementa) precede the first label.'}

if __name__ == '__main__':
    main()
