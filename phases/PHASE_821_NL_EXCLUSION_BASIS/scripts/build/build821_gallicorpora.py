"""PHASE_821 build: Gallicorpora HTR-MSS-15e-Siecle (assembled TEI with a <sourceDoc>; SegmOnto zones), the French
source of MANIFEST (d3).

Text:
  galli_fr1376_erec   Paris, BnF, fr. 1376, Chretien de Troyes, Erec et Enide (opening), Gallica views f197-f205,
                      f207 (f206 not transcribed: a text-zone break)                                  panel 19

Layer: the <sourceDoc> line text (the ALTO line transcription by Noe Leroy, graphemic, abbreviations unexpanded).
Run: python -I build821_gallicorpora.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common821 as C  # noqa: E402

SCRIPT = Path(__file__).name
SRC = C.SCOUT / 'gallicorpora' / 'full_btv1b10549431k.xml'


def main():
    surfaces = C.read_sourcedoc(SRC)
    specs = []
    prev = None
    for sid, pg in surfaces:
        n = int(sid.lstrip('f'))
        specs.append((sid, pg, prev is not None and n == prev + 1))
        prev = n
    counts = {}
    pages = C.alto_pages(specs, counts)
    sp = C.finalize(pages)
    counts['splits'] = sp
    meta = dict(status='decisive', panel_no=19, alt_rank=None, work='chretien_erec', hand_cluster='BnF fr. 1376',
                genre='verse romance (octosyllabic couplets)', genre_class='literary verse', compilation=False,
                date='1285-1315 (Gallica record)', in_period=True, script='gothic textualis',
                shelfmark='Paris, BnF, fr. 1376',
                inclusion=dict(manuscript_lines=True, splits_recoverable=True, abbr_unexpanded_or_marked=True,
                               hand_corrected=True, word_division_not_editorial=True),
                case_policy='kept: CATMuS-style graphemic transcription (capitals preserved as written)',
                abbr_policy='sign shapes kept (graphemic transcription, MUFI characters); no generic mark needed',
                notes=('Gallica views f197-f205 and f207 (ff. 95r-100r; f206 = 99v not transcribed). The codex also '
                       'holds Aimon de Varennes, Florimont; the transcribed pages are the opening of Erec et Enide. '
                       'Drop capitals (DropCapitalLine / DropCapitalZone) excluded as drop_capital and open a unit; '
                       'the later title "Erec & Enide" (TitlePageZone) excluded as heading; the marginal attribution '
                       '"Compose par Crestiens de Troies" excluded as margin. Edge of the period.'))
    info = {'script': SCRIPT, 'source_files': [C.rel(SRC)], 'counts': counts}
    C.write_text('galli_fr1376_erec', 'Chretien de Troyes, Erec et Enide, BnF fr. 1376', 'French', 'L',
                 'Gallicorpora HTR-MSS-15e-Siecle (assembled TEI, sourceDoc)',
                 'sourceDoc line text (graphemic ALTO transcription)', True, meta, info, pages)
    print(C.summary('galli_fr1376_erec', pages, sp), {k: v for k, v in counts.items() if k != 'splits'})


if __name__ == '__main__':
    main()
