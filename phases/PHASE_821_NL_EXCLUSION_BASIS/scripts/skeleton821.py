"""PHASE_821: export C2091's B line skeleton as slot patterns only (1 = certain token slot, 0 = blocker), for the P5
rule (PRE_REGISTRATION §1). No word identity and no position statistic is exported."""
import importlib.util, json, hashlib, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location('hr768', ROOT / 'phases/PHASE_768_HIDDEN_REPEATS/scripts/hr768.py')
HR = importlib.util.module_from_spec(spec); sys.modules['hr768'] = HR; spec.loader.exec_module(HR)
sk = HR.b_skeleton()
slots = [[0 if w is None else 1 for w in ln] for ln in sk['lines']]
out = {'source': 'hr768.b_skeleton (H track, P placement; C2091/PHASE_774)', 'n_lines': len(slots),
       'n_certain': sum(map(sum, slots)), 'slots': slots}
p = ROOT / 'phases/PHASE_821_NL_EXCLUSION_BASIS/data/b_skeleton_slots.json'
p.write_text(json.dumps(out))
print(out['n_lines'], out['n_certain'], hashlib.sha256(p.read_bytes()).hexdigest()[:16])
