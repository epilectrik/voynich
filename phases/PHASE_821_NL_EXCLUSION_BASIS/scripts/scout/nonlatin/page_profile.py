"""Profile PAGE-XML or ALTO ground-truth files (a zip or a directory) for corpus scouting.
Untrusted data; run with python -I. Usage: python -I page_profile.py PATH_TO_ZIP_OR_DIR [n_sample_lines]

Reports, per dataset: pages, lines per region type, whitespace tokens, tokens per line,
line-final hyphen-like marks, and a crude lexical split estimate (share of line ends where
last-token + next-first-token forms a type attested >= 2 times inside lines while one of the
pieces is never attested inside lines). The split estimate is a scouting heuristic only.
"""
import collections
import io
import os
import re
import sys
import xml.etree.ElementTree as ET
import zipfile


def local(t):
    return t.split("}")[-1]


def iter_files(path):
    if path.endswith(".zip"):
        z = zipfile.ZipFile(path)
        for n in sorted(z.namelist()):
            if n.endswith(".xml") and "METS" not in n.upper():
                yield n, z.read(n)
    else:
        for root, _, files in os.walk(path):
            for f in sorted(files):
                if f.endswith(".xml"):
                    with open(os.path.join(root, f), "rb") as fh:
                        yield f, fh.read()


def page_lines(data):
    """Return list of (region_type, text) in document order for PAGE or ALTO."""
    root = ET.parse(io.BytesIO(data)).getroot()
    tag = local(root.tag)
    out = []
    if tag == "PcGts":
        for reg in root.iter():
            if local(reg.tag) != "TextRegion":
                continue
            custom = reg.get("custom", "") + " " + (reg.get("type") or "")
            m = re.search(r"structure \{type:([^;}]+)", custom)
            rtype = m.group(1) if m else (reg.get("type") or "?")
            for tl in reg:
                if local(tl.tag) != "TextLine":
                    continue
                txt = None
                for te in tl:
                    if local(te.tag) == "TextEquiv":
                        for u in te:
                            if local(u.tag) == "Unicode":
                                txt = u.text or ""
                if txt is not None:
                    out.append((rtype, txt))
    elif tag == "alto":
        tags = {}
        for ot in root.iter():
            if local(ot.tag) in ("OtherTag", "LayoutTag"):
                tags[ot.get("ID")] = ot.get("LABEL")
        for blk in root.iter():
            if local(blk.tag) != "TextBlock":
                continue
            rtype = tags.get((blk.get("TAGREFS") or "").split(" ")[0], "?")
            for tl in blk:
                if local(tl.tag) != "TextLine":
                    continue
                parts = []
                for s in tl:
                    if local(s.tag) == "String":
                        parts.append(s.get("CONTENT", ""))
                    elif local(s.tag) == "SP":
                        parts.append(" ")
                out.append((rtype, "".join(parts) if any(local(s.tag) == "SP" for s in tl) else " ".join(parts)))
    return out


def main():
    path = sys.argv[1]
    nshow = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    pages = 0
    reg_lines = collections.Counter()
    main_lines = []  # list of (page, text) for main-like regions
    for name, data in iter_files(path):
        try:
            lines = page_lines(data)
        except ET.ParseError:
            continue
        pages += 1
        for rtype, txt in lines:
            reg_lines[rtype] += 1
            if rtype.lower().startswith("main") or rtype in ("?", "paragraph", "default", "text"):
                main_lines.append((name, txt.strip()))
    toks = [t for _, txt in main_lines for t in txt.split()]
    print("files/pages:", pages, "| lines per region type:", dict(reg_lines.most_common()))
    print("main lines:", len(main_lines), "tokens:", len(toks),
          "tokens/line:", round(len(toks) / max(len(main_lines), 1), 2))
    per = [len(txt.split()) for _, txt in main_lines if txt.split()]
    if per:
        per_s = sorted(per)
        print("median tokens/line:", per_s[len(per_s) // 2],
              "share of lines with >=5 tokens:", round(sum(1 for n in per if n >= 5) / len(per), 3))
    hyph = sum(1 for _, t in main_lines if re.search(r"[-¬‐⸗=֊־]$", t))
    print("lines ending in hyphen-like mark:", hyph)
    inner = collections.Counter()
    for _, txt in main_lines:
        w = txt.split()
        for x in w[1:-1]:
            inner[x] += 1
    joins = cand = 0
    for (p1, a), (p2, b) in zip(main_lines, main_lines[1:]):
        if p1 != p2 or not a or not b:
            continue
        cand += 1
        x, y = a.split()[-1], b.split()[0]
        if inner[x + y] >= 2 and (inner[x] == 0 or inner[y] == 0):
            joins += 1
    print(f"crude lexical split estimate: {joins}/{cand} = {joins / max(cand, 1):.3f}")
    for _, t in main_lines[:nshow]:
        print("   |", t[:140])


main()
