"""Scout-only profile of Welsh Prose 1300-1425 ms-page HTML files (no statistic of the test).

Usage: python -I welsh_page_profile.py <page1.html> [<page2.html> ...]
Reports, per file: number of manuscript lines (div.line), tokens per line (after removing
expansions, fillers, editorial hyphen marks; manuscript word division kept, editorial '|' joins
treated as no-space), share of lines ending in an editorial '+' split, share of tokens carrying an
expansion span, and filler count. Parsing only; the input files are treated as untrusted data.
"""
import re
import sys
from html.parser import HTMLParser


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.lines = []        # list of dicts
        self.cur = None
        self.stack = []        # classes of open spans/divs inside a line

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = a.get('class', '') or ''
        if tag == 'div' and 'line' in cls.split():
            self.cur = {'id': a.get('id', ''), 'parts': [], 'hyphen': False, 'fillers': 0}
            self.lines.append(self.cur)
            self.stack = ['LINE']
            return
        if self.cur is not None:
            self.stack.append(cls if tag in ('span', 'div', 'sup', 'sub', 'del', 'i', 'em') else '')
            if 'hyphen-editorial' in cls:
                self.cur['hyphen'] = True
            if 'filler' in cls:
                self.cur['fillers'] += 1

    def handle_endtag(self, tag):
        if self.cur is None:
            return
        if self.stack:
            top = self.stack.pop()
            if top == 'LINE':
                self.cur = None
                self.stack = []

    def handle_data(self, data):
        if self.cur is None:
            return
        classes = ' '.join(self.stack)
        if 'filler' in classes or 'hyphen-editorial' in classes or 'linenum' in classes:
            return
        if 'nospace' in classes:
            self.cur['parts'].append(('JOIN', ''))
            return
        if 'expan' in classes:
            self.cur['parts'].append(('EXP', data))
            return
        self.cur['parts'].append(('TXT', data))


def profile(path):
    with open(path, encoding='utf-8', errors='replace') as fh:
        html = fh.read()
    p = PageParser()
    p.feed(html)
    n_lines = len(p.lines)
    toks_per_line = []
    n_tok = 0
    n_tok_exp = 0
    n_hyph = 0
    n_fill = 0
    for ln in p.lines:
        # build written form with an expansion marker '~' and editorial joins as no-space
        s = ''
        exp_positions = []
        for kind, d in ln['parts']:
            if kind == 'TXT':
                s += d
            elif kind == 'EXP':
                exp_positions.append(len(s))
                s += '\u0001'  # marker for an expansion (written form = abbreviation sign)
            # JOIN adds nothing: manuscript wrote the items joined
        s = s.replace(' ', ' ')
        toks = [t for t in re.split(r'\s+', s) if t and re.search(r'\w|\u0001', t)]
        toks_per_line.append(len(toks))
        n_tok += len(toks)
        n_tok_exp += sum(1 for t in toks if '\u0001' in t)
        n_hyph += 1 if ln['hyphen'] else 0
        n_fill += ln['fillers']
    print(path)
    print(f'  lines={n_lines} tokens={n_tok} mean_tok_per_line={n_tok / max(n_lines, 1):.2f}')
    print(f'  lines_ending_in_editorial_split={n_hyph} ({n_hyph / max(n_lines, 1):.3f})')
    print(f'  tokens_with_expansion={n_tok_exp} ({n_tok_exp / max(n_tok, 1):.3f})  fillers={n_fill}')
    for ln, k in list(zip(p.lines, toks_per_line))[:6]:
        txt = ''.join(d if kind == 'TXT' else ('~' if kind == 'EXP' else '') for kind, d in ln['parts'])
        print(f'   {ln["id"]:>14} n={k:2d} split={"+" if ln["hyphen"] else " "} | {txt.strip()[:90]}')


if __name__ == '__main__':
    for arg in sys.argv[1:]:
        profile(arg)
