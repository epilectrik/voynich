"""PHASE_800 inventory: Aberdeen Bestiary rubric-based entry estimate (local JSON; no Voynich data)."""
import json
import re
import statistics

d = json.load(open('sources/aberdeen_bestiary/aberdeen_pages.json', encoding='utf-8'))
raw = ' '.join(x.get('latin_raw', '') for x in d if x.get('latin_raw'))
# rubric = 'De xxx.' (optionally 2-4 words) standing between line-end marks, e.g. '\ De castore.\ '
rub = re.compile(r"(?:^|\\\s*|\.\s+)(De\s+[A-Za-z]+(?:\s+[A-Za-z]+){0,4}?)\.?\s*\\")
hits = list(rub.finditer(raw))
print('rubric-like hits:', len(hits))
print([h.group(1) for h in hits[:60]])
# titles field lists the entries per page; count 'De ' items in titles
titles = [x.get('title', '') for x in d]
tit_items = [t for x in titles for t in re.findall(r"De [a-z ]+?;", x)]
print('De-items in page titles:', len(tit_items))
# entry sizes from rubric positions on normalized text
W = re.compile(r"[^\W\d_]+")
pos = [h.start(1) for h in hits]
sizes = []
for i, p in enumerate(pos):
    e = pos[i + 1] if i + 1 < len(pos) else len(raw)
    seg = re.sub(r"\[[^\]]*\]", " ", raw[p:e]).replace('\\', ' ')
    sizes.append(len(W.findall(seg)))
print('tokens in entries:', sum(sizes), 'median:', statistics.median(sizes), 'quartiles:', statistics.quantiles(sizes, n=4), 'max:', max(sizes))
print('total n_words:', sum(x.get('n_words', 0) for x in d))
for h in hits[5:8]:
    print('OPENING:', raw[h.start(1):h.start(1) + 160].replace('\\', '/'))
