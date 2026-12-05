"""PHASE_800 feasibility helper: regex-based HTML -> plain text (keeps line structure; <br>, </p>, </div> -> newline).
Usage: python -I extra_html2txt.py IN.html OUT.txt [START_REGEX] [END_REGEX]
START/END (optional) trim the plain text to [first START line, first END line after it).
"""
import html
import re
import sys

src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding="utf-8", errors="replace").read()
s = re.sub(r"<(script|style)\b.*?</\1>", " ", s, flags=re.S | re.I)
s = re.sub(r"<!--.*?-->", " ", s, flags=re.S)
s = re.sub(r"<br\s*/?>", "\n", s, flags=re.I)
s = re.sub(r"</(p|div|h\d|li|tr|pre|blockquote)>", "\n", s, flags=re.I)
s = re.sub(r"<(p|h\d|li|tr)\b[^>]*>", "\n", s, flags=re.I)
s = re.sub(r"<[^>]+>", "", s)
s = html.unescape(s).replace("\xa0", " ")
lines = [re.sub(r"[ \t]+", " ", l).strip() for l in s.split("\n")]
if len(sys.argv) > 3:
    st = next(i for i, l in enumerate(lines) if re.search(sys.argv[3], l))
    en = len(lines)
    if len(sys.argv) > 4:
        en = next((i for i, l in enumerate(lines) if i > st and re.search(sys.argv[4], l)), len(lines))
    lines = lines[st:en]
out = re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip() + "\n"
open(dst, "w", encoding="utf-8").write(out)
print(f"wrote {dst}: {out.count(chr(10))} lines")
