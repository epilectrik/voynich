"""PHASE_800 astro corpora: regex-only TEI (EEBO-TCP style) -> plain text with structure markers.

No XML/DTD processing (input is untrusted). Output conventions:
  @@DIV<level> type=<type> n=<n>     at each <div..> start
  ## <head text>                     for each <head> element
  blank line between <p>/<lg>/<item>/<ab> blocks
Notes (<note>) are dropped by default (marginalia); --keep-notes keeps them inline in [brackets].
Tables are dropped unless --keep-tables.
Usage: python -I astro_tei2txt.py IN.xml OUT.txt [--keep-notes] [--keep-tables]
"""
import html
import re
import sys


def main():
    src, dst = sys.argv[1], sys.argv[2]
    keep_notes = "--keep-notes" in sys.argv
    keep_tables = "--keep-tables" in sys.argv
    t = open(src, encoding="utf-8", errors="replace").read()
    # body only
    m = re.search(r"<text\b.*", t, re.S)
    t = m.group(0) if m else t
    t = re.sub(r"<teiHeader\b.*?</teiHeader>", " ", t, flags=re.S)
    # EOL hyphen glyph refs and TCP's word-break bar
    t = re.sub(r'<g ref="char:EOLhyphen"\s*/>\s*', "", t)
    t = re.sub(r"<g ref=\"char:[^\"]*\"\s*>([^<]*)</g>", r"\1", t)
    t = re.sub(r"<g [^>]*/>", "", t)
    t = t.replace("∣", "")  # TCP line-break bar inside words
    t = re.sub(r"<gap\b[^>]*?/>", " • ", t)
    t = re.sub(r"<gap\b.*?</gap>", " • ", t, flags=re.S)
    if not keep_notes:
        t = re.sub(r"<note\b.*?</note>", " ", t, flags=re.S)
    else:
        t = re.sub(r"<note\b[^>]*>", " [", t)
        t = t.replace("</note>", "] ")
    if not keep_tables:
        t = re.sub(r"<table\b.*?</table>", "\n\n[TABLE]\n\n", t, flags=re.S)
    # figures in TCP often wrap real text (captions, verse, whole sections): keep their text, drop descriptions
    t = re.sub(r"<figDesc\b.*?</figDesc>", " ", t, flags=re.S)

    def div(mo):
        lvl, attrs = mo.group(1), mo.group(2)
        ty = re.search(r'type="([^"]*)"', attrs)
        n = re.search(r'\bn="([^"]*)"', attrs)
        return f"\n\n@@DIV{lvl} type={ty.group(1) if ty else ''} n={n.group(1) if n else ''}\n\n"

    t = re.sub(r"<div(\d*)\b([^>]*)>", div, t)
    t = re.sub(r"<head\b[^>]*>", "\n\n## ", t)
    t = t.replace("</head>", "\n\n")
    t = re.sub(r"<(p|lg|item|ab|l|closer|opener|signed|trailer|argument)\b[^>]*>", "\n\n", t)
    t = re.sub(r"<lb\b[^>]*/>", " ", t)
    t = re.sub(r"<pb\b[^>]*/>", " ", t)
    t = re.sub(r"<[^>]+>", " ", t)
    t = html.unescape(t)
    lines = []
    for ln in t.split("\n"):
        ln = re.sub(r"[ \t\r\f\v]+", " ", ln).strip()
        lines.append(ln)
    out = re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip() + "\n"
    open(dst, "w", encoding="utf-8").write(out)
    print(f"wrote {dst}: {len(out)} chars")


if __name__ == "__main__":
    main()
