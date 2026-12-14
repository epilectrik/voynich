#!/usr/bin/env python3
"""PHASE_822 build, class S candidates from HSMS / OSTA (Old Spanish prose manuscripts).

Run:  python -I scripts/build/build822_hsms.py [ABBR ...]
Counts only: no statistic conditions on a token's position in its line.

REUSE. PHASE_821's build821_hsms.py is imported UNCHANGED (s822 registers common822 as common821): the written form
(expansions <...> -> one generic mark U+2058; superscripts kept; editorial insertions dropped, editorial deletions kept;
scribal insertions kept; reconstructions and [??] unreadable), case kept, the unit rule (calderon or initial at line
start; first line after a rubric or blank), the exclusions (rubric, running head, catchword, quire mark, gloss,
addenda, blank) and the split rule are PHASE_821's (CORPUS_SPEC 2.3). This wrapper only fills the builder's TEXTS
table with prose candidates, points the manual path at PHASE_821's copy, and sets class 'S' and the S metadata
through common822.OVERRIDE.

Split marking (documentation): complete. HSMS manual (Mackenzie & Buelow) 3.214c and 3.221c: a line-final hyphen is
the transcriber's sign that a word is divided over the line boundary ("Hyphen at line end indicates word divided over
line boundary"); it is added whether or not the scribe wrote one. The build rejoins every such word onto the line
where it begins (split_end = 'rejoined').

Candidate rule (declared before any count; metadata only): the HSMS prose manuscripts already downloaded by PHASE_821
(data_scout/hsms_osta/TEXT.<ABBR>.txt) whose work is prose, dated 14th-15th c. by the codex record, format
'manuscrito'. Verse codices (RIM, ALX, BAE, BAS, BAG, BAT, BER, CID, APO) and the cancioneros (PN5, PN9) are not
candidates.
"""
import csv
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s822 as S  # noqa: E402

C = S.C
H = S.builder('build821_hsms')
H.MANUAL = C.RAW821 / 'hsms' / 'HSMS-manual.pdf'          # PHASE_821's copy of the manual (read only)

MARKING = ('complete: a line-final hyphen is always the transcriber\'s mark of a word divided over the line boundary '
           '(HSMS manual 3.214c, 3.221c), added whether or not the scribe wrote one')
# abbr: (short title, work key, genre, genre_class)
CANDS = {
    'CZM': ('Libro del caballero Zifar', 'zifar', 'prose romance', 'literary prose'),
    'TRY': ('Historia troyana (Guido delle Colonne, Castilian translation)', 'historia_troyana_guido',
            'prose history / romance', 'literary prose'),
    'TAM': ('Ruy Gonzalez de Clavijo, Historia del gran Tamorlan', 'tamorlan', 'travel account (prose)',
            'documentary'),
    'LUC': ('Juan Manuel, Conde Lucanor', 'conde_lucanor', 'exempla (prose, with verse morals)',
            'religious/didactic prose'),
    'CMN': ('Lanfranc, Cirugia mayor (Arte complida de cirugia)', 'lanfranc_cirugia_mayor', 'surgery (prose)',
            'technical'),
    'ESP': ('Alfonso Chirino, Espejo de medicina', 'chirino_espejo', 'medicine (prose)', 'technical'),
    'FLO': ('Fernando de Cordoba, Suma de la flor de cirugia', 'flor_de_cirugia', 'surgery (prose)', 'technical'),
    'LCA': ('Pero Lopez de Ayala, Libro de la caza de las aves', 'ayala_caza_aves', 'falconry (prose)',
            'technical'),
    'MEN': ('Juan Alvarez de Salamiellas, Libro de menescalia', 'menescalia', 'veterinary medicine (prose)',
            'technical'),
    'MLS': ('De las medicinas', 'de_las_medicinas', 'pharmacology (prose)', 'technical'),
    'TES': ('Tesoro de los remedios', 'tesoro_remedios', 'remedies (prose)', 'technical'),
    'VIS': ('Estefano de Sevilla, Visita y consejo de medicos', 'visita_consejo', 'medicine (prose)', 'technical'),
    'CIS': ('Enrique de Villena, Arte cisoria', 'arte_cisoria', 'carving treatise (prose)', 'technical'),
    'ARP': ('Aritmetica practica', 'aritmetica_practica', 'arithmetic (prose with numerals)', 'technical'),
    'DTM': ('Martin Perez, Diccionario eclesiastico (Libro de las confesiones)', 'martin_perez',
            'confessional manual (prose)', 'religious/didactic prose'),
    'MAC': ('Macer herbolario', 'macer_herbolario', 'herbal (prose)', 'technical'),
    'RAM': ('Juan Fernandez de Heredia, Libro de actoridades (Rams de flores)', 'heredia_actoridades',
            'sententiae compilation (prose)', 'legal/learned compilation'),
    'SEC': ('Pseudo-Aristotle, Secreto de los secretos (Heredia)', 'secretum_secretorum',
            'mirror for princes (prose)', 'religious/didactic prose'),
}


def codex_of(abbr):
    head = (H.SRC / f'TEXT.{abbr}.txt').read_text(encoding='utf-8').splitlines()[:6]
    hid = re.search(r'HSMS-\d+', head[0]).group(0)
    with open(H.SRC / 'codices.tsv', encoding='utf-8') as f:
        return next(r for r in csv.DictReader(f, delimiter='\t') if r['HSMS_ID'] == hid)


def year(s):
    m = re.search(r'(\d{4})', s or '')
    return int(m.group(1)) if m else None


def main(only=None):
    for abbr, (short, work, genre, gclass) in CANDS.items():
        if only and abbr not in only:
            continue
        cx = codex_of(abbr)
        y0, y1 = year(cx['SPDT_inicio']), year(cx['SPDT_fin'])
        in_period = y0 is not None and y1 is not None and 1300 <= y0 and y1 <= 1500
        tid = f'hsms_{abbr}'
        shelf = f"{cx['Biblioteca']}, {cx['Signatura']}"
        hand = f"{cx['Biblioteca']} {cx['Signatura']}"
        date = f"{cx['SPDT_inicio']} - {cx['SPDT_fin']}"
        H.TEXTS[abbr] = (tid, 'alternate', None, None, f'{short} ({shelf})', work, hand, genre, False, date,
                         in_period)
        incl = {'manuscript_lines': True, 'splits_recoverable': True, 'abbr_unexpanded_or_marked': True,
                'hand_corrected': True, 'word_division_not_editorial': True}
        sm = S.s_meta(tid, layout='prose, run-on (work and transcription layout)', layout_ok=True, marking=MARKING,
                      marking_ok=True, inclusion=incl,
                      extra_notes=('Run-on prose in one or two columns; Conde Lucanor ends each exemplum with a verse '
                                   'moral, kept as text lines (verse is not a §3 exclusion).' if abbr == 'LUC' else ''))
        sm['genre_class'] = gclass
        sm['in_period'] = in_period
        C.OVERRIDE[tid] = {'cls': 'S', 'meta': sm,
                           'build': {'script': S.script_note('build822_hsms.py', 'build821_hsms.py')}}
        H.build(abbr)


if __name__ == '__main__':
    main(set(sys.argv[1:]) or None)
