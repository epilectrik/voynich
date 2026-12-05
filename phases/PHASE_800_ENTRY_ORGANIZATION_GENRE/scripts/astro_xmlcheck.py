"""PHASE_800 astro: report where the characters of a TEI body go (tables, notes, gaps). Regex only."""
import re
import sys

t = open(sys.argv[1], encoding="utf-8", errors="replace").read()
b = re.search(r"<text\b.*", t, re.S)
b = b.group(0) if b else t
print("file chars", len(t), "body chars", len(b))
print("plain text in body", len(re.sub(r"<[^>]+>", "", b)))
for tag in ["table", "note", "figure", "gap", "list", "lg", "p", "q"]:
    found = re.findall(r"<%s\b.*?</%s>" % (tag, tag), b, re.S)
    s = sum(len(re.sub(r"<[^>]+>", "", m)) for m in found)
    print(f"{tag}: n={len(found)} plain chars={s}")
print("gap elements:", len(re.findall(r"<gap\b", b)))
print("desc of gaps:", sorted(set(re.findall(r'reason="([^"]*)"', b)))[:10])
