"""Spot-check line-end word-split marking in an HSMS/OSTA transcription (scouting, PHASE_821).

Usage: python -I osta_split_check.py <TEXT.XXX.txt> [max_examples]

Verifies a corpus convention only (is every split marked with a line-final '-'?); computes no test statistic.
Heuristic: for consecutive text lines not ending in '-', join the last token of line i with the first token of
line i+1; if the joined form occurs elsewhere in the same file as a whole word, while it does not occur as
two separate words elsewhere, print it as a candidate unmarked split for manual inspection.
"""
import re
import sys
from collections import Counter

TAG = re.compile(r'\{[A-Z0-9=]+\.?\s?|\}|\[fol\.[^\]]*\]|\{RMK:[^}]*\}')


def clean_token(t):
    t = re.sub(r'<<([^>]*)>>', r'\1', t)       # superscripts -> letters
    t = re.sub(r'<([^>]*)>', r'\1', t)         # expansions -> letters (for matching only)
    t = re.sub(r'\[\^?#?\d?#?([^\]]*)\]', r'\1', t)
    t = re.sub(r'\(\^?[^)]*\)', '', t)
    t = re.sub(r'[^\w&ç]', '', t.lower())
    return t


def main(path, max_ex=25):
    max_ex = int(max_ex)
    lines = []
    with open(path, encoding='utf-8') as fh:
        for raw in fh:
            s = raw.rstrip('\n')
            if s.startswith('[fol.'):
                lines.append(None)  # folio boundary
                continue
            s = TAG.sub(' ', s).strip()
            if not s:
                continue
            lines.append(s)
    words = Counter()
    bigrams = Counter()
    for s in lines:
        if s is None:
            continue
        toks = [clean_token(t) for t in s.split()]
        toks = [t for t in toks if t]
        words.update(toks)
        bigrams.update(zip(toks, toks[1:]))
    n_lines = sum(1 for s in lines if s)
    n_hyph = sum(1 for s in lines if s and s.endswith('-'))
    cands = []
    for a, b in zip(lines, lines[1:]):
        if not a or not b or a.endswith('-'):
            continue
        ta, tb = a.split(), b.split()
        if not ta or not tb:
            continue
        x, y = clean_token(ta[-1]), clean_token(tb[0])
        if not x or not y:
            continue
        j = x + y
        if words.get(j, 0) >= 2 and bigrams.get((x, y), 0) == 0:
            cands.append((ta[-1], tb[0], words[j]))
    print(f'{path}: text lines {n_lines}, lines ending in "-": {n_hyph}, candidate unmarked splits: {len(cands)}')
    for c in cands[:max_ex]:
        print('   ', c)


if __name__ == '__main__':
    main(*sys.argv[1:3])
