"""Pick a deterministic random sample of tree paths in a size range (untrusted data; python -I).
Usage: python -I pick_sample.py TREE_JSON MIN_BYTES MAX_BYTES K SEED
"""
import json
import random
import sys

path, lo, hi, k, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
with open(path, encoding="utf-8") as fh:
    d = json.load(fh)
files = [e["path"] for e in d["tree"] if e["type"] == "blob" and e["path"].endswith(".xml")
         and lo <= e.get("size", 0) <= hi]
random.Random(seed).shuffle(files)
print(len(files), "in range")
for p in files[:k]:
    print(p)
