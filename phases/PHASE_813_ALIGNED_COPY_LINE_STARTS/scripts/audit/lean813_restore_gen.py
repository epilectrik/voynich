"""Restore external/phase813_gen/run813_<ensemble>.jsonl after an accidental partial overwrite (lean-expert results
check, 2026-12-11). Same code path as run813.generate_all (lsq813.generate, seeds lsq813.gen_seed(e, m), m 0..999),
same output paths; then verify each file's SHA-256 against the hash the locked run recorded in results/run813.json.
No measurement; nothing in the repository's tracked files is written."""
import hashlib
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(r'C:\git\epilectrik\voynich')
PHD = ROOT / 'phases' / 'PHASE_813_ALIGNED_COPY_LINE_STARTS'
sys.path.insert(0, str(PHD / 'scripts'))
import psutil  # noqa: E402
psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
import lsq813 as T  # noqa: E402

S = T.S
rec = json.loads((PHD / 'results' / 'run813.json').read_text(encoding='utf-8'))['generated']
sk = S.skeleton()
classes = T.build_java()


def job(e):
    name = T.ENSEMBLES[e]
    path = T.GEN / f'run813_{name}.jsonl'
    seeds = [T.gen_seed(e, m) for m in range(1000)]
    T.generate(name, seeds, path, classes, sk)
    h = hashlib.sha256(path.read_bytes()).hexdigest()
    return name, h, h == rec[name]['sha256'], os.getpid()


with ThreadPoolExecutor(len(T.ENSEMBLES)) as ex:
    res = list(ex.map(job, range(len(T.ENSEMBLES))))
ok = True
for name, h, same, pid in res:
    ok &= same
    print(f'{name}: sha256 {h[:16]} {"MATCHES the locked run" if same else "DIFFERS from the locked run " + rec[name]["sha256"][:16]}',
          flush=True)
print('RESTORE ' + ('OK: all five files identical to the locked run' if ok else 'FAILED'), flush=True)
print(f'restore pid {os.getpid()}', flush=True)
