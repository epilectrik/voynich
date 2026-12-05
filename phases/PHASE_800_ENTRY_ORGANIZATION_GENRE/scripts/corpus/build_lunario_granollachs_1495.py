# -*- coding: utf-8 -*-
"""PHASE_800 corpus: Bernat de Granollachs, Lunario (Castilian; Zaragoza: Pablo Hurus, 1495), from the OSTA
transcription of HSMS item HSMS-0472-0002 -> cleaned entries.

Entries: the rubricated sections (Nupcias, Adviento, Quatro temporas) and one entry per year 1495-1550 (rubric
"Año. Mil. ..." as heading_label; the lunar table of each year is removed, its prose kept), and the closing note on
the tables. Removed: the summary that opens the Lunario (a preface), the city tables, the closing address and
colophon.
Run: python -I build_lunario_granollachs_1495.py
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import astro_common as ac  # noqa: E402
import osta_common as oc  # noqa: E402

WORK = 'lunario_granollachs_1495'
SRC = ac.raw_path('osta_old_spanish', 'texts', 'TEXT.REP.txt')
YEAR = re.compile(r'^Año\.?\s+Mil\b')
COLOPHON = re.compile(r'^Señor muy virtuoso')


def main():
    cv = oc.Converter(table_columns=('2', '3'))
    t = cv.convert(open(SRC, encoding='utf-8').read())
    secs = oc.sections(t)
    entries, removed = [], []
    for s in secs:
        if s['item'] != 'HSMS-0472-0002':
            continue
        rub = oc.tidy(s['rub'] or '')
        paras = list(s['paras'])
        if s['start'] == 'item':
            removed.append(f'opening summary (preface, {sum(len(p.split()) for _, p in paras)} words)')
            continue
        if not rub:
            # the closing section: note on the tables, then the address to the patron and the colophon
            cut = [i for i, (_, p) in enumerate(paras) if COLOPHON.match(p)]
            if cut:
                removed.append(f'closing address and colophon ({len(paras) - cut[0]} paragraphs)')
                paras = paras[:cut[0]]
        subs = [oc.tidy(p) for _, p in paras if p.strip()]
        if not subs:
            removed.append(f'empty section {rub!r}')
            continue
        if YEAR.match(rub):
            heading, label = '', rub        # a dated label: "Año. Mil. cccc. lxxxxv."
        else:
            heading, label = rub, ''
        entries.append(ac.entry(0, heading, label, True, subs, group='',
                                heading_basis='original' if (heading or label) else 'none'))
    print('codes:', cv.log)
    print('removed:', *removed, sep='\n  ')
    meta = {
        'work_id': WORK, 'family_id': 'repertorio_lunario',
        'title': 'Lunario (Castilian version, with yearly entries 1495-1550)',
        'author': 'Bernat de Granollachs', 'language': 'es', 'date': '1495',
        'genre': 'ASTRO', 'subtype': 'calendar',
        'genre_basis': 'catalogue subject: lunary / perpetual almanac (movable feasts, conjunctions, eclipses by '
                       'year)',
        'source': ('external/phase800_corpora/osta_old_spanish/OSTA-1.0.0.zip -> texts/TEXT.REP.txt, item '
                   'HSMS-0472-0002 (OSTA, Zenodo 18931376; transcription by F. Gago Jover, HSMS; copy Madrid BNE '
                   'INC/2470(2)); CC BY-NC-SA 4.0'),
        'licence_class': 'research_only',
        'entry_level': 'year (and three feast-rule sections)',
        'break_basis': 'author', 'subentry_basis': 'printer',
        'removed': ('the opening summary of the Lunario (fol. 42v-43r, 290 words: what the book contains, how '
                    'eclipse sizes and the day are counted; treated as its preface); the lunar table of every year '
                    '(DIAG); the two tables of hours and points for cities (CB2 blocks); the closing address to '
                    'the patron with the colophon (fol. 72r) and the Latin motto in the final illustration; '
                    'miniatures; signatures; folio markers; transcriber remarks; transcriber-supplied letters '
                    '[..]; the joiner [+]'),
        'notes': (
            'break check (entry: year and section): 20/20 correct, seed 800 (each sampled start is a year rubric '
            'in the transcription). '
            'Item boundary: OSTA/HSMS item HSMS-0472-0002 (fol. 42v-72v of the 1495 volume). The calendar month '
            'pages, sign/purge/bloodletting tables and the vein man that precede it belong to item 0001 and are '
            'in repertorio_tiempos_1492 (the feasibility report had counted them here, hence 60 entries, not '
            '75). '
            'Entries: Nupcias, Adviento (rubric printed "Aaviento", corrected by the transcriber; the printed '
            'reading is kept), Quatro temporas; 56 years 1495-1550; and an unrubricated closing note on the '
            'tables (e0060, after the city tables, opened by a paragraph mark). Year entries: heading empty, '
            'heading_label holds the dated rubric ("Año. Mil. cccc. lxxxxv."); the text is formulaic (eclipse '
            'notes, movable feasts, golden number, dominical letter), so entries are short (37-107 tokens) and '
            'end with the dominical letter (single letters at entry ends are content, not residue). '
            'Sub-entries: paragraph marks (%) of the print; most entries have one. '
            'Transcription codes as in repertorio_tiempos_1492: abbreviations not expanded (combining macron, '
            'U+0304, on the letter before the transcriber\'s expansion), printed readings kept over corrections, '
            'superscripts rejoined, c\' -> ç, n~ -> ñ, hyphenation joined; Roman numerals kept as written. '
            'Licence CC BY-NC-SA 4.0: research_only, never to enter the repository. '
            'Dependence: printed with Li\'s Repertorio, which calls itself additions to this Lunario (family '
            'repertorio_lunario); a Castilian version of Granollachs\'s Catalan/Latin lunari, so other Granollachs '
            'editions would belong to the same family.'),
    }
    return meta, entries, removed


if __name__ == '__main__':
    meta, entries, removed = main()
    ac.write(ac.clean_path(WORK), meta, entries)
