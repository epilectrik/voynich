# PHASE_815 — Can a decipherable verbose cipher with scribal conventions reproduce Currier B?

**Status:** PRE-REGISTRATION v2 with the v2.1 grid extension and the v2.2 null-family refit (2026-12-12), revised
after the lean-expert design audit (`results/audit/lean_design_audit.md`, D1–D20; five blocking items, all addressed,
section 10) and the confirmation pass (`results/audit/lean_confirmation_pass.md`; section 10).
- Fitting is complete: family A PASS on all four plaintexts; B1 and B3 FIT NOT REACHED under v2.2, which is final
  (section 4.4).
- The scrambled smoke is done (commit 483d8f00). Not locked.
- No held-out statistic (section 4.6) has been computed on any unscrambled model output. The fitting computed only the
  statistics each knob is built to produce.
- **Rule (design audit D1):** no order-invariant or held-out statistic is computed on model output before the lock;
  the smoke masks the vocabulary statistics.

---

## 1. Question and origin

- **Origin.** After PHASE_814 the user asked what fits if Currier B carries coherent information. The best-fitting
  family named was an encoding in which the same underlying unit can be written several ways, with the choice tied to
  position. Its concrete forms (modified verbose or homophonic ciphers) are untested rivals in STATUS_BRIEF §4, and
  C2080's scope says "a modified Naibbe (e.g. line-initial conventions, boundary rules) is a new test". The user
  agreed to build one and run it through the battery ("go ahead", 2026-12-11).
- **The base.** The Naibbe cipher (Greshko 2025, Cryptologia; GV1 tables; PHASE_757's verified harness) is a
  decipherable verbose homophonic substitution cipher of real plaintext. As published it is excluded (C2080): B lies
  outside it on edge-glyph coupling (D2), adjacent repetition (D3), line-zone dependence (D6), order information beyond
  edge coupling (D5), and in 15 of 64 variants on cross-folio trigram recurrence (D4).
- **The modification.** In a verbose homophonic cipher the encoder chooses freely among the homophones of each chunk;
  every choice decodes to the same letters. The published cipher makes that choice with cards. Here it is made with
  the card weights times four scribal conventions, each a ratio taken from Currier B and raised to a fitted strength:
  - **J (junction):** prefer homophones whose first glyph suits the last glyph of the word before;
  - **Z (line zone):** prefer homophones whose first and last glyphs suit the word's place in the line;
  - **L (line state):** for a line's first word, prefer homophones whose first glyph suits the first glyph of the line
    above;
  - **D (avoidance):** for a line's first word, weight homophones that repeat the first glyph of the line above by
    exp(−λD).
  The null families add **nulls**: at each slot, with probability ν, a meaningless token from a small reserved set
  that the reader drops.
- **Q.** Does any decipherable variant whose fitted targets are reached reproduce B on the statistics its
  conventions were not built to produce?

## 2. What is already known, and what is not blind

**B's values are known** for every statistic used here (PHASE_757 panel and descriptives; PHASE_811–813 line-start
statistics; PHASE_814's KOFF). **The published cipher's values are known** (PHASE_757).

**Anticipated outcomes, per statistic** (design audit D6; written before any held-out statistic is computed on model
output):

| Statistic | B | Known reference | Anticipated |
|---|---|---|---|
| D3 (BASE, family A) | +0.015 | PHASE_757 −1.07 to −0.59; v1 family-B pilots at ν 0.025: −0.61 to −0.85 | outside, B above |
| single-occurrence type share | 0.669 | GV1/GV2 0.41–0.54 (PHASE_757); 0.585 with 3% space removal and noise; grille fits 0.45–0.65 (PHASE_778) | outside, B above |
| types | 4,640 | PHASE_757 example 5,666; C2085 GV1 4,255 per 20,000 tokens | direction uncertain; steering lowers types |
| D5 | 0.040 | PHASE_757: B below every variant mean; steering lowers the homophone dilution of chunk order | outside, B below (family A); the null families, where nulls would dilute order, are not run (FIT NOT REACHED, section 4.4) |
| KOFF | excess −0.0004 (at null) | no copying mechanism in the model | in band (a floor; section 4.6) |
| G2L2_FK | z +0.10 (at null) | first-order line state only | in band (a floor) |
| X_ROW_S_FK | z +0.74 (near null) | no mechanism | in band (a floor) |
| D4 | 2.41–2.47 | PHASE_757 GV1/P-REC/stream z +1.75; steering concentrates homophones (raises recurrence) | **open** |

**The expected reading in advance:** NOT REPRODUCED in family A, on D3 and the single-occurrence share. D4 is the main
open statistic. D5 is read in family A only; the null families, where it would have been open, are not run (section
4.4). Family A's D3 is held out but **not blind** (the v1 pilots and
PHASE_757 give it).

**Exposed in design** (model side; built-in statistics, letter recovery, and the null-concentration check):
- v1 design members and the v1 fit (`results/audit/fit815_v1*`): D2, D6, line-start G2 and same-start ratio at several
  settings; the 66-null family's D3 pilots (−0.81 to −0.40 at ν 0.025–0.30).
- The design audit's checks (`results/audit/lean815_*`):
  - built-in statistics at the v1 fitted settings on 20 members;
  - first-parse recovery 0.988–0.995 (two-parse strings, share 0.006 in every variant);
  - null concentration: one null (TOP1, `ch`) reaches D3 −0.012 [−0.065, +0.015] at ν 0.20; three nulls −0.33 to −0.43;
    66 nulls −0.52 to −0.65 (ν 0.10–0.30).
- v2 tests and checks (this revision): same-start ratio 0.882 / 0.513 / 0.228 at λD 0 / 2 / 4 (one P-REC member); any-parse
  recovery 1.0000.
- The v2 fit's pilot and verification values of D2, D6, G2, same-start ratio and (null families) D3: the partial v2
  record (`results/audit/fit815_v2_partial*`), v2.1 (`results/audit/fit815_v2_1*`) and v2.2 (`results/fit815.json`,
  `fit815_log.txt`). These are fitted statistics only. The null families' curves and joint grids include D3 at ν
  0.025–0.05, near family A's no-null setting; family A's D3 is already marked not blind.
- The scrambled smoke (`results/audit/smoke_run815*`): every statistic of scrambled members and of scrambled B, with
  the vocabulary statistics masked. It carries no reading.

**Never computed on unscrambled model output:** D4, D5, G2L2, X_ROW_S, KOFF, K1OFF, types, single-occurrence share,
and D3 in BASE and family A.

## 3. Data

- **Currier B:** the H-track P-placement skeleton of PHASE_812–814 (`lsq812.skeleton`): 21,610 certain word slots,
  blockers at uncertain words, paragraphs as `lsq812.paragraphs`. The run asserts the skeleton hash against PHASE_813.
- **Plaintexts:** PHASE_757's four: P-REC (Latin recipe, Codicillus), P-PHA (Latin pharmacy, Antidotarium), P-ITA
  (Italian, Dante's Inferno), P-NH (Latin prose, Pliny's Natural History); source files checksummed.
- **Cipher:** the published GV1 code and tables (external/naibbe-cipher, commit f2675ec); checksummed.
- **Transcription noise:** PHASE_757's H–F-matched model (ρ 0.068 per token; `noise_model.json`, checksummed), applied
  to every model member, including in the fitting, because B is a transcription (design audit D10).

## 4. Design (`scripts/lsq815.py`)

### 4.1 The cipher's options
- Respacing as published (one-letter chunk with probability 17/36 at each step); the stream starts at a random
  plaintext line; no member cycles its plaintext (design audit).
- Homophones: up to 6 per one-letter chunk, up to 36 per two-letter chunk (prefix × suffix), minus strings equal to a
  one-letter token (the published UNAMBIGUOUS rule). Base weight: card weights (20, 8, 8, 8, 4, 4 of 52).
- **Simplification:** independent draws with the card weights instead of a shuffled deck. Consecutive draws repeat a
  table with probability 0.231 against 0.216 under the deck (design audit D15), which favours the model slightly on D3.
- **Decodability:** every option decodes to its chunk under some parse of the published decryptor (19,050 of 19,050);
  18,947 do so under the first parse (the tables' two-parse strings).

### 4.2 Conventions
- Each convention is an observed-over-expected ratio from Currier B's real text on the skeleton, shrunk toward 1:
  (n + κ) / (E + κ), with E the count expected if the outcome did not depend on the context and κ = 5 (design audit
  D11; the v1 add-0.5 smoothing gave ratios up to 29 on thin rows). The largest ratios are now well supported (J: s→a
  4.9 from 164 pairs; L: q→ch 2.7 from 28).
- **J:** context = the last glyph of the previous token in the same line segment (PHASE_757's adjacency).
- **Z:** context = zone (the line's first position, its last, others; blockers count as positions), applied to the
  first and to the last glyph.
- **L:** context = the first glyph of the line above, same paragraph (PHASE_786 units).
- **D:** a homophone whose first glyph equals the first glyph of the line above is weighted exp(−λD).
- An option's weight is base × J^λJ × Z^λZ × L^λL × D; the encoder draws one option in proportion.
- **The model carries B's tables, not only fitted numbers** (design audit D19): its J, Z and L ratios are B's.

### 4.3 Nulls
- At each slot, with probability ν, the encoder writes a null instead of the next chunk. Null candidates: the published
  prefix entries that are never a whole token and that the decryptor parses as no letters (66).
- **Null sets, chosen by a fixed rule, never from B:** candidates ranked by card weight, then alphabetically. TOP1 = the
  first (`ch`); TOP3 = the first three (`ch`, `cph`, `cth`); ALL = all 66.
- **Families:** A (no nulls), B1 (TOP1), B3 (TOP3). The 66-null family of v1 is kept only as a record: **FIT AT GRID
  EDGE, D3 not reached** (ν 0.30, D3 about −0.43 against B's +0.015), scoped to that null set (design audit D5); it is
  not run.

### 4.4 Fitting (pre-lock; `scripts/fit815.py`; `results/fit815.json`, `fit815_log.txt`)
- Knobs and their fit statistics: λJ on D2, λZ on D6, λL on PHASE_811's G2 z (FK, N, 500 draws), λD on the same-start
  ratio, ν on D3 (B1, B3). Every member is written with transcription noise before measurement.
- Fits: A × {P-REC, P-PHA, P-ITA, P-NH}; B1 and B3 × {P-REC, P-NH}.
- **Stage 1:** coordinate descent on coarse grids (λJ, λZ, λL ∈ {0.5 … 3}; λD ∈ {0, 1, 2, 3, 4, 6}; ν ∈ {0.025 …
  0.30}), 10 members per point, two passes.
- **Stage 2:** for each knob, bisection between the coarse neighbours that bracket B's value, 30 members per
  evaluation, 4 halvings; passes repeated (at most 3) until no knob moves by more than 0.05 (ν 0.01). A knob whose
  coarse curve does not bracket B's value stays at its grid edge and is flagged.
- **Stage 3 (verification gate):** 50 fresh members at the final point. **PASS if B lies inside the members' 10–90%
  band on every fitted target** (D2, D6, G2; D3 in B1 and B3). The same-start ratio is reported separately: a target
  where reachable (section 4.6).
- **A variant whose fit fails verification is not run**; it is recorded as FIT NOT REACHED (pre-lock). The SR3 variants
  use the P-REC fit of their family.
- **v2.1 grid extension (2026-12-12, before the lock).** The first v2 fit (stopped at oracle-c2's HOLD; record
  `results/audit/fit815_v2_partial*`) verified all four family-A fits on every target, including the same-start ratio.
  The null families stopped at the grid edges without reaching their targets: B1 (one null) reached D3 at ν 0.30 but
  not D6 (0.10–0.11 at λZ 3, the edge) nor, for P-REC, D2; B3 (three nulls) did not reach D3 (−0.10 at ν 0.30). So
  that an unreached target is not an artefact of the grid, the null families' grids are extended (λ up to 6, λD up to
  8, ν up to 0.50); family A's grid and its four fits are unchanged (the fit is deterministic and resumes them). A
  null rate of 0.40–0.50 (nearly every other word a null) is far beyond historical practice; a fit that needs it is
  stated so.
- B's targets with the fit instruments: D2 0.2278, D6 0.1718, G2 z +5.80, same-start ratio 0.555, D3 +0.0148.
- **v2.1 fitted values and verification** (record `results/audit/fit815_v2_1*`; commit 0fd56234; 50 fresh members,
  the members' 10–90% band; "edge" as flagged by the v2.1 procedure, see the note under the table):

| Fit | λJ | λZ | λL | λD | ν | Edge | Verification | Members' 10–90% band where B (D2 0.2278, D6 0.1718, G2 +5.80, SAME 0.555, D3 +0.0148) lies outside |
|---|---|---|---|---|---|---|---|---|
| A/P-REC | 1.5469 | 2.2344 | 1.9844 | 1.6562 | 0 | — | **PASS** (SAME reached) | — |
| A/P-PHA | 1.5781 | 2.2344 | 2.0156 | 1.7812 | 0 | — | **PASS** (SAME reached) | — |
| A/P-ITA | 1.6719 | 1.9531 | 2.2656 | 2.0312 | 0 | — | **PASS** (SAME reached) | — |
| A/P-NH | 1.6094 | 2.3594 | 2.1094 | 1.6562 | 0 | — | **PASS** (SAME reached) | — |
| B1/P-REC | 5.9688 | 6 | 6 | 8 | 0.50 | λZ, λL, λD, ν | FAIL | D2 [0.206, 0.223]; D6 [0.084, 0.094]; SAME [0.855, 0.971]; D3 [−0.010, +0.008] |
| B1/P-NH | 4.9688 | 6 | 5.9688 | 8 | 0.50 | λZ, λD, ν | FAIL | D2 [0.174, 0.189]; D6 [0.086, 0.095]; G2 [+2.76, +5.75]; SAME [0.847, 0.973]; D3 [−0.011, +0.007] |
| B3/P-REC | 3.6562 | 4.4062 | 5.6562 | 2.8438 | 0.50 | ν | FAIL | D3 [−0.147, −0.083] |
| B3/P-NH | 2.9844 | 3.9688 | 5.5312 | 2.5938 | 0.50 | ν | FAIL | D2 [0.170, 0.182]; D6 [0.154, 0.168]; D3 [−0.108, −0.060] |

- **Edge flags in v2.1 (confirmation pass X1).** Some flagged or unflagged stops were not at the grid edge: stage 2
  bisected inside brackets taken from an earlier pass's coarse curve, so B1/P-NH λJ 4.97 and λL 5.97 and B3/P-NH λJ 2.98
  and λZ 3.97 stopped at the top of a stale bracket (B3/P-NH's D2 and D6 misses are procedure misses). And the
  not-bracketed rule moved B1's ν to the far edge (0.50) along a flat D3 curve, although the v2 fit had B1/P-REC inside
  its D3 band at ν 0.30 (P-NH narrowly missed); D6 at ν 0.2–0.3 with λZ above 3 was never evaluated.
- **What the v2.1 null fits show (descriptive, pre-lock; a result of that procedure, not a bound on what null designs
  can do):**
  - One null (B1): D3's median stays at or just below 0 for ν 0.30–0.50 (B +0.015). At ν 0.50 the null halves D6 (0.09
    against 0.17), lifts the same-start ratio to about 0.9 (a single null cannot be steered) and narrows D3's band so
    that B lies above it.
  - Three nulls (B3): at the strengths that reach D2, D6, G2 and SAME on P-REC, D3 stays at −0.15 to −0.08 at ν 0.50
    (the grid edge), and it fell as the steering strengths rose.
  - The v2.1 procedure found no setting that passes verification in either null design; it does not show that none
    exists.
- **v2.2 refit of the null families (2026-12-12, before the lock; confirmation pass X1 / S1).** Because the null
  families are the steelman for B's adjacent repeats (design audit D5) and v2.1's search was procedure-limited, B1 and
  B3 are refitted once more, on the same grids and targets, with a corrected procedure fixed here before it runs
  (`scripts/fit815.py` v2.2):
  - after stage 1, a joint coarse grid over (ν, λZ) scored on D3 and D6 together (squared distances to B in units of
    the members' SD, taken as the grid median of the per-point SDs), 10 members per point; the best point is taken;
  - in stage 2, each knob's coarse curve is recomputed at the current point before its bisection (no stale bracket);
  - a knob whose fresh curve does not bracket B goes to the grid point whose median is nearest B, or, among grid points
    within one SE of that median, to the one nearest the current value (no jump to the far edge along a plateau);
  - a knob is flagged as at the edge only if it ends on the grid's first or last point;
  - fresh seeds; verification as before (50 fresh members, 10–90% band on D2, D6, G2 and D3).
  - Only fitted statistics are computed, so every held-out statistic stays blind. **v2.2 is final whatever it shows:**
    a null fit that passes is run (with its SR3 variant); one that fails is FIT NOT REACHED under v2.2 and is
    described as a result of this procedure, not as an expressibility limit. Family A's fits are unchanged (resumed).
- **v2.2 fitted values and verification** (`results/fit815.json`, `fit815_log.txt`; 50 fresh members, the members'
  10–90% band; "edge" = ends on the grid's first or last point):

| Fit | λJ | λZ | λL | λD | ν | Edge | Verification | Members' 10–90% band where B (D2 0.2278, D6 0.1718, G2 +5.80, SAME 0.555, D3 +0.0148) lies outside |
|---|---|---|---|---|---|---|---|---|
| B1/P-REC | 4.1562 | 6 | 5 | 8 | 0.40 | λZ, λD | FAIL | D6 [0.120, 0.133]; SAME [0.766, 0.936]; D3 [−0.017, +0.009] |
| B1/P-NH | 6 | 6 | 5 | 4 | 0.50 | λJ, λZ, ν | FAIL | D2 [0.204, 0.216]; D6 [0.085, 0.094]; G2 [+2.14, +5.61]; SAME [0.878, 0.994]; D3 [−0.010, +0.011] |
| B3/P-REC | 2.4219 | 3.2812 | 3.7812 | 2.3438 | 0.50 | ν | FAIL | D2 [0.134, 0.148]; D6 [0.143, 0.152]; D3 [−0.101, −0.039] |
| B3/P-NH | 3.0312 | 3.9062 | 4.9062 | 2.5938 | 0.40 | — | FAIL | D3 [−0.127, −0.061] |

- **Joint (ν, λZ) grid** (10 members per point, the other knobs at their stage-1 values): best points B1/P-REC ν 0.15,
  λZ 5 (D3 −0.024, D6 0.167); B1/P-NH ν 0.20, λZ 6 (D3 −0.020, D6 0.172); B3/P-REC ν 0.30, λZ 4 (D3 −0.154, D6 0.176);
  B3/P-NH ν 0.40, λZ 4 (D3 −0.106, D6 0.172). Highest D3 median anywhere on the joint grid: +0.005, +0.007, −0.115,
  −0.062 (B +0.015).
- **What the v2.2 null fits show (descriptive, pre-lock; a result of this procedure on bounded grids, not a bound on
  what null designs can do; stage 2 stopped at its three-pass cap in all four fits, unconverged):**
  - **One null (B1): on these grids (λZ ≤ 6, λD ≤ 8), the null rate traded D3 against D6 and the same-start ratio.**
    - On the joint grid, D3 and D6 came near B together only at its two best points (ν 0.15 / λZ 5 and ν 0.20 /
      λZ 6). There D3 was −0.017 to −0.039.
    - D3's median reached zero only at ν 0.40–0.50, and once at ν 0.30 on a stage-2 curve. Its highest stage-curve
      median was +0.006 (B +0.015).
    - Stage 2 moved ν to 0.40 / 0.50. There, with λZ at its maximum, D6 was 0.13 / 0.09 and the same-start ratio
      0.86 / 0.95, and B lies just above D3's band.
    - Search points were scored only on their own knob's target (D3 and D6 jointly on the joint grid). So no claim is
      made about settings that were not scored on all targets.
  - **Three nulls (B3): D3's median stayed below B at every point evaluated.** It was at most −0.025 (P-REC) and
    −0.052 (P-NH) on the stage curves, and at most −0.11 and −0.06 on the joint grid. In P-REC's stage-1 curves D3 fell
    as the steering strengths rose. B3/P-NH reached every other target, including the same-start ratio, and missed
    only D3. B3/P-REC's D2 and D6 misses are procedure misses: ν moved from 0.30 to 0.50 as the last step of the last
    pass, after all four strengths had been fitted at 0.30. D3's median at ν 0.30 was also below B (−0.06 to −0.09).
  - **Consequence (pre-registered above; v2.2 is final): all four null fits are FIT NOT REACHED and are not run.**
    - The locked run is BASE/P-REC, the four family-A variants and A/P-REC/SR3.
    - The null designs stay untested on every held-out statistic. Adjacent repetition (D3) is read only in family A,
      without nulls.

### 4.5 Variants (`scripts/run815.py`; 1,000 members each; every member noised)

| Variant | Plaintext | Strengths, nulls, space removal |
|---|---|---|
| BASE/P-REC | P-REC | no steering, no nulls (the published choice, independent draws); pipeline check only, no reading |
| A/P-REC, A/P-PHA, A/P-ITA, A/P-NH | each | fitted λ; no nulls |
| A/P-REC/SR3 | P-REC | A/P-REC's λ; 3% space removal (a slot takes two chunks written as one word; the first part steered on its first glyph, the second on its last) |
| B1/P-REC, B1/P-NH, B1/P-REC/SR3 | | fitted λ and ν; one null. **FIT NOT REACHED (v2.2, section 4.4); not run** |
| B3/P-REC, B3/P-NH, B3/P-REC/SR3 | | fitted λ and ν; three nulls. **FIT NOT REACHED (v2.2, section 4.4); not run** |

Seeds `[815, variant, member]` (encoding), `[…, 1]` (noise), `[…, 3]` (statistics); B `[815, 99]`. Smoke: seed base 8150.

### 4.6 Statistics and their roles

| Role | Statistics | Use |
|---|---|---|
| **fitted targets** | D2, D6, G2_FK; the same-start ratio where its fit verified; D3 in B1, B3 (not run) | must be reached (5.3) |
| **built in, not fitted** | ASYM_FK; the same-start ratio where its fit did not verify | reported; "B outside on [statistic], built in, not reached" |
| **discriminating held-out** | D3 (BASE and family A only; anticipated), D4, D5, types, single-occurrence share | decide the reading |
| **guards** | KOFF, G2L2_FK, X_ROW_S_FK | floors for this model class: B and the model are both near null, so they detect overshoot only (design audit D9) |
| descriptive | Zipf slope, mean token length, maximum identical run, top-token share, ASYM_TRIM_FK, G2 per-pair excess, K1OFF | reported |

- D3 and D4 were certified by controls that do not build them in (PHASE_757, 778). D5 was certified only by a control
  that builds it in (M1); an outside D5 is stated so. Types and the single-occurrence share were never certified;
  their member spread is small, so small gaps reach p2 ≤ 0.01 (section 5.4).
- G2 z is not scale-free; its per-pair excess is reported beside it (design audit D17).

## 5. Gates, placement and the reading

### 5.1 Gates
- **Decipherability:** on every chunk of the first 20 members of each variant (before space removal and noise; nulls
  excluded), the share recovered under some parse of the published decryptor is at least 0.999. First-parse letter
  recovery (PHASE_757's measure) is reported as descriptive.
- **BASE pipeline check** (design audit D13): BASE's members' medians must lie within D2 [0.002, 0.015], D3 [−1.3,
  −0.4], D4 [0.3, 2.5], D5 [0.03, 0.15], D6 [−0.01, 0.02] (PHASE_757's published-cipher ranges, widened for noise and
  independent draws). If not, every reading is UNRESOLVED (pipeline). BASE itself gets no reading.
  - D4 was added at the confirmation pass (S4). Its source is PHASE_757's GV1/P-REC member medians, 0.92–1.79 across
    the 8 layouts; the stream layout with noise gives 1.00.
  - Under the scrambled smoke the gate fires by design, since scrambling removes D2, D3 and D5.
- **Bad members:** more than 5% failed members makes a variant UNRESOLVED.

### 5.2 Placement
B's value on each statistic is placed against the variant's members with PHASE_812's `place`: outside at p2 ≤ 0.01 (at
most 4 of 1,000 at or beyond B), in band at 5–95%, otherwise tail.

### 5.3 The reading (checked in this order)

| Reading | Condition |
|---|---|
| UNRESOLVED (pipeline) / UNRESOLVED / NOT DECIPHERABLE | as in 5.1 |
| **FIT NOT REACHED on [targets]** | B outside on a fitted target; held-out placements reported as descriptive, no NOT SEPARATED reading |
| **NOT REPRODUCED on [statistics]** | B outside on a discriminating held-out statistic (family A's D3 marked "anticipated") or on a guard (marked "overshoot") |
| **NOT SEPARATED on [the discriminating statistics]; guards at the floor** | none outside |

Every reading also states the built-in statistics B lies outside of ("B outside on SAME_RATIO, built in, not
reached").

### 5.4 Reported with every variant (design audit D8)
- **PHASE_757/778's locked exclusion rule, for comparison:** outside = B beyond the members' [min, max] and |z| > 3.09;
  a variant excludes with at least two outside, including D3 or D4. Counted: D3 (family A only), D4, D5.
- **Size check:** members 0–49 as pseudo-B, each placed against the other members under the same rule; the share that
  would read NOT REPRODUCED (expected about 0.08 under exchangeability). If it exceeds 0.15, readings are given per
  statistic only.
- **Outside thresholds:** per statistic, the members' 0.4% and 99.6% quantiles: the interval B must leave to be called
  outside. A NOT SEPARATED reading is bounded by them.
- NOT REPRODUCED is a placement label, weaker than the exclusion rule. It is never called an exclusion.

## 6. Rule check
- **R1 scrambled smoke** (`PHASE815_SMOKE=1`): every model member and B scrambled (tokens within lines, lines within
  paragraphs), vocabulary statistics of model members masked (design audit D1), seed base 8150; pipeline and finiteness
  only, no thresholds.
- **R2 fit verification** (section 4.4, stage 3): a gate.
- **R3 BASE pipeline check** (section 5.1): a gate, in the run.
- **R4 size check, R5 outside thresholds** (section 5.4): in the run.
- No new positive control is needed for D3 and D4 (certified in PHASE_757/778); the guards are not decision-bearing
  beyond overshoot.

## 7. Reading (pre-written)

Every reading names: the statistics; that the guards are floors; that the model carries B's J, Z and L tables and
fitted strengths; that the GV1 tables were tuned on B by their author.

- **Family A (no nulls).**
  - NOT REPRODUCED on D3 (anticipated) adds only one thing to C2080: these conventions do not change the cipher's
    suppression of adjacent repeats.
  - On the other statistics: "A decipherable verbose homophonic cipher of [plaintext], with its homophone choice
    steered by junction, line-zone, line-state and avoidance conventions fitted to Currier B, is [not separated from /
    outside] B on [statistics]."
- **Null families (B1, B3).** Not applicable in this run: FIT NOT REACHED before the lock (section 4.4). The text that
  would have applied: the family-A text, with "and [one / three] reserved nulls at rate ν" added, and without adjacent
  repetition among the statistics read (it is fitted there).
- **B1, B3 (pre-lock record):** "The pre-registered fitting procedure (v2.2) did not reach B's [targets] with [one /
  three] reserved nulls within the stated grids (λ ≤ 6, λD ≤ 8, ν ≤ 0.50; section 4.4). This is not an
  expressibility limit, and the null designs are untested on every held-out statistic."
- **NOT SEPARATED** (if it applies): "… is not separated from Currier B on D4, D5, types and single-occurrence share
  [and D3 in family A], within the outside thresholds stated; the guards are at the floor." This would be the first
  content-carrying model the project has not separated from B on these statistics. It is not evidence that B is a
  cipher, nor of any content: other statistics are untested, the conventions and tables come from B, and the GV1
  tables were tuned on B. **Any sentence relating it to B carrying content is echo-class and needs the user's
  sign-off.**
- **NOT REPRODUCED on D5 or D3** in every decipherable variant: "B's [statistic] lies outside every tested
  decipherable cipher of real plaintext with these conventions and without nulls [side]." (The run contains no null
  variant, so the sentence covers family A only; D3 with nulls is untested.) For D5, in PHASE_757's framing: B carries less
  token-to-token order information than these decodable encryptions of real text. Scoped to this family and these
  conventions.
- **FIT NOT REACHED at run time** (a run variant on which B falls outside a fitted target with 1,000 members): "within
  this cipher's homophone choice, the conventions at the fitted strengths could not produce B's [statistic]." The
  pre-lock null-fit records use the B1/B3 sentence above.
- **Every reading:** "This is a measurement about one cipher family with conventions fitted to B. It is not evidence
  about what produced B, and supports no reading of B's content."

**Registry (proposed at the write-up):** one Tier-2 row (measurement about a generator family); a C2080 scope note
naming the exact form tested (GV1 tables, independent draws, stream layout, J/Z/L/D steering, no nulls). The note
also states that one- and three-null designs were fitted and did not pass verification under the pre-registered
procedure (v2.2). They are untested, not shown incapable. The same scope goes in STATUS_BRIEF §4's "modified verbose
ciphers" entry. No Tier-0 change.

## 8. Not excluded, and limits (whatever the result)
- One table family (Greshko's, tuned on Currier B by its author), one respacing rule, stream layout only (design audit
  D18), four plaintexts in family A. The null families were fitted on two (P-REC, P-NH) and not run.
- Conventions as defined here (first/last glyph ratios, line-start avoidance); other conventions, other units
  (syllables, words) and other null designs are untested.
  - The 66-null set is recorded at its grid edge only.
  - The one- and three-null sets are FIT NOT REACHED under v2.2 (section 4.4). They are untested on the held-out
    statistics.
  - Ciphers with nulls are therefore untested on every held-out statistic, including adjacent repetition.
- Independent card draws instead of a deck.
- Strengths fitted per plaintext; the SR3 variants reuse the P-REC fit.
- Not tested: word-level codebooks, syllable codebooks with spelling variation, other verbose ciphers, position-keyed
  word tables.

## 9. Files
| File | Role |
|---|---|
| `scripts/lsq815.py` | cipher options, null sets, B's convention tables, encoder, decipherability, the G2 fit statistic |
| `scripts/fit815.py` | the fitting (section 4.4) |
| `scripts/run815.py` | the locked run (`PHASE815_SMOKE=1`: scrambled smoke) and the checksum step |
| `scripts/audit/test815.py` | structural tests |
| `scripts/audit/lean815_*.py` | the design audit's checks |

Lock step: `python scripts/run815.py --write-checksums`; commit; tag `phase815-lock`. A run with `ALLOW_UNLOCKED`
set bypasses the lock checks (it is recorded in the provenance) and carries no reading.

## 10. Audit record

**Design audit (lean-expert, `results/audit/lean_design_audit.md`).**

| Item | Severity | Fix in v2 |
|---|---|---|
| D1 | blocking | the smoke masks the vocabulary statistics of model members |
| D2 | blocking | fitting refined (bisection, 30 members) and verified on 50 fresh members against a pre-registered tolerance (10–90% band); fit and run instruments of the same construction (G2 with 500 draws), with different seeds (B 5.80 at the fit's seed, 6.31 at the run's; inside every family-A band) |
| D3 | blocking | reading hierarchy with FIT NOT REACHED; fitted targets separated from built-in-not-fitted statistics; per-family reading text; the avoidance convention D added and fitted to the same-start ratio, reported separately where not reached |
| D4 | blocking | decipherability gated on any-parse recovery (≥ 0.999 on every chunk of 20 members); first-parse recovery descriptive |
| D5 | blocking | concentrated-null families B1 (TOP1) and B3 (TOP3), chosen by card weight; the 66-null family kept only as a FIT AT GRID EDGE record |
| D6 | should-fix | anticipated outcomes per statistic (section 2) |
| D7 | should-fix | family A's D3 labelled held out, not blind, anticipated; reading split |
| D8 | should-fix | NOT REPRODUCED never called an exclusion; PHASE_757/778 rule reported; size check; outside thresholds; certification notes |
| D9 | should-fix | KOFF, G2L2, X_ROW_S are guards (overshoot only) |
| D10 | should-fix | noise on every member (fit and run); SR3 + noise variant per family |
| D11 | should-fix | observed-over-expected ratios shrunk toward 1 (κ = 5) |
| D12 | should-fix | missing checksum file stops the locked run; plaintext sources and the noise model checksummed |
| D13 | should-fix | BASE pipeline tolerances; no reading |
| D14 | should-fix | run815's roles, "reached" fields and BASE handling |
| D15–D19 | note | stated in sections 4 and 8 |
| D20 | note | section 7's echo-class sentence; registry scope |

**Confirmation pass (lean-expert, `results/audit/lean_confirmation_pass.md`; read-only, no statistic computed).**
Verdict: READY AFTER X1, with S2–S4 applied and S1 decided.

| Item | Severity | Disposition |
|---|---|---|
| X1 | blocking | the v2.1 null-fit account overclaimed; section 4.4 rewritten (edge-flag note; descriptive, "not a bound") and section 7 given a separate pre-lock sentence |
| S1 | should-fix | option (a): the v2.2 refit of B1 and B3, procedure fixed and committed before it ran (d1805eb2), final whatever it showed; result FIT NOT REACHED for all four (section 4.4) |
| S2 | should-fix | text rescoped to the run's content (family A, no nulls): sections 2, 4.5, 7 (null-family paragraph, D3/D5 sentence, registry scope) and 8 |
| S3 | should-fix | transcript file checksummed (6de7d667) |
| S4 | should-fix | D4 in the BASE pipeline gate, from PHASE_757's GV1/P-REC medians (6de7d667; section 5.1) |
| N1–N3 | note | R1 scrambled smoke (483d8f00): 72 members, 0 failed, every non-masked statistic finite; the BASE gate fires under scrambling as designed; size check 0.00 with 12 members is structural. No change |
| N4 | note | D2 row: same construction, different seeds |
| N5 | note | this record filled before `--write-checksums`; the run checks that the checksum file is the tagged one, and records the Python and numpy versions |
| N6 | note | status line, the D1 rule (top), exposures (section 2) |
| N7 | note | `lsq815.py` docstring corrected (66 nulls; B1/B3; convention D) |
| N8 | note | family-A resume verified; no change |

**Re-confirmation after v2.2 (lean-expert, `results/audit/lean_reconfirmation_v2_2.md`; read-only).** Nothing
blocking. Every number in section 4.4 matches the record; the procedure-miss account holds; the N5 check is correct;
S2 is applied.
- Applied: FIX 1–3 (the B1 and B3 wording in section 4.4 scoped to the points evaluated; the three-pass cap stated),
  NOTE 1–4 (B3/P-REC wording, the joint-grid SD, the v2.2 exposure citation, "(not run)" in section 4.6), and the
  ALLOW_UNLOCKED sentence (section 9).
- Not done: the optional re-smoke.
  - The D4 gate reads a statistic every member already carries (run815's ALL_STATS; computed in the smoke).
  - The N5 check runs before any member is generated, and the run stops if it fails. Its no-tag branch was exercised
    at the commit before the lock (provenance call: tag absent, check False).
