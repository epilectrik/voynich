"""Profile an EpiDoc/TEI file for corpus scouting (untrusted data; run with python -I).
Counts line breaks, line breaks inside a word (break="no"), abbreviation markup, supplied/gap
markup, and a rough whitespace token count of the edition text. No statistic of the PHASE_821
test is computed here.
Usage: python -I epidoc_profile.py FILE [FILE ...]
"""
import re
import sys
import xml.etree.ElementTree as ET

TEI = "{http://www.tei-c.org/ns/1.0}"


def local(tag):
    return tag.split("}")[-1] if isinstance(tag, str) else ""


def profile(path):
    tree = ET.parse(path)
    root = tree.getroot()
    edition = None
    for div in root.iter(TEI + "div"):
        if div.get("type") == "edition":
            edition = div
            break
    if edition is None:
        edition = root.find(f".//{TEI}body")
    if edition is None:
        print(path, "no edition/body")
        return
    counts = {}
    lb_total = lb_no = 0
    for el in edition.iter():
        t = local(el.tag)
        counts[t] = counts.get(t, 0) + 1
        if t == "lb":
            lb_total += 1
            if el.get("break") == "no":
                lb_no += 1
    # rough text: drop <ex>, <supplied>, <reg>, <corr>, <gap>, <note>, <del>? keep orig/sic
    skip = {"ex", "supplied", "reg", "corr", "note", "gap", "head", "figure"}

    out = []

    def walk(el):
        t = local(el.tag)
        if t in skip:
            if el.tail:
                out.append(el.tail)
            return
        if t == "lb":
            out.append("\n" if el.get("break") != "no" else "‖")  # mark in-word break
        if el.text:
            out.append(el.text)
        for ch in el:
            walk(ch)
        if el.tail:
            out.append(el.tail)

    walk(edition)
    txt = "".join(out)
    lines = [ln for ln in txt.split("\n") if ln.strip()]
    toks = re.findall(r"\S+", txt.replace("‖", ""))
    print(f"== {path}")
    print(f"  lb={lb_total} lb_break_no={lb_no} split_rate={lb_no / max(lb_total, 1):.3f}")
    print(f"  rough_tokens(no ex/supplied/reg)={len(toks)} nonempty_lines={len(lines)}")
    keys = ["expan", "abbr", "ex", "am", "supplied", "gap", "unclear", "choice", "reg", "orig",
            "sic", "corr", "cb", "pb", "milestone", "w", "g", "space", "hi", "num", "add", "del"]
    print("  tags:", {k: counts.get(k, 0) for k in keys if counts.get(k, 0)})
    langs = set(d.get("{http://www.w3.org/XML/1998/namespace}lang") for d in root.iter(TEI + "div"))
    print("  div langs:", langs)
    print("  sample lines:")
    for ln in lines[:8]:
        print("   |", ln.strip()[:120])


for p in sys.argv[1:]:
    try:
        profile(p)
    except ET.ParseError as e:
        print(p, "parse error", e)
