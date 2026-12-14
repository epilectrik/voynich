"""PHASE_821 follow-up scouting: one-line summary per CATMuS shelfmark from the *.meta.json files written
by catmus_meta_columns.py. Counts only.

Usage: python -I catmus_meta_summary.py <dir> [min_tokens]

Prints: language, century, shelfmark, project, genre, verse, rows (lines), main-zone lines, tokens,
hyphen-final share. Rows are lines shuffled within a shelfmark in CATMuS, so no unmarked-split count is
possible here; the source repository (per project) is needed for that.
"""
import json
import os
import sys
from collections import Counter, defaultdict


def main(d, min_tok=0):
    agg = defaultdict(lambda: {'rows': 0, 'main': 0, 'tok': 0, 'hy': 0, 'genre': Counter(), 'verse': Counter(),
                               'project': Counter(), 'lang': Counter(), 'cent': Counter()})
    for f in sorted(os.listdir(d)):
        if not f.endswith('.meta.json'):
            continue
        rows = json.load(open(os.path.join(d, f), encoding='utf-8'))['rows']
        for r in rows:
            a = agg[r.get('shelfmark')]
            t = (r.get('text') or '').strip()
            a['rows'] += 1
            if 'Main' in str(r.get('region')):
                a['main'] += 1
                a['tok'] += len(t.split())
                if t[-1:] in ('-', '=', '¬', '⸗'):
                    a['hy'] += 1
            for k, c in (('genre', 'genre'), ('verse', 'verse'), ('project', 'project'), ('lang', 'language'),
                         ('cent', 'century')):
                a[k][str(r.get(c))] += 1
    for sm, a in sorted(agg.items(), key=lambda kv: (kv[1]['lang'].most_common(1)[0][0], -kv[1]['tok'])):
        if a['tok'] < min_tok:
            continue
        top = lambda c: '/'.join(k for k, _ in c.most_common(2))
        print(f"{top(a['lang'])}\t{top(a['cent'])}\t{sm}\t{top(a['project'])}\t{top(a['genre'])}\t{top(a['verse'])}\t"
              f"rows={a['rows']}\tmain={a['main']}\ttok={a['tok']}\thy={a['hy'] / max(a['main'], 1):.3f}")


if __name__ == '__main__':
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 0)
