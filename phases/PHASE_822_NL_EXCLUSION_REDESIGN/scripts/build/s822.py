"""PHASE_822 wrapper helpers (class S build). No work at import beyond module registration.

Reuse rule: the PHASE_821 builders (../../../PHASE_821_NL_EXCLUSION_BASIS/scripts/build/build821_*.py) are imported
UNCHANGED. Before they are imported, common822 (a marked copy of common821) is registered as sys.modules['common821'],
so every written-form, unit and split rule they apply is PHASE_821's, while their output goes to PHASE_822's
data/built/ and their paths resolve to the PHASE_821 downloads (read only) or PHASE_822's data/raw/ (new extracts).

Counts only: nothing here conditions on a token's position in its line.
"""
import importlib
import json
import re
import sys
import unicodedata
from pathlib import Path

sys.dont_write_bytecode = True                   # importing the PHASE_821 builders must not write into PHASE_821
HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import common822 as C  # noqa: E402

sys.modules['common821'] = C                     # the PHASE_821 builders now write through common822
if str(C.BUILD821) not in sys.path:
    sys.path.append(str(C.BUILD821))

RES = C.PH / 'results'
REPORT = RES / 'build822_report.json'
INCL_KEYS = C.INCLUSION_KEYS


def builder(name):
    """Import a PHASE_821 builder module unchanged (e.g. 'build821_ref')."""
    return importlib.import_module(name)


def script_note(wrapper, reused):
    return (f'{C.rel(HERE / wrapper)} (wrapper) reusing {C.rel(C.BUILD821 / reused)} unchanged, with common822 '
            f'registered as common821')


def slug(s, n=40):
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(ch for ch in s if not unicodedata.combining(ch))
    s = re.sub(r'[^A-Za-z0-9]+', '_', s).strip('_')
    return s[:n].strip('_')


def selection():
    """Status stamping from the last report (two-pass build): {text_id: (status, panel_no, alt_rank)}. Before any
    report exists every candidate is 'alternate' (an S candidate) or 'descriptive' (fails a metadata rule)."""
    if not REPORT.exists():
        return {}
    rep = json.loads(REPORT.read_text(encoding='utf-8'))
    out = {}
    for i, t in enumerate(rep.get('decisive_S', []), 1):
        out[t] = ('decisive', i, None)
    for i, t in enumerate(rep.get('alternates_S', []), 1):
        out[t] = ('alternate', None, i)
    for t in rep.get('descriptive_S', []):
        out[t] = ('descriptive', None, None)
    return out


def stamp(text_id, meta_ok):
    """(status, panel_no, alt_rank) for a candidate: from the last report if it lists the text, else 'alternate' when
    the metadata rules pass and 'descriptive' otherwise."""
    sel = selection()
    if text_id in sel:
        return sel[text_id]
    return ('alternate', None, None) if meta_ok else ('descriptive', None, None)


def s_meta(text_id, *, layout, layout_ok, marking, marking_ok, inclusion, extra_notes='', judgement=None):
    """The class-S metadata block added to every S candidate's meta (extra keys beyond PHASE_821's META_KEYS)."""
    ok = layout_ok and marking_ok and all(inclusion[k] for k in INCL_KEYS)
    st, pno, alt = stamp(text_id, ok)
    m = {'status': st, 'panel_no': pno, 'alt_rank': alt, 'inclusion': dict(inclusion),
         's_rules': {'layout': layout, 'layout_run_on': bool(layout_ok),
                     'split_marking': marking, 'split_marking_complete_documented': bool(marking_ok)}}
    if judgement:
        m['s_judgement'] = judgement
    if extra_notes:
        m['s_notes'] = extra_notes
    return m
