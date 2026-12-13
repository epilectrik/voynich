"""Size/convention summary for HSMS/OSTA transcription files (scouting, PHASE_821).

Usage: python -I osta_size.py <TEXT.XXX.txt> [...]

Reports per file: number of text lines (outside {RMK}/{HD}/{CW}/{SG} lines and folio markers), whitespace tokens on
those lines, and the number of lines ending in '-' (the HSMS line-end division marker). These are size and
inclusion properties for corpus scouting; no line-position statistic is computed.
"""
import re
import sys

SKIP = re.compile(r'^\s*(\[fol\.|\{RMK:|\{HD\.|\{CW\.|\{SG\.|\{ILL|\{MIN|\{DIAG|\{BLNK)')
TAGS = re.compile(r'\{[A-Z0-9=]+\.\s?|\}')


def main(paths):
    print('file | text_lines | tokens | lines_ending_hyphen | share')
    for p in paths:
        n_lines = n_tok = n_h = 0
        with open(p, encoding='utf-8') as fh:
            for raw in fh:
                s = raw.rstrip('\n')
                if not s.strip() or SKIP.match(s):
                    continue
                s = re.sub(r'\{RMK:[^}]*\}', ' ', s)
                s = TAGS.sub(' ', s).strip()
                if not s:
                    continue
                toks = [t for t in s.split() if re.search(r'\w', t)]
                if not toks:
                    continue
                n_lines += 1
                n_tok += len(toks)
                if s.endswith('-'):
                    n_h += 1
        share = n_h / n_lines if n_lines else 0
        print(f'{p.rsplit("/", 1)[-1]} | {n_lines} | {n_tok} | {n_h} | {share:.3f}')


if __name__ == '__main__':
    main(sys.argv[1:])
