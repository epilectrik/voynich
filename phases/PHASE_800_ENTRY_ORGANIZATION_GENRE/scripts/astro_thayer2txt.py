"""PHASE_800 astro: LacusCurtius (Thayer) Latin pages -> plain text. Regex only (input untrusted).

<H3> chapter titles -> '## ' lines; <P> -> blank-line paragraphs; page numbers, section anchors,
editorial footnote markers and the navigation chrome are removed. Book boundaries get '@@BOOK <name>'.
Usage: python -I astro_thayer2txt.py OUT.txt IN1.html [IN2.html ...]
"""
import html
import re
import sys


def conv(t):
    # keep only the text body between the first H2 (book title) and the trailing navigation table
    m = re.search(r"<H2\b", t, re.I)
    if m:
        t = t[m.start():]
    t = re.sub(r"<(script|style)\b.*?</\1>", " ", t, flags=re.S | re.I)
    t = re.sub(r"<!--.*?-->", " ", t, flags=re.S)
    t = re.sub(r"<SPAN CLASS=\"pagenum\">.*?</SPAN>", " ", t, flags=re.S | re.I)
    t = re.sub(r"<A CLASS=\"sec\"[^>]*>[^<]*</A>", " ", t, flags=re.I)
    t = re.sub(r"<A CLASS=\"ref\"[^>]*>.*?</A>", " ", t, flags=re.S | re.I)  # footnote refs
    t = re.sub(r"<SUP>.*?</SUP>", " ", t, flags=re.S | re.I)
    # drop the end-of-page navigation (tables after the text)
    t = re.split(r"<TABLE\b[^>]*CLASS=\"(?:nav|bottom|footer)", t, flags=re.I)[0]
    def one_line(s):
        return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s)).strip()

    t = re.sub(r"<H3\b[^>]*>(.*?)</H3>", lambda mo: "\n\n## " + one_line(mo.group(1)) + "\n\n", t, flags=re.S | re.I)
    t = re.sub(r"<H2\b[^>]*>(.*?)</H2>", lambda mo: "\n\n@@BOOK " + one_line(mo.group(1)) + "\n\n", t,
               flags=re.S | re.I)
    t = re.sub(r"<(P|DIV|BLOCKQUOTE|TABLE|TR)\b[^>]*>", "\n\n", t, flags=re.I)
    t = re.sub(r"<BR\s*/?>", "\n", t, flags=re.I)
    t = re.sub(r"<[^>]+>", " ", t)
    t = html.unescape(t)
    t = t.replace("†", " ")  # crux
    lines = [re.sub(r"[ \t\r\f\v ­]+", " ", ln).strip() for ln in t.split("\n")]
    # heading lines: collapse internal whitespace
    out = re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip() + "\n"
    out = re.sub(r"^## \s*", "## ", out, flags=re.M)
    out = re.sub(r"^@@BOOK \s*", "@@BOOK ", out, flags=re.M)
    return out


def main():
    out, ins = sys.argv[1], sys.argv[2:]
    s = "\n\n".join(conv(open(p, encoding="utf-8", errors="replace").read()) for p in ins)
    open(out, "w", encoding="utf-8").write(s)
    print(f"wrote {out}: {len(s)} chars")


if __name__ == "__main__":
    main()
