# -*- coding: utf-8 -*-
"""PHASE_810 POST HOC diagnostic (written after the primary instrument check failed; not pre-registered).

The pre-registered instrument check (G0 n-gram cloze/log2V: Voynich below both PHASE_691 NL corpora) failed on the
PHASE_810 corpora. Is that the estimator (n-gram vs the PHASE_691 masked transformer) or the corpora/splits
(PHASE_810: labels excluded, block split for NL)? Run the same n-gram estimators on the PHASE_691 corpora with their
own train/val/test files, in EVA letters (and G2 for Voynich), and report cloze/log2V with V fixed at 20/26/26 as in
PHASE_691.6.
Output: results/posthoc/diag810_p691.json, .txt
Note (lean-expert R14): the PHASE_691 NL test lines all carry one folio id, so the bootstrap intervals in the JSON for
LAT-691-orig and ENG-691-orig rest on a single unit and are degenerate; do not cite them.
"""
import json
import math
import sys
from pathlib import Path

PH = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import entropy810 as E  # noqa: E402

P691 = PH.parents[0] / 'PHASE_691_VOYNICH_CHARLM' / 'data'
OUT = PH / 'results' / 'posthoc'


def load(d):
    lines = []
    for s in ('train', 'val', 'test'):
        for line in open(d / f'corpus_{s}.jsonl', encoding='utf-8'):
            r = json.loads(line)
            words = [w for w in r['tokens'] if E.re.fullmatch(r'[a-z]+', w)]
            if words:
                lines.append({'unit': r['folio'] if s == 'test' else f"{r['folio']}:{r['line']}", 'split': s,
                              'words': words})
    return lines


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for name, d, Vfix, segs in (('VOY-691', P691, 20, ('G0', 'G2')), ('LAT-691-orig', P691 / 'lang_latin', 26, ('G0',)),
                                ('ENG-691-orig', P691 / 'lang_english', 26, ('G0',))):
        lines = load(d)
        for seg in segs:
            r = E.run(name, lines, seg)
            r['cloze_log2Vfixed'] = r['cloze_bits_per_content_unit'] / math.log2(Vfix) if seg == 'G0' else None
            rows.append(r)
    txt = ['POST HOC: n-gram estimators on the PHASE_691 corpora and splits (PHASE_691.6 transformer: '
           'Voynich 0.207, Latin 0.362, English 0.299)']
    for r in rows:
        txt.append(f"{r['corpus']:<14s}{r['seg']}  causal/h1 {r['causal_h1']:.3f}  cloze/h1 {r['cloze_h1']:.3f}  "
                   f"cloze bits {r['cloze_bits_per_content_unit']:.3f}  cloze/log2V {r['cloze_log2V']:.3f}"
                   + (f"  cloze/log2(V fixed as 691.6) {r['cloze_log2Vfixed']:.3f}" if r['cloze_log2Vfixed'] else '')
                   + f"  bits/word {r['causal_bits_per_word']:.2f}")
    (OUT / 'diag810_p691.json').write_text(json.dumps(rows, indent=1, default=str), encoding='utf-8')
    (OUT / 'diag810_p691.txt').write_text('\n'.join(txt) + '\n', encoding='utf-8')
    print('\n'.join(txt))


if __name__ == '__main__':
    main()
