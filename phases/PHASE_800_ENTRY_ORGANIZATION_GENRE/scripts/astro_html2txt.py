"""PHASE_800 astro corpora: regex-only HTML -> plain text (paragraph = blank-line block).

Usage: python -I astro_html2txt.py OUT.txt IN1.html [IN2.html ...] [--bold-heads] [--drop-class pagehead,border]
  --bold-heads : a <b>...</b> at the very start of a paragraph is emitted on its own line prefixed '## '
Input is untrusted: nothing is executed; scripts/styles are removed.
"""
import html
import re
import sys


def conv(t, bold_heads):
    t = re.sub(r"<(script|style|head)\b.*?</\1>", " ", t, flags=re.S | re.I)
    t = re.sub(r"<!--.*?-->", " ", t, flags=re.S)
    t = re.sub(r"<p class=(?:\"|')?(?:pagehead|border|internal_navigation)[^>]*>.*?</p>", " ", t, flags=re.S | re.I)
    t = re.sub(r"<div class=(?:\"|')?footer.*", " ", t, flags=re.S | re.I)
    if bold_heads:
        t = re.sub(r"(<p\b[^>]*>)\s*<b>(.*?)</b>", lambda m: "\n\n## " + re.sub(r"<[^>]+>", " ", m.group(2)) + "\n", t,
                   flags=re.S | re.I)
    t = re.sub(r"<(p|div|h\d|li|tr|blockquote)\b[^>]*>", "\n\n", t, flags=re.I)
    t = re.sub(r"<br\s*/?>", "\n", t, flags=re.I)
    t = re.sub(r"<[^>]+>", " ", t)
    t = html.unescape(t)
    lines = [re.sub(r"[ \t\r\f\v ]+", " ", ln).strip() for ln in t.split("\n")]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip() + "\n"


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    bold = "--bold-heads" in sys.argv
    out, ins = args[0], args[1:]
    parts = []
    for p in ins:
        raw = open(p, "rb").read()
        try:
            t = raw.decode("utf-8")
        except UnicodeDecodeError:
            t = raw.decode("cp1252", errors="replace")
        parts.append(f"@@FILE {p.split('/')[-1].split(chr(92))[-1]}\n\n" + conv(t, bold))
    s = "\n\n".join(parts)
    open(out, "w", encoding="utf-8").write(s)
    print(f"wrote {out}: {len(s)} chars")


if __name__ == "__main__":
    main()
