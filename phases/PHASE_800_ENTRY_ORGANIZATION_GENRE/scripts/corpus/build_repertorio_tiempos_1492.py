# -*- coding: utf-8 -*-
"""PHASE_800 corpus: Andrés de Li, Repertorio de los tiempos (Zaragoza: Pablo Hurus, 1495; first ed. 1492), from the
OSTA transcription of HSMS item HSMS-0472-0001 -> cleaned entries.

The volume holds two catalogue items: HSMS-0472-0001 (Repertorio, fol. 1r-42r) and HSMS-0472-0002 (Granollachs's
Lunario, fol. 42v-72v; built by build_lunario_granollachs_1495.py). This script takes item 0001.
Entries: the rubricated chapters; the unrubricated opening section (marked by an eight-line initial); the twelve
calendar months (their prose only; the saints' calendar table is removed); two unrubricated sections that follow
tables (moon-sign instructions with the signs' rule over the body; bloodletting practice).
Run: python -I build_repertorio_tiempos_1492.py
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import astro_common as ac  # noqa: E402
import osta_common as oc  # noqa: E402

WORK = 'repertorio_tiempos_1492'
SRC = ac.raw_path('osta_old_spanish', 'texts', 'TEXT.REP.txt')
MONTH_PAGE = re.compile(r'^(?:Enero|Febrero|Março|Abril|Mayo|Junio|Julio|Agosto|Seti\S*bre|Octubre|Noui\S*bre|'
                        r'Dezi\S*bre)\b.*\bluna\b', re.I)
SIGNS = r'(?:Aries|Taurus|Geminis|Cancer|Leo|Uirgo|Libra|Scorpius|Sagitarius|Capricornus|Aquarius|Piscis|' \
        r'Fuego|Ayre|Tierra|Agua)'
SIGN_TABLE = re.compile(r'(?:\s*' + SIGNS + r'\.?){8,}\s*$')


def convert():
    cv = oc.Converter(table_columns=('2', '3'))
    t = cv.convert(open(SRC, encoding='utf-8').read())
    return cv, oc.sections(t)


def main():
    cv, secs = convert()
    entries, removed, skipped_empty = [], [], []
    for s in secs:
        if s['item'] != 'HSMS-0472-0001':
            continue
        rub = oc.tidy(s['rub'] or '')
        paras = list(s['paras'])
        if rub in ('Reportorio delos tiēpos.', 'Prologo.'):
            removed.append(rub)
            continue
        if not paras:
            skipped_empty.append(rub)
            continue
        if MONTH_PAGE.match(rub):
            # the saints' calendar table comes before the month's first paragraph mark
            while paras and not paras[0][0]:
                removed.append(f'calendar table of "{rub[:20]}" ({len(paras[0][1].split())} words)')
                paras.pop(0)
        last = paras[-1][1]
        m = SIGN_TABLE.search(last)
        if m:
            removed.append(f'sign/element table at end of "{rub}"')
            paras[-1] = (paras[-1][0], last[:m.start()].strip())
        subs = [oc.tidy(p) for _, p in paras if p.strip()]
        heading, label = rub, ''
        entries.append(ac.entry(0, heading, label, True, subs,
                                heading_basis='original' if heading else 'none'))
    print('codes:', cv.log)
    print('removed:', *removed, sep='\n  ')
    print('empty rubrics (no own text):', skipped_empty)
    meta = {
        'work_id': WORK, 'family_id': 'repertorio_lunario',
        'title': 'Repertorio de los tiempos',
        'author': 'Andrés de Li', 'language': 'es',
        'date': '1492 (this copy: Zaragoza, Pablo Hurus, 10 June 1495)',
        'genre': 'ASTRO', 'subtype': 'calendar',
        'genre_basis': 'catalogue subject: computus and calendar (times, months, planets, signs; calendar with '
                       'monthly advice)',
        'source': ('external/phase800_corpora/osta_old_spanish/OSTA-1.0.0.zip -> texts/TEXT.REP.txt, item '
                   'HSMS-0472-0001 (OSTA, Zenodo 18931376; transcription by F. Gago Jover, HSMS; copy Madrid BNE '
                   'INC/2470(2)); CC BY-NC-SA 4.0'),
        'licence_class': 'research_only',
        'entry_level': 'chapter (rubric); calendar month',
        'break_basis': 'author', 'subentry_basis': 'printer',
        'removed': ('title rubric and title text; the dedicatory prologue ("Prologo."); three rubrics with no '
                    'text of their own ("Siguen se los meses.", "Siguen se los planetas.", the explicit "Fenece el '
                    'reportorio delos tiempos."); the saints\' calendar table at the head of each of the twelve '
                    'month pages (120-190 words of day letters, golden numbers and feast names each); the '
                    'sign/element table closing the Piscis chapter; the golden-number table (DIAG); the '
                    'three-column tables of signs, purging and bloodletting days and the vein-man figure labels '
                    '(CB3 blocks); miniatures, illustrations and their inscriptions; signatures; folio markers; '
                    'transcriber remarks; transcriber-supplied letters [..]; the joiner [+]'),
        'notes': (
            'break check (entry: chapter and calendar month): 20/20 correct, seed 800 (19 sampled starts are '
            'rubrics in the transcription; one is the paragraph mark that opens the section after the '
            'golden-number table). '
            'Item boundary: the volume (Zaragoza: Pablo Hurus, 1495) holds two catalogue items; OSTA/HSMS mark '
            'HSMS-0472-0001 (Repertorio) as fol. 1r-42r and HSMS-0472-0002 (Lunario) from fol. 42v. This file '
            'follows that division, so it includes the calendar that follows the explicit "Fenece el reportorio" '
            '(fol. 27r-42r): twelve month pages (e0043-e0054, prose advice on farming, diet and bloodletting), '
            'an unrubricated section on finding the moon\'s sign with the signs\' rule over the body (e0055) and '
            'an unrubricated section on bloodletting practice (e0056). The feasibility report had put this '
            'calendar with the Lunario; drop e0043-e0056 to keep the Repertorio chapters only (42 entries). '
            'e0001 has no rubric: it is the opening section after the prologue, marked by an eight-line initial. '
            'Months: chapters exist for January to October only, as printed; the June calendar page is '
            'rubricated "Julio" (printer\'s error, kept). '
            'Headings are the rubrics as transcribed (heading_label empty; no chapter numbers in the source). '
            'Sub-entries: paragraph marks (%) of the print; most chapters have one. '
            'Transcription codes: brace codes resolved; Latin terms marked {LAT} are part of the author\'s text '
            'and kept; (x)[y] keeps the printed reading x; abbreviations expanded by the transcriber (<..>) are '
            'NOT expanded: the supplied letters are removed and a combining macron (U+0304) marks the '
            'abbreviation on the preceding letter (q̄ for que, tiēpo); superscript letters rejoined; c\' -> ç, '
            'n~ -> ñ; hyphenation joined; drop-cap second capitals lowercased (DJa -> Dja). Roman numerals kept '
            'as written. '
            'Licence CC BY-NC-SA 4.0: research_only, never to enter the repository. '
            'Dependence: printed together with the Lunario of Granollachs (family repertorio_lunario); the '
            'Repertorio presents itself as additions to that Lunario.'),
    }
    return meta, entries, removed, skipped_empty


if __name__ == '__main__':
    meta, entries, removed, skipped = main()
    ac.write(ac.clean_path(WORK), meta, entries)
