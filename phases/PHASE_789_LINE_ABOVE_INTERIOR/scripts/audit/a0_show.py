import json
from pathlib import Path
r = json.load(open(Path(__file__).resolve().parents[2] / 'results' / 'smoke789_results.json'))
for k, v in r['baseline'].items():
    print(k, v['dressed_by_first_unit'], v['weight_covered'])
