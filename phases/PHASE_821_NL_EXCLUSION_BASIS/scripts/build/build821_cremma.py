"""PHASE_821 build: CREMMA ground truth (ALTO, SegmOnto zones, CATMuS-style graphemic transcription).

Texts:
  cremma_lat6395_medea      BnF lat. 6395, Seneca, Medea (from v. 284)   HTR-United/CREMMA-Medieval-LAT  panel 16
  cremma_penn909_eneydes    UPenn Ms. Codex 909, Saint-Gelais, Eneydes   HTR-United/cremma-medieval      panel 18
  cremma_bodmer168_otinel   Cologny, Bodmer 168, Chanson d'Otinel        HTR-United/cremma-medieval      panel 20
  cremma_reglat1616_otinel  Vatican, Reg. lat. 1616, Otinel (descriptive: second witness of the same work)

Layer: the raw ALTO (<page>.xml), not the ChocoMufin-normalised copy (<page>.chocomufin.xml), which merges u/v and
i/j. Raw files downloaded from GitHub at fixed commits into data/raw/<text>/ (list: data/raw/alto_download_list.tsv).
Run: python -I build821_cremma.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common821 as C  # noqa: E402

RAW = C.RAW
SCRIPT = Path(__file__).name
CM_COMMIT = 'HTR-United/cremma-medieval@bc4a105f6e8316a9b30d9ce5d98dda2ba947d7d4'
LAT_COMMIT = 'HTR-United/CREMMA-Medieval-LAT@292525969ad98380b398e6606a9c2a36d51913ae'
CASE = 'kept: CATMuS guidelines, "Capital letters MUST be preserved"; the raw layer keeps the written letter forms'
ABBR = 'sign shapes kept (graphemic transcription, MUFI characters); no generic mark needed'
CM_SPACES = ('cremma-medieval documentation (README and htr-united.yml transcription-guidelines): "The spaces in the '
             'dataset are not homogeneously represented, sometimes transcriptions reproduce the manuscript spacing '
             'while others use lexical spaces." Which manuscripts use lexical spaces is not stated.')


def files(d):
    return sorted(p for p in (RAW / d).glob('*.xml'))


def build(text_id, d, *, title, language, cls, meta, source, order_key, follows_fn, **opt):
    fs = sorted(files(d), key=order_key)
    specs, prev = [], None
    for p in fs:
        pid = p.stem
        cont = prev is not None and follows_fn(prev, pid)
        specs.append((pid, C.read_alto(p), cont))
        prev = pid
    counts = {}
    pages = C.alto_pages(specs, counts, **opt)
    sp = C.finalize(pages)
    counts['splits'] = sp
    build_info = {'script': SCRIPT, 'source_files': [C.rel(p) for p in fs], 'source_commit': source, 'counts': counts}
    path, h = C.write_text(text_id, title, language, cls, 'CREMMA (' + source.split('@')[0] + ')',
                           'raw ALTO line text (graphemic; pre-ChocoMufin)', True, meta, build_info, pages)
    print(C.summary(text_id, pages, sp), counts)
    return path


def spread_follows(prev, cur):
    # double-page spreads '286v-287r' -> '287v-288r'
    a, b = prev.split('-')[1], cur.split('-')[0]
    return C.follows(a, b)


def lat6395():
    meta = dict(status='decisive', panel_no=16, alt_rank=None, work='seneca_medea', hand_cluster='BnF lat. 6395',
                genre='drama (verse tragedy)', genre_class='literary verse', compilation=False,
                date='14th c.', in_period=True, script='Latin, semitextualis libraria',
                shelfmark='Paris, BnF, lat. 6395',
                inclusion=dict(manuscript_lines=True, splits_recoverable=True, abbr_unexpanded_or_marked=True,
                               hand_corrected=True, word_division_not_editorial=True),
                case_policy=CASE, abbr_policy=ABBR,
                notes=('Main zone only; marginal speaker labels (each opening with a paraph) excluded as speaker and '
                       'used as the paraph that opens the speech on the main line beside it; the act heading '
                       '"Tertius Actus nutrix" (an untyped DefaultLine) excluded as heading by a declared content '
                       'rule; transcription credited to the SCTA project with abbreviation corrections (README).'))
    return build('cremma_lat6395_medea', 'cremma_lat6395', title='Seneca, Medea (from v. 284), BnF lat. 6395',
                 language='Latin', cls='L', meta=meta, source=LAT_COMMIT, order_key=lambda p: p.stem,
                 follows_fn=spread_follows, speaker_paraph=True,
                 heading_rule=lambda t: 'Actus' in t)


def cm_follows(prev, cur):
    return C.follows(prev, cur)


def penn909():
    meta = dict(status='decisive', panel_no=18, alt_rank=None, work='saint_gelais_eneydes',
                hand_cluster='UPenn Ms. Codex 909', genre='verse translation (decasyllabic couplets)',
                genre_class='literary verse', compilation=False, date='c. 1505-10 (catalogue 1450-1510)',
                in_period=False, script='lettre batarde', shelfmark='Philadelphia, UPenn, Ms. Codex 909',
                inclusion=dict(manuscript_lines=True, splits_recoverable=True, abbr_unexpanded_or_marked=True,
                               hand_corrected=True, word_division_not_editorial=False),
                case_policy=CASE, abbr_policy=ABBR,
                notes='Word division: ' + CM_SPACES + ' Pages 49r-53v, 63r-73r, 75r (three text zones).')
    return build('cremma_penn909_eneydes', 'cremma_penn909', title='Octavien de Saint-Gelais, Eneydes, Penn Codex 909',
                 language='French', cls='L', meta=meta, source=CM_COMMIT,
                 order_key=lambda p: C.folio_key(p.stem), follows_fn=cm_follows)


def bodmer168():
    meta = dict(status='decisive', panel_no=20, alt_rank=None, work='otinel', hand_cluster='Cologny, Bodmer 168',
                genre='chanson de geste (laisses)', genre_class='literary verse', compilation=False,
                date='13th c.', in_period=False, script='Anglo-Norman gothic', shelfmark='Cologny, Bodmer 168',
                inclusion=dict(manuscript_lines=True, splits_recoverable=True, abbr_unexpanded_or_marked=True,
                               hand_corrected=True, word_division_not_editorial=False),
                case_policy=CASE, abbr_policy=ABBR,
                notes=('Word division: ' + CM_SPACES + ' Verse-initial letters stand apart in a letter column and '
                       'are transcribed as a separate token; per PRE_REGISTRATION §2 the verse-initial letter is '
                       'rejoined (any line whose first token is a single letter is joined to its second token; a '
                       'one-letter word standing in the column is fused too, a known error of the rule). Laisse '
                       'openings: drop capitals (DropCapitalLine) open a unit.'))
    return build('cremma_bodmer168_otinel', 'cremma_bodmer168', title="Chanson d'Otinel, Cologny, Bodmer 168",
                 language='French', cls='L', meta=meta, source=CM_COMMIT,
                 order_key=lambda p: int(p.stem.split('_')[0]),
                 follows_fn=lambda a, b: int(b.split('_')[0]) == int(a.split('_')[0]) + 1, detached_initial=True)


def reglat1616():
    meta = dict(status='descriptive', panel_no=None, alt_rank=None, work='otinel',
                hand_cluster='Vatican, Reg. lat. 1616', genre='chanson de geste (laisses)',
                genre_class='literary verse', compilation=False, date='14th c.', in_period=True,
                script='gothic', shelfmark='Vatican, BAV, Reg. lat. 1616',
                inclusion=dict(manuscript_lines=True, splits_recoverable=True, abbr_unexpanded_or_marked=True,
                               hand_corrected=True, word_division_not_editorial=False),
                case_policy=CASE, abbr_policy=ABBR,
                notes=('Second witness of Otinel (one witness per work: descriptive). Same verse-initial letter rule '
                       'as Bodmer 168. Word division: ' + CM_SPACES))
    return build('cremma_reglat1616_otinel', 'cremma_reglat1616', title="Chanson d'Otinel, Vatican Reg. lat. 1616",
                 language='French', cls='L', meta=meta, source=CM_COMMIT,
                 order_key=lambda p: C.folio_key(p.stem.split('_')[-1]),
                 follows_fn=lambda a, b: C.follows(a.split('_')[-1], b.split('_')[-1]), detached_initial=True)


if __name__ == '__main__':
    for f in (lat6395, penn909, bodmer168, reglat1616):
        f()
