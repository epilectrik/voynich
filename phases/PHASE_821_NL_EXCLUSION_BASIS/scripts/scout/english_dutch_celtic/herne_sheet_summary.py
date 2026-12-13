"""Scout-only: summarise the Herne (Zenodo 10005366) spreadsheets without openpyxl.

Usage: python -I herne_sheet_summary.py <spreadsheets.zip>
Prints the per-codex summary table (silent_voices_summary.xlsx) and, from codex_info.xlsx, the
distinct (codex, scribe, date, transcription status) combinations with page counts.
"""
import io
import re
import sys
import zipfile
from collections import Counter


def read_sheet(xbytes, sheet='xl/worksheets/sheet1.xml'):
    x = zipfile.ZipFile(io.BytesIO(xbytes))
    strings = []
    if 'xl/sharedStrings.xml' in x.namelist():
        ss = x.read('xl/sharedStrings.xml').decode('utf-8')
        for si in re.findall(r'<si>(.*?)</si>', ss, flags=re.S):
            strings.append(''.join(re.findall(r'<t[^>]*>(.*?)</t>', si, flags=re.S)))
    xml = x.read(sheet).decode('utf-8')
    rows = []
    for r in re.findall(r'<row[^>]*>(.*?)</row>', xml, flags=re.S):
        row = {}
        for c in re.finditer(r'<c r="([A-Z]+)\d+"([^>]*?)(?:/>|>(.*?)</c>)', r, flags=re.S):
            col, attrs, inner = c.group(1), c.group(2), c.group(3) or ''
            v = re.search(r'<v>(.*?)</v>', inner, flags=re.S)
            isv = re.search(r'<is>.*?<t[^>]*>(.*?)</t>', inner, flags=re.S)
            val = None
            if 't="s"' in attrs and v:
                val = strings[int(v.group(1))]
            elif isv:
                val = isv.group(1)
            elif v:
                val = v.group(1)
            row[col] = val
        rows.append(row)
    return rows


def main(path):
    z = zipfile.ZipFile(path)
    summ = read_sheet(z.read('spreadsheets/silent_voices_summary.xlsx'))
    for r in summ:
        print(' | '.join(str(r.get(k, '')) for k in sorted(r, key=lambda s: (len(s), s))))
    print()
    ci = zipfile.ZipFile(io.BytesIO(z.read('spreadsheets/codex_info.xlsx')))
    sheets = sorted(n for n in ci.namelist() if re.match(r'xl/worksheets/sheet\d+\.xml$', n))
    for sh in sheets:
        rows = read_sheet(z.read('spreadsheets/codex_info.xlsx'), sh)
        if not rows:
            continue
        header = rows[0]
        cols = {v: k for k, v in header.items() if v}
        if 'scribe' not in cols:
            continue
        cnt = Counter()
        for r in rows[1:]:
            if r.get(cols.get('language')) != 'Middle Dutch':
                continue
            cnt[(r.get(cols['codex_sig']), r.get(cols['scribe']), r.get(cols.get('date')),
                 r.get(cols.get('transcription')))] += 1
        print('sheet', sh, 'columns:', list(cols)[:20])
        for k, v in sorted(cnt.items(), key=lambda kv: (str(kv[0][0]), -kv[1])):
            print('  ', k, v)


if __name__ == '__main__':
    main(sys.argv[1])
