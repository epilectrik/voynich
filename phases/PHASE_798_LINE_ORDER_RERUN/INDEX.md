# PHASE_798 — The registered scripts re-run with line order corrected

**Bookkeeping:** COMPLETE (v7.49, 2026-12-07). C1400 Tier 2 → 3 (its 0/8 verdict did not survive numeric line order); C963 Tier 2 → 3 (with PHASE_799); value notes on C1403, C1200, C1341 and C1031; each re-run row flagged with its verdict. No constraint row. The status lines below are as recorded at the run.

**Status:** RUN COMPLETE (2026-12-03); results recorded. **Bookkeeping not done**: no registry change, no version
bump, not pushed. Locked at `phase798-lock` (ac867895).

**Question.** PHASE_797 found that the scripts behind 28 live rows order line ids as text ('10' before '2'). Does
correcting the order change what those rows register?

**Design** (`PRE_REGISTRATION.md` v3; lean-expert design audit, 14 required edits applied). Each script ran
unchanged, in a git worktree at its own commit (library, parser and inputs as registered), three times:
- **A:** the transcript as is;
- **C:** every line id prefixed with '0', which changes every id string but keeps the order;
- **B:** line ids zero-padded, so each script's own text sort gives numeric order.

Seeds were fixed. An opened-file log proved each run read its worktree's own transcript and nothing else. C1400 ran
as a chain after the P510 script whose zone labels it reads. A leg map of 424 entries, built from the registered rows
and arms A and C before the lock, fixed for each registered value its locator, precision and decision criterion.
The locked evaluator applies the rules leg by leg.

## Checks
- **A reproduces the registered values.** The exceptions, which get no order verdict, are listed in the
  pre-registration v3:
  - NOT_REPRODUCED: C1375 T2 z; C1387 n and its within-section reading.
  - SOURCE_MISMATCH: C1212's "lowest z", C1393's "resets at line boundary", C1375's 3/7 tally, C1200's reset
    verdict, C894's pre-reverification values, C833's t13 counts.
- **C equals A** apart from a run-time field and C690/C691's printed record ids. Padding has no side effect on any
  computed value, including through the library's `line_id == '1'` header test.
- **Invariants (tokens, lines, folios, pre-filter paragraph counts) are equal in A, B and C for every script.**
- **Guards:**
  - C1398's four zones match one to one across arms (centroid r 0.91–0.99).
  - P510's best_k is 4 in every arm.
  - C690/C691's selected A records differ between arms, so their per-record legs are NOT EVALUABLE.

## Post-run completions (disclosed; `scripts/rule3_798.py`, `results/eval798_final.json`)
The locked `eval798.json` is kept as written. Two mechanical gaps were found after the run and closed by applying
locked text, with no new criterion:
1. **Rule 3 (SEED-UNCERTAIN) was not applied to script-verdict legs**, because the evaluator saw p values only for
   coded legs.
   - Applied as locked to every flipped Monte Carlo leg: C963's five flipped tests become SEED-UNCERTAIN.
   - With α = 0.00143 and 1,000 shuffles, arm B's p sits at the shuffle floor (0.000999), inside the ±0.0024 band.
   - The two C963 composite legs (number significant, verdict) follow their components.
2. **C1393's two across-line legs** had a decision locator that reads the p value, while the locked rule text reads
   "CARRY-OVER CONFIRMED if p < 0.001 else NO CARRY-OVER".
   - Applied to the located p: A 0.209 and B 0.263, so NO CARRY-OVER in both arms: ORDER-ROBUST.

## Results (registered parser and library of each script's commit; arm B = numeric order)
| Row | Verdict | What changes in numeric order |
|---|---|---|
| **C1400** (paragraph state does not predict the next paragraph's zone; 0/8) | **ORDER-SENSITIVE** | 0/8 → 3/8 after disambiguation. T3 cross-zone transitions become STATE_PREDICTIVE (LR 0.365 vs baseline 0.385; A 0.296 vs 0.407). T6 tail product predicts the next zone (χ² 10.1, p 0.12 → 23.8, p 0.0006). The thermal disambiguation moves from SHARED_ENVIRONMENT to MIXED: the lag gradient is no longer flat (lag-1/2/3 e rho 0.31, 0.26, 0.15 against 0.23, 0.18, 0.23). The shuffle (p 0.565 → 0.122) and adjacent-vs-non-adjacent (0.69 → 0.16) legs keep their verdicts. |
| **C1403** (MONOSTATE is thematic dominance) | **ORDER-SENSITIVE** | Folio ICC 0.286 → 0.370; the script's label moves MIXED → FOLIO_DOMINATED. This is the row's own direction, but the registered "71% paragraph" split changes. Section AXM means and the reframe verdicts are unchanged. |
| **C1200** (order encodes procedural state; resets at line boundaries) | **ORDER-SENSITIVE** | Across-line carryover +0.021 → −0.106; the script's verdict moves STRONGER_WITHIN → WITHIN_LINE_ONLY, which is the row's own wording. The within-line legs (+0.247, p < 0.001; 1.94×, 0.60×) are unchanged. |
| **C1341** (mode ~80% from token identity) | **ORDER-SENSITIVE** (knife edge) | Accuracy 0.7997 → 0.8063, across the script's 0.80 cut: MIXED → PASS_IDENTITY. Noted before the lock. Mode A recall 0.894 → 0.864. |
| **C963** (body homogeneity) | **PARTIAL**: five flipped tests SEED-UNCERTAIN; coverage partial | Script 08: the qo-prefix fraction changes with body position after length control (partial rho −0.076 → −0.159; analytic p 6×10⁻⁹), and so does EN (−0.033 → −0.084; analytic p 0.0024, above the script's α). The script's verdict moves FAIL ("homogeneous") → PASS with 3 of 7 features significant, but every flip is at the shuffle floor and therefore SEED-UNCERTAIN under rule 3. Line-length rho −0.229 → −0.333. Scripts 01 and 03 keep FAIL. Scripts 02 and 04–07 were not run. |
| C1402 (no sequential convergence at any scale) | ORDER-ROBUST | Global rho −0.019 → −0.055; within-paragraph and adjacent-paragraph legs stay null. |
| C1398 (paragraph zones) | ORDER-ROBUST | Zones match (r ≥ 0.91); signatures and section/REGIME legs hold. |
| C1120, C1121 (lifecycle) | ORDER-ROBUST | — |
| C1338, C1340, C1343, C1344, C1345 (suffix-mode rows) | ORDER-ROBUST | — |
| C1031 (FL cross-line independence) | PARTIAL (two uncovered legs) | All covered legs robust: narrow endpoint rho 0.003 → 0.040, still not significant; the verdict stays FL_CROSS_LINE_WEAK. |
| C1212 (cross-token chaining) | PARTIAL (one source mismatch) | Cross-line MI ratio 1.262 → 1.264; all covered legs robust. |
| C1339, C1342, C1346, C1375, C1387, C1393, C1396, C894, C1206 | PARTIAL | Every covered, reproduced leg robust or descriptive; legs from other scripts not covered. |
| C690, C691 | PARTIAL | Per-record legs NOT EVALUABLE (different records selected); the values are mostly identical. |
| C833 | PARTIAL | Every leg SOURCE MISMATCH or not covered. |

## Reading
- For most rows the text sort did not change what the script decided. Their registered verdicts are not artefacts of
  scrambled line order, though PHASE_797's semantic faults for them still stand.
- **Four registered verdicts depended on the scrambled order.**
  - **C1400's "paragraph state does not predict the next paragraph" is the clearest.** In numeric order three of its
    eight tests pass, and the thermal continuity no longer reads as shared environment alone. Its folio-residualised
    −0.161 (now −0.196) is still the artefact PHASE_797 named.
  - **C1403's ICC and C1200's across-line leg move toward the rows' own wording.**
  - **C1341 sits on its cut.**
- **C963's "body lines are homogeneous after length control" is not secure.**
  - In numeric order the qo-prefix share falls through the paragraph body after length control, with an analytic p
    of 6×10⁻⁹.
  - The locked shuffle test cannot certify it at its tiny α with 1,000 draws, so the verdict is SEED-UNCERTAIN, not
    upheld.
  - This matches C2111: terminal-heavy lines thin out through the body.
- **None of these B values is a new registered finding.** They are the old scripts' statistics with their old
  nulls, semantic faults included. A changed verdict means the registered verdict depended on scrambled units.

## What it changes (for bookkeeping, on the user's word)
- **C1400:** the "0/8" verdict did not survive correct line order. Flag the row ORDER-SENSITIVE with the numeric-order
  values; its claim needs a locked re-test with a proper null.
- **C963:** flag the homogeneity claim as not established in numeric order (SEED-UNCERTAIN; the qo gradient after
  length control is the lead).
- **C1403, C1200, C1341:** a value note each.
- **The order-robust rows:** a short note that the line-order flag was checked and the verdict holds in numeric order,
  for the covered legs.

## Limits
- **Order only.** Only the line-order fault is isolated; nulls, thresholds and the semantic faults PHASE_797
  recorded are unchanged.
- **Same library as registered.** Parser and library are those of each script's commit.
- **The leg map was not separately audited.** It was built blind to arm B and fixed at the lock.
- **Rule 3 at very small α.** With α = 0.00143 and N = 1,000, no flip to significance can escape SEED-UNCERTAIN: the
  floor p 0.000999 lies inside the band.
- **Partly unblinded.** PHASE_797 had computed numeric-order values for C1206, C894, C1387, C833 and C1342–C1346 with
  today's library.

## Files
- `PRE_REGISTRATION.md`, `scripts/run798.py`, `scripts/diffAC798.py`, `scripts/eval798.py`, `scripts/rule3_798.py`.
- `results/check798.json`, `results/armC_diff798.json`, `results/leg_map798.json` (and `legmap/part_*.json`,
  `legmap/BRIEF.md`), `results/eval798_selftest.json`, `results/eval798.json` (locked evaluator output),
  `results/eval798_final.json` (with the two disclosed completions).
- `results/runs/<script>__<commit>/arm{A,B,C}/`: outputs, stdout, stderr and opened-file logs per arm;
  `results/runs/run798_log.json`; `results/pre_stdout.txt`, `results/locked_stdout.txt`.
