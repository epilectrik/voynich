"""Scout-only profile of the C14NL zip (KANTL, CC BY-SA 3.0). No statistic of the test.

Usage: python -I c14nl_profile.py <C14NL.zip> [n_examples]
For every XML text in the zip (read in memory, nothing extracted): counts <lb/> lines, tokens
(<w> elements if present, otherwise whitespace tokens of the body text), tokens whose element
spans an <lb/> (line-end split inside a word), split marks, <abbr> counts, place/date/hand
attributes. Prints totals, the token-count distribution and a few reconstructed lines.
"""
import re
import sys
import zipfile
from collections import Counter

TAG = re.compile(r'<[^>]+>')


def body_of(xml):
    i = xml.find('<body')
    j = xml.find('</body>')
    return xml[i:j] if i >= 0 else ''


def profile_text(name, xml):
    body = body_of(xml)
    n_lb = len(re.findall(r'<lb\b', body))
    has_w = '<w' in body
    # written layer: drop expansions held in attributes (abbr content is the written form)
    b = re.sub(r'<note\b.*?</note>', ' ', body, flags=re.S)
    if has_w:
        words = re.findall(r'<w\b[^>]*>(.*?)</w>', b, flags=re.S)
        n_tok = len(words)
        n_split = sum(1 for w in words if '<lb' in w)
    else:
        n_tok = None
        n_split = None
    # line reconstruction from the written layer
    t = re.sub(r'\s+', ' ', b)
    t = re.sub(r'<lb\b[^>]*/?>', '\n', t)
    t = re.sub(r'<pb\b[^>]*/?>', '\n<PB>\n', t)
    t = TAG.sub('', t)
    t = re.sub(r'[ \t\r]+', ' ', t)
    lines = [ln.strip() for ln in t.split('\n')]
    lines = [ln for ln in lines if ln and ln != '<PB>']
    ws_tok = sum(len(ln.split()) for ln in lines)
    n_abbr = len(re.findall(r'<abbr\b', body))
    hands = re.findall(r'<hand\w*\b[^>]*>', xml)[:2]
    date = re.findall(r'<origDate[^>]*>([^<]*)<', xml)[:1]
    place = re.findall(r'<origPlace[^>]*>([^<]*)<', xml)[:1]
    hyph_marks = sum(1 for ln in lines if ln.endswith(('-', '=', '¬')))
    return dict(name=name, lb=n_lb, lines=len(lines), tok=n_tok if n_tok is not None else ws_tok,
                has_w=has_w, split=n_split, abbr=n_abbr, hands=hands, date=date, place=place,
                hyph=hyph_marks, sample=lines[:4])


def main(path, n_ex=4):
    z = zipfile.ZipFile(path)
    res = []
    for info in z.infolist():
        if not info.filename.lower().endswith('.xml'):
            continue
        xml = z.read(info).decode('utf-8', errors='replace')
        res.append(profile_text(info.filename, xml))
    print('texts:', len(res))
    toks = sorted(r['tok'] for r in res)
    print('tokens total:', sum(toks), ' median per text:', toks[len(toks) // 2], ' max:', toks[-1])
    print('texts >= 1000 tokens:', sum(1 for x in toks if x >= 1000), ' >= 2000:', sum(1 for x in toks if x >= 2000))
    lines = sum(r['lines'] for r in res)
    print('lines total:', lines, ' mean tokens/line:', round(sum(toks) / max(lines, 1), 2))
    sp = [r for r in res if r['split'] is not None]
    if sp:
        print('texts with <w>:', len(sp), ' words spanning <lb/>:', sum(r['split'] for r in sp),
              ' per line:', round(sum(r['split'] for r in sp) / max(sum(r['lines'] for r in sp), 1), 3))
    print('lines ending in a hyphen-like mark (written layer):', sum(r['hyph'] for r in res))
    print('abbr elements:', sum(r['abbr'] for r in res))
    dirs = Counter(r['name'].split('/')[0] for r in res)
    print('folders:', dict(dirs))
    for r in res[:n_ex]:
        print('---', r['name'], 'lb', r['lb'], 'tok', r['tok'], 'split', r['split'], 'abbr', r['abbr'],
              r['date'], r['place'], r['hands'][:1])
        for ln in r['sample']:
            print('     |', ln[:110])


if __name__ == '__main__':
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 4)
