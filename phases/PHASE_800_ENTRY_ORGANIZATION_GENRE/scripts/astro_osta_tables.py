"""PHASE_800 astro: read the OSTA metadata xlsx (nested in the untrusted zip) with regex only and print
rows whose text matches a keyword regex. Rows are rebuilt from sheet1 cell references and sharedStrings.
Usage: python -I astro_osta_tables.py OSTA.zip tabla-obras.xlsx "REGEX"
"""
import io
import re
import sys
import zipfile
import html


def main():
    outer = zipfile.ZipFile(sys.argv[1])
    member = [n for n in outer.namelist() if n.endswith(sys.argv[2])][0]
    inner = zipfile.ZipFile(io.BytesIO(outer.read(member)))
    ss_xml = inner.read("xl/sharedStrings.xml").decode("utf-8")
    strings = []
    for si in re.findall(r"<si>(.*?)</si>", ss_xml, re.S):
        strings.append(html.unescape("".join(re.findall(r"<t[^>]*>(.*?)</t>", si, re.S))))
    sheet = inner.read("xl/worksheets/sheet1.xml").decode("utf-8")
    rx = re.compile(sys.argv[3], re.I)
    rows = re.findall(r"<row[^>]*>(.*?)</row>", sheet, re.S)
    header = None
    for r in rows:
        cells = []
        for attrs, body in re.findall(r"<c ([^>]*?)(?:/>|>(.*?)</c>)", r, re.S):
            v = re.search(r"<v>(.*?)</v>", body or "", re.S)
            val = v.group(1) if v else ""
            if 't="s"' in attrs and val:
                val = strings[int(val)]
            else:
                isv = re.search(r"<t[^>]*>(.*?)</t>", body or "", re.S)
                if isv:
                    val = isv.group(1)
            cells.append(val.replace("\n", " ")[:160])
        if header is None:
            header = cells
            print(" | ".join(header))
            continue
        line = " | ".join(cells)
        if rx.search(line):
            print(line)


if __name__ == "__main__":
    main()
