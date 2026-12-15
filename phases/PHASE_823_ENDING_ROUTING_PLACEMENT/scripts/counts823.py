"""PHASE_823 section 6 P1 addendum: decisive-text SIZES at each candidate N (sizes are declared non-blind, section 3.2).
Counts within-line pairs only (primary units and the orthographic variant). No statistic of section 4 is computed.
Writes results/decisive_counts823.json."""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pilot823 as P  # noqa: E402  (import has no side effects beyond module setup; logging only in main())

G, g821 = P.G, P.g821


def main():
    d1, d2, r1, r2 = P.decisive_ids()
    meta = {t['text_id']: t for t in r1['texts']}
    meta.update({t['text_id']: {**meta.get(t['text_id'], {}), **t} for t in r2['texts']})
    rows = []
    for tid, ph, panel in [(i, P.P821, '821') for i in d1] + [(i, P.P822, '822S') for i in d2]:
        path = ph / f'data/built/{tid}.json'
        if not path.exists():
            alt = (P.P821 if ph == P.P822 else P.P822) / f'data/built/{tid}.json'
            path = alt
        built = json.load(open(path, encoding='utf-8'))
        raw, cnt = G.nl_raw(built, g821.retain)
        n = {}
        for tag, fn in (('primary', G.units_nl), ('orth', lambda w: G.units_nl(w, orth=True))):
            T = G.pair_table(G.corpus_from_lines(raw['lines'], raw['page'], raw['ltype'], fn))
            n[tag] = int(T['n'])
        m = meta.get(tid, {})
        rows.append({'text_id': tid, 'panel': panel, 'lang': m.get('language'), 'cls': built.get('class') or m.get('class'),
                     'pairs': n['primary'], 'pairs_orth': n['orth'], 'path': str(path)})
        print(rows[-1])
    out = {'texts': rows, 'labelled_at': {}}
    for N in (2000, 4000, 8000):
        lab = [r for r in rows if min(r['pairs'], r['pairs_orth']) >= N]
        out['labelled_at'][N] = {'n': len(lab), 'by_class': {c: sum(r['cls'] == c for r in lab) for c in ('L', 'N', 'S')},
                                 'languages': sorted({r['lang'] for r in lab})}
    print(json.dumps(out['labelled_at'], indent=1))
    json.dump(out, open(P.RES / 'decisive_counts823.json', 'w', encoding='utf-8'), indent=1)


if __name__ == '__main__':
    main()
