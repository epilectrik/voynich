# PHASE_787 — What trace does the line-start avoidance leave?

**Status:** COMPLETE (bookkeeping done in v7.47, 2026-11-30). Registered as C2102 (Tier 2). A lean-expert check of
the registry wording against the locked results was run before registration; where the row and this record
differ in wording, the row carries the corrected scope.

**Question.** PHASE_786 found that consecutive lines avoid the same first glyph. By what means do the starts come to
differ: a line break moved by a word, a glyph prefixed to a word that begins like the line above, like words whose
first glyph differs, or different first words?

**Lock.** Tag `phase787-lock` (6e8955c2). Pre-registration v3 after a lean-expert design audit (9 edits), a
confirmation pass (6 edits) and a full calibration after each. ZL confirmatory, H descriptive.

## Results (locked rules)

| Test | Currier A | Currier B |
|---|---|---|
| **Early break** (the avoided start sits second in the lower line) | NOT DETECTED: share −0.03 (95% −0.21 to +0.15); at most about 13% of the avoidance | NOT DETECTED: share +0.16 (−0.07 to +0.40); at most about 42% |
| **Prefixed start** (glyph + something beginning like the neighbour) | NOT DETECTED: 273 pairs against 265.3 ± 4.7, p 0.065 | NOT DETECTED: 127 against 127.6, p 0.63 |
| **K** (likeness beneath the first glyph, one line apart minus two) | nothing detected: z +0.12, p 0.92 | **ALIKE UNDERNEATH THE FIRST GLYPH**: z +2.61, p 0.0088 |

- **K in B.** Mean kin of first words one line apart 0.297, two apart 0.285; the difference is +0.012 against a null
  of −0.008 ± 0.007. The third-word guard does not fire (z −0.15, p 0.88), so the likeness is at the first word, not
  a general likeness of adjacent lines. On the H track the same test gives z +2.15, p 0.03. The effect is small and
  sits just inside the 0.01 line.
- **Two-word channel (Q3, reported, not judged).** A: share −0.06 (−0.22 to +0.11). B: −0.17 (−0.48 to +0.09).
- **Squeeze (Q1, descriptive, no baseline for line-final words).** Lines with a line below: −7.9 lines in A (95%
  −35 to +21), −8.6 in B (−34 to +17), against deficits of 89 and 75. Paragraph-last lines in B: +13.2 (+2 to +25),
  which cannot be squeezing.
- **H track:** the same pattern throughout (early-break shares −0.05 and +0.16; nesting p 0.14 and 0.63).

## Bounds from the calibration
- Early break: the share is calibrated against f, the fraction of the avoidance made by early breaks, with the rest
  made by exchanging lines or replacing the first word. The upper bounds above are in those terms.
- K: a likeness planted on a tenth of the lines is caught at least 36 times in 40. **Unlikeness is not bounded** (on
  four lines in ten, 29 and 27 of 40), so a K at its null says little against "different first words".
- Prefixed start: caught at least 36 times in 40 when planted on a fifth of the lines; a tenth is not bounded.

## Reading
- **Currier A,** where the avoidance is strongest, shows none of the traces looked for. It is not made by moving line
  breaks (at most about an eighth of it), nor by prefixing a glyph on a fifth of the lines or more, nor by like words
  with a changed first glyph on a tenth of the lines or more. What is left is that the first words differ as words,
  which this design cannot confirm because unlikeness is not bounded.
- **Currier B** shows one trace: first words on neighbouring lines are a little more alike beneath their first glyph
  than first words with the same starts elsewhere in the paragraph. Early breaks are not detected but are bounded only
  at about 42%.
- The PHASE_786 reading stands and is sharpened: the avoidance is not an effect of where lines were broken, at least
  in A. The words that begin the lines differ.

These are statements about how line starts are arranged. None says what the text means.

## Not excluded
- Early breaks making up to about 13% (A) or 42% (B) of the avoidance; a squeeze of any size (no valid baseline).
- A prefixed start on fewer than a fifth of the lines (A's count is above its null at p 0.065).
- Different first words, in either language.

## Files
- `PRE_REGISTRATION.md` — design, calibration tables, both audit records.
- `scripts/ls787.py`, `cal787.py`, `run787.py`; `scripts/audit/` (audit scripts).
- `results/phase787_log.txt`, `phase787_results.json`, `phase787_stdout.txt`, `cal787.json`, `cal787_log.txt`.
