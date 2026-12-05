"""PHASE_800 feasibility helper: drop lines matching SKIP_REGEX, then drop every [...] span (editorial apparatus,
additions from other editions), keeping line structure for heading detection.
Usage: python -I extra_strip_brackets.py IN.txt OUT.txt SKIP_REGEX
Headings keep their text but lose bracketed concordance numbers.
"""
import re
import sys

src, dst, skip = sys.argv[1], sys.argv[2], re.compile(sys.argv[3])
lines = [l for l in open(src, encoding="utf-8", errors="replace").read().splitlines() if not skip.search(l)]
txt = "\n".join(lines)
n_before = len(re.findall(r"[^\W\d_]+", txt))
# remove bracket spans, preserving the newlines inside them so line-based heading detection still works
txt = re.sub(r"\[[^\]]*\]", lambda m: "\n" * m.group(0).count("\n"), txt)
n_after = len(re.findall(r"[^\W\d_]+", txt))
open(dst, "w", encoding="utf-8").write(txt + "\n")
print(f"wrote {dst}: word tokens {n_before} -> {n_after}")
