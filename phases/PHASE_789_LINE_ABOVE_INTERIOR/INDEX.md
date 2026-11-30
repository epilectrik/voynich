# PHASE_789 — Does the middle of a line react to the line above, and is the line-start avoidance made with ordinary words?

**Status:** COMPLETE (bookkeeping done in v7.47, 2026-11-30). Registered as C2105 (Tier 2). A lean-expert check of
the registry wording against the locked results was run before registration; where the row and this record
differ in wording, the row carries the corrected scope.

**Questions.** PHASE_786 to 788: a line's first glyph is chosen against the first glyph of the line above.
(V) Is the word overhead in the line above more or less often like the word below it than the rest of that line?
(X) Is the avoidance made with words that are ordinary as they stand, or by a glyph put in front of a word?

**Lock.** Tag `phase789-lock` (4a827a65). Pre-registration v2 after a lean-expert design audit (10 edits, among
them a replaced V statistic and a replaced X3 null) and a full re-calibration. ZL confirmatory, H descriptive.

## Results (locked rules)

| Test | Currier A | Currier B |
|---|---|---|
| **V** first glyph overhead | nothing: 632 against 605.1 within pairs, z +1.12, p 0.26 | nothing: 1,615 against 1,480.3, z +1.65, p 0.098 |
| **V** same word overhead | nothing: 41 against 43.9, z −0.26, p 0.79 | nothing: 117 against 104.5, z +0.87, p 0.39 |
| **V** same word beneath another first glyph | nothing: 46 against 55.0, z −0.74, p 0.46 | nothing: 81 against 70.3, z +1.43, p 0.15 |
| **X2** lower line starts with an ordinary word | **HOLDS**: 26 same-start pairs against 78.4, ratio 0.33 (0.21 to 0.46) (forced, see below) | **HOLDS**: 84 against 143.4, ratio 0.59 (0.47 to 0.70), p 0.0001 |
| **X2** lower line starts with a dressed word | 17 against 38.0, ratio 0.45 (0.27 to 0.64), p 0.0001 | 36 against 43.5, ratio 0.83 (0.61 to 1.05), p 0.094 |
| **X2** dressed against ordinary, within first glyph | not separated: +0.16 (−0.46 to +0.78) | not separated: +0.11 (−0.28 to +0.44) |
| **X3** a glyph put in front where the starts would agree | **NOT DETECTED**: 19 against 26.5 ± 4.2, p 0.97 | **NOT DETECTED**: 12 against 13.5 ± 3.2, p 0.73 |

- **V, descriptive.** Adjacent lines are a little more alike than shuffled ones everywhere in the line, not at the
  overhead word in particular: first glyph overhead at 1.06 (A) and 1.05 (B) of the shuffle rate, elsewhere 1.03
  and 1.02; in B the same word 1.12 overhead and 1.03 elsewhere. The displacement profile is raised at every
  displacement from −3 to +3. Word-count correlation of adjacent lines +0.20 (A), +0.07 (B).
- **Controls.** Brunschwig 1500: the same first letter and the same word stand overhead less often (z −5.1 and
  −5.3; the same word at 0.73 of the shuffle rate). Aberdeen Bestiary, gibberish, Seraphinianus: nothing
  (|z| ≤ 1.1, Seraphinianus U −1.8).
- **Class shares.** First words: plain 0.59, dressed 0.23, other 0.18 (A); 0.67, 0.20, 0.13 (B). Middle words,
  reweighted to the same first glyphs: dressed 0.09 (A) and 0.10 (B).
- **Descriptive, not judged.** The nested count without the class restriction (the lower first word's second glyph
  is the first glyph of the line above, any class) is 145 against 124.6 ± 7.5 in A (p 0.004 against count-matched
  orders; +20 lines) and 70 against 67.7 in B (p 0.39). In A this is mostly `qo` under `o` (the `o`→`q` succession
  of the exploration); `q` cannot be tested as an added glyph (pre-registration).
- **H track:** V nothing (|z| ≤ 1.4). X2 plain 0.29 (A) and 0.62 (B); dressed 0.40 and 0.69 (B p 0.003 on H against
  0.094 on ZL); X3 not detected (p 0.89, 0.35).

## Reading
- **The middle of the line shows nothing specific to the word overhead.** In B, copies of the overhead word on 1%
  of words, or an avoided quarter of agreeing first glyphs, would have been caught; in A, copies on 5% and an
  avoided quarter. The reaction to the line above that the first glyph shows is not found in the line's middle.
  A likeness to the line above that does not depend on place is not tested by this arm; the descriptive rates put
  it at a few per cent.
- **The avoidance is made with ordinary words.** Where the lower line starts with a word that the interior uses as
  it stands, same-start neighbours are as rare as anywhere (A 0.33, B 0.59). So it is not a dressing applied to
  line starts whatever the line above has.
- **A glyph put in front on a clash is not detected,** and the count is below its null in both languages. Bound:
  it would have been caught making 71% of A's avoidance (43%: 34 times in 40) and a third of B's.
- Together with PHASE_787 (line breaks moved: at most about 13% in A): in A the writer starts the line with a
  different ordinary word. Not excluded: `q` put before an `o` word (A: about 20 lines, a quarter of the deficit);
  a clash dressing below the bounds; a different word brought to the front from inside the line.

These are statements about how lines are arranged. None says what the text means.

## Limits
- X2's verdict for plain words in A was fixed by arithmetic before the run (pre-registration); B's was open.
- "Overhead" is an offset proxy (unit counts), not a measured position; words after a drawing break are left out.
- X3 sees only dressings that make a form the interior does not use, and its bound in A is weak (71%).
- B's dressed class is not separately significant on ZL (p 0.094); the classes are not separated in either language.

## Files
- `PRE_REGISTRATION.md` — design, calibration table, blinding record, audit record.
- `scripts/ls789.py`, `cal789.py`, `run789.py`; `scripts/audit/` (audit scripts and outputs).
- `results/phase789_log.txt`, `phase789_results.json`, `phase789_stdout.txt`, `cal789.json`, `cal789_log.txt`.
