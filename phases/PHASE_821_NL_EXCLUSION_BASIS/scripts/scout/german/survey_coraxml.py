"""Scouting inventory of a CorA-XML corpus archive (ReM / ReF / ReN).
Per text: header metadata, token/line counts, line-end split counts, abbreviation-mark proxy.
No line-position statistic is computed.
Usage: python -I survey_coraxml.py corpus.(zip|tar.gz) out.tsv

Split counts:
  split_struct  = tokens whose first dipl part is the last dipl of a layout line and which have further dipl parts
                  (the token continues on the next line). Robust to ReM's unassigned second parts.
  split_marker  = tokens with several dipl parts whose first part carries a line-break marker:
                  ReM/ReF '(=)' (unmarked break) or '=' (scribal hyphen); ReN '#' (pre-edited join) or '-'/'=' (scribal).
"""
import sys, zipfile, tarfile, csv
import xml.etree.ElementTree as ET

ABBR_CHARS = set('ꝛꝯꝰꝫꝗꝙꝓꝑꝝ⁊ᷓᷠᷤᷦᷘ'
                 'ꝭ⸗¬ˢ̄̅͛᷑')

HDR = ['title', 'genre', 'reference', 'reference-secondary', 'medium', 'date', 'time', 'language', 'language-type',
       'language-region', 'language-area', 'library', 'library-shelfmark', 'topic', 'text-type', 'corpus', 'extent',
       'extract', 'notes-manuscript', 'text-author', 'text', 'extent-size', 'size', 'notes-transcription', 'place',
       'hands', 'scribe_or_printer', 'base_for_transcription', 'token', 'columns']
ALIAS = {'text_ReN': 'title', 'date_ReN': 'date', 'reference_secondary': 'reference-secondary',
         'notes_manuscript': 'notes-manuscript', 'notes_transcription': 'notes-transcription', 'author': 'text-author'}


def iter_members(path):
    if path.endswith('.zip'):
        z = zipfile.ZipFile(path)
        for n in sorted(n for n in z.namelist() if n.endswith('.xml')):
            yield n, z.read(n)
    else:
        with tarfile.open(path, 'r:*') as t:
            for m in t:
                if m.isfile() and m.name.endswith('.xml'):
                    yield m.name, t.extractfile(m).read()


def header_meta(h):
    meta = {k: '' for k in HDR}
    if h is None:
        return meta
    found = False
    for k in HDR:
        el = h.find(k)
        if el is not None:
            meta[k] = (el.text or '').strip(); found = True
    if not found and (h.text or '').strip():
        for line in (h.text or '').splitlines():
            k, sep, v = line.partition(':')
            k = ALIAS.get(k.strip(), k.strip())
            if sep and k in meta and not meta[k]:
                meta[k] = v.strip()
        meta['title'] = meta['title'] or meta['text']
    meta['notes-transcription'] = meta['notes-transcription'][:300]
    return meta


def main(path, out):
    rows = []
    for n, data in iter_members(path):
        try:
            root = ET.fromstring(data)
        except ET.ParseError as e:
            rows.append({'file': n, 'error': str(e)[:80]}); continue
        if root.tag != 'text':
            rows.append({'file': '/'.join(n.split('/')[-2:]), 'error': 'not CorA-XML (root=%s)' % root.tag}); continue
        meta = header_meta(root.find('header'))
        lay = root.find('layoutinfo')
        lines = lay.findall('line') if lay is not None else []
        npages = len(lay.findall('page')) if lay is not None else 0
        ncols = len(lay.findall('column')) if lay is not None else 0
        line_end_ids = set()
        for ln in lines:
            rng = ln.get('range') or ''
            a, _, b = rng.partition('..')
            line_end_ids.add(b or a)
        ntok = npunc = s_struct = s_marker = s_unmarked = s_marked = ndipl = nabbr = 0
        for tok in root.iter('token'):
            dipls = tok.findall('tok_dipl') or tok.findall('dipl')
            if tok.get('type') == 'punc':
                npunc += 1; continue
            ntok += 1
            ndipl += len(dipls)
            if len(dipls) > 1:
                ids = [d.get('id') for d in dipls]
                if any(i in line_end_ids for i in ids[:-1]):
                    s_struct += 1
                first = dipls[0].get('trans') or ''
                if first.endswith('(=)') or first.endswith('#'):
                    s_marker += 1; s_unmarked += 1
                elif first.endswith('=') or first.endswith('-') or first.endswith('⸗') or first.endswith('¬'):
                    s_marker += 1; s_marked += 1
            for d in dipls:
                u = d.get('utf') or ''
                if any(ch in ABBR_CHARS for ch in u):
                    nabbr += 1
        nl = len(lines)
        rows.append({'file': '/'.join(n.split('/')[-2:]), **meta, 'pages': npages, 'cols': ncols, 'lines': nl,
                     'tokens': ntok, 'punc': npunc, 'dipl': ndipl, 'split_struct': s_struct,
                     'split_marker': s_marker, 'split_unmarked': s_unmarked, 'split_marked': s_marked,
                     'dipl_with_abbr_sign': nabbr,
                     'tok_per_line': round(ntok / nl, 2) if nl else '',
                     'split_per_line': round(max(s_struct, s_marker) / nl, 3) if nl else ''})
    keys = []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    with open(out, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, keys, delimiter='\t'); w.writeheader(); w.writerows(rows)
    print(len(rows), 'texts ->', out)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
