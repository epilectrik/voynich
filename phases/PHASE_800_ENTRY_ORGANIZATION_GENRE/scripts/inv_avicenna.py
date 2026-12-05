"""PHASE_800 inventory: Avicenna Canon (Arabic, G&B zip) book boundaries and Book II (simples) entry structure."""
import re
import statistics
import zipfile

W = re.compile(r"[^\W\d_]+", re.UNICODE)
z = zipfile.ZipFile('external/gaskell-bowern/data/meaningful.zip')
name = [n for n in z.namelist() if 'Avicenna' in n][0]
t = z.read(name).decode('utf-8').replace('\r\n', '\n')
books = [(m.start(), m.group(0).strip()) for m in re.finditer(r"^\s*الكتاب\s+ال\S+\s*$", t, re.M)]
print('book headings:', len(books))
for i, (p, h) in enumerate(books):
    e = books[i + 1][0] if i + 1 < len(books) else len(t)
    print(f"  {p:>8} {h}  tokens={len(W.findall(t[p:e]))}")
# rubric words typical of Book II simples entries
for rub in ['الماهية', 'الاختيار', 'الطبع', 'الخواص', 'الأفعال والخواص', 'الفصل', 'فصل في', 'الفن', 'المقالة', 'التعليم']:
    print(rub, len(re.findall(r"(?:^|\n)\s*" + rub, t)))
# show a window of book II
if len(books) > 1:
    p = books[1][0]
    print('--- book II window ---')
    print(t[p:p + 1500])
    mid = p + (books[2][0] - p) // 2 if len(books) > 2 else p + 200000
    print('--- book II middle ---')
    print(t[mid:mid + 1500])
