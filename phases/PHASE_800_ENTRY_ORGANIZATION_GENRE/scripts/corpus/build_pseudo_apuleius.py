# -*- coding: utf-8 -*-
"""PHASE_800 corpus: Pseudo-Apuleius, Herbarius (ed. Howald and Sigerist, Corpus Medicorum Latinorum IV, 1927), from
the archive.org djvu OCR (corpusmedicoruml4192unse).

  python -I build_pseudo_apuleius.py [--check] [--show] [--diag A B]

Entry = one chapter 'N. HERBA X' (131 chapters, the last 'EFFECTVS HERBAE MANDRAGORAE'). heading = the title words
('HERBA PLANTAGO'); heading_label = the chapter numeral, taken from the chapter sequence because the OCR garbles the
printed numerals. Sub-entries = the numbered cures ('1. Ad capitis dolorem.' + its text; the cure numbers removed),
an unnumbered opening description where a chapter has one, and the 'Nomina herbae' paragraph.
The OCR interleaves the edition's apparatus with the text page by page. Each page is: running head (chapter title
with page number and cure range), text, then witness list, testimonia and critical apparatus. A line is apparatus when
it is dense in manuscript sigla, apparatus words (om., add., codd., usque ad curam) and line numbers; once apparatus
starts, the rest of the page (to the next running head) is dropped. Interpolations from Dioscorides (marked
'Interpolationes ex Diosc.' in the edition) are dropped to the end of the chapter. Removed also: the preface and
indexes before chapter I, running heads, marginal line numbers, signature lines, OCR debris, the works after the
Herbarius (De taxone, Sextus Placitus ...). Logic only; no source text here.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import herbal800 as H  # noqa: E402

SRC = H.raw('external', 'phase800_corpora', 'pseudo_apuleius_cml4', 'cml4_djvu.txt')
END = re.compile(r'^ANONYMI DE TAXONE')
TITLEWORD = re.compile(r'\b(?:HERBA|HERDA|HERBAE|EFFECTVS)\b')
CHAPTER = re.compile(r'^[^A-Za-z]*(?P<num>[IVXLCDMHOlJA]{1,9}[.,:]?L?\.?)?\s*(?:[a-zA-Z]{1,3}\.?\s+)?'
                     r'(?P<title>(?:HERBA|HERDA|EFFECTVS)\b[A-Za-z .,ÀÓ]*)$')
CURE = re.compile(r'^(?P<num>[0-9lI$S\]]{1,3})\s*(?P<dot>[.,:]?)\s+(?P<rest>[A-ZÀÁÂÄ$][^\n]*)$')
# a cure number misread as a letter ('b. Ad uentris dolorem.')
CURE_LETTER = re.compile(r'^(?P<num>[bSsl$])\s*(?P<dot>\.)\s+(?P<rest>(?:Ad|Si)\b[^\n]*)$')
# source references printed under the text (testimonia)
TESTIMONIA = re.compile(r'\b(?:Ps\.\s*-|Plin\.|Diosc\.|Marc\.|Isid\.|Orib\.|Gal\.)\s*\w')
SIGLUM = re.compile(r'^\(?(?:[A-Z][A-Za-z]{0,3}\d?|[A-Z]{2,5}|f|y|fy|yf|j|Q\^?|8|5|6|\$|\||«|»|—)\)?[.,;:^]?$')
APP_WORD = re.compile(r'^(?:om|add|codd?|interpol|usque|curam|cura|curae|curas|tit|morb|sqq|conf|cf|ed|al|om\.|'
                      r'Hal|Orib|Plin|Diosc|Marc|Isid|Gal|Ps|Ser|Sangall|Lips|Vind|Cass|alio|loco|post|ante|'
                      r'titulum|textus|omissis|seqq|in|ex)\.?[,;:]?$')
LATIN_CAP = {'Ad', 'Si', 'Et', 'In', 'Qui', 'Quod', 'Est', 'Hos', 'Item', 'Sed', 'Nam', 'Cum', 'Hanc', 'Haec', 'Huius',
             'Herba', 'Herbae', 'Herbam', 'Itali', 'Graecis', 'Galli', 'Daci', 'Afri', 'Punici', 'Aegyptii', 'Latini',
             'Tusci', 'Dardani', 'Spani', 'Siculi', 'Romani', 'Nomina', 'Nascitur', 'Vt', 'Ut', 'De', 'Ne', 'Ab',
             'Contra', 'Aduersus', 'Quae', 'Eius', 'Hac', 'Hoc', 'Eam', 'Ea', 'Mulier', 'Mulieri', 'Mulieres'}
INTERPOL = re.compile(r'^Interpolatio')
SIGNATURE = re.compile(r'^Corp\.\s*med\.')
NOMINA = re.compile(r'^Nomina herbae')

ROMAN = [(100, 'C'), (90, 'XC'), (50, 'L'), (40, 'XL'), (10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')]


def roman(n):
    s = ''
    for v, r in ROMAN:
        while n >= v:
            s += r
            n -= v
    return s


def app_score(s):
    """Share of apparatus-like tokens in a line (sigla, apparatus words, numbers, bars)."""
    toks = s.split()
    if not toks:
        return 0.0, 0
    n = 0
    for i, t in enumerate(toks):
        if re.fullmatch(r'[\d—\-–.,;:()]+', t):
            n += 1
        elif t.strip('.,;:()') in LATIN_CAP:
            continue
        elif SIGLUM.match(t) or APP_WORD.match(t):
            n += 1
    return n / len(toks), len(toks)


def norm_title(t):
    t = t.replace('HERDA', 'HERBA').replace('À', 'A').replace('Ó', 'O')
    # OCR debris inside a title ('we', 'jJ', 'ie.') is dropped; a word read in mixed case ('Bovis') is kept
    t = ' '.join(w.upper() for w in t.split() if not (len(w.strip('.')) <= 3 and any(c.islower() for c in w)))
    t = re.sub(r'[^A-Z ]', ' ', t)
    return re.sub(r'\s+', ' ', t).strip()


def ocr_fix(s):
    """Fix the OCR forms of the rubric openings only (no other correction): accented 'Ad', 'Si' read as digits."""
    s = re.sub(r'(?<![\w])[ÀÁÂÄ]+A?d\b', 'Ad', s)
    s = re.sub(r'^(\d{1,2}\s*[.,]?\s+|)(?:\$?8[1I]|\$[1I]|S[1I]|9[1I]|5[1I])(?=\s+[a-z])', r'\1Si', s)
    return re.sub(r'\s*\|\s*$', '', s)


def classify(lines):
    """Return list of (kind, text): head (running head), chap, cure, text, app, junk."""
    out = []
    for s in lines:
        s = ocr_fix(s.strip())
        if not s:
            out.append(('blank', ''))
            continue
        letters = re.findall(r'[^\W\d_]', s)
        if SIGNATURE.match(s):
            out.append(('junk', s))
            continue
        caps = [c for c in letters if c.isupper()]
        if TITLEWORD.search(s) and len(s) <= 60 and len(caps) >= 0.7 * len(letters):
            m = CHAPTER.match(s)
            if re.search(r'\d', s) or not m or not (m.group('num') or '').strip():
                out.append(('head', s))          # running head (page number, cure range, or no numeral)
            else:
                out.append(('chap', norm_title(m.group('title'))))
            continue
        if len(letters) <= 3:
            out.append(('num' if re.fullmatch(r'[\d—\-–\s]+', s) else 'junk', s))
            continue
        # a marginal line number (5, 10, 15 ...) printed before a text line: strip it when the rest is plain text
        mm = re.match(r'^(\d{1,3})\s+(?=\S)', s)
        if mm and int(mm.group(1)) % 5 == 0 and app_score(s[mm.end():])[0] < 0.15 and len(s[mm.end():]) > 3:
            s = s[mm.end():]
        sc, nt = app_score(s)
        if (s.startswith(('«', '«:')) or re.match(r'^[«8By]\s*:', s) or re.search(r'usque ad curam|codd\.', s)
                or TESTIMONIA.search(s)):
            out.append(('app', s))
            continue
        m = CURE.match(s) or CURE_LETTER.match(s)
        if m and app_score(m.group('rest'))[0] < 0.15 and len(s) <= 90:
            out.append(('cure', s))
            continue
        if nt < 4 and sc >= 0.3:
            out.append(('junk', s))      # too short to tell ('Id uulnera.', 'Vr post syn.'): dropped, no mode change
            continue
        if re.match(r'^\d{1,3}\s+[a-z]', s) or sc >= 0.3:
            out.append(('app', s))
            continue
        out.append(('text', s))
    return out


def main():
    L = open(SRC, encoding='utf-8').read().split('\n')
    lab = classify(L)
    first = next(i for i, (k, s) in enumerate(lab) if k == 'chap' and s == 'HERBA PLANTAGO')
    last = next(i for i in range(first, len(L)) if END.match(L[i].strip()))
    if '--diag' in sys.argv:
        k = sys.argv.index('--diag')
        a, b = int(sys.argv[k + 1]), int(sys.argv[k + 2])
        for i in range(a - 1, b):
            sc = app_score(L[i].strip())[0]
            print(f'{i + 1:6d} {lab[i][0]:5s} {sc:.2f} | {L[i].strip()[:110]}')
        return
    chapters = []
    cur = None
    interp = False         # inside an interpolation from Dioscorides (to the end of the chapter)
    stats = {'app_lines': 0, 'interp_lines': 0, 'sandwiched_dropped': 0, 'cures': 0}
    # Apparatus continuation lines can look like plain Latin. A run of text/cure lines that sits between apparatus
    # lines (or between apparatus and a running head, page number or chapter head) is taken as apparatus when it
    # is short; text runs that touch text, a running head on their upper side or a chapter head are kept.
    idx = [i for i in range(first, last) if lab[i][0] not in ('blank', 'junk', 'num')]
    drop = set()
    j = 0
    while j < len(idx):
        if lab[idx[j]][0] not in ('text', 'cure'):
            j += 1
            continue
        k = j
        while k + 1 < len(idx) and lab[idx[k + 1]][0] in ('text', 'cure'):
            k += 1
        prev_kind = lab[idx[j - 1]][0] if j > 0 else 'head'
        next_kind = lab[idx[k + 1]][0] if k + 1 < len(idx) else 'head'
        if prev_kind == 'app' and next_kind in ('app', 'head', 'chap') and k - j + 1 <= 4:
            drop.update(idx[j:k + 1])
        j = k + 1
    for i in idx:
        kind, s = lab[i]
        if kind == 'head':
            continue
        if kind == 'chap':
            if cur is not None and s == cur['title']:
                continue                                 # the title repeated by a running head
            cur = {'title': s, 'line': i + 1, 'subs': [], 'curnum': 0}
            chapters.append(cur)
            interp = False
            continue
        if cur is None:
            continue
        if INTERPOL.match(s):
            interp = True
            continue
        if interp:
            stats['interp_lines'] += 1
            continue
        if kind == 'app':
            stats['app_lines'] += 1
            continue
        if i in drop:
            stats['sandwiched_dropped'] += 1
            stats.setdefault('dropped_sample', []).append(f'{i + 1}: {s}')
            continue
        m = (CURE.match(s) or CURE_LETTER.match(s)) if kind == 'cure' else None
        if kind == 'cure':
            cur['subs'].append([m.group('rest')])
            cur['curnum'] += 1
            stats['cures'] += 1
            continue
        if NOMINA.match(s):
            cur['subs'].append([s])
            continue
        if not cur['subs']:
            cur['subs'].append([])
        cur['subs'][-1].append(s)
    out = []
    for n, c in enumerate(chapters, 1):
        subs = []
        for p in c['subs']:
            t, _, _ = H.join_lines(p, None, hyphens='-¬')
            t = re.sub(r'\[[^\]]{0,12}\]', ' ', t)      # bracketed line numbers left by the OCR
            t = re.sub(r'\b\d+\b', ' ', t)               # marginal numerals caught inside text lines
            t = re.sub(r'\s+([,.;:])', r'\1', t)
            t = re.sub(r'^(?:[0-9lI$S\]\[|]{1,3}\s*[.,]?\s*|[.,;:]\s*)(?=[A-Z])', '', t.strip())  # cure-number residue
            t = re.sub(r'(\w)-\s*$', r'\1', t)          # a word cut at a page foot whose rest was dropped
            if len(re.findall(r'[^\W\d_]{3,}', t)) >= 2:
                subs.append(t)
            elif t.strip():
                stats.setdefault('tiny_dropped', []).append(t)
        if not subs:
            stats.setdefault('empty', []).append(c['title'])
            continue
        e = H.entry(len(out) + 1, c['title'], 'original', True, subs, label=roman(n) + '.')
        e['source_line'] = c['line']
        out.append(e)
    meta = {
        'work_id': 'pseudo_apuleius', 'family_id': 'pseudo_apuleius',
        'title': 'Herbarius (Herbarium Apulei Platonici)', 'author': 'Pseudo-Apuleius',
        'language': 'la', 'date': '4th c. (text); ed. Howald and Sigerist, CML IV, 1927',
        'genre': 'HERBAL', 'genre_basis': 'herbal: one chapter per plant with numbered cures and plant names',
        'source': 'external/phase800_corpora/pseudo_apuleius_cml4/cml4_djvu.txt  (archive.org '
                  'corpusmedicoruml4192unse, OCR of CML IV 1927)',
        'licence_class': 'open', 'entry_level': 'plant', 'break_basis': 'author', 'subentry_basis': 'author',
    }
    meta['removed'] = ('preface, sigla and the index of ailments before chapter I; running heads; witness lists, '
                       'testimonia, synonym apparatus (Synonyma, codd. interpol.) and critical apparatus at the foot '
                       'of each page; interpolations from Dioscorides (Interpolationes ex Diosc.) to the end of their '
                       'chapter; marginal line numbers; signature lines; OCR debris; cure numbers; the works after '
                       'the Herbarius (De taxone and following).')
    meta['notes'] = (f'{len(out)} chapters in source order. Cleaning is automatic and line-based on a noisy OCR, so '
                     'quality is limited: OCR misreadings throughout (sucum -> sueum, c -> e, ad -> Àd), a few lines '
                     'out of order where the OCR read the page out of sequence, some apparatus lines probably kept '
                     'and some text lines probably lost at page feet. Chapter numerals in heading_label come from the '
                     'chapter sequence (the printed numerals are garbled by the OCR). Sub-entries: the numbered cures '
                     '(each opens with its rubric, Ad ...), an unnumbered opening passage where a chapter has one, and '
                     'the Nomina herbae paragraph; break_basis and subentry_basis author (chapters and numbered cures '
                     'are the work\'s own divisions; the numbering is the editors\'). '
                     f'Counts: {stats["cures"]} cure rubrics found; {stats["app_lines"]} apparatus lines dropped; '
                     f'{stats["sandwiched_dropped"]} short plain-looking runs between apparatus lines dropped as '
                     'apparatus (a sample read by eye was nearly all apparatus, with a few real text lines); '
                     f'{stats["interp_lines"]} interpolation lines dropped. All 131 chapter heads were found; a cure '
                     'whose rubric number the OCR garbled stays inside the previous cure, and a few first rubrics '
                     'were lost (the chapter then opens with Herba ...). Residual noise: OCR digits inside words '
                     '(1dropicos, 1n for in; validator edge flag "1"), a few apparatus words (sigla) left in the '
                     'text, about 2 per 1,000 tokens. Validator edge flag "caput": the Latin word. The Latin text is '
                     'shorter than the inventory\'s raw count (about 12K tokens vs 36K raw) because two thirds of the '
                     'raw OCR is apparatus, testimonia and Dioscorides interpolations. '
                     'break check (chapter): 20/20 correct, seed 800. family: own family.')
    H.write(meta, out)
    print('stats:', {k: (len(v) if isinstance(v, list) else v) for k, v in stats.items()}, '| chapters',
          len(chapters))
    if '--dropped' in sys.argv:
        import random
        cd = stats.get('dropped_sample', [])
        for t in random.Random(800).sample(cd, min(40, len(cd))):
            print('  DROPPED', t[:120])
    if '--check' in sys.argv:
        H.break_sample(out, seed=800)
    if '--show' in sys.argv:
        n = len(out)
        H.show(out, [0, 1, 2, n // 2, n // 2 + 1, n - 2, n - 1], width=300)


if __name__ == '__main__':
    main()
