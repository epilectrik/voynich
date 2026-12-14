"""PHASE_821 follow-up scouting: read only the text and metadata columns of selected CATMuS Medieval
parquet files over HTTP range requests (no line images are downloaded). Counts only.

Usage: python -I catmus_meta_columns.py <out_dir> <split/file.parquet> [...]

For each file: rows, project, genre, verse, century, line types, regions, tokens, lines ending in a hyphen
('-', '=', not-sign, U+2E17), and a sample of lines. Writes <out_dir>/<file>.meta.json (text column kept,
for line-level inspection; CC BY 4.0 per the dataset card; git-ignored folder).
"""
import json
import os
import sys
from collections import Counter

import fsspec
import pyarrow.parquet as pq

BASE = 'https://huggingface.co/datasets/CATMuS/medieval/resolve/main/'
COLS = ['text', 'language', 'century', 'region', 'script_type', 'shelfmark', 'verse', 'genre', 'project',
        'line_type', 'gen_split']


def main(out_dir, files):
    fs = fsspec.filesystem('http')
    os.makedirs(out_dir, exist_ok=True)
    for f in files:
        url = BASE + f
        with fs.open(url, 'rb', block_size=2 ** 20) as fh:
            pf = pq.ParquetFile(fh)
            names = pf.schema_arrow.names
            cols = [c for c in COLS if c in names]
            tab = pf.read(columns=cols)
        rows = tab.to_pylist()
        txt = [r.get('text') or '' for r in rows]
        toks = sum(len(t.split()) for t in txt)
        hy = sum(1 for t in txt if t.rstrip()[-1:] in ('-', '=', '¬', '⸗'))
        meta = {c: dict(Counter(str(r.get(c)) for r in rows).most_common(6))
                for c in cols if c not in ('text',)}
        print(f)
        print(f'  rows={len(rows)} tokens={toks} tok/line={toks / max(len(rows), 1):.2f} '
              f'hyphen-final lines={hy} ({hy / max(len(rows), 1):.3f})')
        for c in ('project', 'genre', 'verse', 'century', 'line_type', 'region', 'shelfmark'):
            if c in meta:
                print(f'  {c}: {meta[c]}')
        for t in txt[:5]:
            print('   |', t[:120])
        with open(os.path.join(out_dir, os.path.basename(f) + '.meta.json'), 'w', encoding='utf-8') as out:
            json.dump({'file': f, 'columns': cols, 'rows': rows}, out, ensure_ascii=False)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
