"""PHASE_821 follow-up scouting: verify line-end word splits in a Huygens MVN diplomatic TEI file.
Counts only (lines, tokens, split boundaries). No line-position statistic is computed.

Usage: python -I mvn_split_verify.py <file.xml> [--examples N]

Written layer: <expan> dropped (abbr kept), <ex> -> '~', <g/> -> '~', <note> dropped.
Each manuscript <lb/> starts a line. For every boundary between two consecutive non-empty lines:
  scribal   = a <c type="shy"> written by the scribe before the <lb/>
  plain     = a line-final '-' / '=' / not-sign in the text itself (Serrure writes hyphens as text)
  editorial = a <supplied><c type="shy"></supplied> (the editor marks an unmarked split)
  nows      = no whitespace (newline included) on either side of the <lb/> (the MVN guideline rule),
              block-element boundaries (</l>, <p>, ...) counting as whitespace
  lexical   = candidate unmarked split not flagged by any of the above: the join of the last word of
              line i and the first word of line i+1 occurs as a whole word elsewhere (>= 2 times) and
              at least one of the two parts never occurs as a whole word elsewhere.
The lexical count is a screening heuristic; examples are printed for eyeballing.
"""
import re
import sys
from collections import Counter

NL = '\u0001'
SHY_S = '\u0002'
SHY_E = '\u0003'


def norm(w):
    w = w.lower().replace('~', '')
    return re.sub(r'[^a-zà-ÿęȩ]', '', w)


def main(path, n_ex=12):
    d = open(path, encoding='utf-8').read()
    b = d[d.find('<text'):]
    b = re.sub(r'<note\b.*?</note>', '', b, flags=re.S)
    b = re.sub(r'<expan\b.*?</expan>', '', b, flags=re.S)
    b = re.sub(r'<ex\b[^>]*>.*?</ex>', '~', b, flags=re.S)
    b = re.sub(r'<g\b[^>]*/>', '~', b)
    b = re.sub(r'<supplied\b[^>]*>\s*<c\b[^>]*type="shy"[^>]*>.*?</c>\s*</supplied>', SHY_E, b, flags=re.S)
    b = re.sub(r'<c\b[^>]*type="shy"[^>]*>.*?</c>', SHY_S, b, flags=re.S)
    # the newline before <lb/> is kept as whitespace: in the run-on files it is the only word separator
    b = re.sub(r'<lb\b[^>]*/>', NL, b)
    # block-level element boundaries are word boundaries (a verse <l> ends a word by construction)
    b = re.sub(r'</?(?:l|p|head|lg|div|ab|text|body|group|fw|item|list|row|cell|table)\b[^>]*>', ' ', b)
    b = re.sub(r'<[^>]+>', '', b)
    raw_lines = b.split(NL)
    lines = []
    for ln in raw_lines:
        txt = ln
        lines.append(txt)
    # boundaries between consecutive non-empty lines
    idx = [i for i, ln in enumerate(lines) if re.sub(r'[\s' + SHY_S + SHY_E + ']', '', ln)]
    n_lines = len(idx)
    toks_per_line = []
    for i in idx:
        t = re.sub('[' + SHY_S + SHY_E + ']', '', lines[i])
        toks_per_line.append(len(t.split()))
    n_tok = sum(toks_per_line)
    # whole-word frequencies from line-internal words (not first or last word of a line)
    inner = Counter()
    for i in idx:
        ws = re.sub('[' + SHY_S + SHY_E + ']', '', lines[i]).split()
        for w in ws[1:-1]:
            nw = norm(w)
            if nw:
                inner[nw] += 1
    c = Counter()
    lex_ex, nows_ex = [], []
    for a, bb in zip(idx, idx[1:]):
        left, right = lines[a], lines[bb]
        ls = left.rstrip()
        if ls.endswith(SHY_E):
            c['editorial'] += 1
            continue
        if ls.endswith(SHY_S):
            c['scribal'] += 1
            continue
        if ls[-1:] in ('-', '=', '¬', '⸗'):
            c['plain_hyphen'] += 1
            continue
        if left and right and not left[-1].isspace() and not right[0].isspace():
            c['nows'] += 1
            if len(nows_ex) < n_ex:
                nows_ex.append((left.split()[-1:], right.split()[:1]))
            continue
        lw = left.split()
        rw = right.split()
        if not lw or not rw:
            continue
        p1, p2 = norm(lw[-1]), norm(rw[0])
        if not p1 or not p2:
            continue
        j = p1 + p2
        if inner[j] >= 2 and (inner[p1] == 0 or inner[p2] == 0):
            c['lexical'] += 1
            if len(lex_ex) < n_ex:
                lex_ex.append((lw[-1], rw[0], inner[j], inner[p1], inner[p2]))
    n_b = max(n_lines - 1, 1)
    marked = c['scribal'] + c['plain_hyphen'] + c['editorial'] + c['nows']
    print(path)
    print(f'  lines(non-empty)={n_lines} tokens={n_tok} tok/line={n_tok / max(n_lines, 1):.2f}')
    print(f'  splits: scribal hyphen <c shy>={c["scribal"]} plain line-final hyphen={c["plain_hyphen"]} '
          f'editorial supplied hyphen={c["editorial"]} '
          f'no-whitespace={c["nows"]}  -> marked total={marked}  rate/line={marked / n_b:.4f}')
    print(f'  lexical candidates (unflagged)={c["lexical"]}  rate/line={c["lexical"] / n_b:.4f}')
    print(f'  upper bound (marked + lexical)/line={(marked + c["lexical"]) / n_b:.4f}')
    tok_abbr = sum(1 for i in idx for w in lines[i].split() if '~' in w)
    print(f'  tokens with an abbreviation mark={tok_abbr} ({tok_abbr / max(n_tok, 1):.3f})')
    if nows_ex:
        print('  no-whitespace examples:', nows_ex)
    for e in lex_ex:
        print('  lexical cand: %r | %r  join_freq=%d part_freqs=%d,%d' % e)


if __name__ == '__main__':
    n = 12
    if '--examples' in sys.argv:
        n = int(sys.argv[sys.argv.index('--examples') + 1])
    main(sys.argv[1], n)
