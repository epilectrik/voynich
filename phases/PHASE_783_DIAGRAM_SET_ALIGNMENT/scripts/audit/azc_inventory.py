"""Inventory of diagram loci on the AZC pages, from the ZL IVTFF source.
Prints transcriber notes and, per run of consecutive loci of one type, the
number of loci and words. Prints NO word forms (keeps label content unexposed)."""
import re, sys
src = sys.argv[1]
folio_re = re.compile(r'^<(f\d+[rv]\d?)>\s+<!(.*)>')
locus_re = re.compile(r'^<(f\d+[rv]\d?)\.(\d+),([@+&=*])(\w\w)>\s+(.*)$')
want_I = {'A', 'C', 'Z', 'S'} if len(sys.argv) < 3 else set(sys.argv[2])
cur = None; keep = False
runs = []  # (type, n_loci, n_words)
def flush():
    global runs
    for t, n, w in runs:
        print(f"    {t}: {n} loci, {w} words")
    runs = []
for line in open(src, encoding='utf-8', errors='replace'):
    line = line.rstrip('\n')
    m = folio_re.match(line)
    if m:
        flush()
        ill = re.search(r'\$I=(\w)', m.group(2))
        keep = bool(ill) and ill.group(1) in want_I
        cur = m.group(1)
        if keep:
            print(f"\n=== {cur}  {m.group(2).strip()}")
        continue
    if not keep:
        continue
    if line.startswith('#'):
        flush()
        if line.strip('# ').strip():
            print("  " + line[:230])
        continue
    m = locus_re.match(line)
    if m:
        typ = m.group(4); text = m.group(5)
        text = re.sub(r'<![^>]*>', '', text)
        text = re.sub(r'<[^>]*>', '', text)
        nw = len([w for w in re.split(r'[.,]', text) if w.strip()])
        new_unit = m.group(3) in '@*='
        if runs and runs[-1][0] == typ:
            t, n, w = runs[-1]
            runs[-1] = (t, n + 1, w + nw)
        else:
            runs.append((typ, 1, nw))
flush()
