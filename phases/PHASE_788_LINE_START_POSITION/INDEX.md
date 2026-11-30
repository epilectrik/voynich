# PHASE_788 — Does the line-start avoidance survive when line position in the paragraph is held fixed?

**Status:** COMPLETE (bookkeeping done in v7.47, 2026-11-30). Registered as C2103 and C2104 (Tier 2). A lean-expert check of
the registry wording against the locked results was run before registration; where the row and this record
differ in wording, the row carries the corrected scope.

**Question.** PHASE_786 measured the avoidance against shuffles of line order, which do not hold line position
fixed. A reading of the whole transcription suggested that the lines after a paragraph's head have start preferences
of their own. Is the avoidance that, in part or whole?

**Lock.** Tag `phase788-lock` (71bf1e5a). Pre-registration v2 after a lean-expert design audit (10 edits) and a full
re-calibration. ZL confirmatory, H descriptive. T, S, H and P were **not blind** (see the pre-registration).

## Results (locked rules)

| Test | Currier A | Currier B |
|---|---|---|
| **T** (starts permuted within section and position class) | **SURVIVES**: 58 pairs against 150.6 ± 11.0, ratio 0.39, z −8.4; eight classes 0.38 | **SURVIVES**: 139 against 208.1 ± 12.5, ratio 0.67, z −5.5; eight classes 0.66 |
| **S** (interior lines only, interior shuffled) | **PRESENT**: 25 of 458 pairs against 60.2, ratio 0.42 (0.27 to 0.60) | **PRESENT**: 55 of 568 against 92.4, ratio 0.60 (0.47 to 0.73) |
| **H** (share of the deficit against one marginal that position makes) | **LITTLE**: +0.05 (0.04 to 0.06); 4.9 of 93 lines | **LITTLE**: −0.03 (−0.06 to −0.01); −1.4 of 47 lines |
| **P** (line 2 against shuffles of line order) | own distribution, p 0.0002 | own distribution, p 0.0002 |
| **G** (line 2 against interior lines after the same glyph, t and k) | p 0.0050: not only because it follows a t or k line | p 0.0018 (t stratum only; k had one interior line) |

- PHASE_786 figure reproduced: 0.39 (A) and 0.65 (B) against shuffles of line order.
- F (start glyph by depth inside the interior): smallest p 0.15 (A) and 0.24 (B); no label.
- **Same-start pairs by kind, observed / expected from the position marginals.**
  A: line 2 to 3: 13 / 27.4; line 3 to interior: 6 / 21.5; interior to interior: 26 / 68.9; into the last line: 9 / 21.7.
  B: line 2 to 3: 29 / 38.0; line 3 to interior: 23 / 26.6; interior to interior: 63 / 86.8; into the last line: 16 / 24.6.
- **Line 2 and line 3, observed / expected under shuffles.**
  A line 2: d 68 / 40.2, q 12 / 32.4, sh 6 / 16.2, t 3 / 10.8. A line 3: q 58 / 32.5, t 19 / 10.8, s 7 / 15.3
  (p 0.0002, reported, not judged).
  B line 2: o 66 / 36.8, q 25 / 36.7, sh 4 / 11.6. B line 3: q 53 / 36.8, o 24 / 36.5 (p 0.012, not judged).
  Last line: A p 0.0024, B p 0.011 (not judged; this test fires up to 31 times in 200 under avoidance alone).
- **G counts, A.** After a k head, line 2 starts with d 21 times in 41; interior lines after k: 2 in 11. After a t
  head: d 14 in 45, against 7 in 55.  **B.** After a t head, line 2 starts with o 16 times in 62; interior lines
  after t: 3 in 56.
- **H track:** the same throughout (T 0.37 and 0.65; S 0.40 and 0.56; share +0.05 and −0.02; G p 0.008 and 0.004).

## Reading
- **The avoidance is not an effect of line position.** With every line's start permuted only among lines of the
  same section and the same position class, the deficit is as large as against plain shuffles, and the eight-class
  cut changes nothing. Among interior lines alone, with the paragraph's own mix kept, it is there in both
  languages at about the same strength. Position preferences of the manuscript's size produce a ratio of 0.98 to
  1.02 in the calibration; they account for about 5% of A's deficit and none of B's.
- **The paragraph does have an opening order, and it is a separate fact.** Line 2 starts with d far more than the
  paragraph's other lines in A (68 against 40) and with o in B (66 against 37); q is held back at line 2 and comes
  at line 3 in both. In A and B this is not only a matter of following a gallows line: interior lines that follow
  a t or k line do not show it.
- PHASE_786 and PHASE_787 stand as stated.

These are statements about how line starts are arranged. None says what the text means.

## Limits
- T, S, H and P were not blind. T's ratio was known in advance from PHASE_786 and the exploratory table; what the
  run adds is the null and its spread.
- G has low power (35 to 46% against position marginals of this size) and rests on 45 to 62 lines 2 and 11 to 56
  interior lines per stratum; in B only the t stratum could be used. Its statement is confined to lines 2 after t
  or k heads.
- Line 3 and the last line were not judged. Their tables are descriptive.
- T does not keep a paragraph's own mix of starts; that makes it conservative, and it fired regardless.

## Files
- `PRE_REGISTRATION.md` — design, calibration table, blinding record, audit record.
- `scripts/ls788.py`, `cal788.py`, `run788.py`; `scripts/audit/` (audit scripts).
- `results/phase788_log.txt`, `phase788_results.json`, `phase788_stdout.txt`, `cal788.json`, `cal788_log.txt`.
