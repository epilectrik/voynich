"""PHASE_800 feasibility: strip a downloaded TEI (EEBO-TCP) or HTML file to plain text.

Regex-based only (no XML/DTD processing). Run with python -I; input is untrusted data.
  python -I regimen_strip.py tei  IN.xml  OUT.txt
  python -I regimen_strip.py html IN.html OUT.txt

Output conventions (for entry_probe.py):
  - each TEI <div type=...> start becomes a line '@@DIV <type>'
  - each <head> becomes a line '### <head text>' with blank lines around it
  - each <q> start becomes a line '@@Q' (quoted verse opening a commentary section)
  - <p>, <lg>, <l>, <br>, <li> become paragraph / line breaks (blank line after </p>)
  - <note>, <figure>, <gap>, <fw>, <teiHeader>, <script>, <style> content is dropped
  - EEBO-TCP end-of-line hyphen glyphs are removed (word joined); combining abbreviation strokes removed
"""
import html
import re
import sys


def strip_tei(s):
    m = re.search(r"<text[\s>]", s)
    if m:
        s = s[m.start():]
    for tag in ("note", "figure", "gap", "fw", "desc", "figDesc"):
        s = re.sub(r"<%s\b[^>]*/>" % tag, " ", s)
        s = re.sub(r"<%s\b[^>]*>.*?</%s>" % (tag, tag), " ", s, flags=re.S)
    s = re.sub(r'<g ref="char:EOL(?:un)?hyphen"\s*/>\s*', "", s)
    s = re.sub(r'<g ref="char:cmbAbbrStroke">.*?</g>', "", s)
    s = re.sub(r"<g\b[^>]*>(.*?)</g>", r"\1", s, flags=re.S)
    s = re.sub(r"<g\b[^>]*/>", "", s)
    s = re.sub(r"\s*<pb\b[^>]*/>\s*", " ", s)  # page break inside a paragraph must not split it
    s = re.sub(r"[-­]\s*<lb\b[^>]*/>", "", s)  # diplomatic line-end hyphen + <lb/> (ALC): join word
    s = re.sub(r"<lb\b[^>]*/>", "", s)
    s = re.sub(r'<div\d?\b[^>]*type="([^"]*)"[^>]*>', lambda m: "\n\n@@DIV %s\n\n" % m.group(1), s)
    s = re.sub(r"<head\b[^>]*>(.*?)</head>",
               lambda m: "\n\n### " + re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", m.group(1))).strip() + "\n\n",
               s, flags=re.S)
    s = re.sub(r"<q\b[^>]*>", "\n\n@@Q\n\n", s)  # quoted verse opening a section (Paynell 1528)
    s = re.sub(r"</p>|</lg>|</item>|</trailer>|</closer>|</opener>|</argument>", "\n\n", s)
    s = re.sub(r"<p\b[^>]*>|<lg\b[^>]*>|<item\b[^>]*>", "\n\n", s)
    s = re.sub(r"</l>\s*", "\n", s)  # verse lines: one line each, no blank line between
    s = re.sub(r"<[^>]+>", "", s)
    return s


def strip_html(s):
    for tag in ("script", "style", "sup", "noscript"):
        s = re.sub(r"<%s\b[^>]*>.*?</%s>" % (tag, tag), " ", s, flags=re.S | re.I)
    s = re.sub(r"<h([1-6])\b[^>]*>(.*?)</h\1>",
               lambda m: "\n\n### " + re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", m.group(2))).strip() + "\n\n",
               s, flags=re.S | re.I)
    s = re.sub(r"</p>|</div>|</li>|</tr>", "\n\n", s, flags=re.I)
    s = re.sub(r"<br\s*/?>", "\n", s, flags=re.I)
    s = re.sub(r"<[^>]+>", "", s)
    return s


def main():
    mode, src, dst = sys.argv[1:4]
    with open(src, encoding="utf-8", errors="replace") as fh:
        s = fh.read()
    s = strip_tei(s) if mode == "tei" else strip_html(s)
    s = html.unescape(s)
    s = s.replace("̄", "").replace("̃", "")
    s = re.sub(r"[ \t\r\f\v]+", " ", s)
    s = re.sub(r" *\n *", "\n", s)
    s = re.sub(r"\n{3,}", "\n\n", s)
    with open(dst, "w", encoding="utf-8") as fh:
        fh.write(s.strip() + "\n")
    print("wrote", dst, len(s), "chars")


if __name__ == "__main__":
    main()
