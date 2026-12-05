"""PHASE_800 corpus feasibility probe (lightweight; no Voynich data).

Splits a plain-text comparison text into ENTRIES at lines matching a heading regex,
optionally into SUB-ENTRIES at blank lines (or a second regex) inside each entry,
and reports: entry count, word tokens (letters only), median / IQR tokens per entry,
sub-entry counts, and the first N entry openings as evidence.

Run with python -I when the input is an untrusted download, e.g.
  python -I phases/PHASE_800_ENTRY_ORGANIZATION_GENRE/scripts/entry_probe.py FILE --pattern "^CAP" [--show 3]

Options:
  --pattern REGEX      a line matching this (re.search, after strip) starts a new entry (required)
  --sub REGEX          a line matching this starts a sub-entry inside an entry (default: blank-line blocks)
  --start REGEX        ignore everything before the first line matching this
  --end REGEX          ignore everything from the first line (after start) matching this
  --skip REGEX         drop lines matching this (running heads, page markers, apparatus)
  --encoding ENC       default utf-8 (errors replaced)
  --show N             print N entry openings (default 3), spread across the text
  --min-tokens K       entries with < K tokens are counted separately as 'stubs' (default 0 = none)
  --json               print a JSON summary line at the end
  --isolated           a heading line must also be preceded AND followed by a blank line (skipped lines ignored)
"""
import argparse
import json
import re
import statistics
import sys

WORD = re.compile(r"[^\W\d_]+", re.UNICODE)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--pattern", required=True)
    ap.add_argument("--sub", default=None)
    ap.add_argument("--start", default=None)
    ap.add_argument("--end", default=None)
    ap.add_argument("--skip", default=None)
    ap.add_argument("--encoding", default="utf-8")
    ap.add_argument("--show", type=int, default=3)
    ap.add_argument("--min-tokens", type=int, default=0)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--isolated", action="store_true")
    a = ap.parse_args()

    with open(a.file, encoding=a.encoding, errors="replace") as fh:
        lines = fh.read().splitlines()

    pat = re.compile(a.pattern)
    sub = re.compile(a.sub) if a.sub else None
    skip = re.compile(a.skip) if a.skip else None
    if a.start:
        s = re.compile(a.start)
        for i, ln in enumerate(lines):
            if s.search(ln):
                lines = lines[i:]
                break
    if a.end:
        e = re.compile(a.end)
        for i, ln in enumerate(lines[1:], 1):
            if e.search(ln):
                lines = lines[:i]
                break

    if skip:
        lines = [ln for ln in lines if not skip.search(ln)]
    iso_ok = set(range(len(lines)))
    if a.isolated:
        iso_ok = set(i for i in range(len(lines))
                     if (i == 0 or not lines[i - 1].strip()) and (i == len(lines) - 1 or not lines[i + 1].strip()))
    pre_tokens = 0
    entries = []  # list of dict(head, subs=[list of token lists])
    cur = None
    blank_run = True
    for li, ln in enumerate(lines):
        st = ln.strip()
        if st and li in iso_ok and pat.search(st):
            cur = {"head": st[:120], "subs": [[]]}
            entries.append(cur)
            blank_run = False
            toks = WORD.findall(st)
            cur["subs"][-1].extend(toks)
            continue
        toks = WORD.findall(st)
        if cur is None:
            pre_tokens += len(toks)
            continue
        if sub is not None:
            if st and sub.search(st) and cur["subs"][-1]:
                cur["subs"].append([])
        else:
            if not st:
                blank_run = True
                continue
            if blank_run and cur["subs"][-1]:
                cur["subs"].append([])
            blank_run = False
        cur["subs"][-1].extend(toks)

    sizes = [sum(len(s) for s in e["subs"]) for e in entries]
    nsubs = [len([s for s in e["subs"] if s]) for e in entries]
    stubs = sum(1 for n in sizes if n < a.min_tokens) if a.min_tokens else 0
    tot = sum(sizes)
    out = {
        "file": a.file,
        "entries": len(entries),
        "tokens_in_entries": tot,
        "tokens_before_first_entry": pre_tokens,
        "median_tokens_per_entry": statistics.median(sizes) if sizes else None,
        "q1_q3": (statistics.quantiles(sizes, n=4)[0], statistics.quantiles(sizes, n=4)[2]) if len(sizes) > 3 else None,
        "min_max": (min(sizes), max(sizes)) if sizes else None,
        "stubs_lt_min": stubs,
        "median_subentries_per_entry": statistics.median(nsubs) if nsubs else None,
        "share_entries_with_2plus_subs": round(sum(1 for n in nsubs if n >= 2) / len(nsubs), 3) if nsubs else None,
    }
    for k, v in out.items():
        print(f"{k}: {v}")
    if entries and a.show:
        idx = sorted(set([0, len(entries) // 2, len(entries) - 1] + list(range(1, a.show - 2))))[: max(a.show, 3)]
        print("--- sample openings ---")
        for i in idx:
            first = " ".join(entries[i]["subs"][0][:25])
            print(f"[{i}] HEAD: {entries[i]['head']!r} | {sizes[i]} tok, {nsubs[i]} sub | {first}")
    if a.json:
        print(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    sys.exit(main())
