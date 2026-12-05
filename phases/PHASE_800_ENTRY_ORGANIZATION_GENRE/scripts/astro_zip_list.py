"""PHASE_800 astro: list or safely extract members of an untrusted zip (no zip-slip; nothing executed).

Usage:
  python -I astro_zip_list.py ZIP list [REGEX]            # list members (name, size) matching REGEX
  python -I astro_zip_list.py ZIP extract REGEX OUTDIR    # extract matching members, flattened to basenames
  python -I astro_zip_list.py ZIP read MEMBER [N]         # print the first N chars (default 3000) of a member
"""
import os
import re
import sys
import zipfile


def main():
    zp, mode = sys.argv[1], sys.argv[2]
    z = zipfile.ZipFile(zp)
    if mode == "list":
        rx = re.compile(sys.argv[3], re.I) if len(sys.argv) > 3 else None
        for i in z.infolist():
            if rx is None or rx.search(i.filename):
                print(f"{i.file_size}\t{i.filename}")
    elif mode == "extract":
        rx = re.compile(sys.argv[3], re.I)
        out = sys.argv[4]
        os.makedirs(out, exist_ok=True)
        n = 0
        for i in z.infolist():
            if i.is_dir() or not rx.search(i.filename):
                continue
            base = re.sub(r"[^A-Za-z0-9._-]", "_", os.path.basename(i.filename))
            if not base or base.startswith("."):
                continue
            with z.open(i) as src, open(os.path.join(out, base), "wb") as dst:
                dst.write(src.read())
            n += 1
        print(f"extracted {n} files to {out}")
    elif mode == "read":
        n = int(sys.argv[4]) if len(sys.argv) > 4 else 3000
        data = z.read(sys.argv[3])
        sys.stdout.buffer.write(data[:n])
        print()


if __name__ == "__main__":
    main()
