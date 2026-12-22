"""PHASE_825 design input: SIZES ONLY of the Markelov (2026) material, as his code selects it.

Counts bifolia, pages, lines, words and within-line word pairs (the units PHASE_823's R is computed on) for the fitting
half, the test half and both, and per bifolio. No statistic of routing, junction or anything else is computed on the
manuscript or on generated text (both stay blind until the pre-registration is frozen).
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PH = HERE.parent
EXT = PH / 'external' / 'markelov_v1.0' / 'amarcus-voynich-9cd78fb'
sys.path.insert(0, str(EXT))
import voynich_scribe as S  # noqa: E402  (module defines classes; main() is not called)


def size(bifolia):
    pages = lines = words = pairs = 0
    for bf in bifolia:
        for pg in bf['pages']:
            pages += 1
            for _, ln in pg['lines']:
                lines += 1
                words += len(ln)
                pairs += max(len(ln) - 1, 0)
    return {'bifolia': len(bifolia), 'pages': pages, 'lines': lines, 'words': words, 'pairs': pairs}


def main():
    raw = S.Transcription.load(S.TRANSCRIPTION)
    fmt = S.Transcription.format(raw)
    herbal = S.Transcription.select_bifolia(fmt, language='A', scribe='1', section='H')
    train, test = herbal[0::2], herbal[1::2]
    out = {'all_24': size(herbal), 'exemplar': size(train[:1]), 'fit_half_without_exemplar': size(train[1:]),
           'test_half': size(test), 'fit_plus_test_23': size(train[1:] + test),
           'per_bifolio_test': {'+'.join(p['name'] for p in bf['pages'][:1]) + f'..({len(bf["pages"])}p)': size([bf])['pairs']
                                for bf in test},
           'per_bifolio_fit': {'+'.join(p['name'] for p in bf['pages'][:1]) + f'..({len(bf["pages"])}p)': size([bf])['pairs']
                               for bf in train[1:]},
           'para_start_lines_test': sum(ps for bf in test for pg in bf['pages'] for ps, _ in pg['lines'])}
    (PH / 'results' / 'sizes825.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
