"""Scout-only profile of a LAEME TEI XML file: are <lb/> manuscript lines, how are line-end word
splits and abbreviations encoded? No statistic of the test is computed.

Usage: python -I laeme_line_profile.py <file.xml>
Streams the <body>: counts <w> per <lb/>-delimited line, <w> elements that contain an <lb/>
(split words), <w> with <abbr>/<am>/<ex>, and prints a few reconstructed lines in two layers:
written (am kept as '~', ex dropped) and expanded.
"""
import re
import sys
import xml.etree.ElementTree as ET

NS = {'tei': 'http://www.tei-c.org/ns/1.0'}
T = '{http://www.tei-c.org/ns/1.0}'


def text_layers(el):
    """Return (written, expanded) strings of an element; am -> '~' in written, ex only in expanded."""
    written, expanded = [], []
    has_lb = False

    def walk(e):
        nonlocal has_lb
        tag = e.tag.replace(T, '')
        if tag == 'lb':
            has_lb = True
            written.append('|')
            expanded.append('|')
        elif tag == 'note':
            pass
        elif tag == 'am':
            written.append('~')
        elif tag == 'ex':
            expanded.append(''.join(e.itertext()))
        else:
            if e.text:
                written.append(e.text)
                expanded.append(e.text)
            for c in e:
                walk(c)
                if c.tail:
                    written.append(c.tail)
                    expanded.append(c.tail)
            return
        if e.tail is not None and False:
            pass

    walk(el)
    return ''.join(written).strip(), ''.join(expanded).strip(), has_lb


def main(path):
    tree = ET.parse(path)
    body = tree.getroot().find('.//tei:body', NS)
    lines, cur = [], []
    n_w = n_split = n_abbr = 0
    split_examples = []
    loci = []
    for el in body.iter():
        tag = el.tag.replace(T, '')
        if tag == 'locus':
            loci.append((el.text or '').strip())
        if tag == 'lb' and el is not None:
            # count only lb that are direct children of ab/body (not inside w)
            pass
    ab = body.find('tei:ab', NS)
    for el in list(ab):
        tag = el.tag.replace(T, '')
        if tag == 'lb':
            lines.append(cur)
            cur = []
        elif tag == 'locus':
            lines.append(cur)
            cur = ['<' + (el.text or '').strip() + '>']
        elif tag == 'w':
            w, x, has_lb = text_layers(el)
            n_w += 1
            if has_lb:
                n_split += 1
                if len(split_examples) < 8:
                    split_examples.append((w, x))
                lines.append(cur + [w.split('|')[0] + '|'])
                cur = [w.split('|')[-1]]
                continue
            if '~' in w:
                n_abbr += 1
            cur.append(w)
        elif tag == 'pc':
            if el.text:
                cur.append(el.text)
    lines.append(cur)
    lines = [ln for ln in lines if ln]
    nw = [sum(1 for t in ln if not t.startswith('<') and re.search(r'\w', t)) for ln in lines]
    print(path)
    print(f'  words={n_w} lb-lines={len(lines)} mean_words_per_line={sum(nw) / max(len(nw), 1):.2f}')
    print(f'  words containing <lb/> (line-end splits)={n_split} ({n_split / max(len(lines), 1):.3f} per line)')
    print(f'  words with abbreviation mark={n_abbr} ({n_abbr / max(n_w, 1):.3f})')
    print('  loci (first 5):', loci[:5])
    print('  split examples (written | expanded):', split_examples)
    for ln in lines[1:9]:
        print('   ', ' '.join(ln)[:120])


if __name__ == '__main__':
    main(sys.argv[1])
