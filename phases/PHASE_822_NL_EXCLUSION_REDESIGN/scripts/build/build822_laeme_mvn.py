#!/usr/bin/env python3
"""PHASE_822 build, class S candidates already built by PHASE_821 as descriptive high-split texts:
  laeme_ayenbite  Dan Michel, Ayenbite of Inwyt (London, BL, Arundel 57; autograph, 1340), LAEME tagged sample;
  mvn_hbsr        De Heber-Serrurecodex (Gent, UB, 1374), MVN.

Run:  python -I scripts/build/build822_laeme_mvn.py
Counts only: no statistic conditions on a token's position in its line.

REUSE. PHASE_821's build821_laeme.py and build821_mvn.py are imported UNCHANGED (s822 registers common822 as
common821), and their run_text() is called with the same arguments as in PHASE_821 except class 'S' and the S
metadata (CORPUS_SPEC 2.6, 2.8). Split words are rejoined onto the line where they begin, exactly as in PHASE_821:
  - LAEME: a <w> containing <lb/> (every word is a <w>, and the transcription records every manuscript line break as
    <lb/>, LAEME documentation "lb: line break in the original"; so a divided word always holds an <lb/>).
  - MVN: a scribal hyphen <c type="shy"> before <lb/>; an editor-supplied <supplied><c type="shy"/></supplied>; a
    word with no whitespace either side of <lb/> (MVN guidelines 5.2.3 / 6.8.3: "Uit het ontbreken van 'whitespace'
    ... volgt hier dat 'li' en 'chame' hier een enkel woord vormen").
Layout: Ayenbite is run-on prose. Heber-Serrure is VERSE WRITTEN RUN-ON (rhymed couplets written continuously across
the line; verse ends fall mid-line and were marked by punctuation, removed here). It is named as an S source in
PRE_REGISTRATION §2; it passes S1 on the reading that the layout rule concerns the page layout (run-on versus
line-unit), and it is flagged as a judgement call with a sensitivity count in the report.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s822 as S  # noqa: E402

C = S.C
LA = S.builder('build821_laeme')
MV = S.builder('build821_mvn')
MV.CHARDECL = C.RAW821 / 'mvn' / 'charDecl.xml'          # PHASE_821's copy of the MVN sign table (read only)

INCL_OK = {'manuscript_lines': True, 'splits_recoverable': True, 'abbr_unexpanded_or_marked': True,
           'hand_corrected': True, 'word_division_not_editorial': True}


def ayenbite():
    tid = 'laeme_ayenbite'
    common = {'case_policy': 'kept: "only capitalise where the manuscript has capitals or littorae notabiliores"',
              'abbr_policy': 'superscript-letter and tilde signs kept as combining characters; other marked '
                             'abbreviations (<am/> empty) as U+2058',
              'script': 'Latin (textura semiquadrata / textualis)'}
    meta = dict(status='alternate', panel_no=None, alt_rank=None, work='ayenbite', hand_cluster='Arundel_57',
                genre='religious prose (translation of the Somme le Roi)', genre_class='religious/didactic prose',
                compilation=False, date='1340 (autograph)', in_period=True, shelfmark='London, BL, Arundel 57',
                inclusion=dict(INCL_OK),
                notes=('Author\'s autograph; LAEME tagged sample only (non-contiguous folio ranges, each a text '
                       'zone). Run-on prose with manuscript punctuation (removed). Split rate about 0.22; every '
                       'divided word rejoined onto its starting line (class S).'), **common)
    sm = S.s_meta(tid, layout='run-on prose', layout_ok=True,
                  marking='complete by construction: every word is a <w> and every manuscript line break an <lb/>; '
                          'a divided word is a <w> containing <lb/>', marking_ok=True, inclusion=dict(INCL_OK))
    meta.update(sm)
    C.OVERRIDE[tid] = {'build': {'script': S.script_note('build822_laeme_mvn.py', 'build821_laeme.py')}}
    LA.run_text(tid, 'ayenbitet.xml', 'Dan Michel, Ayenbite of Inwyt (London, BL, Arundel 57), LAEME tagged sample',
                'S', meta)


def hbsr():
    tid = 'mvn_hbsr'
    layer = 'TEI <abbr>/<orig>/<sic> (diplomatic); <expan>, <reg>, <corr>, editor notes and assigned heads dropped'
    common = {'case_policy': 'kept: MVN guidelines prescribe imitating majuscule/minuscule forms (VDS §15.8)',
              'abbr_policy': 'sign shapes kept (<g ref> via charDecl.xml; superscripts as combining letters)',
              'script': 'Latin (Gothic cursiva / textualis)'}
    hm = dict(status='alternate', panel_no=None, alt_rank=None, work='heber_serrure_ms', hand_cluster='Gent_UB_1374',
              genre='verse compilation written run-on (Spiegel historiael excerpts, Rinclus, Martijn)',
              genre_class='literary verse', compilation=True, date='2nd half 14th c.', in_period=True,
              shelfmark='Gent, UB, 1374', inclusion=dict(INCL_OK),
              notes=('One copyist (the Tweede Partie-kopiist / Speculum scribe). Verse written run-on; split rate '
                     'about 0.20 (scribal <c type="shy"> plus editor-supplied hyphens); every divided word rejoined '
                     'onto its starting line (class S).'), **common)
    sm = S.s_meta(tid, layout='verse written run-on (page layout run-on; verse ends mid-line)', layout_ok=True,
                  marking='complete: scribal <c type="shy">, editor-supplied shy where the scribe wrote none, and '
                          'no-whitespace joins at <lb/> (MVN guidelines 5.2.3, 6.8.3)', marking_ok=True,
                  inclusion=dict(INCL_OK),
                  judgement=('S1 layout: verse written run-on, not prose. Passes on the reading that S1 concerns the '
                             'page layout (run-on versus line-unit); named as an S source in PRE_REGISTRATION §2. '
                             'Flagged; the report gives S without it.'))
    hm.update(sm)
    C.OVERRIDE[tid] = {'build': {'script': S.script_note('build822_laeme_mvn.py', 'build821_mvn.py')}}
    MV.run_text(tid, 'hbsr.xml', 'De Heber-Serrurecodex (Gent, UB, 1374)', 'S', hm, layer,
                extra={'page_filter': lambda pid: not pid.startswith('x')})


if __name__ == '__main__':
    ayenbite()
    hbsr()
