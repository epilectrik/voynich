"""List the largest XML files in a GitHub recursive tree JSON (untrusted data; run with python -I).
Usage: python -I tree_sizes.py TREE_JSON [N]
"""
import json
import sys

path = sys.argv[1]
n = int(sys.argv[2]) if len(sys.argv) > 2 else 40
with open(path, encoding="utf-8") as fh:
    d = json.load(fh)
print("truncated:", d.get("truncated"))
files = [e for e in d["tree"] if e["type"] == "blob" and e["path"].endswith(".xml")]
print("xml files:", len(files))
sizes = sorted(files, key=lambda e: -e.get("size", 0))
for e in sizes[:n]:
    print(e["size"], e["path"])
import statistics
s = [e.get("size", 0) for e in files]
print("median size", statistics.median(s))
for t in (20000, 50000, 100000, 200000):
    print(">", t, sum(1 for x in s if x > t))
