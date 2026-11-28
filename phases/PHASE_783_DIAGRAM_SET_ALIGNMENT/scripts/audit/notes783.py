"""Print the transcriber's '#' note lines for the tested folios, with quoted strings and anything inside <...> masked,
and any token with typical EVA bigrams masked, so that no word form is shown."""
import re
ZL = r'C:\git\epilectrik\voynich\data\transcriptions\reference\ZL_official.txt'
FOLIOS = ['f67r1', 'f67r2', 'f67v1', 'f67v2', 'f68v1', 'f68v2', 'f68r3', 'f68v3']
EVA = re.compile(r'(qo|aiin|ain|dy|ee|ckh|cth|cph|cfh|ol\b|ok|ot|chd|shd|^[a-z]*y$)')
cur = None
lines = open(ZL, encoding='utf-8', errors='replace').read().splitlines()
for raw in lines:
    m = re.match(r'^<(f\w+)>', raw)
    if m:
        cur = m.group(1)
        continue
    m = re.match(r'^<(f\w+)\.', raw)
    if m:
        cur = m.group(1)
        continue
    if cur in FOLIOS and raw.startswith('#'):
        t = re.sub(r"'[^']*'", "'<Q>'", raw)
        t = re.sub(r'"[^"]*"', '"<Q>"', t)
        t = re.sub(r'<[^>]*>', '<T>', t)
        out = []
        for w in t.split():
            core = re.sub(r'[^a-z]', '', w)
            out.append('<W>' if core and EVA.search(core) and w.islower() and len(core) > 2 else w)
        print(f'{cur}: ' + ' '.join(out))
