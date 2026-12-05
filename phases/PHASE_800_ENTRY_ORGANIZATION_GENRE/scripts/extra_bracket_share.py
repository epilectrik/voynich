"""PHASE_800 feasibility helper: share of word tokens inside [...] (editorial apparatus) in a line range.
Usage: python -I extra_bracket_share.py FILE START_REGEX END_REGEX [SKIP_REGEX]
"""
import re
import sys

WORD = re.compile(r"[^\W\d_]+")
fn, start, end = sys.argv[1:4]
skip = re.compile(sys.argv[4]) if len(sys.argv) > 4 else None
lines = open(fn, encoding="utf-8", errors="replace").read().splitlines()
s = next(i for i, l in enumerate(lines) if re.search(start, l))
e = next(i for i, l in enumerate(lines) if i > s and re.search(end, l))
txt = "\n".join(l for l in lines[s:e] if not (skip and skip.search(l)))
tot = len(WORD.findall(txt))
brk = re.findall(r"\[[^\]]*\]", txt, flags=re.S)
inb = sum(len(WORD.findall(b)) for b in brk)
short = [b for b in brk if len(WORD.findall(b)) <= 12]
longb = [b for b in brk if len(WORD.findall(b)) > 12]
print(f"tokens={tot} in_brackets={inb} share={inb / max(tot, 1):.3f} n_brackets={len(brk)} "
      f"short(<=12w)={len(short)} tok={sum(len(WORD.findall(b)) for b in short)} "
      f"long={len(longb)} tok={sum(len(WORD.findall(b)) for b in longb)}")
for b in short[:6]:
    print("  short:", b.replace("\n", " ")[:90])
for b in longb[:3]:
    print("  long:", b.replace("\n", " ")[:90], "...", b.replace("\n", " ")[-40:])
