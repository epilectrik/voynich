"""PHASE_821 CorA-XML reader shared by build821_ref.py and build821_ren.py. No work at import. Counts only.

read(path) returns the layout (pages -> columns -> lines, in document order), the token/comment stream in document
order, and for every diplomatic segment (ReF tok_dipl / ReN dipl) the index of the layout line that holds it.

CorA facts used here (ReF documentation II.2.9, III.1; ReN Transkriptionshandbuch ch. 2, 7, 9):
- a <token> is one modern word form; its diplomatic segments are the scribe's written units. Segments of one token
  on different layout lines are a line-end word split (ReF '(=)' unmarked / '=' scribal hyphen; ReN '#' / '-' / '=').
  Segments of one token on the same line were written apart by the scribe ('#' joins of the pre-editing).
- layoutinfo <line range="tA_dB..tC_dD"> covers diplomatic segments, in document order.
"""
import re
import xml.etree.ElementTree as ET


def header_dict(root):
    h = root.find('header')
    out = {}
    if h is None or not (h.text or '').strip():
        return out
    key = None
    for line in h.text.split('\n'):
        m = re.match(r'^([A-Za-z_\-]+)\s*:(.*)$', line)
        if m:
            key = m.group(1).strip()
            out[key] = m.group(2).strip()
        elif key:
            out[key] += '\n' + line
    return out


def _range(r):
    a, _, b = (r or '').partition('..')
    return a, (b or a)


def read(path, dipl_tag):
    """dipl_tag: 'tok_dipl' (ReF) or 'dipl' (ReN)."""
    root = ET.parse(path).getroot()
    hdr = header_dict(root)
    lay = root.find('layoutinfo')
    cols = {c.get('id'): c for c in lay.findall('column')}
    lines_by_id = {l.get('id'): l for l in lay.findall('line')}
    col_order = [c.get('id') for c in lay.findall('column')]
    line_order = [l.get('id') for l in lay.findall('line')]
    col_pos = {c: i for i, c in enumerate(col_order)}
    line_pos = {l: i for i, l in enumerate(line_order)}
    pages = []
    for p in lay.findall('page'):
        a, b = _range(p.get('range'))
        cids = col_order[col_pos[a]:col_pos[b] + 1]
        pcols = []
        for cid in cids:
            c = cols[cid]
            la, lb = _range(c.get('range'))
            pcols.append({'id': cid, 'name': c.get('name') or '',
                          'lines': line_order[line_pos[la]:line_pos[lb] + 1]})
        pages.append({'id': p.get('id'), 'no': p.get('no') or '', 'side': p.get('side') or '', 'cols': pcols})
    # stream of tokens and text-level comments, document order
    stream = []
    dipl_ids = []
    for el in root:
        if el.tag == 'token':
            ds = [{'id': d.get('id'), 'trans': d.get('trans') or '', 'utf': d.get('utf') or ''}
                  for d in el.findall(dipl_tag)]
            for d in ds:
                dipl_ids.append(d['id'])
            tt = el.find('.//token_type')
            stream.append({'kind': 'tok', 'id': el.get('id'), 'trans': el.get('trans') or '', 'dipls': ds,
                           'type': el.get('type') or '', 'ttype': tt.get('tag') if tt is not None else ''})
        elif el.tag == 'comment':
            stream.append({'kind': 'com', 'type': el.get('type') or '', 'text': (el.text or el.get('tag') or '').strip()})
    dpos = {d: i for i, d in enumerate(dipl_ids)}
    line_of = {}
    seq = []          # global line sequence: (page index, col index, line id, line name)
    for pi, pg in enumerate(pages):
        for ci, c in enumerate(pg['cols']):
            for lid in c['lines']:
                la, lb = _range(lines_by_id[lid].get('range'))
                li = len(seq)
                seq.append({'page': pi, 'col': ci, 'id': lid, 'name': lines_by_id[lid].get('name') or ''})
                if la in dpos and lb in dpos:
                    for k in range(dpos[la], dpos[lb] + 1):
                        line_of[dipl_ids[k]] = li
    unassigned = [d for d in dipl_ids if d not in line_of]
    shift = []
    st = root.find('shifttags')
    if st is not None:
        for e in st:
            a, b = _range(e.get('range'))
            shift.append((e.tag, a, b))
    return {'root': root, 'header': hdr, 'pages': pages, 'stream': stream, 'line_of': line_of, 'lines': seq,
            'unassigned': unassigned, 'shift': shift}


def token_ranges(stream, shift):
    """Map shifttag ranges over token ids to a per-token tag set."""
    order = [s['id'] for s in stream if s['kind'] == 'tok']
    pos = {t: i for i, t in enumerate(order)}
    tags = {}
    for tag, a, b in shift:
        if a not in pos or b not in pos:
            continue
        for k in range(pos[a], pos[b] + 1):
            tags.setdefault(order[k], set()).add(tag)
    return tags


def page_key(p):
    m = re.match(r'(\d+)', p['no'] or '')
    return (int(m.group(1)) if m else None, p['side'])


def next_page_key(k):
    n, side = k
    if n is None:
        return None
    if side == 'r':
        return (n, 'v')
    if side == 'v':
        return (n + 1, 'r')
    return (n + 1, '')          # pages numbered without a side (Seitenzählung)


def line_name_gaps(d):
    """Global line indices whose line number does not follow the previous line of the same column."""
    out = set()
    prev = None
    for li, ln in enumerate(d['lines']):
        m = re.match(r'(\d+)', ln['name'] or '')
        n = int(m.group(1)) if m else None
        if prev is not None and prev[0] == ln['page'] and prev[1] == ln['col'] and n is not None and \
                prev[2] is not None and n != prev[2] + 1:
            out.add(li)
        prev = (ln['page'], ln['col'], n)
    return out


def assemble(C, d, words, info, page_id, line_id):
    """Build common821 page records. words[li] = list of C.T; info[li] = dict with optional keys excluded,
    interrupted, interior_gap, opens, split (unlinked marked split at the line end), rejoined (a split word was
    placed on this line), zone (a text zone starts at this line). A zone start inside a CorA page opens a new page
    record (id + '~k', continues False)."""
    pages = []
    li = 0
    for pi, pg in enumerate(d['pages']):
        cur = None
        k = 0
        for c in pg['cols']:
            for _lid in c['lines']:
                inf = info.get(li, {})
                if cur is None or (inf.get('zone') and cur['lines']):
                    k += 1
                    pid = page_id(pg) if k == 1 else f'{page_id(pg)}~{k}'
                    cur = C.page(pid, [], not inf.get('zone'))
                    pages.append(cur)
                ln = C.make_line(line_id(pg, c, d['lines'][li]), words.get(li, []),
                                 excluded=inf.get('excluded'), interrupted=inf.get('interrupted', False),
                                 interior_gap=inf.get('interior_gap', False), split=inf.get('split', False),
                                 opens_unit=inf.get('opens', False))
                if inf.get('rejoined'):
                    ln['flags']['split_end'] = 'rejoined'
                cur['lines'].append(ln)
                li += 1
    assert li == len(d['lines'])
    return pages
