"""Locus structure (id, marker+type, clock position, word count) for chosen pages. No word forms printed."""
import re, sys
src = sys.argv[1]; pages = set(sys.argv[2].split(','))
for line in open(src, encoding='utf-8', errors='replace'):
    line = line.rstrip('\n')
    m = re.match(r'^<(f\d+[rv]\d?)\.(\w+),([@+&=*~])(\w+)>\s+(.*)$', line)
    if not m or m.group(1) not in pages:
        if line.startswith('#') and getattr(sys, '_cur', None) in pages and line.strip('# '):
            print('   ', line[:110])
        mm = re.match(r'^<(f\d+[rv]\d?)>', line)
        if mm:
            sys._cur = mm.group(1)
            if sys._cur in pages:
                print('==', sys._cur)
        continue
    body = m.group(5)
    clocks = re.findall(r'<!(\d\d:\d\d)>', body)
    other = [c for c in re.findall(r'<!([^>]*)>', body) if not re.fullmatch(r'\d\d:\d\d', c)]
    text = re.sub(r'<[^>]*>', '', body)
    nw = len([w for w in text.split('.') if w.replace(',', '')])
    unread = '?' if re.search(r'[?*]|@\d+;', text) else ''
    print(f"{m.group(1)}.{m.group(2)} {m.group(3)}{m.group(4)} clock={','.join(clocks) or '-'} words={nw}{unread} {other if other else ''}")
