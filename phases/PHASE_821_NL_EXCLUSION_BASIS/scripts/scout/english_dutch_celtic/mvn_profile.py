"""Scout-only profile of a Huygens MVN diplomatic edition XML (github HuygensING/mvn-xml).
No statistic of the test is computed.

Usage: python -I mvn_profile.py <file.xml>
Builds the written layer (expansions in <ex>/<expan> dropped and replaced by '~', <abbr> kept,
notes dropped), splits it at manuscript <lb/> (lb with an n attribute), and reports: lines,
tokens/line, verse lines (<l>) vs prose (<p>) share, splits (no whitespace on either side of
<lb/>, or a <c type="shy"> before it), hand notes, and example lines.
"""
import re
import sys
from collections import Counter


def main(path):
    d = open(path, encoding='utf-8').read()
    hands = re.findall(r'<handNote\b[^>]*>(.*?)</handNote>', d, flags=re.S)
    body_start = d.find('<text')
    b = d[body_start:]
    n_l = len(re.findall(r'<l\b', b))
    n_p = len(re.findall(r'<p\b', b))
    b = re.sub(r'<note\b.*?</note>', '', b, flags=re.S)
    b = re.sub(r'<expan\b.*?</expan>', '', b, flags=re.S)       # drop expansion of choice
    b = re.sub(r'<ex\b[^>]*>.*?</ex>', '~', b, flags=re.S)      # ex-only expansions -> marker
    b = re.sub(r'<ex\b[^>]*/>', '~', b)
    b = re.sub(r'<g\b[^>]*/>', '~', b)                          # abbreviation glyph
    b = re.sub(r'<c\b[^>]*type="shy"[^>]*>(.*?)</c>', r'\1<SHY/>', b, flags=re.S)
    # mark manuscript line breaks; keep whether whitespace surrounds them
    b = re.sub(r'<lb\b[^>]*\bn="[^"]*"[^>]*/>', '\u0001', b)
    b = re.sub(r'<lb\b[^>]*/>', '\u0001', b)  # blank-line lb (empty) also break
    b = re.sub(r'<(?!SHY)[^>]+>', '', b)        # strip remaining tags (keeps whitespace layout)
    # split detection: char before and after \u0001 both non-space (ignoring tag-only gaps)
    splits = len(re.findall(r'\S\u0001\S', b))
    shy = b.count('<SHY/>')
    b = b.replace('<SHY/>', '')
    lines = [re.sub(r'\s+', ' ', ln).strip() for ln in b.split('\u0001')]
    lines = [ln for ln in lines if ln]
    toks = [len(ln.split()) for ln in lines]
    print(path)
    print(f'  <l>={n_l} <p>={n_p}  ms lines(non-empty)={len(lines)} tokens~={sum(toks)} '
          f'mean tok/line={sum(toks) / max(len(lines), 1):.2f}')
    print(f'  splits without whitespace at <lb/>={splits}  scribal hyphen <c type=shy>={shy}  '
          f'per line={splits / max(len(lines), 1):.3f}')
    tok_abbr = sum(1 for ln in lines for w in ln.split() if '~' in w)
    print(f'  tokens with abbreviation marker={tok_abbr} ({tok_abbr / max(sum(toks), 1):.3f})')
    print('  handNotes:', [re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', h)).strip()[:120] for h in hands[:4]])
    hist = Counter(min(t, 15) for t in toks)
    print('  tokens/line histogram (capped 15):', dict(sorted(hist.items())))
    for ln in lines[200:214]:
        print('     |', ln[:110])


if __name__ == '__main__':
    main(sys.argv[1])
