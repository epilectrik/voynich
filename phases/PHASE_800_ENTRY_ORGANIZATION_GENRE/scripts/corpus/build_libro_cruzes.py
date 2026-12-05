# -*- coding: utf-8 -*-
"""PHASE_800 corpus: Libro de las cruzes ('Ubayd Allah / Oueydalla; Alfonsine translation, 1259), Madrid BNE
MSS/9294, from the OSTA transcription HSMS-0078 -> cleaned entries.

Entries: rubrics that open a chapter: main chapters ("El capitulo septimo fabla ...", "Capitulo sexto fabla ...")
and the sub-chapters inside them ("El segundo capitulo de los Reyes ...", "Otro capitulo ...", "Capitulo de los
Judizios ..."). group = the main chapter. Chapter 1 has no chapter rubric: it opens at the incipit rubric of the text.
Rubrics inside chapters (mostly "Et depues camyaron las figuras en esta otra manera.", introducing the diagrams) are
the author's subdivisions and start a sub-entry. Removed: the prologue with the chapter list, diagrams, symbols.
Run: python -I build_libro_cruzes.py
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import astro_common as ac  # noqa: E402
import osta_common as oc  # noqa: E402

WORK = 'libro_cruzes'
SRC = ac.raw_path('osta_old_spanish', 'texts', 'TEXT.CRZ.txt')
M = '̄'
CAPWORD = r'\bca' + M + r'?p[\w' + M + r']*lo\b'
CHAP = re.compile(r'^\W*(?:(?:El|Este|Otro)\s+(?:\S+\s+){0,2}?)?' + CAPWORD, re.I)
MAIN = re.compile(r'^\W*(?:\S+\s+){1,6}?fabla\b', re.I)
UPTO = re.compile(r'^(.*?' + CAPWORD + r')(.*)$', re.I)
TO_FABLA = re.compile(r'^((?:\s*\S+){0,4}?\s*\.?\s*fabla)\b(.*)$', re.I)
NUMWORD = re.compile(r'^(\s*\.?\s*[ivxlcdmj][ivxlcdmjo]*[oa]?\.?(?=\s)|\s*(?:primo|primero|seg\S*ndo|t\S*cero|q\S*arto|'
                     r'qu\S*nto|sexto|septimo|ochauo|noueno|decimo|dozeno|trezeno)\b|\s*es\b)(.*)$', re.I)
NOMERGE = re.compile(CHAP.pattern + r'|^\W*Et\s+(?:de\s?pues|estas|por|son)\b', re.I)
INCIPIT = re.compile(r'^\W*En el nombre de dyos\. Este es el libro de las cruzes', re.I)


def split_heading(rub):
    """'El capitulo .xxvio. fabla en saber ...' -> ('en saber ...', 'El capitulo .xxvio. fabla');
    'El segundo capitulo de los Reyes.' -> ('de los Reyes.', 'El segundo capitulo')."""
    m = UPTO.match(rub)
    if not m:
        return rub, ''
    label, rest = m.group(1), m.group(2)
    f = TO_FABLA.match(rest)
    if f:
        label, rest = label + f.group(1), f.group(2)
    else:
        n = NUMWORD.match(rest)
        if n:
            label, rest = label + n.group(1), n.group(2)
    return oc.tidy(rest), oc.tidy(label)


def main():
    cv = oc.Converter(table=('DIAG',), heads=False, initial_para=True, big_initial=99)
    t = cv.convert(open(SRC, encoding='utf-8').read())
    secs = oc.sections(t, split_after_table=False, no_merge=NOMERGE)
    entries, removed, inner, mains = [], [], [], []
    started, cur, group = False, None, ''
    for s in secs:
        rub = oc.tidy(s['rub'] or '')
        paras = [oc.tidy(p) for _, p in s['paras']]
        if not started:
            if rub and INCIPIT.match(rub):
                started = True
                group = '01 incipit of the text (no chapter rubric)'
                mains.append((group, rub))
                cur = ac.entry(0, rub, '', True, paras, group=group)
                entries.append(cur)
            else:
                removed.append(f'before the text: {rub[:50]!r} ({sum(len(p.split()) for p in paras)} words)')
            continue
        is_chap = bool(rub and CHAP.match(rub))
        fragment = bool(rub and s.get('after_lacuna') and rub[:1].islower() and re.search(r'capitulo', rub, re.I))
        if is_chap or fragment:
            heading, label = (rub, '') if fragment else split_heading(rub)
            if fragment or MAIN.match(rub):
                # group id: running index of the main chapter plus the manuscript's own chapter label
                group = f'{len(mains) + 1:02d} ' + (label or 'rubric begins in a lacuna')
                mains.append((group, rub))
            cur = ac.entry(0, heading, label, True, paras, group=group,
                           heading_basis='original' if heading or label else 'none')
            entries.append(cur)
            continue
        if rub:
            inner.append(rub)
            if paras:
                paras[0] = rub + ' ' + paras[0]
            else:
                paras = [rub]
        cur['subentries'].extend(paras)
    for e in entries:
        e['subentries'] = [x for x in e['subentries'] if re.search(r'[^\W\d_]', x)]
    empty = [e for e in entries if not e['subentries']]
    for e in empty:
        removed.append(f'chapter with no text: {e["heading_label"]} {e["heading"][:40]}')
    entries = [e for e in entries if e['subentries']]
    print('codes:', cv.log)
    print('main chapters:', len(mains), *[f'{g}: {r[:70]}' for g, r in mains], sep='\n  ')
    print('inner rubrics kept as sub-entry starts:', len(inner))
    print('removed:', *removed, sep='\n  ')
    meta = {
        'work_id': WORK, 'family_id': 'alfonsine',
        'title': 'Libro de las cruzes',
        'author': "'Ubayd Allah (Oueydalla); Castilian translation for Alfonso X", 'language': 'es',
        'date': '1259',
        'genre': 'ASTRO', 'subtype': 'astrological_treatise',
        'genre_basis': 'catalogue subject: mundane astrology (judgements of conjunctions, the "cruzes")',
        'source': ('external/phase800_corpora/osta_old_spanish/OSTA-1.0.0.zip -> texts/TEXT.CRZ.txt (OSTA, Zenodo '
                   '18931376; HSMS-0078, transcription by L. Kasten, J. Nitti, W. Jonxis-Henkemans; Madrid BNE '
                   'MSS/9294); CC BY-NC-SA 4.0'),
        'licence_class': 'research_only',
        'entry_level': 'chapter and sub-chapter',
        'break_basis': 'author', 'subentry_basis': 'author',
        'removed': ('the prologue with the list of chapters and its closing rubric ("Et aqui se acaban los '
                    'capitulos ... Et aqui compieça el texto", 2.4K words); the diagrams of the constellations '
                    '(=DIAG= blocks, 675) and symbols; running heads; one gloss; words the scribe deleted (^); '
                    'transcriber-supplied letters and punctuation [..] (supplied initials kept); the space code %2; '
                    'folio markers'),
        'notes': (
            'break check (entry: chapter and sub-chapter): 20/20 correct, seed 800 (each sampled start is a '
            'chapter or sub-chapter rubric in the transcription). '
            'Two levels, both rubricated by the scribe: main chapters ("El capitulo .xxvio. fabla ...", '
            '"Capitulo sexto fabla ...") and sub-chapters inside them ("El segundo capitulo de los Reyes ...", '
            '"Otro capitulo de las quemadas ...", "Capitulo segundo desta razon."); entries are both kinds (90), '
            'group = the main chapter (59 groups, id = running index plus the manuscript\'s own label). Chapter 1 '
            'has no chapter rubric: it opens at the incipit "En el nombre de dyos. Este es el libro de las cruzes '
            '...", kept as its heading. The manuscript numbers its main chapters to .Lxv.; 59 carry a rubric with '
            '"fabla": chapters 11, 14, 17-19 and 48 have none, so their text falls under the preceding chapter '
            '(as sub-chapters where a sub-chapter rubric exists, e.g. "Capitulo en Judgar el termino ..."); the '
            'numbering of the rubrics is also irregular (two "tercero" sub-chapters in chapter 10, ".xlix." '
            'after ".xlvij."). Rubrics that only mention a chapter ("Esposition de los Judizios del .xvi. '
            'capitulo.", "Esta es la segonda costellation ... del .xxxvi. capitulo.") are inner rubrics. '
            'Three leaves are lost ([...] in the transcription, before fol. 41r, 42r and 43r): chapter 8\'s '
            'rubric survives only from "acercando se unos a otros ..." (heading = that fragment, label empty), '
            'and text is missing around these places. '
            'Inner rubrics: 654 rubrics inside chapters, almost all "Et depues camyaron (trastornaron) las '
            'figuras en esta otra manera." introducing a diagram; they start a sub-entry and stay in the text. '
            'Much of the text is short formulaic descriptions of the removed diagrams ("En la primera figura '
            'destas es Saturnus en la segunda casa ..."), so sub-entries are many and short (median 13 per '
            'entry) and entries end with house names (".xija.", "decima"); chapter 6\'s sub-chapter "Capitulo en '
            'los Judizios de la coniunction de Saturno & de Mars" holds 427 of them (10.5K tokens). '
            'Validator: "caput" at entry edges is the Dragon\'s Head (Caput draconis), not residue. '
            'Transcription codes as in judizios_estrellas (abbreviations marked with U+0304, not expanded; scribal '
            'deletions removed, scribal insertions kept; flagged errors kept as written). '
            'Licence CC BY-NC-SA 4.0: research_only, never to enter the repository. '
            'Dependence: same Alfonsine translation workshop as the Judizios de las estrellas (family '
            'alfonsine); a translation from Arabic.'),
    }
    return meta, entries, removed, inner, mains


if __name__ == '__main__':
    meta, entries, removed, inner, mains = main()
    ac.write(ac.clean_path(WORK), meta, entries)
