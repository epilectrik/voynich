"""Digital Mishnah TEI scouting: rebuild manuscript lines from <lb/> milestones.
Untrusted data; run with python -I. Usage: python -I dm_lines.py FILE.xml [n_show]
Skips label, note, fw, head, milestone, gap, and add[@rend='pointing'] (letters implied by later
pointing); keeps abbreviations as written (abbr, not expan); counts line fillers (surplus
reason=fill) separately and excludes them from tokens. Scouting only; no test statistic.
"""
import re
import statistics
import sys
import xml.etree.ElementTree as ET

T = "{http://www.tei-c.org/ns/1.0}"
SKIP = {"label", "note", "fw", "head", "milestone", "gap", "expan", "teiHeader", "pc"}


def local(t):
    return t.split("}")[-1] if isinstance(t, str) else ""


def main():
    root = ET.parse(sys.argv[1]).getroot()
    nshow = int(sys.argv[2]) if len(sys.argv) > 2 else 8
    body = root.find(f".//{T}body")
    lines, cur = [], []
    fills = []
    state = {"fill_line": False}

    def flush():
        lines.append(("".join(cur), state["fill_line"]))
        cur.clear()
        state["fill_line"] = False

    def walk(el):
        t = local(el.tag)
        if t == "lb":
            if el.get("break") == "no":
                cur.append("‖")
            flush()
        elif t in SKIP or (t == "add" and el.get("rend") == "pointing"):
            pass
        elif t == "surplus" and el.get("reason") == "fill":
            state["fill_line"] = True
        else:
            if el.text:
                cur.append(el.text)
            for ch in el:
                walk(ch)
        if el.tail:
            cur.append(el.tail)

    walk(body)
    flush()
    toks_per_line = [len(re.sub("‖\\s*", "", s).split()) for s, _ in lines]
    nonempty = [n for n in toks_per_line if n > 0]
    print("lines:", len(lines), "non-empty:", len(nonempty), "tokens:", sum(nonempty))
    print("tokens/line median:", statistics.median(nonempty), "share of lines with >=5 tokens:",
          round(sum(1 for n in nonempty if n >= 5) / len(nonempty), 3))
    print("lines ending in a filler:", sum(1 for _, f in lines if f), "in-word breaks:",
          sum(1 for s, _ in lines if s.rstrip().endswith("‖")))
    abbr = sum(len(re.findall(r"\S+['׳’]", s)) for s, _ in lines)
    print("tokens carrying an abbreviation mark (apostrophe/geresh):", abbr)
    shown = 0
    for s, f in lines:
        s2 = " ".join(s.split())
        if s2:
            print("   |", s2[:110], "[FILL]" if f else "")
            shown += 1
            if shown >= nshow:
                break


main()
