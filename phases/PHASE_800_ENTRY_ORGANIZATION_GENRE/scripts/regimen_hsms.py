"""PHASE_800 feasibility: clean an HSMS (Hispanic Seminary of Medieval Studies) semi-paleographic
transcription page (docs/text-XXX.htm) to plain text. Regex/brace parsing only; run with python -I.

  python -I regimen_hsms.py IN.htm OUT.txt

Conventions (HSMS):
  {HD. ...}  running head  -> dropped        {CW. ...} catchword -> dropped
  {RMK ...}  editor remark -> dropped        {AD. ...} marginal addition (source refs) -> dropped
  {ILL. ...} illustration  -> dropped        [fol. 1r] folio marker -> dropped
  {RUB. ...} rubric        -> '### <text>' on its own line (entry/sub-entry heading candidate)
  {LAT. ...} Latin quote   -> kept as text, wrapped in '«...»' so it can be counted / removed later
  {INn. ...} initial marker -> dropped (with any description); {CBn. column begin -> marker dropped, content kept
  <...>      expansion of abbreviation -> brackets removed, letters kept; (x)[y] -> y (emendation)
  '-' inside a word (line-end hyphen of the print) -> removed;  '%' paragraph sign -> paragraph break
"""
import html
import re
import sys

DROP = {"HD", "CW", "RMK", "AD", "ILL", "IN"}  # IN: initial marker (may carry a description)


def parse_braces(s):
    out = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c == "{":
            m = re.match(r"\{([A-Z]+)\d*[.:]?", s[i:])
            if not m:
                out.append(c)
                i += 1
                continue
            tag = m.group(1)
            depth = 1
            j = i + 1
            while j < n and depth:
                if s[j] == "{":
                    depth += 1
                elif s[j] == "}":
                    depth -= 1
                j += 1
            inner = s[i + len(m.group(0)): j - 1] if depth == 0 else s[i + len(m.group(0)):]
            if tag in DROP:
                pass
            elif tag == "RUB":
                t = parse_braces(inner)
                t = re.sub(r"\s+", " ", t.replace("%", " ")).strip()
                out.append("\n\n### " + t + "\n\n")
            elif tag == "LAT":
                out.append(" «" + parse_braces(inner) + "» ")
            else:
                out.append(parse_braces(inner))
            i = j
        else:
            out.append(c)
            i += 1
    return "".join(out)


def main():
    src, dst = sys.argv[1:3]
    with open(src, encoding="utf-8", errors="replace") as fh:
        s = fh.read()
    s = re.sub(r"<script\b.*?</script>|<style\b.*?</style>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<[^>]+>", "", s)          # real HTML tags (transcription brackets are escaped as &lt; &gt;)
    s = html.unescape(s)
    s = re.sub(r"\[fol\.[^\]]*\]", " ", s)
    s = parse_braces(s)
    s = re.sub(r"\([^()\n]{0,12}\)\[([^\]\n]{0,12})\]", r"\1", s)   # (error)[emendation]
    s = re.sub(r"<+([^<>\n]{0,20})>+", r"\1", s)                     # expansions
    s = re.sub(r"(?<=[^\W\d_])-\s*\n\s*(?=[^\W\d_])", "", s)          # line-end hyphen
    s = re.sub(r"(?<=[^\W\d_])-(?=[^\W\d_])", "", s)                  # in-line hyphen of the print
    s = s.replace("%", "\n\n")
    s = re.sub(r"[ \t\r\f\v]+", " ", s)
    s = re.sub(r" *\n *", "\n", s)
    s = re.sub(r"\n{3,}", "\n\n", s)
    with open(dst, "w", encoding="utf-8") as fh:
        fh.write(s.strip() + "\n")
    print("wrote", dst, len(s))


if __name__ == "__main__":
    main()
