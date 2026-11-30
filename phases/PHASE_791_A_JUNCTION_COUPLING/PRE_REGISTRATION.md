# PHASE_791 — Word-junction coupling inside Currier A lines: pre-registration

**Version 4 (2026-11-30), after a lean-expert design audit (12 required edits, all applied) and three calibrations.**

## Why
- C234 ("Currier A is position-free") and its neighbours were retracted in v7.46: their source grouped rows by word
  and folio, not by line. Nothing measured now says whether word order inside a Currier A line is free.
- C225 (transition validity 2.1%) applies B's class grammar to A. C2025 finds class given previous class at its
  within-line shuffle null (z +0.37), but most A tokens fall outside the 49 classes (C224: 13.6%), so that test has
  little resolution in A. This phase asks about the glyph units at the junction of two words, the layer at which B
  shows boundary coupling (C1212, C1563) and to which B's class-pair dependence reduces (C2094). A PRESENT here
  contradicts neither row; it would add a scope note to C2025's summary ("bag-of-line at both class and MIDDLE
  layers").
- PHASE_790 (exploratory) saw such coupling in A: interior pairs, uncertain spaces merged, excess +0.094 bits
  against within-line shuffles (z +22), +0.074 against three position bands (z +17).

## What is and is not blind
- **J is not blind.** Its value on these lines was seen in PHASE_790. What this phase adds for J is a fixed rule, a
  null that holds word position, and calibration on worlds that have position preferences but no junction rule.
- **D and S are blind.** Neither the reversed-direction statistic nor any comparison of A's junction table with B's
  has been computed on Currier A's real order, by the calibration script or by the design audit (the audit's own
  record of what it computed on A is in "Audit record" below).

## Data
- ZL transcription, paragraph text (locus types P*), Currier A; words before a line's first drawing break.
- Words separated by an uncertain space (comma) are merged into one word. Lines with an unreadable word are dropped.
- **Interior** of a line: its words other than the first and the last. Lines whose interior has 4 words or more
  (647 lines, 3,187 adjacent interior pairs).
- Glyph units as in PHASE_786 (`ch`, `sh`, benched gallows as one unit).
- Currier B, same rules (1,825 lines), supplies the reference junction table for S and the comparison figures.

## Statistics
All are computed on adjacent pairs of interior words, pooled over lines.
- **J:** plug-in mutual information (bits) between the last unit of word *i* and the first unit of word *i*+1.
- **D:** J minus J_rev, where J_rev is the mutual information between the last unit of word *i*+1 and the first unit
  of word *i*. A coupling at the written junction raises J and not J_rev. A coupling that reads the same in both
  directions raises both.
- **S:** the mean, over A's junctions, of B's junction table W_B[last unit, first unit]. W_B is the log of B's
  observed junction counts over their mean under 200 band permutations of B, each count plus 0.5.

## Nulls
- **Band permutation (all three tests):** each interior is permuted within three position bands (np.array_split:
  positions in order, larger bands first, so in 4- and 5-word interiors — half of A's lines — the last interior
  word never moves). It keeps every line's words and each word's band. Exact for words exchangeable within their
  band; preferences inside a band break it (cells P0, P1, P2).
- **Reversal (D only):** each interior is reversed as a whole with probability one half. It keeps every adjacency
  and removes only the direction. Exact only if each interior is as likely forwards as backwards; any front–back
  position preference breaks it, and a symmetric coupling inflates D's spread under the band null (cell C: band
  alone 16 of 200). D therefore needs both.
- **Scrambled table (S only):** the S excess (A's junction table minus its band-permutation expectation, weighted by
  W_B, over the number of pairs) against the same excess weighted by W_B with its unit labels permuted,
  independently among the units that occur as a word's last unit and among those that occur as a first unit. It asks
  whether A's junction excess follows B's table more than a table of the same values with unrelated unit
  assignments. Applied to S itself, the relabelling also moves A's own unit frequencies and swamps the junction part.
- 5,000 draws of each. One-sided p = (1 + number of draws at or above the observed value) / 5,001.

## Decision rules (three tests)
| Test | Label | Otherwise |
|---|---|---|
| J against band permutation, **p ≤ 0.002** (threshold set in calibration so that the false-call rate stays within 1%; see the revision record) | PRESENT | NOT DETECTED |
| D against band permutation **and** against reversal (both p ≤ 0.01) | DIRECTIONAL | NOT SHOWN DIRECTIONAL |
| S against band permutation **and** its excess against the scrambled table (both p ≤ 0.01) | ALIGNED WITH B'S TABLE | NOT DETECTED |

- J's call is not blind (PHASE_790). D and S are two blind tests read separately, at most 0.02 chance of a false
  call in either; no correction.
- The confirmatory run is ZL with uncertain spaces merged. One run.
- Reported with every test: the excess (observed minus the band-permutation mean), its z, and for J a bootstrap
  interval over lines (400 resamples within interior length).

## Reading of the cells (fixed now)
- **J PRESENT, D DIRECTIONAL:** the last unit of a word and the first unit of the next depend on each other beyond
  position and line composition, and the dependence sits at the written junction (end of the left word, start of
  the right) rather than reading the same in both directions. It does not show which word adapts to which, or
  whether this is a rule on glyphs or a by-product of preferred word pairs.
- **J PRESENT, D not:** neighbouring words are related beyond position, but a coupling located at the junction is
  not shown. A coupling that reads the same in both directions (cell C) is not excluded, nor is a junction coupling
  below D's power (bound Rh), nor an ordered relation between other parts of the words. Runs of words that share a
  unit do not reach A's J excess (audit: at most 0.018 bits against 0.085).
- **S ALIGNED WITH B'S TABLE:** A's junction excess points the way B's junction table does, more than with 99% of
  relabelled tables. It does not show the tables are equal or share a mechanism; their correlation is reported
  descriptively. If D is NOT SHOWN DIRECTIONAL, a version of B's preferences that reads the same in both directions
  is enough (cell C fires S).
- **S NOT DETECTED with J PRESENT:** A's coupling is not shown to follow B's table. Bounds: R1 and Rh (all of B's
  table), M50 (half of it).
- None of these is a statement about meaning. A junction coupling is a property of how words are written next to
  each other; it does not separate language from a constructed notation (B has it, and so do ordinary texts with
  sandhi or agreement).

## Descriptive (no label)
- J at two words' distance (last unit of word *i*, first unit of word *i*+2).
- The same three tests with uncertain spaces split, on lines without any uncertain space, and on the H track (the
  same pages in a second reading; not independent).
- The same three tests against a full permutation of the interior (no bands) and with two bands.
- Currier B's J and D (against bands and against the full permutation), and the ratio of A's J excess to B's, with a
  bootstrap interval.
- The junction pairs that contribute most to A's J, beside their B values; the correlation of the two log-ratio
  tables over cells with an expected count of 5 or more in both.
- J for the first pair of the line (first word → second word) and the last pair, against the interior permuted
  within bands with the line's first and last word fixed; for the last pair the bands are laid out from the end of
  the line.

## Calibration (`scripts/cal791.py`; 1,000 permutations per member)
Worlds are built from Currier A's own lines and words. Of A's real order they use two figures that were already
known: the J excess and the position dependence of units.

| Cell | World | Members | Bar |
|---|---|---|---|
| N0 | interior fully permuted | 200 | each test at most 6 calls |
| P0 | no junction rule; A's exact position profile (words exchanged between lines of the same interior length, at the same position) | 200 | each test at most 6 calls |
| P1 | no junction rule; words ordered by the mean position of their (first unit, last unit) class plus noise, tuned to A's position dependence | 200 | each test at most 6 calls |
| P2 | the same at twice the strength | 200 | each test at most 6 calls |
| C | B's table applied to both the end–start and the start–end pair of neighbours (a coupling that reads the same in both directions), tuned to A's J excess | 200 | D at most 6 calls |
| R1 | B's table as a rule of the written direction, tuned to A's J excess | 40 | J, D, S each at least 36 |
| Rh | the same at half A's J excess | 40 | reported (power at half size) |
| X1 | a rule of the same strength that is not B's (B's table with unit labels permuted; its table is drawn by the same relabelling as the S null) | 100 | J, D at least 90; S at most 3 |
| Xh | the same at half strength | 40 | reported |
| XW | a structured rule that is not B's: A's within-word association of last and first unit, tuned to A's J excess | 100 | J, D at least 90; S at most 3 |
| M50 | half B's table, half relabelled, tuned to A's J excess | 40 | reported (bound for S NOT DETECTED) |

- 6 calls in 200 is the largest count with probability above 1% when the true rate is 1%.
- If a null cell fails its bar, the test concerned is revised before the lock and the calibration is repeated in
  full; the revision is recorded here. If it still fails, that test is run as descriptive only.
- If a power cell fails its bar, the test concerned is revised before the lock and the calibration repeated in full;
  if it still fails, the test is run as descriptive only.

### Calibration results (v4; `results/cal791_log.txt`)
| Cell | Members | J calls | D calls (band alone, reversal alone) | S calls (band alone, scramble alone) | Mean J excess | Bar |
|---|---|---|---|---|---|---|
| N0_shuffle | 200 | 0 | 1 (3, 2) | 3 (6, 3) | +0.0000 | met |
| P0_slot | 200 | 1 | 0 (1, 0) | 0 (6, 0) | +0.0009 | met |
| P1_position | 200 | 1 | 2 (4, 3) | 2 (3, 4) | -0.0002 | met |
| P2_position_x2 | 200 | 0 | 3 (6, 3) | 0 (2, 1) | -0.0001 | met |
| C_symmetric | 200 | 200 | 3 (16, 3) | 200 (200, 200) | +0.0839 | met (D) |
| R1_rule_B | 40 | 40 | 40 (40, 40) | 40 (40, 40) | +0.0843 | met |
| Rh_rule_B_half | 40 | 40 | 40 (40, 40) | 40 (40, 40) | +0.0410 | reported |
| X1_rule_scrambled | 100 | 100 | 99 (99, 100) | 1 (14, 1) | +0.0859 | met |
| Xh_rule_scrambled_half | 40 | 39 | 37 (37, 39) | 0 (9, 0) | +0.0537 | reported |
| XW_rule_withinword | 100 | 100 | 100 (100, 100) | 0 (0, 0) | +0.0887 | met |
| M50_rule_halfB | 40 | 40 | 40 (40, 40) | 39 (40, 39) | +0.0904 | reported |

- Tuned strengths: P1_position 3.902, P2_position_x2 7.803, C_symmetric 2.036, R1_rule_B 1.168, Rh_rule_B_half 0.722, X1_rule_scrambled 1.425, Xh_rule_scrambled_half 1.109, XW_rule_withinword 1.230, M50_rule_halfB 1.862. Targets: J excess 0.0845 bits, position dependence 0.0172 bits.
- All bars met. S NOT DETECTED would bound a coupling that follows B's table in full at A's size or half of it (R1, Rh: 40 of 40) and one that follows it by half (M50: 39 of 40). D NOT SHOWN DIRECTIONAL would bound a junction coupling of half A's J excess (Rh: 40 of 40; Xh: 37 of 40).

## Revision record
- **v1 → v2 (S).** In the first calibration (`results/cal791_v1_log.txt`) every null cell and every power cell
  passed except X1: S, tested against band permutation alone, was called in 24 of 100 worlds whose rule was not
  B's (bar: at most 3). A strong rule of any kind lines up with B's table by chance more often than permuted order
  does. S was made to exceed a scrambled-table null as well.
- **v2 → v3 (S).** In the second calibration (`results/cal791_v2_log.txt`), S was called in 0 of 40 R1 and 0 of 40
  Rh worlds. The scramble was applied to S, whose value is mostly A's unit frequencies weighted by W_B (scramble SD
  about 0.08 bits against an S excess of about 0.09). It is now applied to the S excess. The calibration was
  repeated in full.
- **v2 → v3 (audit).** Label "SHARES B'S RULE" replaced by "ALIGNED WITH B'S TABLE"; the readings of D rewritten (D
  locates the coupling, it does not show a direction of dependence); cells P0, XW and M50 added; the power-failure
  rule added; the edge descriptive fixed (it crashed, and its last-pair null had almost no variance); the dry mode
  now covers it; the lock check now covers the unit library and the transcription files and requires the files to
  be in the tag.
- **v3 → v4 (J).** In the third calibration (`results/cal791_v3_log.txt`) every cell passed except P0: under A's
  exact position profile with no junction rule, J was called at p ≤ 0.01 in 8 of 200 worlds (bar: at most 6; mean J
  excess +0.0009 bits, the band null's small bias from positions it does not move). J's threshold is tightened to
  p ≤ 0.002, at which the four null cells give 0, 1, 1 and 0 calls in 200 and every power cell is unchanged. The
  claim for J stays a false-call rate within 1%. The calibration was repeated in full.
- D and S were not computed on Currier A's real order between any of the versions.

## Audit record
Lean-expert design audit, 2026-11-30: LOCKABLE AFTER EDITS. Computed on Currier A by the audit: J-type first and
last line pairs on A lines whose interiors were shuffled; worlds built from A's exact per-slot position profile,
with J, D and S on those worlds; the within-word association of A's last and first units, from the word stock only.
No D, S, J_rev or A-against-B table comparison on A's real order. The audit's own worlds (300–500 permutations):
A's exact position profile J 1 of 60, D 0 of 60 (mean J excess +0.0005; the bias of the band null from the fixed
last word is at most about 0.002 bits against a null SD of 0.004); symmetric coupling with position preferences at
A's size and at twice it, D 0 of 60 each; a shared first/last unit likeness, D 3 of 150.

## What the result will not show
- The band null holds position at three bands. Position structure finer than that is covered only as far as cells
  P0, P1 and P2 cover it.
- D locates the coupling, not the direction of dependence.
- J and D do not separate a glyph rule from preferred ordered word pairs.
- A space read as definite that falls inside a word adds word-internal glyph pairs to J and to D. The split and
  comma-free variants bound only the marked part of this.
- A coupling between the start of one word and the end of the next lowers D, so NOT SHOWN DIRECTIONAL is not
  evidence of free order.
- The band null leaves more of a coupling in place in short interiors (half of A's are 4–5 words, a fifth of B's),
  so the A/B ratio of excesses against bands is not a ratio of rule strengths.
- The scrambled-table null treats "a rule that is not B's" as B's values with unrelated unit assignments. A rule
  that resembles B's for a reason both share (for example the same common words) counts as aligned.
- S compares with B's table as measured here. A table of A's own cannot be validated on the lines it was fitted to.
- Lines with fewer than six words, words after a drawing break, and the line's first and last words are outside
  the confirmatory tests.
- The result does not address the PHASE_789 question (whether a word is brought to the front of the line).

## Files
`scripts/wj791.py` (library), `scripts/cal791.py` (calibration), `scripts/run791.py` (the locked run);
`results/cal791_v1_log.txt`, `cal791_v2_log.txt`, `cal791_v3_log.txt` (superseded calibrations), `cal791_log.txt`, `cal791.json`.
