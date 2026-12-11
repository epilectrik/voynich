"""Write results/input_checksums812.json from run812.checksums(); run immediately before the lock commit."""
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import run812  # noqa: E402  (nothing runs at import)
cs = run812.checksums()
run812.CHECKSUMS.write_text(json.dumps(cs, indent=1), encoding='utf-8')
print(f'{len(cs)} files written to {run812.CHECKSUMS}')
