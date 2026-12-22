"""PHASE_825 freeze: write freeze825_hashes.json (sha256 of every file the run depends on, plus the run settings).
Run once, at the freeze, after the confirmation pass; run825.py refuses run mode unless every listed file matches.

usage: python freeze825.py [--check]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PH = HERE.parent
ROOT = PH.parents[1]
OUT = PH / 'freeze825_hashes.json'
P = 'phases/PHASE_825_COPYING_SCRIBE_ROUTING/'
P823 = 'phases/PHASE_823_ENDING_ROUTING_PLACEMENT/'
EXT = P + 'external/markelov_v1.0/amarcus-voynich-9cd78fb/'
FILES = [
    P + 'PRE_REGISTRATION.md',
    P + 'scripts/g825.py', P + 'scripts/run825.py', P + 'scripts/pilot825.py', P + 'scripts/sizes825.py',
    P + 'scripts/freeze825.py',
    P + 'results/pilot825.json', P + 'results/sizes825.json', P + 'results/repro_main_table.txt',
    P + 'results/smoke825_k20.json', P + 'results/smoke825_k30.json', P + 'results/audit/lean_design_audit.md',
    P + 'external/dl/voynich-v1.0.zip',
    EXT + 'voynich_scribe.py', EXT + 'data/ZL3b-n.txt', EXT + 'data/ZL3b-n.params.json',
    P823 + 'scripts/g823.py', P823 + 'scripts/pilot823.py',
]
OPTIONAL = [P + 'results/audit/lean_confirmation.md']


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--check', action='store_true')
    a = ap.parse_args()
    sys.path.insert(0, str(HERE))
    import g825 as g
    import run825 as r
    files = FILES + [f for f in OPTIONAL if (ROOT / f).exists()]
    hashes = {f: g.sha256(ROOT / f) for f in files}
    if a.check:
        fz = json.loads(OUT.read_text(encoding='utf-8'))
        bad = [k for k, v in fz['files'].items() if hashes.get(k, g.sha256(ROOT / k)) != v]
        print('freeze check:', 'OK' if not bad else f'DIFFERS {bad}')
        return
    settings = {k: getattr(r, k) for k in ('SEED', 'K_MS', 'K_GEN', 'M_GEN', 'SEED_TEST0', 'SEED_FIT0', 'MS_SID',
                                           'Z_BAR', 'T19_REPRO', 'CODES', 'ROBUST', 'SPLIT_UNITS')}
    OUT.write_text(json.dumps({'settings': settings, 'files': hashes}, indent=1), encoding='utf-8')
    print(f'wrote {OUT} ({len(hashes)} files)')


if __name__ == '__main__':
    main()
