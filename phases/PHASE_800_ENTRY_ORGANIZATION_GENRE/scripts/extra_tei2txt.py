"""PHASE_800 feasibility helper: regex-based TEI (EEBO-TCP style) -> plain text, no DTD/entity processing.

Output conventions (one block per paragraph, blank line between blocks):
  '@@DIV <type> <n>'   at each <div ...> opening (nesting depth given by number of @)
  '### <text>'         for each <head>
  paragraphs / items / lines as plain text blocks
Notes (<note>), the teiHeader, <figDesc> and <gap> contents are dropped; <gap> leaves '_'.
Usage: python -I extra_tei2txt.py IN.xml OUT.txt
"""
import html
import re
import sys

src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding="utf-8", errors="replace").read()
s = re.sub(r"<teiHeader\b.*?</teiHeader>", "", s, flags=re.S)
s = re.sub(r"<note\b[^>]*/>", "", s)
s = re.sub(r"<note\b.*?</note>", " ", s, flags=re.S)
s = re.sub(r"<figDesc\b.*?</figDesc>", " ", s, flags=re.S)
s = re.sub(r"<g ref=\"char:EOLhyphen\"\s*/>\s*", "", s)
s = re.sub(r"<gap\b[^>]*/>", "_", s)
s = re.sub(r"<gap\b.*?</gap>", "_", s, flags=re.S)
s = re.sub(r"<lb\b[^>]*/>", " ", s)
s = re.sub(r"<pb\b[^>]*/>", " ", s)


def divrep(m):
    attrs = m.group(2)
    t = re.search(r'type="([^"]*)"', attrs)
    n = re.search(r'\bn="([^"]*)"', attrs)
    return "\n\n@@DIV%s %s %s\n\n" % (m.group(1), t.group(1) if t else "-", n.group(1) if n else "-")


s = re.sub(r"<div(\d?)\b([^>]*)>", divrep, s)
s = re.sub(r"<head\b[^>]*>(.*?)</head>", lambda m: "\n\n### " + re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", m.group(1))).strip() + "\n\n", s, flags=re.S)
s = re.sub(r"</?(p|item|l|lg|list|closer|opener|trailer|argument|label|table|row|cell|q|sp|byline|dateline|signed|salute)\b[^>]*>", "\n\n", s)
s = re.sub(r"<[^>]+>", " ", s)
s = html.unescape(s)
out = []
for block in re.split(r"\n\s*\n", s):
    b = re.sub(r"\s+", " ", block).strip()
    if b:
        out.append(b)
open(dst, "w", encoding="utf-8").write("\n\n".join(out) + "\n")
print(f"wrote {dst}: {len(out)} blocks")
