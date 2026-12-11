# PHASE_812 — lean-expert confirmation pass (pre-lock)

## What I read

- `PRE_REGISTRATION.md` v2;
- `lsq812.py`, `run812.py`, `cal812.py`;
- `results/cal812_log.txt` and `results/audit/cal812_relabel.txt`;
- `results/audit/smoke_run812_log.txt`;
- `scripts/audit/scramble_null812.py`, `cal812_relabel.py`.

## Blindness record

No statistic was computed on an unscrambled generated member. I ran two new checks, both on B-derived plants only:

| Script | What it checks |
|---|---|
| `scripts/audit/lean812_rowlink.py` | X_ROW_S power on COPY, NEG and POS (100 each, 300 draws) |
| `scripts/audit/lean812_align_cost.py` | null-sampler cost under a same-start excess (18 members per setting) |

Newly exposed:
- B's X_ROW_S z: +0.89 (300 draws, reference seed);
- B's longest interiors: 17, 21, 21, 22, 26 lines.

## Findings

### E1 — SHOULD-FIX: D1 is resolved well enough to lock; extend the excess guard to R15

**Verdict.** The FK + R15 + excess guard combination is sound for the error that matters: a false NOT REPRODUCED
(B above) caused by scale.
- **FK is right for Timm.** For the case D1 was about (Timm, whose extra start glyphs come from mutations and folio
  heads; K_R15 12–19), FK is on B's scale (null sd 12.8–12.9 against 13.3). FK is the right primary there.
- **R15 disagreement already protects the label.** If R15 disagrees with FK, the label is TAIL.

**The INFL miss does not count against FK.** Its expectation was ill-posed: INFL dilutes B's dependence (about 28% of
pairs touch a replaced start). It does not hold the dependence fixed while widening the inventory, so "FK above R15"
was not a test of D1.

**What INFL does show is FK's failure mode.** A rare glyph that outnumbers a structured low-frequency glyph pushes the
structured one into OTHER (here plausibly B's `p`). Then:
- R15 and FK can be biased in the same direction, so their agreement no longer protects the label;
- the FK excess guard shares FK's failure mode.

The R15 excess is the measure that is robust to noise categories: extra categories raise the null mean, not the
excess. In the design audit's demonstration, 15% of starts replaced by rare letters changed R15's excess from 78 to 77
and FK's to 73.

**Fix.** The guard fires if B's excess lies inside the members' 5–95% band in EITHER coding (FK or R15), on every
statistic on which B was outside on z.
- It still only moves labels away from NOT REPRODUCED.
- Store `G2_R15_EX` and `ASYM_R15_EX` in the member rows. `run812` already stores R15 excess in `row['excess']`.
  This is a one-line change.

### E2 — SHOULD-FIX: D2 is resolved; one gap in the reading, shown by OVER

**What is resolved.** Labels carry their side, and the code implements it (`core_label`, `ensemble_label`).

**The OVER result.** OVER (members' median G2 z +9.8, 1.65× B's) reads TAIL (B low) because the ensemble is wide. The
rule is working as written, but §7 then under-reports this case:
- "Any REPRODUCED or overshoot is reported first" leaves out TAIL (B low);
- yet TAIL (B low) is how a generator at well above B's magnitude will usually read.

**Fix.**
- Report TAIL (B low) first as well.
- Its per-ensemble reading: "this generator produces start-to-start dependence at or above B's magnitude; B lies in
  its lower tail."
- State in §5 that the overshoot label needs clear separation, and that a chain-like generator at about 1.65× B's z
  read TAIL (B low) in the rule check.

### E3 — NOTE: D4 is resolved in substance; of the three misses, only COPY needs a change

| Miss | Rule change? | Why |
|---|---|---|
| OVER | none | wording only (E2) |
| INFL | none | E1 extends the guard |
| COPY | yes, a qualifier change | E4 |

The plant family itself is adequate:
- the dilution ladder is monotone (0, 0, 30, 148 members ≥ B on G2);
- expectations were written first, with the file's hash in the log;
- the relabel with the fixed skip bound reproduces all nine labels.

### E4 — SHOULD-FIX (strongly recommended): add a pooled line-above statistic to the confinement qualifier

**Problem.** As COPY showed, the confinement qualifier has almost no power against composition copying. Each X_*
statistic sees one position in about nine of line N. Yet copying from a uniformly chosen word of the line above is
exactly how the Timm port links lines (25% of words). So "differs in confinement" will essentially never fire for
Timm, and a Timm REPRODUCED or TAIL would read "no qualifier".

**Check** (`lean812_rowlink.py`; B-derived plants; FK; same N draws). The statistic is X_ROW_S: independence G2,
diagonal included, between the first glyph of every word 2..n of line N and the start of line N+1. Each word counts
once.

| Corpus | X_ROW_S median z | B's position |
|---|---|---|
| B | +0.89 | — |
| COPY plant | +6.79 (q05 +5.24, q95 +9.02) | B below all 98 members (2 sampler skips at the default cap) |
| NEG | −0.18 | B at the 84th percentile |
| POS | −0.16 | B at the 84th percentile |

So X_ROW_S separates the COPY plant from B completely, where X_W2_S reached only p2 0.078.

**Fix.**
- Add X_ROW_S_FK to the confinement qualifier, with a matching R15 record.
- Re-run cal812's COPY plant (expected: the qualifier fires, B below).
- Update the qualifier false-flag count (8 statistics, about 8%).

It remains a descriptive qualifier and does not change labels.

### E5 — BLOCKING: TimmAligned will probably end UNRESOLVED, because the null sampler stalls on a same-start excess

**The mechanism.** In TimmAligned a line start copies the start above with p = 0.25. It is exact 55% of the time,
and most mutated copies keep the first glyph unit. So about 20% or more of starts repeat the start above, on a base
with no avoidance.

**Check** (`lean812_align_cost.py`; B-derived, starting from B's 0.555 ratio). Plant ALIGN_p: each interior line
after the first takes the first word of the line above with probability p.

| Plant | SAME_RATIO median | Status | Time |
|---|---|---|---|
| ALIGN_0.15 | 1.17 | 18 of 18 ok | max 4 s |
| ALIGN_0.25 | 1.40 | 13 ok, 2 retried, **3 of 18 skipped even at the 20 M cap** | up to 57 s per member |

**Why the expected result is UNRESOLVED.**
- TimmAligned starts from a base same-start ratio of about 1.0, not 0.555, so its excess will be larger than
  ALIGN_0.25's.
- The skip share will therefore exceed 5%, and the label will be UNRESOLVED by share.
- The pool smoke could not show this: scrambled members sit near the expected same-start count.

**The other ensembles are not affected.** The ensembles with an exposed same-start excess (the reset grilles,
1.08–1.24) are in ALIGN_0.15's range.

**Fix** (any one, before the lock):
- **(a) A fallback sampler.** When the 20 M retry fails, use an exact-target fallback sampler: Metropolis swaps of
  readable lines, accepted only if the paragraph's same-start count is unchanged (uniform target on the constraint
  set; `lsq811._metropolis` with a flat weight, `keep_same`), started from the observed order, with burn-in and
  thinning.
  - Certify it against rejection draws on B and ALIGN_0.15: equal null mean and sd of G2 and ASYM within Monte
    Carlo error.
  - Record which members used it.
- **(b) Drop TimmAligned.**
- **(c) Keep it with a pre-written expectation of UNRESOLVED.** That would make it padding.

**What TimmAligned actually tests.** Exact vertical copies land on the diagonal, and the design blanks and conditions
the diagonal away. TimmAligned therefore tests the off-diagonal links built by mutated first units, which are aimed
mostly at rare letters (OTHER under FK). It does not test "vertical copying" as such. State this in §2 and §8.

**The aligned definition is reasonable as a stress variant**: copying by readable position, clipped to the line
above. The original p2_battery is uniform, and adding the variant is right given D11.

### E6 — SHOULD-FIX (fix before the lock; trivial): two pre-written sentences are false for TimmAligned

**Problem.**
- §1: "The property shared by all of them is the absence of any rule that ties a line's first word to the first word
  of the line above."
- §7's REPRODUCED reading: "with no rule tying line starts together".

TimmAligned ties the start to the start above (p 0.25 of copies). Both sentences are false for that ensemble.

**Fix.**
- Name the property per ensemble.
- For TimmAligned, a REPRODUCED reads: "a vertical copier with mutation reaches B's magnitude off the diagonal; its
  same-start excess (C2101) still separates it from B."

### E7 — NOTE: one skip can make a label UNRESOLVED at the band edge

The skip bound compares categories after filling every bad member at ±10⁹. At R = 1,000, one skip can move q05 or q95
enough to switch REPRODUCED ↔ TAIL when B sits at a band edge, which gives UNRESOLVED from a single skip.
- This errs on the conservative side, so it is acceptable.
- Say so in §5 ("UNRESOLVED by the bound can arise from a single skip at a band edge"), so that it is not read as a
  sampler problem.

### E8 — NOTE: a code detail in the excess guard

The guard's placement uses every `ok` row, including members with a non-finite z, which are counted as bad elsewhere.
- This is harmless; excess is finite when z is not.
- For consistency, use the same member set as the z placement.

### E9 — NOTE: bookkeeping

- §10 D9 says "85 pairs in two workers"; the smoke log says 90. Correct §10.
- §2's B table omits B's N_B4 values (G2_B4, ASYM_B4 on this skeleton, computed with the reference seed in cal812).
  Add them, and X_ROW_S +0.89 if E4 is adopted.
- §9 should say how `input_checksums812.json` is written: the command, and that it is committed in the lock commit.
  `run812` reads the file but does not write it.

### E10 — NOTE: checked and found correct

- **Seeds and determinism**: 96 of 96 members identical across workers.
- **The retry** restores `Q.MAX_PROPOSALS` in `finally`.
- **N_B4 failures** are isolated from the primaries.
- **Per-member errors** are counted as bad.
- **`check_alignment`** is applied to raw output, before `on_skeleton` truncates.
- **`input_files()`** covers the generator code, the parameter files, the Naibbe tables and the P-REC plaintext
  (`codicillus_complete_latin.txt`).
- **The FK identity**: B's FK equals its R15, and the cal's NEG and POS have identical FK and R15.
- **The pipeline check** is implemented.
- **The error-rate statements** are right, apart from the count in E4.
- **The C2096 wording** is right.

## Answers to the three questions

1. **D1, D2 and D4.** They are resolved well enough to lock, subject to the E1 and E2 edits. FK + R15 + the guard is
   sound in the direction that matters; extend the guard to R15 excess (E1). The misses need one change, the COPY
   qualifier (E4). OVER needs wording only (E2). INFL needs no rule change.
2. **New problems.**
   - The TimmAligned sampler stall (E5).
   - TimmAligned contradicts two pre-written sentences (E6).
   - A single skip at a band edge gives UNRESOLVED (E7).
   - Bookkeeping (E8, E9).
3. **Still blocking: E5.** Fix the sampler, drop TimmAligned, or pre-declare its expected UNRESOLVED. E4 and E6 are
   not blocking, but I recommend doing them before the lock; both are cheap.
