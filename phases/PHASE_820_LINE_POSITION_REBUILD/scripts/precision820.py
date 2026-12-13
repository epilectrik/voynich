#!/usr/bin/env python3
"""PHASE_820 v3: the precision sample of the lexical join rule (PRE_REGISTRATION §2.4), with the manual judgements.

The sample: 50 of GER-BR1500's 1,762 unmarked lexical flags, drawn with random.Random(820500) (repair820.
precision_sample). Each was judged against the raw source lines (the context printed in the output) before the lock and
before any statistic of this phase: "break" = the two pieces are one word split at the line end; "probable" = a
compound written split at the line end whose joined form is attested; "not a break" = two words.
Writes results/precision820_judgements.json. Text only; no bits. No work at import.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
OUT = HERE.parent / 'results' / 'precision820_judgements.json'

# judged 2026-12-13 against the raw context lines (sample_index: (judgement, note))
JUDGEMENTS = {
    0: ('break', 'schedlich (schaedlich)'), 1: ('break', 'inbeissung'), 2: ('break', 'distillieren'),
    3: ('break', 'bereit'), 4: ('break', 'zynnen (tin vessels; "blihen od zyn|nen")'), 5: ('break', 'ouch'),
    6: ('break', 'distilliert'), 7: ('break', 'balneum (marie)'), 8: ('break', 'gruenen'), 9: ('break', 'mertzen'),
    10: ('break', 'getruncken'), 11: ('break', 'getruncken'), 12: ('break', 'getruncken'), 13: ('break', 'alle'),
    14: ('break', 'latinischen'), 15: ('break', 'getriben'), 16: ('break', 'lutert (luetert)'), 17: ('break', 'wachsen'),
    18: ('probable', 'milchroum: "Kuee milch | roum wasser"; a compound split at the line end, joined form attested 2x'),
    19: ('break', 'kriechen ("von den krie|chen", the Greeks)'), 20: ('break', 'gethon'), 21: ('break', 'tutscher'),
    22: ('break', 'essen'), 23: ('break', 'allein'), 24: ('break', 'Kriechen'), 25: ('break', 'menstruum'),
    26: ('break', 'tutscher'), 27: ('break', 'massen'), 28: ('break', 'Saxifraga'), 29: ('break', 'wurtzlen'),
    30: ('break', 'bestetiget'), 31: ('break', 'gethon'), 32: ('break', 'gewesen'), 33: ('break', 'getrucken'),
    34: ('break', 'getruncken'), 35: ('break', 'stercket'), 36: ('break', 'getruncken'), 37: ('break', 'getruncken'),
    38: ('break', 'capitel'), 39: ('break', 'getruncken'), 40: ('break', 'getruncken'), 41: ('break', 'wassern'),
    42: ('break', 'leren'), 43: ('break', 'genetzt'), 44: ('break', 'febres'), 45: ('break', 'allen'),
    46: ('break', 'wermen'), 47: ('break', 'heimlichen'), 48: ('break', 'bereiten'), 49: ('break', 'gewesen'),
}


def build():
    import repair820 as R
    sample = R.precision_sample(R.audit_pairs('GER-BR1500'))
    if sorted(JUDGEMENTS) != [s['sample_index'] for s in sample]:
        raise AssertionError('judgements do not cover the drawn sample')
    rows = [{**s, 'judgement': JUDGEMENTS[s['sample_index']][0], 'note': JUDGEMENTS[s['sample_index']][1]} for s in sample]
    n = len(rows)
    k_break = sum(r['judgement'] == 'break' for r in rows)
    k_prob = sum(r['judgement'] == 'probable' for r in rows)
    return {'seed': R.SEED_PRECISION, 'n': n, 'population': 'GER-BR1500 unmarked lexical flags (raw source)',
            'breaks': k_break, 'probable': k_prob, 'not_breaks': n - k_break - k_prob,
            'precision_strict': k_break / n, 'precision_inclusive': (k_break + k_prob) / n, 'rows': rows}


def main():
    rec = build()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(rec, indent=1, ensure_ascii=False), encoding='utf-8')
    print(f"precision: {rec['breaks']} breaks, {rec['probable']} probable, {rec['not_breaks']} not, of {rec['n']} -> "
          f"strict {rec['precision_strict']:.2f}, inclusive {rec['precision_inclusive']:.2f}; wrote {OUT}")


if __name__ == '__main__':
    main()
