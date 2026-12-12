# PHASE_815 confirmation pass before the lock (lean-expert)

**Reviewed:** PRE_REGISTRATION.md (v2, v2.1 note, section 4.4 table; commit 51fe354e), `scripts/lsq815.py`,
`fit815.py`, `run815.py`, `scripts/audit/test815.py`; `results/fit815.json` and `fit815_log.txt` (commit 0fd56234);
`results/audit/fit815_v2_partial*`, `test815_log.txt`, `smoke_run815_log.txt`, `smoke_run815.json`,
`smoke_run815_members.json` (commit 483d8f00); my design audit (`lean_design_audit.md`, D1–D20); for provenance,
`lsq812.merged_flags`, `lsq813.skeleton_sha256`, `grille778.skeleton`, `naibbe_harness.noise_model`;
`git log -- phases/PHASE_815_POSITIONAL_CIPHER_MODEL`.

**Not run:** run815.py, fit815.py, test815.py (not imported, no `--help`). No statistic of Currier B or of any model
output was computed. I only read the recorded JSON and log files (field listings and finiteness checks on the smoke
JSON; the smoke values are of scrambled text).

**Scope:** rigor, bookkeeping, provenance, wording. No interpretation.

## Verdict in short

The locked run is correctly set up. It runs BASE/P-REC, the four family-A variants and A/P-REC/SR3. Excluding B1 and
B3 follows the pre-registered rule. The smoke is clean as a pipeline check. One blocking item remains, and it is
text: the descriptive claims about the null fits in section 4.4 contradict the phase's own v2 partial record, and the
fit procedure cannot support them. Three cheap code and text fixes should go in before the lock, because the lock
freezes the checksummed files. One decision about the null families is open.

---

## BLOCKING

### X1. Section 4.4's account of the null fits claims more than the procedure shows, and contradicts the v2 partial record
**Where:** PRE_REGISTRATION.md:158–164 (the "What the null fits show" bullets), the "Edge" column of the table at
150–153, and section 7's FIT NOT REACHED sentence (263–264) if it is applied to these pre-lock records.

**What the records show:**
- **D3 was reached in B1 before the grid was extended.** In the v2 fit (grids up to λ 3, ν 0.30), B1/P-REC at ν 0.30
  had B inside the members' 10–90% band on D3: [−0.029, +0.016] ok (fit815_v2_partial_log.txt:102). It missed D6 (λZ
  at its then-edge 3) and D2. B1/P-NH missed D3 narrowly ([−0.025, +0.012], line 123).
- **The v2.1 fit did not explore that region. It moved ν to the new edge.**
  - D3's median curve is flat from ν 0.30 upward. In pass 1, ν 0.3, 0.4 and 0.5 gave −0.001, −0.002 and −0.001, and
    the coarse argmin chose 0.3 (fit815_log.txt:12).
  - Stage 2 then applied the not-bracketed rule (fit815.py:160–163: take the grid end nearer to B). It moved ν to
    0.50 (fit815_log.txt:17).
  - At ν 0.50 the single null halves D6 and narrows D3's band. B is now outside it: [−0.010, +0.008]
    (fit815_log.txt:28).
  - D6 was evaluated only at ν 0.10 (pass 0, where λZ 3 already gives 0.184, line 4) and at ν 0.50 (pass 1, line 9).
    D6 at ν 0.2–0.3 with λZ above 3 was never evaluated.
  - The extension was made so that an unreached target is not a grid artefact (PRE_REGISTRATION.md:135–137). For B1 it
    did not achieve that aim: it replaced a D6 miss at the old λZ edge with a D3 miss at the new ν edge.
- **Not every B1 knob ended at its grid edge.**
  - B1/P-REC: λJ 5.97 is just under 6, so effectively at the edge.
  - B1/P-NH: λJ ended at 4.97. Stage 2 bisects inside the bracket from the last coarse pass. That bracket was [4, 5],
    computed at ν 0.4 (line 34), and the bisection ran after ν had moved to 0.50 (lines 38–39). λJ stopped at the
    bracket's top, not at the grid edge (6), and was not flagged.
  - The same stale-bracket stop explains B3/P-NH's D2 and D6 misses: λJ 2.98 at the top of [2.5, 3] (lines 81, 86,
    91) and λZ 3.97 at the top of [3, 4] (lines 82, 87, 92). These misses come from the procedure, not from the grid.
- **So "Within these two null designs, no setting reaches B's repeats and B's zone structure together" (line 164) is
  not supported.**
  - Coordinate descent on bounded grids cannot establish that no setting exists.
  - The phase's own record shows D3 reached at ν 0.30 in B1/P-REC.
  - D6 was not searched at that ν.
  - "With every steering strength at its grid edge" (line 161) is also inexact (B1/P-NH λJ).

**What stands:**
- The FIT NOT REACHED label for all four null fits stands. The pre-registered procedure was followed
  (fit815.py:191–192; run815.py:169), and each fit fails verification. B3 fails on D3, at the ν edge: −0.15 to −0.06,
  and D3 fell as the steering strengths rose (lines 54 against 59, 80 against 85). B1 fails on several targets.
- What does not stand is reading these records as an expressibility limit of null designs.

**Fix (text only):**
1. Replace lines 158–164 with this wording (adjust as needed):
   > - **What the null fits show (descriptive, pre-lock; a result of the pre-registered procedure, not a bound on
   >   what null designs can do):**
   >   - One null (B1): D3's median stays at or just below 0 for ν 0.30–0.50 (B +0.015). In the v2 fit (λ ≤ 3,
   >     ν ≤ 0.30), B1/P-REC was inside its 10–90% band on D3 at ν 0.30 but not on D6 (λZ at its then-edge 3) or D2;
   >     P-NH narrowly missed D3. In the v2.1 fit the not-bracketed rule moved ν to the new edge 0.50, because D3's
   >     curve is flat from 0.30. At ν 0.50 the null halves D6 (0.09 against 0.17), lifts the same-start ratio to
   >     about 0.9 (a single null cannot be steered) and narrows D3's band, so that B lies above it. Settings near
   >     ν 0.30 with λZ above 3 were not evaluated.
   >   - Three nulls (B3): at the strengths that reach D2, D6, G2 and SAME on P-REC, D3 stays at −0.15 to −0.08 at
   >     ν 0.50 (the grid edge), and it fell as the steering strengths rose.
   >   - The fit is coordinate descent on bounded grids (λ ≤ 6, λD ≤ 8, ν ≤ 0.50). It found no setting that passes
   >     verification in either null design; it does not show that none exists.
2. Footnote the table's Edge column. These knobs stopped at the upper end of a stage-2 bracket taken from an earlier
   pass's coarse curve, not at the grid edge, and the procedure did not flag them: B1/P-NH λJ 4.97 and λL 5.97; B3/P-NH
   λJ 2.98 and λZ 3.97. B1/P-REC λJ 5.97 is effectively at the edge. Mark B3/P-NH's D2 and D6 misses as procedure
   misses.
3. In line 134, "B1 (one null) reached D3 at ν 0.30" holds for P-REC only. Add "(P-NH narrowly missed)".
4. Section 7: add a separate sentence for the pre-lock records: "B1, B3: the pre-registered fitting procedure did not
   reach B's [targets] with [one / three] reserved nulls within the stated grids (section 4.4); not an
   expressibility limit." Keep the existing FIT NOT REACHED sentence (263–264) for run-time misses only.
5. Do not carry the commit message of 0fd56234 ("three nulls cannot reach B's adjacent repeats") into the write-up.
   For B3 it holds only at the fitted strengths and within ν ≤ 0.50.

---

## SHOULD-FIX (before the lock: the files involved are checksummed)

### S1. A decision on the null families: refit, or record them as untested
- Without B1 and B3, the phase answers its question (PRE_REGISTRATION.md:32–33) for family A only. Family A's D3 and
  single-occurrence share are anticipated outside (section 2).
- The concentrated-null families were the steelman for D3 (design audit D5). After X1 it is open whether one null can
  reach D3 and D6 together.
- **Option (a), preferred if the null steelman should enter the C2080 scope note: a v2.2 refit of B1 and B3 only.**
  - Recompute each knob's coarse curve at the current point before its stage-2 bisection, so that no bracket is
    stale.
  - Pre-state a plateau rule for a knob that is not bracketed: take the grid point whose median is nearest B. Among
    points within one member SE of it, take the one nearest the current value, not the far edge.
  - Optionally add a joint coarse grid over (ν, λZ) for B1.
  - This is legitimate before the lock. Only fitted statistics are computed. Which variants are run is decided blind
    to every held-out statistic. So another blind iteration of the fit does not bias any held-out reading.
  - Disclose it as v2.2 beside v2.1.
- **Option (b): lock as is.** Record in sections 4.4, 7 and 8, and in the proposed C2080 scope note, that one- and
  three-null designs were fitted and did not pass verification under this procedure. They are untested, not shown
  incapable.

### S2. Text that still assumes null-family results
After B1 and B3 dropped out:
- **PRE_REGISTRATION.md:259–262.** "NOT REPRODUCED on D5 or D3 in every decipherable variant … every tested decipherable
  cipher … with these conventions" now covers family A only (no nulls). Add "without nulls" to the sentence. This
  matters most for D3, which the null designs were meant to address and which this run does not test with nulls.
- **251–252.** The "Null families (B1, B3)" reading paragraph: mark it "not applicable in this run (FIT NOT REACHED
  before the lock, section 4.4)".
- **268–270 (registry).** "The null sets actually run" means none. Word the scope note per S1.
- **274.** "Four plaintexts (two in the null families)": the null families were fitted on two plaintexts and not run.
- **48 and 55.** "D5 … open in the null families": not tested. D5 is read in family A only.
- **4.5 table (173–174).** Mark the B1 and B3 rows "FIT NOT REACHED, not run".

### S3. The transcript data file is not checksummed; the merged-line flags depend on it and are not covered by the skeleton assert
- `input_files()` (run815.py:88–106) checksums voynich.py but not `data/transcriptions/interlinear_full_words.txt`
  (voynich.py `DATA_PATH`).
- The skeleton is read from it (grille778.py:55–75) and is protected by the hash assert (run815.py:264–265). That hash
  covers lines, folio, par_initial and keys only (lsq813.py:136–139).
- `lsq812.merged_flags` (lsq812.py:72–81) reads the transcript's `line_key` grouping directly, and the skeleton hash
  does not see it.
  - The merged flags decide which paragraphs enter the line-start statistics for B and every member: G2_FK (a fitted
    target), SAME_RATIO, ASYM, the guards G2L2 and X_ROW_S, and KOFF/K1OFF.
  - My design audit (D12) missed this file.
- **Fix:** add `ROOT / 'data' / 'transcriptions' / 'interlinear_full_words.txt'` to `input_files()`. Optionally store
  `int(sum(merged))` and a hash of the merged-flag vector in `res` beside the skeleton hash.

### S4. The BASE pipeline check omits D4, the main open statistic
- `BASE_TOL` (run815.py:52) gates D2, D3, D5 and D6. D13 asked for D4 as well. D4 is the statistic the reading turns
  on, and a pipeline error specific to it would go uncaught.
- **Fix:** add a D4 tolerance taken from PHASE_757's raw GV1/P-REC/stream arrays
  (`phases/PHASE_757_NAIBBE_RIVAL_PANEL/results/naibbe_raw_offset0.npz`), widened for noise and independent draws as
  for the others. The PHASE_757 INDEX gives variant means of 0.20–1.67. Mirror the change in section 5.1.
- Alternatively, state in 5.1 why D4 is not gated.
- This uses only published-cipher values that are already known, so nothing is unblinded.

---

## NOTE

### N1. The BASE gate firing under scrambling is expected, not a defect (smoke_run815_log.txt:4)
- Scrambling (tokens within lines, lines within paragraphs) removes BASE's junction coupling (D2 0.0003), its adjacent-
  repeat suppression (D3 −0.045) and its order information (D5 0.0001). All three fall outside ranges set for
  unscrambled BASE. D6 is about 0 for BASE either way.
- So the gate is live, not a trivial pass.
- **Side effect:** the smoke exercised no reading branch below "UNRESOLVED (pipeline)". Their inputs were computed,
  finite and of the right type in every variant: fit_missed, outside_discriminating, outside_guards,
  built_in_not_reached, rule_757_778 and size_check. The string assembly is trivial.
- Optional: a no-data check of the hierarchy with synthetic placements.

### N2. Size check 0.00 with 12 members is structural (smoke_run815_log.txt:7 and the same lines for the other variants)
- With 11 other members the smallest attainable p2 is 2/12 ≈ 0.17 > 0.01, so no pseudo-B can be outside. The check can
  fire only in the locked run (999 others; outside means at most 4 at or beyond).
- Not a pipeline problem.

### N3. The rest of the smoke is clean
- 72 of 72 members ok; no non-finite value in any statistic other than the vocabulary statistics.
- types, single-occurrence share, Zipf slope, mean length and top-token share are NaN for every member (D1 holds).
- Any-parse recovery is 1.0 on every checked member; first-parse recovery 0.9899–0.9911.
- Family A writes no nulls.
- SR3 joined slots: median 626.5 of 21,610 slots (2.9%; 3% expected; range 603–677).
- The scrambled-B values are B-side only and carry no reading.

### N4. The G2 target instruments have the same construction but different seeds
- `g2_only` and `lsq813.measure` both use 500 hybrid draws, the same FK coding and the same quasi-G2 computation. B is
  5.80 at the fit's seed and 6.31 at the run's seed (design audit, key numbers).
- The difference sits well inside every family-A verification band: G2 q10 3.4–4.6, q90 7.5–8.1 (fit815.json).
- Line 300's "fit instrument = run instrument" would be more exact as "same construction (500 draws), different
  seeds".

### N5. Lock procedure
- PRE_REGISTRATION.md and scripts/audit/*.py are checksummed (run815.py:94, 105). Fill section 10's "Confirmation pass"
  (line 316) and record the R1 smoke outcome (commit 483d8f00; N1–N3) **before** `--write-checksums`. Otherwise the
  locked run will stop on changed inputs.
- The lock check (run815.py:255–261) confirms that the tag exists and that the inputs match the checksum file. It does
  not confirm that the checksum file is the tagged one. Optional: compare it with `git show phase815-lock:<path>`.
- Optional: record the Python and numpy versions in `provenance()`.

### N6. Status and blindness record
- PRE_REGISTRATION.md:3 still says "v2". Add v2.1 and "fit complete; scrambled smoke done".
- Section 2's "Exposed in design" (58–69) should list the v2 partial fit record (`results/audit/fit815_v2_partial*`,
  fitted statistics only) and the scrambled smoke (vocabulary masked).
- D1's requested one-line rule (no order-invariant statistic on model output before the lock) is implemented in code
  and section 6 R1 but is not stated in section 2. Add it for completeness.

### N7. Stale docstring in lsq815.py:17–18
"Nulls (family B only)" and "(69 strings)" do not match the text: the nulls number 66 after the decryptor filter
(test815_log.txt T7), and the families are now B1 and B3. The text is cosmetic, but the file is checksummed, so fix it
before the lock or leave it.

### N8. Family-A resume verified
The four family-A fits in fit815.json are identical to the v2 partial record in final strengths and in every
verification value. Grid, targets and stages are equal, and `resumed: true` is set. The v2.1 extension touched only
the null-family grids (fit815.py:42–48). It was committed (a70f0dc1) before the extended fit ran, and the partial
record is kept. The extension is legitimate, since it was made before the lock and saw only fitted statistics, and its
procedure is adequately disclosed. Its outcome is not described correctly (X1).

## Design-audit items carried through

- **Carried in code and text:**
  - D1 (smoke masking, run815.py:188–190)
  - D2 (refined fit with verification)
  - D3 (reading hierarchy, run815.py:332–345; roles at 211–217)
  - D4 (any-parse gate at 0.999)
  - D5 (B1/B3; 66-null record)
  - D6 and D7 (section 2; "anticipated" label, run815.py:341)
  - D8 (5.4; rule_757, size check, outside thresholds)
  - D9 (guards)
  - D10 (noise on every member; SR3 variant)
  - D11 (κ 5 shrinkage)
  - D12 (missing checksum file stops the run; plaintexts and noise model checksummed)
  - D14
  - D15–D20
- **Not fully carried:**
  - D13: D4 is missing from the BASE tolerances (S4).
  - D12: the transcript file is uncovered. This gap is new and was missed in my audit (S3).
  - D1: the section 2 rule line is missing (N6).
  - D2/D16: wording only (N4).

---

**Verdict: READY AFTER X1 (fix the section 4.4/7 null-fit wording), with S2–S4 also applied before the lock (cheap;
the files are checksummed) and S1 decided (refit the null families as v2.2, or record them as untested).**
