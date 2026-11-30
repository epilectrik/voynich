"""PHASE_790 audit: re-run the eight CAS scripts that share the faulty loader, with the loader replaced by one that
reads the real folio (column 2) and line number (column 11). Nothing is written into the CAS folder: the scripts'
writes are diverted. Scope otherwise as in the originals (H track, all placements).

  python cas_rerun790.py > ../results/cas_rerun790_stdout.txt
"""
import contextlib
import importlib
import io
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CAS = ROOT / 'phases' / 'CAS_currier_a_schema'
sys.path.insert(0, str(CAS))
MODS = ['cas_phase1_atomicity', 'cas_phase2_fields', 'cas_phase3_markers', 'cas_phase4_sections', 'cas_phase5_normalize',
        'cas_phase6_boundary', 'cas_ab_encapsulation_test', 'cas_deep_structure_tests']
JSONS = {'cas_phase1_atomicity': 'cas_phase1_results.json', 'cas_phase2_fields': 'cas_phase2_results.json',
         'cas_phase3_markers': 'cas_phase3_results.json', 'cas_phase4_sections': 'cas_phase4_results.json',
         'cas_phase5_normalize': 'cas_phase5_results.json', 'cas_phase6_boundary': 'cas_phase6_results.json',
         'cas_ab_encapsulation_test': 'cas_encapsulation_results.json', 'cas_deep_structure_tests': 'cas_deep_structure_results.json'}


def rows(langs):
    out = []
    with open(ROOT / 'data' / 'transcriptions' / 'interlinear_full_words.txt', encoding='utf-8') as f:
        f.readline()
        for i, line in enumerate(f):
            p = [x.strip('"').strip() for x in line.rstrip('\n').split('\t')]
            if len(p) > 12 and p[12] == 'H' and p[6] in langs and p[0]:
                out.append({'token': p[0].lower(), 'folio': p[2], 'line': p[11], 'section': p[3], 'language': p[6],
                            'seq': i, 'folio_line': f'{p[2]}_{p[11]}'})
    return out


class Sink(io.StringIO):
    def __exit__(self, *a):
        return False


def guarded_open(path, mode='r', *a, **k):
    return Sink() if 'w' in mode or 'a' in mode else open(path, mode, *a, **k)


def short(o, n=900):
    try:
        s = json.dumps(o, default=str)
    except TypeError:
        s = repr(o)
    return s if len(s) <= n else s[:n] + ' ...'


for name in MODS:
    m = importlib.import_module(name)
    if hasattr(m, 'load_currier_a_data'):
        m.load_currier_a_data = lambda: rows({'A'})
    if hasattr(m, 'load_all_data'):
        m.load_all_data = lambda: rows({'A', 'B'})
    m.open = guarded_open
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            res = m.main()
        err = None
    except Exception as e:  # noqa: BLE001
        res, err = None, repr(e)
    old = json.load(open(CAS / JSONS[name])) if (CAS / JSONS[name]).exists() else {}
    print('=' * 100)
    print(name, '-- ERROR ' + err if err else '')
    keep = [l for l in buf.getvalue().splitlines() if re.search(r'VERDICT|Chi2|->|\[\+\]|\[-\]|Scores', l)]
    print(' printed (corrected run):')
    for l in keep[:40]:
        print('   ', l.strip())
    keys = list((res or {}).keys()) if isinstance(res, dict) else []
    for k in keys:
        print(f' [{k}]')
        print('    committed:', short(old.get(k)))
        print('    corrected:', short(res.get(k)))
