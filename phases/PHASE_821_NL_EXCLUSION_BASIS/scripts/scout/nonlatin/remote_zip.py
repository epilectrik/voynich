"""Read selected members of a remote zip via HTTP range requests (no full download).
Untrusted data; run with python -I. Writes chosen members (by suffix filter) to OUTDIR.
Usage: python -I remote_zip.py URL OUTDIR SUFFIX [MAX_MEMBERS]
       python -I remote_zip.py URL - list          (just list members)
Uses curl (subprocess) for ranged GETs; only the central directory and chosen members are fetched.
"""
import io
import os
import struct
import subprocess
import sys
import zlib


def get_range(url, start, end):
    out = subprocess.run(["curl", "-s", "-L", "--max-time", "120", "-r", f"{start}-{end}", url],
                         capture_output=True, check=True).stdout
    return out


def get_size(url):
    hdr = subprocess.run(["curl", "-s", "-L", "-I", "--max-time", "60", url], capture_output=True).stdout.decode("latin-1")
    size = None
    for line in hdr.splitlines():
        if line.lower().startswith("content-length:"):
            size = int(line.split(":")[1].strip())
    return size


def main():
    url, outdir, suffix = sys.argv[1], sys.argv[2], sys.argv[3]
    maxm = int(sys.argv[4]) if len(sys.argv) > 4 else 10 ** 9
    size = get_size(url)
    tail = get_range(url, size - 65536, size - 1)
    i = tail.rfind(b"PK\x05\x06")
    cd_size, cd_off = struct.unpack("<II", tail[i + 12:i + 20])
    cd = get_range(url, cd_off, cd_off + cd_size - 1)
    members = []
    p = 0
    while p < len(cd) and cd[p:p + 4] == b"PK\x01\x02":
        (comp, _, _, _, csize, usize, nlen, elen, clen) = struct.unpack("<HHHIIIHHH", cd[p + 10:p + 34])
        lho = struct.unpack("<I", cd[p + 42:p + 46])[0]
        name = cd[p + 46:p + 46 + nlen].decode("utf-8", "replace")
        members.append((name, comp, csize, usize, lho))
        p += 46 + nlen + elen + clen
    if suffix == "list":
        for m in members:
            print(m[0], m[3])
        print(len(members), "members")
        return
    os.makedirs(outdir, exist_ok=True)
    n = 0
    for name, comp, csize, usize, lho in members:
        if not name.endswith(suffix) or n >= maxm:
            continue
        hdr = get_range(url, lho, lho + 29)
        nlen, elen = struct.unpack("<HH", hdr[26:30])
        start = lho + 30 + nlen + elen
        data = get_range(url, start, start + csize - 1)
        if comp == 8:
            data = zlib.decompress(data, -15)
        safe = name.replace("/", "__").replace("\\", "__")
        with open(os.path.join(outdir, safe), "wb") as fh:
            fh.write(data)
        n += 1
    print("wrote", n, "members to", outdir)


main()
