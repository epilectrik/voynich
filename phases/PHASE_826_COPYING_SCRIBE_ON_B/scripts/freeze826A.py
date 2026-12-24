"""PHASE_826 freeze A: copy the gate output to results/gates826A.json and hash every file stage 0 depends on.
usage: PYTHONHASHSEED=0 python freeze826A.py [--check]"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stage0_826 as s  # noqa: E402

if '--check' in sys.argv:
    s.check_freeze()
    print('freeze A check: OK')
else:
    assert not s.FREEZE.exists(), 'freeze A already written'
    out = json.loads((s.RES / 'stage0_826.json').read_text(encoding='utf-8'))
    tag = s.code_tag()
    assert all(out[x]['tag'] == tag and out[x]['pass'] for x in ('G1', 'G3', 'G4')), 'gates missing, failed or from other code'
    assert not set(out) & {'ENV', 'CAND', 'B', 'LABEL'}
    (s.RES / 'gates826A.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
    fz = {'tag': tag, 'files': {f: s.g.sha256(s.h.ROOT / f) for f in s.REQUIRED}}
    s.FREEZE.write_text(json.dumps(fz, indent=1), encoding='utf-8')
    print('freeze A written:', len(fz['files']), 'files')
