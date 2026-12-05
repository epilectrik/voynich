"""PHASE_800 astro: HSMS/OSTA semi-paleographic transcription -> plain text. Regex only (input untrusted).

Brace codes are resolved innermost-first:
  dropped with content: RMK (remarks), HD (running heads), SG (signatures), CW (catchwords), MIN (miniatures),
                        DIAG / =DIAG (diagram text), BLNK, LAT / GRK / ARB / HEB (foreign-script glosses)
  RUB (rubric)       -> its content becomes a '## ' heading line
  IN<n> (initials), CB<n> (columns) and anything else -> code dropped, content kept
[fol. Nr] markers dropped; '%' (paragraph mark) starts a new paragraph; <...> abbreviation expansions kept without
brackets; short (x) scribal deletions inside words dropped; [x] supplied letters kept; c' -> ç, n~ -> ñ;
end-of-line hyphens joined.
Usage: python -I astro_hsms2txt.py IN.txt OUT.txt
"""
import re
import sys

DROP = {"RMK", "HD", "SG", "CW", "MIN", "DIAG", "=DIAG", "BLNK", "LAT", "GRK", "ARB", "HEB", "FN"}
INNER = re.compile(r"\{([^{}]*)\}")
CODE = re.compile(r"^\s*(=?[A-Z]+)\d*\s*[.:=]?")


def handle(m):
    body = m.group(1)
    cm = CODE.match(body)
    code = cm.group(1) if cm else ""
    rest = body[cm.end():] if cm else body
    if code in DROP or code.rstrip("=") in DROP:
        return " "
    if code == "RUB":
        txt = re.sub(r"-\s*\n\s*", "", rest).replace("\n", " ")
        return "\n@@RUB " + txt + "\n"
    return rest


def main():
    t = open(sys.argv[1], encoding="utf-8", errors="replace").read()
    t = re.sub(r"\[fol\.[^\]]*\]", " ", t)
    for _ in range(10):
        t2 = INNER.sub(handle, t)
        if t2 == t:
            break
        t = t2
    t = t.replace("{", " ").replace("}", " ")
    t = re.sub(r"-\s*\n\s*(?!@@RUB)", "", t)
    out, buf = [], []
    for ln in t.split("\n"):
        if ln.startswith("@@RUB "):
            if buf:
                out.append(" ".join(buf))
                buf = []
            out.append("\n## " + ln[6:].strip() + "\n")
        else:
            buf.append(ln.strip())
    if buf:
        out.append(" ".join(buf))
    s = "\n".join(out)
    s = s.replace("%", "\n\n")
    s = re.sub(r"<<([^<>]*)>>", r"\1", s)  # superscripts
    s = re.sub(r"<([^<>]*)>", r"\1", s)  # expansions
    s = re.sub(r"(?<=\w)\([^()\s]{1,20}\)|\([^()\s]{1,20}\)(?=\w)", "", s)
    s = s.replace("[", "").replace("]", "")
    s = s.replace("c'", "ç").replace("C'", "Ç").replace("n~", "ñ").replace("N~", "Ñ")
    s = s.replace("((", "(").replace("))", ")")
    s = "\n".join(re.sub(r"[ \t]+", " ", x).strip() for x in s.split("\n"))
    s = re.sub(r"\n{3,}", "\n\n", s).strip() + "\n"
    open(sys.argv[2], "w", encoding="utf-8").write(s)
    print(f"wrote {sys.argv[2]}: {len(s)} chars")


if __name__ == "__main__":
    main()
