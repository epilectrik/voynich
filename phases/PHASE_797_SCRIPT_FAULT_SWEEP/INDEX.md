# PHASE_797 — Script-level sweep of the live registry for known fault patterns

**Status:** STAGES 1–2 COMPLETE (2026-12-03); audit (reading only). **Bookkeeping not done**: no registry change.
Stage 3 (weak links, an F5 detector, re-tests) not started.

**Question.** Several registered rows have fallen to faults in their scripts rather than in their statistics: line
ids sorted as text (C1258–C1260, PHASE_795/796), header lookups that silently fell back to the wrong columns
(C233–C237, PHASE_790), labels computed from the tokens being compared (C1258), nulls at the wrong level, and
comparisons against a fixed 50% instead of a shuffle (C1423). Which other live rows rest on scripts with the same
faults?

## Method
**Stage 1: static scan** (`scripts/sweep797.py`). Every `.py` file under `phases/`, `scratchpad/` and
`archive/scripts/` (3,807 files) is parsed and checked for:
- **F1, line ids ordered as text.** `sorted()`, `.sort()`, `min()`/`max()`, `sort_values()` or `groupby()` calls whose
  key or iterable involves line ids, with no numeric conversion in the call. `token.line` is a string ('1' to '54';
  404 H-track tokens carry letter ids such as '9a'), so pandas also reads `line_number` as strings. A file that
  converts line ids with `int()` somewhere is marked, not cleared.
- **F2, header lookups by quoted name** in the raw transcript (`header.index('folio')`).
- **F3, the raw transcript read without an H-track filter.**
- **F4, a fixed chance baseline in code** (weak, text pattern).

Each flagged script is linked to live rows through their claim files (script named: "strong" link), INDEX rows, and
`MAPS/claim_to_phase.md` (same phase folder: weak link).

Scanner check: all 11 known-faulty scripts are caught (`parallel_mode_tracks_test.py`, `gradient_decomposition.py`,
`mode_b_state_tracking.py`, `c965_prefix_retest.py`, `paragraph_termination_trigger.py`,
`cross_mode_category_coupling.py`, `parallel_track_probe.py`, `paragraph_continuation_test.py`,
`sequential_content_prediction.py`, `cas_phase1_atomicity.py`, `cas_phase2_fields.py`), and C1423's
`suffix_mode_mechanism.py`, which keeps transcript order, is not. Two regex faults in the first run (`int(` matching
inside `print(`, and `\b` not splitting `folio_lines`) were fixed before the counts below.

**Stage 2: agent review** of each strong (row, script) pair (five Opus reviewers, reading only). For each pair:
does the fault change data the registered statistic depends on (order-dependent use of the sorted sequence, the
wrong columns, unfiltered tracks)? Also checked on the same scripts: S1 null at the wrong level, S2 label built
from the compared tokens, S3 fixed baseline instead of a shuffle, S4 a grouping key that does not mean what the
claim says. Verdicts: AFFECTED, POSSIBLY AFFECTED, NOT AFFECTED, WRONG SCRIPT LINK.

## Stage 1 results
- 3,807 scripts scanned; 576 flagged: F1 in 444 (346 with no int conversion anywhere in the file, 98 with one),
  F3 in 120, F4 in 18, F2 in 10.
- Of 1,736 live rows at Tier 0–2, 1,547 link to at least one script or phase folder.
- 350 live rows link to a flagged script; 84 of them strongly (the row's own claim file names a flagged script with
  F1 and no conversion, F2 or F3): 57 scripts in 46 phase folders.
- A static flag is a lead, not a fault: a sort only matters if the statistic uses the order. Stage 2 decides.

## Stage 2 results (the 84 strongly linked rows; 90 row-script pairs; `results/review/row_verdicts.json`)
| Verdict | Rows |
|---|---|
| AFFECTED | 35 (28 through the line sort; 7 through a loader or design fault only) |
| POSSIBLY AFFECTED | 2 (C1024, C708) |
| NOT AFFECTED by the flagged fault | 43 (the sort was harmless or a false positive; many carry a semantic fault, below) |
| WRONG SCRIPT LINK | 3 (C481; C965 and C934, whose files name `c965_prefix_retest.py` only as the broken re-test) |

The reviewers are same-model agents reading code, with small read-only reconstructions in the scratchpad. Where
they give a value "in numeric order" it was computed with today's library and parser, not under a lock: those are
leads for re-tests, not results.

**AFFECTED through the line sort (F1).** Paragraphs built from text-sorted lines, or adjacent-line pairs formed in
text order. Reconstructions reproduce the registered counts exactly from the faulty builds.
- Paragraph-level negatives: C963 (body homogeneity; only 40 of its 174 paragraphs are real paragraphs in real
  order), C1402 and C1403 (no convergence; 81 of 264 real), C1398 (81 of 264), C1400 (291 of 585), C1120 and C1121
  (40 of 174). Gluing paragraphs together pushes trends toward zero, so these registered nulls are not yet evidence.
  C1400's "thermal anti-correlation" (−0.161) is also about what removing each folio's mean from about 3.3
  paragraphs gives under no dependence.
- Cross-line legs: C1031 (18.7% of adjacent pairs are not neighbours; 46.7% of paragraphs mixed), C1212 (its
  cross-line leg only; 17.9% of pairs wrong, and raw MI compared at n 2,334 against 13,737; the within-line z about 20
  is unaffected), C1393 (18% of cross-line pairs wrong; its own check prints "NOT CONSISTENT"), C1200.
- Position and opener legs: C1396 (paragraph position test only), C833, C690, C691, C894 (Tier 3), C1387 (does not
  reproduce in either order with today's library: sign reversed), C1206 (quintiles of text-sorted folio lines; the
  registered e rise disappears in a numeric-order reconstruction, the h decline holds).
- Mode rows: C1338–C1346 pick the paragraph header after a text sort (wrong in 42 of 477 paragraphs, small shifts);
  their larger problems are semantic: line mode is computed from the suffixes it is compared with (C1340, C1341's
  80% is largely built in), and C1346 has an operator-precedence bug in its single-factor variance figures.

**AFFECTED through other faults.**
- C477 (HT tail correlation, r 0.504): the raw transcript is read without the H filter (2–4× token inflation on AZC
  folios, unevenly by section).
- C1379: looks up columns `line` and `token`, which do not exist; every token gets line '' (5 of 22 features
  constant zero), and its "within-line" pairs are within-folio.
- C1022, C1027: tokens outside the class map are dropped before the paragraph-start check, losing about 441 of 583
  paragraph boundaries.
- C424 (C424.c refinement): labels not filtered (144 of 453 Section P "entries" are labels).
- C958: the 24.9% partial R² is overfitting (818 cells, 465 with one line); its own shuffle gave p 0.593.
- C961: only the class-number tau is tested; "prefix/kernel not significant" has no test behind it.
- C1375: the decode maps each word to a fixed string, so token MI cannot rise under any decode; the "opposite of
  decipherment" result is built in.

**Semantic faults in rows the line sort does not affect** (59 rows carry at least one S-code; see the findings
files). Recurring kinds: corpus-wide or pooled-token nulls for folio-level labels (C1226, C1242, C1245, C1396's
REGIME tests), labels built from the compared tokens (C1201's PREFIX enrichment, C1385's kernel anticorrelation as a
part-whole artefact, C1062, C1117's T3), fixed thresholds or baselines instead of shuffles (C1058, C1060, C1429,
C1055, C870's 86% singletons ≈ the hapax rate), and grouping units that are not what the claim says (C847, C1117's
T7, C1401's section coding).

**Corrections to v7.48 notes (same day).** The C1031 note says "this row's cross-line null stands"; C1031 is AFFECTED
(above). The C1341 note says its token-identity measurement "is not contradicted"; its 80% accuracy is largely built
in (mode is computed from the same suffixes). Both notes need rewording at the next bookkeeping.

**Leads not yet followed.**
- Eleven other phase scripts read the raw file with `row.get('line', ...)`, the missing-column pattern of C1379; C1190
  ("replicates C1190 r=0.758") may share C1379's loader. A detector for this pattern (F5) should be added and the scan
  re-run.
- C934's source (`scratchpad/parallel_startup_test.py`) and PARAGRAPH_STATE_COLLAPSE scripts 02, 04–07 (cited by C963)
  were not read.
- 266 more live rows link to flagged scripts only through their phase folder (weak links); they are not reviewed.
- Semantic faults are invisible to the static scan; rows whose scripts were not flagged were not reviewed at all.
- C1387 and C833 do not reproduce with today's library in either line order: a re-run is owed.

## Reading
- The line-sort fault is widespread among scripts that build paragraphs or adjacent-line pairs: 28 of the 84
  strongly linked rows are affected. Scrambled order biases toward the null, so the registered **negatives** built on
  paragraphs (homogeneity, no convergence, no carryover, no ordering) are the least trustworthy, as C1259 was.
- Static flags alone over-call: about half of the flagged sorts were harmless. Every registry action needs the
  pair-level reading, and changed numbers need a locked re-test.
- Nothing here changes the registry yet. Bookkeeping, on the user's word, would add a fault flag to each AFFECTED row
  (as the v7.48 line-order flags on C1256, C1257, C1308–C1312) and correct the C1031 and C1341 notes; demotions wait
  for re-tests.

## Files
- `scripts/sweep797.py`: the scanner and row mapping.
- `results/static_scan.json` (every flagged script with flagged lines), `row_map.json`, `candidates.json`,
  `candidates.tsv` (rows ranked: strong link first, then citations), `strong_by_script.json`,
  `strong_by_phase.json`, `sweep_stdout.txt`.
- `results/review/batch_k_input.json`, `batch_k_findings.json` (stage 2).
