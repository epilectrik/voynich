"""PHASE_821 follow-up scouting: line-end splits in Corpus Middelnederlands (INT BlackLab) TEI exports
(e.g. the WEMAL diplomatic edition of Hattem C 5). Counts only.

Usage: python -I mnl_blacklab_splits.py <doc.xml> [...]

Editor notes (<note resp="editor">) and editorial heads are dropped. Each <lb/> starts a line; tokens are
<w> elements (their <seg> text, <expan> content dropped). For each boundary between consecutive non-empty
lines:
  hyphen  = the last item before <lb/> is a <pc> '-' (or '=' / not-sign)
  lexical = unflagged boundary where last-word + first-word occurs line-internally >= 2 times and one of
            the parts never occurs line-internally (screening for unmarked splits; examples printed).
"""
import re
import sys
from collections import Counter

LB = '\u0001'


def norm(w):
    return re.sub(r'[^a-zà-ÿ]', '', w.lower())


def one(path, n_ex=10):
    d = open(path, encoding='utf-8').read()
    title = re.search(r'<title>(.*?)</title>', d, flags=re.S)
    b = d[d.find('<body'):]
    b = re.sub(r'<note\b.*?</note>', '', b, flags=re.S)
    b = re.sub(r'<head\b[^>]*resp="editor"[^>]*>.*?</head>', '', b, flags=re.S)
    b = re.sub(r'<expan\b.*?</expan>', '~', b, flags=re.S)
    b = re.sub(r'<lb\b[^>]*/>', LB, b)
    b = re.sub(r'<pc\b[^>]*>\s*<seg>\s*([-=¬])\s*</seg>\s*</pc>', r' HYPH\1 ', b)
    b = re.sub(r'<pc\b.*?</pc>', ' ', b, flags=re.S)
    b = re.sub(r'<w\b[^>]*>', ' ', b)
    b = re.sub(r'<[^>]+>', '', b)
    lines = [ln.split() for ln in b.split(LB)][1:]
    lines = [ln for ln in lines if ln]
    inner = Counter()
    for ln in lines:
        for w in ln[1:-1]:
            if not w.startswith('HYPH'):
                inner[norm(w)] += 1
    c = Counter()
    ex = []
    for a, bb in zip(lines, lines[1:]):
        if a[-1].startswith('HYPH'):
            c['hyphen'] += 1
            continue
        p1, p2 = norm(a[-1]), norm(bb[0])
        if p1 and p2 and inner[p1 + p2] >= 2 and (inner[p1] == 0 or inner[p2] == 0):
            c['lexical'] += 1
            if len(ex) < n_ex:
                ex.append((a[-1], bb[0], inner[p1 + p2], inner[p1], inner[p2]))
    n_tok = sum(1 for ln in lines for w in ln if not w.startswith('HYPH'))
    n_abbr = sum(1 for ln in lines for w in ln if '~' in w)
    n = max(len(lines) - 1, 1)
    print(path, '|', re.sub(r'\s+', ' ', title.group(1)).strip() if title else '')
    print(f'  lines={len(lines)} tokens={n_tok} tok/line={n_tok / max(len(lines), 1):.2f} '
          f'abbr-tokens={n_abbr} ({n_abbr / max(n_tok, 1):.3f})')
    print(f'  hyphen splits={c["hyphen"]} rate={c["hyphen"] / n:.4f}  lexical unflagged={c["lexical"]} '
          f'rate={c["lexical"] / n:.4f}  upper={(c["hyphen"] + c["lexical"]) / n:.4f}')
    for e in ex:
        print('   lexical cand: %r | %r join=%d parts=%d,%d' % e)
    return len(lines), n_tok, c


if __name__ == '__main__':
    tot = Counter()
    for p in sys.argv[1:]:
        nl, nt, c = one(p)
        tot['lines'] += nl
        tot['tokens'] += nt
        tot.update(c)
    if len(sys.argv) > 2:
        print('TOTAL', dict(tot), 'hyphen rate', round(tot['hyphen'] / max(tot['lines'], 1), 4),
              'upper', round((tot['hyphen'] + tot['lexical']) / max(tot['lines'], 1), 4))
