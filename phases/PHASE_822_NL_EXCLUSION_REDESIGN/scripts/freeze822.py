"""PHASE_822 freeze helper (PRE_REGISTRATION v2, section 2 "Frozen" and section 6 [D10]).

Writes results/freeze822_hashes.json: sha256 of both build reports and their hash files, ZL_official.txt and the B
loaders (PHASE_821 units821.py, PHASE_782 core782.py), the H-track file and the PHASE_821 scripts and calibration that
run822's descriptives reuse; plus the frozen panel list and N. Run once, immediately before committing and tagging
phase822-freeze; refuses if that tag already exists. It reads files as bytes only (no parsing, no statistic).
Usage: python freeze822.py [--out PATH]   (--out: write elsewhere, for testing)
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PH = HERE.parent
ROOT = PH.parents[1]
P821 = 'phases/PHASE_821_NL_EXCLUSION_BASIS'
P822 = 'phases/PHASE_822_NL_EXCLUSION_REDESIGN'
FILES = [
    f'{P821}/results/build821_report.json',
    f'{P822}/results/build822_report.json',
    f'{P821}/results/build821_hashes.json',
    f'{P822}/results/build822_hashes.json',
    'data/transcriptions/reference/ZL_official.txt',
    f'{P821}/scripts/units821.py',
    'phases/PHASE_782_SERAPHINIANUS_LINE_POSITION/scripts/core782.py',
    'data/transcriptions/interlinear_full_words.txt',
    f'{P821}/scripts/g821.py',
    f'{P821}/scripts/cal821.py',
    f'{P821}/scripts/run821.py',
    f'{P821}/results/cal821.json',
]


def main():
    out = PH / 'results/freeze822_hashes.json'
    if '--out' in sys.argv:
        out = Path(sys.argv[sys.argv.index('--out') + 1])
    elif subprocess.run(['git', 'rev-parse', '-q', '--verify', 'refs/tags/phase822-freeze'], cwd=ROOT,
                        capture_output=True).returncode == 0:
        sys.exit('refused: tag phase822-freeze exists (the frozen hashes are already committed)')
    r1 = json.loads((ROOT / FILES[0]).read_text(encoding='utf-8'))
    r2 = json.loads((ROOT / FILES[1]).read_text(encoding='utf-8'))
    h = {'algorithm': 'sha256', 'note': 'paths relative to the repository root; byte hashes only',
         'files': {f: hashlib.sha256((ROOT / f).read_bytes()).hexdigest() for f in FILES},
         'panel': list(r1['decisive_final']) + list(r2['decisive_S']), 'N': int(r1['proposed_N']['N'])}
    out.write_text(json.dumps(h, indent=1), encoding='utf-8')
    print(f'wrote {out}: {len(h["files"])} files, panel {len(h["panel"])} texts, N {h["N"]}')


if __name__ == '__main__':
    main()
