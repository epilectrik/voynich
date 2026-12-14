"""PHASE_821 build: HTRomance ground truth (ALTO, SegmOnto zones, CATMuS guidelines), the CATMuS / HTR ground truth of
MANIFEST (d).

Texts:
  htr_ita79_dante        BnF ita. 79, Dante, Commedia (Paradiso I-), ff. 54r-56r     medieval-italian   panel 11
  htr_ita583_teseida     BnF ita. 583, Boccaccio, Teseida, ff. 41r-43r              medieval-italian   panel 12
  htr_arsenal1046_ovid   BnF Arsenal 1046, Ovid, Metamorphoses I, ff. 1r-5v          medieval-latin     panel 17
  htr_lat8001_ovid       BnF lat. 8001, Ovid, Metamorphoses XI (alternate: same work as Arsenal 1046)

Layer: raw ALTO (<page>.xml), not the ChocoMufin copy. Downloaded from GitHub at fixed commits into data/raw/<text>/
(list: data/raw/alto_download_list.tsv). Run: python -I build821_htromance.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common821 as C  # noqa: E402

SCRIPT = Path(__file__).name
IT = 'HTRomance-Project/medieval-italian@af3644de3abf2aae544766675e15311aac1963c7'
LA = 'HTRomance-Project/medieval-latin@fe25eb9ffaa37a32333fe0e3f4093ff4dd8186db'
CASE = 'kept: CATMuS guidelines, "Capital letters MUST be preserved"; raw layer keeps the written letter forms'
ABBR = 'sign shapes kept (graphemic transcription, MUFI characters); no generic mark needed'
INCL = dict(manuscript_lines=True, splits_recoverable=True, abbr_unexpanded_or_marked=True, hand_corrected=True,
            word_division_not_editorial=True)


def fnum(p):
    return int(re.search(r'f(\d+)$', p.stem).group(1))


def build(text_id, d, *, title, language, cls, meta, source, **opt):
    fs = sorted((C.RAW / d).glob('*.xml'), key=fnum)
    specs = [(p.stem, C.read_alto(p), i > 0 and fnum(p) == fnum(fs[i - 1]) + 1) for i, p in enumerate(fs)]
    counts = {}
    pages = C.alto_pages(specs, counts, **opt)
    sp = C.finalize(pages)
    counts['splits'] = sp
    info = {'script': SCRIPT, 'source_files': [C.rel(p) for p in fs], 'source_commit': source, 'counts': counts}
    C.write_text(text_id, title, language, cls, 'HTRomance (' + source.split('@')[0] + ')',
                 'raw ALTO line text (graphemic; pre-ChocoMufin)', True, meta, info, pages)
    print(C.summary(text_id, pages, sp), {k: v for k, v in counts.items() if k != 'splits'})


def main():
    build('htr_ita79_dante', 'htr_ita79', title='Dante, Commedia (Paradiso I-), BnF ita. 79', language='Italian',
          cls='L', source=IT,
          meta=dict(status='decisive', panel_no=11, alt_rank=None, work='dante_commedia', hand_cluster='BnF ita. 79',
                    genre='narrative verse (terza rima)', genre_class='literary verse', compilation=False,
                    date='14th c.', in_period=True, script='Italian gothic', shelfmark='Paris, BnF, ita. 79',
                    inclusion=INCL, case_policy=CASE, abbr_policy=ABBR,
                    notes='Gallica views f113-f117 (five consecutive pages). Canto openings: drop capitals.'))
    build('htr_ita583_teseida', 'htr_ita583', title='Boccaccio, Teseida, BnF ita. 583', language='Italian', cls='L',
          source=IT,
          meta=dict(status='decisive', panel_no=12, alt_rank=None, work='boccaccio_teseida',
                    hand_cluster='BnF ita. 583', genre='narrative verse (ottava rima)', genre_class='literary verse',
                    compilation=False, date='15th c.', in_period=True, script='Italian bastarda',
                    shelfmark='Paris, BnF, ita. 583', inclusion=INCL, case_policy=CASE, abbr_policy=ABBR,
                    notes=('Gallica views f85-f89. Chapter rubrics are HeadingLine (excluded, boundary); chapter '
                           'openings carry drop capitals. Stanza-initial outdented capitals are not typed as '
                           'initials, so stanzas are not units (§3); where the transcriber separated an outdented '
                           'initial letter by a space, the transcription is kept as written.')))
    build('htr_arsenal1046_ovid', 'htr_arsenal1046', title='Ovid, Metamorphoses I, BnF Arsenal 1046',
          language='Latin', cls='L', source=LA,
          meta=dict(status='decisive', panel_no=17, alt_rank=None, work='ovid_metamorphoses',
                    hand_cluster='BnF Arsenal 1046', genre='narrative verse (hexameters)',
                    genre_class='literary verse', compilation=False, date='15th c.', in_period=True,
                    script='humanistica', shelfmark='Paris, BnF, Arsenal 1046', inclusion=INCL, case_policy=CASE,
                    abbr_policy=ABBR,
                    notes='Gallica views f5-f14 (ff. 1r-5v). Interlinear insertions excluded as interlinear.'))
    build('htr_lat8001_ovid', 'htr_lat8001', title='Ovid, Metamorphoses XI, BnF lat. 8001', language='Latin',
          cls='L', source=LA, deleted_double_brackets=True,
          meta=dict(status='alternate', panel_no=None, alt_rank=1, work='ovid_metamorphoses',
                    hand_cluster='BnF lat. 8001', genre='narrative verse (hexameters)',
                    genre_class='literary verse', compilation=False, date='13th c.', in_period=False,
                    script='gothic', shelfmark='Paris, BnF, lat. 8001', inclusion=INCL, case_policy=CASE,
                    abbr_policy=ABBR,
                    notes=('Alternate for Arsenal 1046 only (same work). Interlinear glosses and verses added in the '
                           'margin excluded; [[...]] deleted letters removed; single-bracket insertions kept.')))


if __name__ == '__main__':
    main()
