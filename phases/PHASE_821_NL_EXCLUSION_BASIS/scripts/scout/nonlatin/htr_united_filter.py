"""Filter the HTR-United catalogue YAML for given ISO language codes / scripts, without a YAML library.
Untrusted data; run with python -I. Usage: python -I htr_united_filter.py CATALOGUE.yml code1,code2,...
Splits the file into entries at lines starting with '- ' and prints title, language, script, url,
licence and volume lines for entries whose language/script block mentions a requested code.
"""
import re
import sys

path, codes = sys.argv[1], set(sys.argv[2].split(","))
with open(path, encoding="utf-8") as fh:
    text = fh.read()
entries = re.split(r"\n(?=- )", text)
for e in entries:
    langs = re.findall(r"language:\s*\n((?:\s+- .*\n)+)", e + "\n")
    lang_codes = set()
    for block in langs:
        lang_codes |= set(x.strip() for x in re.findall(r"- (.*)", block))
    scripts = set(re.findall(r"iso:\s*(\w+)", e))
    if not (lang_codes & codes or scripts & codes):
        continue
    title = re.search(r"\n\s*title:\s*(.*)", "\n" + e)
    url = re.search(r"url:\s*(\S+)", e)
    lic = re.findall(r"name:\s*(CC[^\n]*|Public[^\n]*|ODbL[^\n]*|MIT[^\n]*|Etalab[^\n]*)", e)
    vol = re.findall(r"metric:\s*(\w+)\s*\n\s*count:\s*(\d+)|count:\s*(\d+)\s*\n\s*metric:\s*(\w+)", e)
    dates = re.findall(r"(notBefore|notAfter):\s*'?(-?\d+)", e)
    fmt = re.search(r"format:\s*(\S+)", e)
    print("==", title.group(1) if title else "?")
    print("   langs", sorted(lang_codes), "scripts", sorted(scripts), "dates", dates, "format", fmt.group(1) if fmt else None)
    print("   url", url.group(1) if url else None, "| lic", lic, "| vol", vol)
