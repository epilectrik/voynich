# PHASE_792 — Is Currier A's word-junction coupling carried by a few frequent word pairs?

**Status:** COMPLETE (bookkeeping done in v7.48, 2026-12-02). Registered as C2107 (Tier 2). A lean-expert check of
the registry wording against the locked results was run before registration.

**Question.** PHASE_791 found a coupling between the last glyph unit of a word and the first unit of the next inside
Currier A lines (J excess +0.085 bits). Is it carried by a few recurring word pairs, by the frequent words, or by
habits of single words — or is it shared across the vocabulary?

**Lock.** Tag `phase792-lock` (661907b6). Pre-registration v3 after a lean-expert design audit (no code fault; five
required edits, four applied and one declined with the reason recorded) and one calibration revision (a z bar added
to H). All three tests were blind. Same material as PHASE_791: ZL, uncertain spaces merged, 647 interiors, 3,187
adjacent pairs, 1,424 word types.

## Results (locked rules; band-permutation null, 5,000 draws)

| Test | Observed | Null | Excess | z | p | Verdict |
|---|---|---|---|---|---|---|
| **T1** J with every distinct ordered word pair counted once | 0.146 | 0.071 ± 0.005 | +0.075 | +15.1 | 0.0002 | **PRESENT** |
| **T2** J where neither word is one of the 30 most frequent (1,656 junctions) | 0.198 | 0.118 ± 0.009 | +0.079 | +8.9 | 0.0002 | **PRESENT** |
| **H** the two halves of the vocabulary depart from expectation in the same cells | 26.1 | 0.0 ± 1.7 | +26.1 | +15.5 (bar 6.0) | 0.0002 | **GENERALISES ACROSS WORDS** |

- **A's values are those of a plain glyph rule of its size.** In the calibration world where a rule on glyph units
  is tuned to A's J excess (R1, 40 members): T1 excess +0.080 (A +0.075), T2 +0.080 (A +0.079), H z from +11.9 to
  +25.4, median +17.9 (A +15.5).
- **No word-level world came near.** Glued frequent pairs and a random preference for every ordered pair give no J
  excess at their greatest strength; random habits of single words give 0.014 to 0.022, a quarter of A's at most,
  with H z between −5.9 and +4.7.
- **Descriptive.**
  - Same-word repeats do not matter: J over junctions whose two words differ, excess +0.086 (z +16.9); 33 junctions
    repeat a word.
  - Recurring pairs are slightly more common than position and line content give: 290 junctions in 115 recurring
    pair types against 251 ± 14 (z +2.8, p 0.003). The commonest: *chol daiin* 13 (expected 7.2), *chol chol* 8
    (7.0), *s aiin* 7 (2.5), *chor chol* 5 (3.7), *chor daiin* 5 (4.4), *s or* 5 (2.6). In the glyph-rule world the
    same count has mean z +1.0; in the habit worlds about +5.
  - Without the frequent words, the sharing between halves is still seen: H2 z +7.8 (R1 world: mean +8.3).
  - Other cuts: 10 words removed, T2 +0.083 (z +12.5); 100 removed (861 junctions left), +0.058 (z +3.9); 300
    removed (380 left), +0.046 (z +1.5, p 0.07). The excess shrinks and the test loses its junctions together; the
    300-word figure is not evidence of absence.
  - Lines with no uncertain space: T1 z +10.2, T2 z +4.8, H z +9.5. H track (same pages): +24.3, +12.3, +26.9.
    The rule would give the same three labels in each.
  - Currier B on the same statistics: T1 +0.152 (z +64), T2 +0.138 (z +38), H z +125.

## Reading (the pre-registered first row)
- The coupling is **not carried only by the repetition of recurring pairs**: counting each ordered pair once keeps
  +0.075 of +0.085.
- It is **present among junctions of words outside the 30 most frequent**, at nearly the full size.
- It **contains a component shared between frequency-balanced halves of the vocabulary**: different words, the same
  favoured and avoided junction cells.
- Together with the calibration (no word-level preference world reaches a quarter of A's size with lines keeping
  their words), the junction coupling in A behaves as a dependence on the edge units of words, not as a set of
  preferred word pairs or of single words' habits.

## Limits
- "Shared across words" cannot separate a rule on glyph units from common preferences of word families with the
  same ending.
- That word-level preferences cannot produce A's size rests on the generators tried (random tables; each line keeps
  its words). A word-level table aligned with edge units is the glyph-rule reading by construction.
- The z bar on H was set from habit worlds a quarter of A's size; how wide their chance alignment would be at A's
  size is not known. A's z (+15.5) sits inside the glyph-rule world's range and far from the habit worlds'.
- Not tested: which feature of the left word carries the coupling (its last unit, or something that goes with it);
  which word adapts to which; the rarest words alone.
- **T2 and T1 compare plug-in MI at slightly different junction counts** in the real order and in the null draws
  (found in PHASE_793's design audit). Plug-in bias falls as the count rises. For T2 the real order kept more
  junctions than the null (1,656 against about 1,620), so the observed bias is smaller and the excess, if anything,
  understated (by roughly 0.002–0.003 bits). PHASE_793 re-measures A's T2 at equal counts.
- PHASE_791's limits carry over (band null's slight lenience, definite spaces inside words, line-first and
  line-last words, short lines, words after a drawing break).
- Nothing here is a statement about meaning.

## What it changes
- PHASE_791's open item is answered: the coupling is not a by-product of a few frequent word pairs.
- The modest surplus of recurring pairs (z +2.8) is a separate, weak observation; it is larger than a glyph rule
  alone gave in calibration on average, and is not tested here.

## Not done
- Bookkeeping for PHASE_791 and PHASE_792 (constraint rows, scope note on C2025, status brief, push).
- Whether C2025's source groups tokens by line (the PHASE_790 loader fault).

## Files
- `PRE_REGISTRATION.md` — design, calibration table, revision record.
- `scripts/wp792.py`, `cal792.py`, `run792.py`.
- `results/phase792_log.txt`, `phase792_results.json`, `phase792_stdout.txt`; `cal792.json`, `cal792_log.txt`;
  superseded calibrations `cal792_v1`, `v2_partial`, `v3`; `dryrun/`.
