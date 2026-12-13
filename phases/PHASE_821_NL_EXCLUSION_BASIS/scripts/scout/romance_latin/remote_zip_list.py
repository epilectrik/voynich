"""List (and optionally extract one member of) a remote ZIP via HTTP Range requests, without downloading it.

Usage:
  python -I remote_zip_list.py <url> list [filter_substring] [max_lines]
  python -I remote_zip_list.py <url> get <member_name> <out_path>

Scouting only (PHASE_821). Reads the central directory (tail of the file) and, for 'get', one member
(stored or deflated). Never executes downloaded content. Supports ZIP64 end-of-central-directory.
"""
import struct
import sys
import urllib.request
import zlib

UA = {'User-Agent': 'scout-client/0.1'}


def http_range(url, start, end):
    req = urllib.request.Request(url, headers=dict(UA, Range=f'bytes={start}-{end}'))
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def total_size(url):
    req = urllib.request.Request(url, method='HEAD', headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return int(r.headers['Content-Length'])


def central_directory(url):
    size = total_size(url)
    tail_len = min(size, 1 << 20)
    tail = http_range(url, size - tail_len, size - 1)
    i = tail.rfind(b'PK\x05\x06')
    if i < 0:
        raise SystemExit('EOCD not found')
    _, _, _, _, n_tot, cd_size, cd_off, _ = struct.unpack('<IHHHHIIH', tail[i:i + 22])
    j = tail.rfind(b'PK\x06\x06')
    if j >= 0:  # ZIP64 EOCD record
        n_tot, cd_size, cd_off = struct.unpack('<QQQ', tail[j + 32:j + 56])
    cd = http_range(url, cd_off, cd_off + cd_size - 1)
    out, p = [], 0
    while p < len(cd) and cd[p:p + 4] == b'PK\x01\x02':
        (method, csize, usize, nlen, xlen, clen, lho) = (
            struct.unpack('<H', cd[p + 10:p + 12])[0], struct.unpack('<I', cd[p + 20:p + 24])[0],
            struct.unpack('<I', cd[p + 24:p + 28])[0], struct.unpack('<H', cd[p + 28:p + 30])[0],
            struct.unpack('<H', cd[p + 30:p + 32])[0], struct.unpack('<H', cd[p + 32:p + 34])[0],
            struct.unpack('<I', cd[p + 42:p + 46])[0])
        name = cd[p + 46:p + 46 + nlen].decode('utf-8', 'replace')
        extra = cd[p + 46 + nlen:p + 46 + nlen + xlen]
        if 0xFFFFFFFF in (csize, usize, lho):  # ZIP64 extra field
            q = 0
            while q + 4 <= len(extra):
                hid, hlen = struct.unpack('<HH', extra[q:q + 4])
                if hid == 1:
                    vals = list(struct.unpack('<' + 'Q' * (hlen // 8), extra[q + 4:q + 4 + (hlen // 8) * 8]))
                    if usize == 0xFFFFFFFF:
                        usize = vals.pop(0)
                    if csize == 0xFFFFFFFF:
                        csize = vals.pop(0)
                    if lho == 0xFFFFFFFF:
                        lho = vals.pop(0)
                q += 4 + hlen
        out.append((name, method, csize, usize, lho))
        p += 46 + nlen + xlen + clen
    return out


def main():
    url, cmd = sys.argv[1], sys.argv[2]
    entries = central_directory(url)
    if cmd == 'list':
        flt = sys.argv[3] if len(sys.argv) > 3 else ''
        mx = int(sys.argv[4]) if len(sys.argv) > 4 else 200
        sel = [e for e in entries if flt in e[0]]
        print(f'{len(entries)} entries; {len(sel)} match {flt!r}')
        for e in sel[:mx]:
            print(f'{e[3]:>12} {e[0]}')
    elif cmd == 'get':
        member, out_path = sys.argv[3], sys.argv[4]
        e = next(x for x in entries if x[0] == member)
        name, method, csize, usize, lho = e
        if csize > 50 * 1024 * 1024:
            raise SystemExit('member too large for scouting')
        hdr = http_range(url, lho, lho + 29)
        nlen, xlen = struct.unpack('<HH', hdr[26:30])
        data = http_range(url, lho + 30 + nlen + xlen, lho + 30 + nlen + xlen + csize - 1)
        if method == 8:
            data = zlib.decompress(data, -15)
        elif method != 0:
            raise SystemExit(f'unsupported method {method}')
        with open(out_path, 'wb') as fh:
            fh.write(data)
        print('wrote', out_path, len(data), 'bytes')


if __name__ == '__main__':
    main()
