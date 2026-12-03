# PHASE_791 — Word-junction coupling inside Currier A lines

**Status:** COMPLETE (bookkeeping done in v7.48, 2026-12-02). Registered as C2106 (Tier 2); scope notes on C2025
and C1212. A lean-expert check of the registry wording against the locked results was run before registration;
where the row and this record differ in wording, the row carries the corrected scope.

**Question.** With C234 ("Currier A is position-free") retracted, is word order inside a Currier A line free? At the
junction of two words, does the last glyph unit of one predict the first unit of the next beyond what the line's
words and their positions give? If so, does the dependence sit at the written junction, and does it follow Currier
B's junction table?

**Lock.** Tag `phase791-lock` (91be05ec). Pre-registration v4 after a lean-expert design audit (12 required edits,
all applied) and four calibrations (three revisions before the lock, recorded in the pre-registration). ZL
confirmatory, uncertain spaces merged; interiors of 4 or more words (647 lines, 3,187 adjacent interior pairs).
**J was not blind** (seen in PHASE_790). **D and S were blind.**

## Results (locked rules)

| Test | Observed | Band-permutation null | Excess | z | p | Verdict |
|---|---|---|---|---|---|---|
| **J** last unit → first unit of the next word (bits) | 0.156 | 0.072 ± 0.005 | +0.085 | +16.5 | 0.0002 | **PRESENT** |
| **D** J minus the reversed direction | 0.102 | 0.011 ± 0.007 | +0.091 | +12.2 | 0.0002 (reversal null 0.0002) | **DIRECTIONAL** |
| **S** B's junction table over A's junctions | −0.025 | −0.097 ± 0.006 | +0.072 | +12.6 | 0.0002 (relabelled table 0.0002) | **ALIGNED WITH B'S TABLE** |

Every p is the smallest the 5,000 draws allow.

- **The reversed direction and the next word but one are at their nulls.** Last unit of the later word against the
  first unit of the earlier: excess −0.006 (z −1.4). Last unit of word *i* against the first unit of word *i*+2:
  −0.001 (z −0.2). The dependence is at the junction and nowhere else these statistics look.
- **Size (descriptive).** B's J excess against bands is +0.183 bits; A's is 0.46 of it (bootstrap 95% 0.44 to
  0.64). The ratio is not a ratio of rule strengths (short interiors keep more of a coupling in the null, and A's
  are shorter). The bootstrap interval of A's excess, +0.083 to +0.118, sits above the point value because
  resampled lines repeat; read it as a lower bound of about 0.08.
- **The two tables agree (descriptive).** Over the 64 cells with an expected count of 5 or more in both languages,
  the log ratios correlate at r +0.70. The largest contributors in A, with B beside them (observed / expected):

| Junction | A | B |
|---|---|---|
| -y q- | 218 / 164.0 = 1.33 | 1.32 |
| -y ch- | 175 / 210.9 = 0.83 | 0.78 |
| -l d- | 121 / 93.5 = 1.29 | 1.15 |
| -y sh- | 74 / 105.6 = 0.70 | 0.61 |
| -y k- | 77 / 57.3 = 1.34 | 1.01 |
| -r o- | 125 / 105.4 = 1.19 | 1.12 |
| -y t- | 44 / 29.5 = 1.49 | 1.14 |
| -s a- | 18 / 7.7 = 2.35 | 2.22 |
| -l q- | 76 / 91.3 = 0.83 | 0.62 |
| -r d- | 43 / 58.8 = 0.73 | 0.44 |
| -r q- | 39 / 53.9 = 0.72 | 0.47 |

- **Other nulls and readings (descriptive).** Full permutation: J excess +0.098 (z +21), D +0.101, S +0.096. Two
  bands: +0.094, +0.099, +0.084. Uncertain spaces split: J +0.119 (z +23). Lines with no uncertain space (396
  lines): J +0.075 (z +11), D +0.085 (z +8), S +0.062 (z +8). H track (the same pages, not independent): J +0.091
  (z +27), D +0.091 (z +18), S +0.079 (z +18). The rule would give the same three labels in each.
- **Line edges (descriptive).** First word → second word in A: excess +0.054 (z +3.2, p 0.003); next-to-last → last:
  +0.037 (z +2.1, p 0.018). In B: +0.225 and +0.196. The coupling is present at A's line edges and is weaker and
  less certain there than in the interior.
- **Currier B on the same measures (descriptive).** J +0.183, D +0.198; the reversed direction is below its null
  (z −6.9 against bands, −1.4 against the full permutation). B's coupling is located at the junction in the same way.

## Reading (the pre-registered cells)
- **Word order inside Currier A lines is not free.** The last unit of a word and the first unit of the next depend
  on each other beyond position and line composition, and the dependence sits at the written junction (end of the
  left word, start of the right) rather than reading the same in both directions.
- **A's junction excess points the way B's junction table does**, more than with any of 5,000 relabelled tables.
  The same pairs are favoured and avoided in both languages (after -y: q-, k-, t- favoured, ch- and sh- avoided;
  after -r and -l: q- avoided).
- This does not show which word adapts to which, or whether this is a rule on glyphs or a by-product of preferred
  word pairs. It does not show that the two tables are equal or share a mechanism.
- It is not a statement about meaning. B has the same coupling, and so do ordinary texts with sandhi or agreement.

## What it changes
- The retracted claim (C234, position-free A) is now contradicted by a measurement, not only left without support.
- C2025's summary ("bag-of-line at both class and MIDDLE layers") needs a scope note: at the class layer A is at its
  shuffle null; at the junction of glyph units it is not. C225 and C2025 are not contradicted (different layer, and
  the class test has little resolution in A).
- The boundary coupling registered for B (C1212, C1563) is a property of both Currier languages, at about half the
  size in A on this measure.
- For PHASE_789's open reading in A (a different word brought to the front of the line): the first pair of the
  line also shows the coupling (z +3.2), so the first word is not placed without regard to the second. That is
  descriptive and does not settle the question.

## Limits
- J's call was not blind; D and S were.
- The band null is slightly lenient under A's exact position profile (8 calls in 200 at p ≤ 0.01 in calibration),
  which is why J's threshold was set at 0.002 before the lock. The observed excess (+0.085) is far outside the range
  of that cell (largest member +0.012).
- A definite space that falls inside a word would add word-internal pairs to J and D. The variants bound only the
  marked uncertain spaces (the comma-free lines still give z +11).
- Lines with fewer than six words, words after a drawing break, and the first and last words are outside the
  confirmatory tests.
- The scrambled-table null treats "not B's rule" as B's values with unrelated unit assignments. A rule that
  resembles B's because both languages share common words counts as aligned.

## Not done
- Whether the coupling is carried by a few frequent word pairs or by the glyph units generally (J with recurring
  ordered word pairs removed; the audit's optional item).
- Whether C2025's source groups tokens by line (the PHASE_790 loader fault) — check before citing it beside this.
- Bookkeeping (a constraint row, the scope note on C2025, the status brief).

## Files
- `PRE_REGISTRATION.md` — design, calibration table, revision record, audit record.
- `scripts/wj791.py`, `cal791.py`, `run791.py`.
- `results/phase791_log.txt`, `phase791_results.json`, `phase791_stdout.txt`; `cal791.json`, `cal791_log.txt`;
  superseded calibrations `cal791_v1`–`v3`; `dryrun/`.
