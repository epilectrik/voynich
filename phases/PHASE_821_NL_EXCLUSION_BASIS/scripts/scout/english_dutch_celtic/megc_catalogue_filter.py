"""Scout-only: parse the text extracted from the MEG-C 2011.1 catalogue PDF and list entries.

Usage: python -I megc_catalogue_filter.py <Catalogue_2011.txt> [genre_regex]
Prints Code | Shelfmark | Scribal text | Word count | Date | Genre | Content for entries whose
Genre matches genre_regex (default: herbal/medica/alchemica/recipe/verse/chronicle).
Also prints overall counts. Parsing only.
"""
import re
import sys

FIELDS = ['County', 'Code', 'Shelfmark', 'Scribal text', 'Sample', 'Content', 'Word count',
          'Source', 'Transcriber', 'Proofread', 'Date', 'Genre', 'Script', 'Reference',
          'Editions', 'Comment']


def parse(path):
    with open(path, encoding='utf-8') as fh:
        lines = [ln.rstrip() for ln in fh]
    entries, cur, last = [], None, None
    for ln in lines:
        s = ln.strip()
        m = None
        for f in FIELDS:
            if s.startswith(f + ' ') or s == f:
                m = f
                break
        if m == 'County' and len(s) > len('County') + 1:
            cur = {}
            entries.append(cur)
        if cur is None:
            continue
        if m:
            cur[m] = s[len(m):].strip()
            last = m
        elif last and s:
            cur[last] = (cur.get(last, '') + ' ' + s).strip()
    return [e for e in entries if 'Code' in e]


def main():
    entries = parse(sys.argv[1])
    rx = re.compile(sys.argv[2] if len(sys.argv) > 2 else
                    r'herbal|medic|alchem|recipe|verse|chronicle|charm|lapidar|astro', re.I)
    print('entries parsed:', len(entries))
    wc = []
    for e in entries:
        try:
            wc.append(int(re.sub(r'\D', '', e.get('Word count', '')) or 0))
        except ValueError:
            pass
    print('total words (catalogue):', sum(wc))
    for e in entries:
        if rx.search(e.get('Genre', '')):
            print(' | '.join([e.get('Code', ''), e.get('Shelfmark', '')[:55], e.get('Scribal text', '')[:30],
                              e.get('Word count', ''), e.get('Date', '')[:22], e.get('Genre', '')[:28],
                              e.get('Content', '')[:40]]))


if __name__ == '__main__':
    main()
