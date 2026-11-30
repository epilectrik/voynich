# PHASE_783 — Same-count diagram label sets: cyclic alignment

**Status:** COMPLETE (bookkeeping done in v7.47, 2026-11-30). Registered as C2099 (Tier 2). A lean-expert check of
the registry wording against the locked results was run before registration; where the row and this record
differ in wording, the row carries the corrected scope.

**Question.** Do the 12-part diagrams (and the 8-part diagrams) of the f67–f68 foldouts carry the same forms in the
same cyclic order, under some rotation or reflection? (A route to an external anchor: closed sets of known count.)

**Lock.** Tag `phase783-lock` (f05466b4). Pre-registration v3 after a lean-expert design audit (14 edits) and a
confirmation pass (11 edits). ZL only.

## Verdicts (locked rule)
| Family | Sets | Confirmatory pairs | minP p | Fisher p | Verdict |
|---|---|---|---|---|---|
| K12 | A1–A6 (f67r1, f67r2 ×3, f67v1, f68v2) | 12 cross-page | 0.30 | 0.44 | **NOT DETECTED (bounded)** |
| K8 | B2–B5 (f67v2, f68v1, f68r3, f68v3) | 6 | 0.94 | 0.94 | **NOT DETECTED (unpowered)** |

- No pair is near a call. The best K12 pair (A1 + A2) has 2 matching positions of 12 (p 0.17); no pair has more
  than 2 identical forms at aligned positions.
- N0 and N2 (descriptive): minP 0.63 / 0.54 (K12), 0.45 / 0.08 (K8).
- The three within-page pairs of f67r2 (descriptive, partly unblinded): at most one one-unit-off match each.

## What the K12 result bounds (from the calibration; see PRE_REGISTRATION.md)
- One pair of 12-part diagrams sharing identically spelled forms at 6 or more of 12 positions (pairs without the
  sector texts A3), or 8 of 12 with moderate spelling variation (λ = 1): detected in at least 80% of planted cases.
- All six sets sharing one list at 6 of 12 positions (λ ≤ 1) or 8 of 12 (λ = 2).
- K8 bounds nothing short of a complete shared list.

## Not excluded
The same things labelled by different properties in different diagrams; names spelled with more variation than the
edit model or as unrelated spellings (C2092); names shorter than 3 glyph units or repeated within a set; sharing
below the bound; diagrams of different counts and the pages left out; relations within one page; readings other than
ZL's.

## Descriptive (no null; not a result)
The order-free totals are small too: each item's best match anywhere in the other set sums to 0–4.5 of a possible
12 (K12) and 0.5–4 of 8 (K8); four K12 pairs share no scoring form at all. The sets hardly share forms even ignoring
order. This has no null and is reported only as context for a follow-up.

## Files
- `PRE_REGISTRATION.md` — design, calibration table, audit record.
- `scripts/dia783.py`, `cal783.py`, `cal783_ext.py`, `run783.py`; `scripts/audit/` (inventory and audit scripts).
- `results/phase783_results.json`, `run_log.txt`; `cal783.json`, `cal783_ext.json`; `dryrun/`.

## Deviations
- One null cell (K8 drift_B) failed the calibration bar as written (2 / 300) and was re-measured at 2,000 fresh
  replicates (0 / 2,000) before the lock; recorded in the pre-registration.
- Maintainer flags: DATA/AZC_NOTATION_PROVENANCE §3 (the Ls loci on f67r2 are the 12 face labels, not the 8 star
  words) and §5 (ZL line 3246 belongs to f68v2, not "f70v2-ish"). Also `data/scans/hires/folio_to_page.json` maps
  f67–f68 to the wrong page images (pages 134–137 are f75; f67v is `page_121.jpeg`, f68v is `page_123.jpeg`).
