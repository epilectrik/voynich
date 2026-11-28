"""Group detection counts (pairs with / without A3) for the K12 pair plants, from results/cal783.json."""
import json
from pathlib import Path
cal = json.loads((Path(__file__).resolve().parents[2] / 'results/cal783.json').read_text())
for lam in ('0.0', '1.0', '2.0'):
    for phi in ('0.5', '0.67', '1.0'):
        bp = cal['scenarios'][f'K12|pair|phi{phi}|lam{lam}']['by_pair']
        a3 = [v for k, v in bp.items() if 'A3_' in k]
        no = [v for k, v in bp.items() if 'A3_' not in k]
        print(f'lam {lam} phi {phi}: without A3 {sum(v[1] for v in no)}/{sum(v[0] for v in no)}  '
              f'with A3 {sum(v[1] for v in a3)}/{sum(v[0] for v in a3)}')
