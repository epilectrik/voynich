"""PHASE_800 inventory: Pliny NH (G&B zip) book boundaries and paragraph structure of books 20-27."""
import re
import statistics
import zipfile

W = re.compile(r"[^\W\d_]+", re.UNICODE)
z = zipfile.ZipFile('external/gaskell-bowern/data/meaningful.zip')
name = [n for n in z.namelist() if "Latin - Technical - Pliny" in n][0]
t = z.read(name).decode('utf-8').replace('\r\n', '\n')
heads = [(m.start(), m.group(1)) for m in re.finditer(r"^\s*liber ([xvil]+)\s*$", t, re.M)]
print('liber headings:', [(h, p) for p, h in heads])
roman = {'i': 1, 'v': 5, 'x': 10, 'l': 50}


def r2i(s):
    v = 0
    for i, c in enumerate(s):
        n = roman[c]
        v += -n if i + 1 < len(s) and roman[s[i + 1]] > n else n
    return v


for i, (p, h) in enumerate(heads):
    e = heads[i + 1][0] if i + 1 < len(heads) else len(t)
    body = t[p:e]
    paras = [b for b in re.split(r"\n\s*\n", body) if W.findall(b)][1:]
    sizes = [len(W.findall(b)) for b in paras]
    n = r2i(h)
    flag = ' <-- herbal/materia medica' if 20 <= n <= 27 else ''
    print(f"liber {h:>6} ({n:>2}) tokens={len(W.findall(body)):>6} paras={len(paras):>4} median_para={statistics.median(sizes) if sizes else 0}{flag}")
    if n == 27:
        for b in paras[:8]:
            print('   B27 PARA:', ' '.join(b.split())[:150])
    if n == 20:
        for b in paras[:5]:
            print('   B20 PARA:', ' '.join(b.split())[:150])
