# PHASE_819 design audit v1 (lean-expert): rigor only

**Audited:** PRE_REGISTRATION.md v1 (commit 1257dcc6), `scripts/pos819.py`, `byt5_819.py`, `cal819.py`, `run819.py`, and
the smoke outputs. Also the PHASE_691 originals (`three_lm_comparison.py`, `byt5_probe.py`, `code_lm_probe.py`),
PHASE_810's `entropy810.py` and INDEX, and the C2015 / C2016 / C2022 rows.

**Scope.** Rigor, nulls, denominators and readings. Interpretation is not judged; no clean-fit or mechanism verdict is
given.

**Blindness kept.**
- No per-position bits or U of any real (unrotated, unshuffled) corpus were computed.
- No ByT5 score was computed at all.
- The checks used within-line letter shuffles, within-line word rotations and shuffles of the corpora, and synthetic
  text.
- Scripts are in `results/audit/checks/`: `audit_a_checks.py` (C1–C3), `audit_a_synth.py` (C4) and
  `audit_a_pooled_rot.py` (C5). JSON and logs sit beside them.
- Levels of U on rotated or word-shuffled corpora were not printed: they would anticipate the pre-registered pooled
  call.

**Verdict: REVISE.** There are three blocking findings: D1 for arm A; D2 and D3 for arm B's readings and comparison
class. The code is sound (D19).

---

## Checks run (arm A; shuffled, rotated and synthetic data only)

**C1. Letter shuffles at full size**
- Set-up: three seeds per corpus; k = 1 was selected everywhere.
- **VOY-ALL.**
  - U_pool (the pre-registered statistic): −0.017, −0.028, −0.012.
  - U_w20, the within-line contrast on lines with ≥ 20 letters: −0.020, −0.005, +0.015, each 95% CI covering 0.
- **NL corpora.**
  - U_pool from −0.030 to +0.073.
  - U_w20 from −0.054 to +0.072 (ENG-691 seed 2 +0.072 [+0.014, +0.129]; LAT-PICC seed 1 +0.059 [+0.007, +0.107]).
- **VOY-ALL__B.** U_pool from −0.027 to +0.034.
- **Reading.** The smoke's +0.149 [+0.106, +0.276] (and +0.055) does not reappear at full size. It came from a
  quarter subset whose bootstrap had 6 units.
  - Per-line mean bits do depend on length in VOY-ALL (r(log L, mean bits) +0.25 to +0.28; lines under 20 letters
    0.08–0.11 bits *lower*).
  - Even so, U_pool and U_w20 differ by ≤ 0.02.

**C2. Synthetic length effect**
- Set-up: iid bits whose mean is 4 + s·10/L, with VOY-ALL's test line lengths and no position term; 20 replicates.
- U_pool by slope: −0.011 at s = 0, −0.001 at s = 0.5, +0.009 at s = 1 (replicate SD 0.032).
- U_w20 is −0.008 at every slope.
- **Reading.** Pooling weights bins 0 and 4 roughly ∝ L for every line of ≥ 11 letters. Only the ~10% of lines below
  11 letters weight them differently, so the length-mix term is about 0.02 even for a strong length slope.

**C3. Rotation null, within-line form**
- Set-up:
  - rot0 is one random within-line *word rotation* of the corpus, refitted. A rotation is a cyclic shift: adjacency
    is kept except at one junction, and the edge words become a uniformly random word of the line.
  - D_rot = U_w20(rot0) − mean over 4 further rotations, each refitted, paired per line, with a unit bootstrap.
  - By exchangeability, E[D_rot] = 0.
- **Result.** All 14 runs (7 corpora × 2 seeds) have a CI covering 0; their mean is −0.010.
  - VOY-ALL: +0.025, −0.013 (CI half-widths about 0.09).
  - NL: −0.117 to +0.073 (half-widths 0.08–0.18).
- **D_word on rot0** = U_w20(rot0) − U_w20(word shuffle of rot0) ranged from −0.082 to +0.162. One run (LAT-691) has a
  CI excluding 0 (+0.132 [+0.006, +0.274]). It is a single shuffle, noisier, and it breaks word junctions (D1).

**C4. Synthetic world, no line-position effect**
- Set-up: iid Zipf words with a fixed internal structure (initial letter from {q,o,d,s,c}, final letter mostly y);
  fitted (k = 4) and scored as arm A.
- **No effect planted:**
  - U_pool +0.070 and +0.159 (two vocabulary draws), U_w +0.168 [+0.069, +0.258];
  - D_rot −0.058 [−0.169, +0.060] and +0.021 [−0.081, +0.124].
- **Effect planted** (each line's first word drawn from a separate rare p/f vocabulary): D_rot −0.246
  [−0.369, −0.136] and −0.206 [−0.283, −0.127].
- **Reading.**
  - U ≠ 0 with no line-position effect at all, and its size moves with vocabulary details.
  - D_rot is 0 there, and it detects planted line-position vocabulary in either direction. A distinct line-initial
    class can make edges *more* predictable, since the BOS context identifies it.

**C5. Rotation null for the pooled statistic**
- Set-up: D_pool = U_pool(rot0) − mean over 4 rotations, with a paired unit bootstrap of bin sums.
- All 8 runs have CIs covering 0: VOY-ALL −0.045, −0.028; LAT-691 +0.033, +0.003; ITA-DANTE +0.036, +0.034;
  GER-BR1500 +0.086, −0.051.
- Bootstrap SD: VOY-ALL 0.030–0.049; NL 0.061–0.091.

---

## Findings

### D1. BLOCKING: arm A's statistic does not measure position in the line (PRE_REGISTRATION §3.4, §3.6, §7; `pos819.py:186–235`)

**What U contains.** C2016's U = (bin 0 + bin 9)/2 − (bin 4 + bin 5)/2 adds three things:
- **(a) Word-edge composition.** Bin 0 always holds the first letter of a word and bin 9 the last letter of a word.
  How predictable those letters are is a property of each script's words.
- **(b) Context truncation.** Edge letters lose cross-word context on one side. The loss scales with each corpus's
  boundary coupling (C1212, C1563) and with its selected k.
- **(c) Line-position vocabulary.** Which words stand at the line edges.

C2016's claim ("position-conditional ... U-shape externally distinct"; "line architecture") is about (c). C4 shows that
(a) and (b) alone give U of +0.07 to +0.17, the same order as C2016's whole contrast (+0.281 against +0.091). A
SURVIVES on U could therefore rest entirely on how EVA words begin and end.

**The four options in §11 Q1:**
- **U(real) − U(own letter shuffle): rejected.** The shuffle refits at k = 1 (C1; the smoke) while the real text
  selects k = 2–4. It cancels neither (a) nor (b), and it is ≈ 0 anyway (C1).
- **A common length band: rejected as the fix.** It only touches the length mix, which is ≈ 0.02 (C1, C2). It leaves
  (a) and (b).
- **Fixed-weight length strata: same objection.** Also, ITA-DANTE has no lines above 35 letters.
- **VOY-ALL__B co-primary:** a scope check, not a fix (D17).
- **A within-line word shuffle: rejected as the primary.** It also destroys cross-word coupling, so U(real) −
  U(word shuffle) still contains (b), and it is noisy with one draw (C3 D_word).

**Fix: the exact primary.** Rotation-null subtraction, keeping C2016's own statistic:

> For corpus c (line context):
> 1. Fit, select and score the real lines → bin sums per test unit.
> 2. For r = 1..R (R ≥ 10):
>    - rotate every line of every split by k_ir ~ Uniform{0, …, n_i − 1} words, seed
>      (819500 + crc32(c) mod 100000, r);
>    - refit and reselect (k, β) on the rotated train and val;
>    - score the rotated test lines → bin sums per unit (the same lines, the same L).
> 3. **D_rot(c) = U(Σ_u S_u) − (1/R) Σ_r U(Σ_u S^r_u)**, with U = PHASE_691's `u_shape_signal(buckets)`.
> 4. **CI.** 2,000 unit draws, the same draw applied to the real and the rotated terms; percentile 95%.
> 5. **Sensitivity (required, D9).** The same quantity with, in each rotated line, the letters within K_r of the wrap
>    junction excluded.

**Why rotation is the right null.**
- It keeps each line's letters, length, word set and all but one junction, so (a), (b) and the length mix cancel.
- It randomises only which words occupy which positions in the line.
- It is exact: E[D_rot] = 0 under "no line-position vocabulary" (C3, C5: 22 of 22 null CIs cover 0).

**Report beside it** (no call): U_pool(real), the C2016 figure re-run; U_w20(real); the rotated term (a) + (b); and D_rot
in the U_w20 form.

**Gate (pre-lock, pass/fail).** D_rot(rot0) on every corpus with the locked code; the CI must cover 0 in all seven.

**Pre-write the split reading.** "U-shape figure holds under an equal fit, but D_rot is not above NL": the figure is
carried by word edges and context, not by line-position vocabulary, and the "line architecture" clause goes to Tier 3.

### D2. BLOCKING: arm B's readings keep evidence the phase's own smoke has already voided (§1, §7 Arm B; `byt5_probe.py` main)

**What the smoke shows.**
- On within-line letter-shuffled sampler lines (no word order and no letter order), PHASE_691's two samplers give
  "real" 7.86 against "shuffled" 7.38.
- That is a gap of +0.48, MWU p 0.0073, at n = 10 each. The original was +0.31, p 0.0026, at n = 50.
- The samplers' differences alone (5+ words against 8–15 words, 52 against 62 bytes, per-line composition) reproduce
  the original's sign at a larger size.
- Across the 70 smoke lines, bpc falls with byte length (r −0.585).

**What that means.**
- This is a broken baseline: a named flaw, new evidence and null-driven.
- It voids leg 3's 6.96 against 6.65 whatever arm B finds.
- It voids leg 2 as well. Leg 2's "67% classifier accuracy" is an in-sample optimal bpc threshold on the same 50 + 50
  samples (`byt5_probe.py`), so the same mismatch carries it.

**Over-claims:**
- HOLDS → "C2022 kept with a scope note" keeps void evidence.
- FAILS → "restated to its supported core, legs 1–2" keeps leg 2, which is not supported.
- DESCRIPTIVE → "flag stays OPEN" ignores the smoke finding.

**Fix.**
- Under every outcome, leg 3's evidence is *replaced* by the paired measurement.
- Leg 2 is recorded as resting on the same unpaired, length-mismatched samples (shown by this phase's smoke), whatever
  the outcome. The tier decision on leg 2 is the user's.
- The FAILS core is at most leg 1. Leg 1 has no shuffled or equal-fit control either (D20).

### D3. BLOCKING: arm B's comparison class cannot separate "contradicts NL priors" from "unreadable to ByT5" (§4.6, §7)

**The problem.**
- Δ_within tests whether ByT5's *pretrained* priors prefer a line's real word order.
- For any text ByT5 cannot read (EVA, an unseen language, an enciphered NL), little order preference is expected,
  whatever structure the text has.
- So:
  - "Voynich Δ ≈ 0 while NL Δ < 0" is the expected result for any unfamiliar text. The FAILS reading "this leg no
    longer separates it" mis-describes that case.
  - "Voynich Δ > 0" (HOLDS) could be a property of how ByT5 scores unfamiliar text, not of Voynich.

**Fix.** Add a familiarity control:
- Each NL corpus enciphered by a fixed seeded letter bijection on a–z (word order and word boundaries kept), on the same
  300 lines.
- Scored real against within-shuffle exactly as the primary. Cost: about +3,600 scored lines (6 × 300 × 2), about 1.5 minutes on CUDA at 24 ms per line.
- **Call.**
  - The NL-contrast clause is supported only if Voynich Δ > 0 (CI) **and** Voynich Δ exceeds every enciphered-NL Δ
    (difference CI excluding 0).
  - Plain-NL Δ < 0 becomes an instrument check (D14).
- **Readings.**
  - **Voynich ≈ enciphered NL:** "ByT5 shows no order preference for text it cannot read; this leg cannot separate
    Voynich from enciphered NL." Demote the clause on that ground, not on "no longer separates it".

### D4. SHOULD-FIX: the length-mix worry is not borne out at full size; correct §9 and §11 Q1

- The smoke's "hint" (+0.149, +0.055 on VOY-ALL letter shuffles) was a 6-unit bootstrap artefact. At full size the
  values are −0.012 to −0.028 (C1).
- A strong synthetic length slope moves U_pool by only about +0.02 (C2).
- Record C1's full-size numbers in §9 and drop "can move U with no positional effect" as a material threat. D1's
  primary cancels the length mix exactly in any case.

### D5. SHOULD-FIX: power and the interval-separation rule (§3.6; `pos819.py:223–235`)

**Expected spreads** (null bootstrap SD, C5): VOY-ALL about 0.03–0.05; NL about 0.06–0.09.

**What the rule needs.**
- "Voynich lower bound > every NL upper bound" needs separations of about 0.25 or more, against the noisiest of six
  NL texts.
- The expected maximum of six null NL values is about +0.08 to +0.10.
- So SURVIVES needs D_rot(VOY) ≳ 0.35 for about even odds.
- The rule is conservative by about a factor √2.

**Fix.**
- Decide on per-pair difference CIs: draw-by-draw differences of independent unit bootstraps; SURVIVES iff all six
  lower bounds > 0 and D_rot(VOY) > 0 (CI).
- Pre-register a power statement from a planted synthetic effect: C4's planted D_rot of about −0.21 to −0.25 was
  detected.
- Optional, decided before calibration: K-fold cross-fitting, scoring every line, to multiply the scored letters
  about 5×. The fidelity check then applies to the original split only.

### D6. SHOULD-FIX: the k grid binds for NL, so "equally fitted" is not met (§3.1, §11 Q3)

- All six NL corpora select k = 4, the grid cap. PHASE_810 R2 and R10 select 6 for LAT-691 and ENG-691.
- **Fix.**
  - The primary at KMAX 8: set `E.KMAX = 8` in-process before the Cloze is built. Cloze and the grid read the module
    global, so no file is edited.
  - Rule: if any corpus selects KMAX, extend it by 2.
  - Keep the fidelity check at KMAX 4 against `entropy810.json`.
- D_rot is far less sensitive to k than U, since both terms share the corpus's context use. U_pool(real) is not.

### D7. SHOULD-FIX: three of six NL comparisons are null-like by construction (§2; `build_corpora810.py`)

- LAT-EBEN, LAT-PICC and GER-BR1500 are mostly print-line fragments (hyphenation rejoined): their line breaks are
  arbitrary with respect to the text, so D_rot ≈ 0 is expected.
  - Exceeding them shows only that Voynich lines are not arbitrary cuts. C956 and C357 already show that: a floor, not
    a discriminator.
- The structured-unit comparisons are LAT-691 and ENG-691 (clause chunks) and ITA-DANTE (verse lines).
- **Fix.** Keep all six in the call (conservative), but:
  - tabulate the corpora by unit type;
  - write SURVIVES as "above three structured-unit NL texts and three arbitrary-cut texts".
- LAT-691 and ENG-691 are in random line order, so their stream descriptive is not meaningful; drop it or label it.

### D8. SHOULD-FIX: NOT REPRODUCED attributes its cause without isolating it (§7 Arm A)

**The problem.** "The excess in C2016 came with NL curves from transformers that fit NL worse" assumes the estimator
is the only change. Three other things change too:
- the scored lines (all test lines against C2016's first 300);
- the NL set (four new texts);
- under D1, the statistic.

**Fix.**
- Lock a like-for-like descriptive: U_pool with the n-gram on PHASE_691's first 300 test lines for VOY, LAT-691 and
  ENG-691 (PHASE_810 R3's positions).
- Pre-write separate readings:
  - "not reproduced on C2016's own corpora" — the estimator;
  - "only against new NL texts" — not the estimator;
  - "U holds, D_rot not" — D1.
- The "unequal fit" demotion applies only in the first case.
- In SURVIVES, "equally fitted" requires D6.

### D9. SHOULD-FIX: the wrap junction in the rotation null

- Each rotated line has one interior junction joining the real last word to the real first word. If line-edge
  vocabularies are distinctive, that junction costs extra bits in the rotated interior.
  - The bias is toward D_rot > 0, of the order of 0.01–0.03.
- C3 and C5 cannot see it, because rot0 contains such junctions too.
- **Fix.** The masked variant (D1 step 5), with SURVIVES required under both.

### D10. SHOULD-FIX: the fidelity check comes after the per-position bits (§3.8, §11 Q10; `run819.py:135–153`)

- `run819.py` scores and *logs* each corpus's U before `fidelity_810` runs.
- **Fix.**
  - Add a totals-only mode to `score_corpus`: skip per-position decomposition and return K, β, bits per letter and
    test letters.
  - Run the fidelity check pre-lock on the real corpora. It computes only aggregates already in `entropy810.json`:
    zero exposure.
  - Repeat it in the locked run before any per-position scoring.

### D11. SHOULD-FIX: G0's rule (§4.5, §11 Q6; `byt5_819.py:212–240`)

- G0 re-scores the *same* 100 deterministic lines, so drift should be ≤ about 0.01 (float16 within 0.01 in the smoke).
  A 0.2 tolerance would pass a different model revision.
- **Fix.**
  - Means within 0.05, and SDs within 0.05 of 0.520 and 0.332 (from `byt5_probe.json`).
  - The same sign then follows (the means differ by 0.31). Requiring the sign separately adds nothing: the sign is
    produced by the samplers (D2).
  - A G0 pass establishes instrument identity only. It is never evidence for the original contrast.
- **Run G0 pre-lock (D18).**
  - It reproduces known aggregates and computes no Δ.
  - Log aggregates only.
  - Amend §9's blindness line to allow it.

### D12. SHOULD-FIX: arm B's intervals ignore clustering (`byt5_819.py:166–179`)

- The 300 lines come from about 40 folios or blocks per corpus, and Δ can cluster by folio or section.
- **Fix.**
  - A unit (folio or block) bootstrap for the call.
  - Average 3 within-shuffles per line, to cut permutation noise.
  - Keep the line bootstrap as descriptive.

### D13. SHOULD-FIX: Δ_within mixes word junctions with edge placement (§4.3, §7 HOLDS)

**What Δ_within mixes.**
- A within-line shuffle changes junctions, and also which word is first (scored with no context), which is last
  (before EOS), and how much in-context adaptation each word gets.
- Rare, long line-initial words in Voynich (C803, C747) against short clause-initial function words in NL could produce
  HOLDS's sign pattern with no "NL prior" on junctions.

**Fix.**
- Add a rotation condition (Δ_rot = real − rotated: edge placement changes, junctions kept) as a locked descriptive.
- The HOLDS reading must name the edge-placement route unless Δ_rot is small relative to Δ_within.

### D14. SHOULD-FIX: NL Δ < 0 is not guaranteed (§4.6, §11 Q7–Q9)

**Why it may not hold.** Scoring is out of design:
- the decoder works from a single pad;
- it was pretrained on short noise spans;
- the text is lowercase, unpunctuated, with early-modern spellings (GER-BR1500, LAT-EBEN, LAT-PICC);
- Dante lines are 24–31 letters.

The order effect may be small or absent for some texts.

**Fix.**
- Treat each plain-NL Δ < 0 as a positive control showing that the instrument has sensitivity on that text.
- An NL text with a null Δ makes that comparison uninformative: neither PARTIAL support nor a failure for Voynich.
- Pre-register the minimum number of passing NL controls needed for a call (for example ≥ 4 of 6).

### D15. NOTE: the intervals carry test-sampling variance only

- Not included: fit, selection or rotation-draw variance (rotation draws are reduced by R ≥ 10).
- A unit bootstrap with ≤ 8 units under-covers: the smoke's 6-unit CI excluded 0 at the null (C1).
  - VOY-ALL__B's 8 test folios get the same flag.

### D16. NOTE: the across-line condition is not byte-matched

- It matches word count only, so its bpc carries the length dependence (r −0.585).
- Descriptive only. Its reading must say so.

### D17. NOTE: VOY-ALL mixes Currier A, Currier B and AZC rings and radii

- Require the call's direction to agree on VOY-ALL__B in arm A, with its intervals flagged (D15).
- Add VOY-ALL__B to arm B as a descriptive.

### D18. NOTE: exposure and procedure

All of the following are calibration with no real-comparison exposure. Run them before the lock:
- the D1 rotation-null gate;
- C1-style letter shuffles at full size (three seeds);
- the D10 fidelity check in totals-only mode;
- G0 (D11);
- a smoke of the enciphered control (D3) on letter-shuffled lines.

Record them in §9.

### D19. NOTE: code review

All correct:
- **Lock guards** (`run819.py:96–108`): the tag exists, the current checksums equal the file, the file equals its copy
  at the tag, and `cal819.json` is non-smoke with gate B passed. Run-once is enforced.
- **Grid ties** (`pos819.py:153–154`): the order matches `entropy810.run`.
- **Per-position bits** (`pos819.py:161`): checked against the stream totals.
- **Letter alignment** (`pos819.py:176`): checked against stream length.
- **Unit-sum reproduction** (`pos819.py:203`): checked.
- **Pairing** (`byt5_819.py:193`): byte counts asserted.
- **Seeds:** deterministic per corpus.
- **Identity permutations:** counted.

Gaps:
- **Model weights not hashed.** Checksums cover the model's refs/main commit string (`byt5_819.py:73–80`), not the
  weight bytes. Hash the cached weight file.
- **SMOKE trigger.** `PHASE819_SMOKE` triggers on any non-empty value, including "0" (`run819.py:38`). That is
  harmless, since smoke writes separate files, but worth a comment.

### D20. NOTE: outside the phase's scope, for the user

- C2022's place in "natural language one token per word: excluded" rests on leg 3 alone (legs 1–2 make no NL
  comparison). Leg 3's original evidence is void per D2.
- Leg 1 (the TinyLlama fine-tuning drop, "comparable to code") has no shuffled or equal-fit control.

### D21. NOTE: scored lines

- C2016 scored the first 300 test lines; this phase scores all test lines.
- Fine, but tie the two together with D8's like-for-like descriptive.
