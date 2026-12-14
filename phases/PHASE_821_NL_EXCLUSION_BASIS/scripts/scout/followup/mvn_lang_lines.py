"""PHASE_821 follow-up scouting: per-language line and token counts in an MVN TEI file whose
groups/texts carry xml:lang (e.g. the Serrure codex, KBR II 144). Counts only.

Usage: python -I mvn_lang_lines.py <file.xml>

A manuscript line (<lb/>) is assigned the inherited xml:lang of the element that contains it.
Tokens are whitespace tokens of the written layer (<expan> and <note> dropped, <ex> content dropped),
assigned to the language in force where the text node sits. Line-final hyphens ('-') are counted per
language as the split marker (Serrure writes the scribal hyphen as text).
"""
import sys
import xml.etree.ElementTree as ET
from collections import Counter

TEI = '{http://www.tei-c.org/ns/1.0}'
XL = '{http://www.w3.org/XML/1998/namespace}lang'
SKIP = {TEI + 'note', TEI + 'expan', TEI + 'teiHeader', TEI + 'ex'}


def main(path):
    root = ET.parse(path).getroot()
    lines = Counter()
    toks = Counter()
    hyph = Counter()
    state = {'buf': '', 'lang': None}
    out = []  # sequence of (lang, text) and ('LB', lang)

    def walk(el, lang):
        lang = el.get(XL, lang)
        if el.tag in SKIP:
            if el.tail:
                out.append((lang_parent[0], el.tail))
            return
        if el.tag == TEI + 'lb':
            out.append(('LB', lang))
        if el.text:
            out.append((lang, el.text))
        for ch in el:
            lang_parent[0] = lang
            walk(ch, lang)
            # tail of child belongs to this element's language
        if el.tail:
            out.append((lang_parent_of[el] if el in lang_parent_of else lang, el.tail))

    lang_parent = [None]
    lang_parent_of = {}
    # record each element's parent language for tails
    def mark(el, lang):
        lang2 = el.get(XL, lang)
        for ch in el:
            lang_parent_of[ch] = lang2
            mark(ch, lang2)
    mark(root, None)
    walk(root, None)
    # rebuild lines
    cur_lang = None
    cur = []
    seq = []
    for item in out:
        if item[0] == 'LB':
            seq.append((cur_lang, ''.join(cur)))
            cur = []
            cur_lang = item[1]
        else:
            cur.append(item[1])
    seq.append((cur_lang, ''.join(cur)))
    for lang, txt in seq[1:]:
        t = txt.split()
        if not t:
            continue
        lines[lang] += 1
        toks[lang] += len(t)
        if txt.rstrip().endswith('-'):
            hyph[lang] += 1
    print(path)
    for lang in sorted(lines, key=lambda k: -lines[k]):
        print(f'  lang={lang}: lines={lines[lang]} tokens={toks[lang]} line-final hyphen={hyph[lang]} '
              f'rate={hyph[lang] / max(lines[lang], 1):.4f}')


if __name__ == '__main__':
    main(sys.argv[1])
