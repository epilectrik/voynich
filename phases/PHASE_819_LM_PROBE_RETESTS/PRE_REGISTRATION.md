# PHASE_819 — Do the PHASE_691 language-model contrasts with natural language survive fitted, controlled re-tests? (C2016; C2022's NL-contrast clause)

**Status:** PRE-REGISTRATION v2 (2026-12-13). Not locked. Answers the lean-expert design audit of v1
(`results/audit/lean_design_audit_v1.md`, D1–D21, verdict REVISE; dispositions at the end). All of the audit is adopted;
two points follow the coordinator's instruction where it differs from the audit text (D9, D5's option; see the table).
- **v1 (commit 1257dcc6).** The draft audited, with its smoke outputs.
- **v2 changes:**
  - **Arm A.** The primary is D_rot, a within-line rotation null on C2016's own pooled statistic, with per-pair
    difference intervals. Also new: the k grid extended, a totals-only fidelity check before any per-position scoring,
    a like-for-like run on C2016's own lines, and NL texts labelled by unit type.
  - **Arm B.** It now asks a new question, with three classes (plain NL, enciphered NL, Voynich), plain-NL positive
    controls, a unit bootstrap, three within-shuffles per line and a rotation condition.
  - **C2022's old evidence.** Its legs 2 and 3 are recorded as void whatever arm B finds (D2).
  - **Calibration.** Five gates with pass rules written in advance; `run819.py` refuses to run unless all pass.
- **Blindness.** Three things have not been computed on any real corpus or real line:
  - per-position bits or a U level;
  - a D_rot statistic;
  - a ByT5 score.

  The audit's checks and this phase's smokes used letter shuffles, rotations, enciphered letter shuffles and synthetic
  text (§9). Two pre-lock gates touch real text but form only aggregates that are already known (§5):
  - A1, totals-only fidelity;
  - B2, G0 on PHASE_691's 100 sampler lines.
- **Origin.** PHASE_810 (v7.50) demoted C2015 to Tier 3 for unequal fit and left open review flags on C2016 and
  C2022. The design is the user's (2026-12-13), revised under the audit.

## 1. Question, origin and scope
- **C2016 (Tier 2).** "Voynich position-conditional entropy U-shape externally distinct from natural language."
  - **Measurement (PHASE_691.6).**
    - Masked character LMs; each letter is masked with only its line as context (first 300 test lines).
    - Position is the index among the line's letters, with pos_frac = index / (L − 1), in 10 bins.
    - U = (bin 0 + bin 9)/2 − (bin 4 + bin 5)/2: Voynich +0.281, Latin +0.091, English −0.066.
  - **The flaw.** The NL curves come from transformers that fit NL worse than Voynich (PHASE_810).
  - **What U contains (D1).** U adds three things:
    - (a) word-edge composition: bin 0 and bin 9 always hold word-edge letters;
    - (b) context truncation at the line edges;
    - (c) line-position vocabulary.

    The claim ("position-conditional", "line architecture") is about (c). Audit C4: (a) and (b) alone give U of
    +0.07 to +0.17 in a synthetic text with no position effect.
- **C2022 (Tier 2).** "Voynich has substantial learnable structure that contradicts natural-language priors."
  - **Leg 3.** ByT5-small, real 6.96 against "shuffled" 6.65 bits per byte (n = 50).
  - **Leg 2.** 67% classifier accuracy: an in-sample optimal threshold on the same samples.
  - **Leg 1.** TinyLlama fine-tuning drop.
  - The NL-contrast clause rests on leg 3. Legs 1–2 make no NL comparison.
- **Calibration fact (v1 smoke; shuffled data only; D2).** On within-line letter-shuffled sampler lines (no word order
  and no letter order), PHASE_691's two samplers give "real" 7.86 against "shuffled" 7.38: +0.48, MWU p 0.0073, n 10
  each. The samplers' differences alone reproduce the original's sign at a larger size:
  - 5+ words against 8–15;
  - 52 against 62 bytes;
  - bpc falls with byte length, r −0.585 over the 70 smoke lines.

  **This voids legs 2 and 3 (a broken baseline, null-driven) whatever arm B finds.** It is recorded at bookkeeping;
  the tier decision on leg 2 is the user's.
- **Q-A (arm A).** In each corpus fitted equally well, do Voynich's line edges cost more cloze bits than a within-line
  word rotation of the same lines predicts (D_rot), by more than in each NL text?
- **Q-B (arm B, a new question; it replaces leg 3).** Under ByT5, does real Voynich word order score worse than its own
  shuffle, against plain NL (positive controls) and NL enciphered by a fixed letter substitution (familiarity
  controls)?
- **Not tested:**
  - why lines are shaped as they are (C956, C357, C1430);
  - C2016's interpretive clauses;
  - C2022 leg 1 (no shuffled or equal-fit control; D20);
  - a transformer re-run with a fit gate.

## 2. Data
- **Arm A corpora.** PHASE_810's full-size set (`phases/PHASE_810_GLYPH_UNIT_COMPRESSION/data/`), built
  deterministically by `build_corpora810.py` and checksummed at the lock. The text is lowercase a–z words, with lines
  kept as units.

  | Corpus | Unit type (D7) | Role | Test lines / units | Letters per test line (p10 / p50 / p90) |
  |---|---|---|---|---|
  | VOY-ALL (EVA, G0) | manuscript line: Currier A, B and AZC (rings and radii count) | primary | 445 / 21 folios | 10 / 38 / 62 |
  | LAT-691 | clause chunk, PHASE_691's random line order | NL, structured | 400 / 20 blocks | 16 / 42 / 64 |
  | ENG-691 | clause chunk, PHASE_691's random line order | NL, structured | 400 / 20 | 18 / 36 / 60 |
  | ITA-DANTE | verse line | NL, structured | 500 / 25 | 24 / 28 / 31 |
  | LAT-EBEN | print-line fragment (cut at the source's newlines and at `. ! ? ;`) | NL, arbitrary cut | 489 / 25 | 24 / 47 / 54 |
  | LAT-PICC | print-line fragment | NL, arbitrary cut | 460 / 23 | 17 / 42 / 69 |
  | GER-BR1500 | print-line fragment | NL, arbitrary cut | 540 / 27 | 15 / 31 / 38 |
  | VOY-ALL__B | manuscript line, Currier B | direction check (§3.6), descriptive | 225 / 8 folios | 31 / 56 / 63 |

  - **Splits.** PHASE_810's: Voynich uses the PHASE_691 folio split; NL uses blocks of 20 lines, seed 810.
  - **Arbitrary cuts (D7).** The print-line cuts are arbitrary with respect to the text, so D_rot ≈ 0 is expected for
    them. Exceeding them shows only that Voynich lines are not arbitrary cuts, which C956 and C357 already show: a
    floor, not a discriminator. The three structured-unit texts are the discriminating comparisons. All six stay in
    the call (conservative).
- **Like-for-like (D8).** C2016's own scoring set, as in PHASE_810 R3 (`diag810_p691.load`,
  `posthoc810_checks.first300`, both imported unedited):
  - PHASE_691's Voynich, Latin and English corpus files;
  - fitted on their train and validation files;
  - scored on the first 300 test lines with PHASE_691's truncation and skip rules.
- **Arm B lines.**
  - **Eligible.** Test and validation lines with 5–30 words: VOY-ALL 683, VOY-ALL__B 419, LAT-691 623, ENG-691 662,
    LAT-EBEN 828, LAT-PICC 693, GER-BR1500 792, ITA-DANTE 927.
  - **Sample.** N = 300 per corpus, `random.Random(819300 + crc32(name) mod 100000)`.
  - **Text.** The words joined by single spaces.

## 3. Arm A: statistic and call (`scripts/pos819.py`)
1. **Estimator.** PHASE_810's `Cloze`, imported from `entropy810.py` unedited.
   - Fitted on train in G0; (k, β) chosen on validation by total bits, with entropy810.run's construction and tie
     order.
   - **The k grid (D6).** It is the module global `entropy810.KMAX`, set in-process; no file is edited.
     - The primary starts at KMAX 8. If the selected k equals the cap, the fit is redone with KMAX + 2, up to a
       ceiling of 16.
     - The chosen k, the final KMAX, and whether the ceiling binds are recorded for every fit.
     - Pre-lock timing on rotated corpora (k only, no bits reported): with the grid open to 16, LAT-691 stops at 9,
       GER-BR1500 at 7 and ITA-DANTE at 4.
   - **Fidelity** stays at KMAX 4 (§3.8).
2. **Context.**
   - **Line-bounded (primary).** PHASE_810's own streams, one per line.
   - **Stream (descriptive).** Each folio's or block's lines concatenated. LAT-691 and ENG-691 are left out of it,
     because their line order is random (D7).
3. **Scored positions.** Every test-split letter, under PHASE_691's position rule (letters only, the 256-id
   truncation, the skip below 4 ids; checked on 5,000 synthetic lines).
   - Per-position bits are the Cloze recursion at each position, and they are checked against the line totals.
4. **Statistic: D_rot (D1).**
   - S_u = per-unit sums of bits and counts in PHASE_691's 10 pooled bins. U(S) = PHASE_691's
     `u_shape_signal(buckets)`: copied verbatim, with an empty bin counting 0.0, and checked against the verbatim
     function.
   - **Rotations.** For r = 1..R (R = 10), every line of every split is rotated by k_ir ~ Uniform{0, …, n_i − 1}
     words, with seed `default_rng((819500 + crc32(name) mod 100000, r))`. The rotated corpus is refitted and
     reselected (KMAX rule) and its test lines scored: the same lines, the same L.
   - **D_rot = U(Σ_u S_u) − (1/R) Σ_r U(Σ_u S^r_u).**
   - **Why rotation.** It keeps each line's letters, length, word set and all but one junction, so (a), (b) and the
     length mix cancel. Only which words occupy which positions is randomised. E[D_rot] = 0 with no line-position
     vocabulary: the audit's C3 and C5 found 22 of 22 null intervals covering 0.
   - **Interval.** 2,000 unit draws (test folios or blocks), the same draw applied to the real and the rotated terms;
     percentile 95%. Seed `default_rng((819100 + crc32(name) mod 100000, context))`.
5. **Beside it (descriptive, no call):**
   - **U_pool(real).** C2016's figure re-run under an equal fit, with its interval.
   - **The rotated term**, (1/R) Σ_r U(S^r): the size of (a) + (b).
   - **D_rot in the U_w20 form.** A within-line contrast on lines with ≥ 20 scored letters (design audit C1).
   - **The masked-junction variant (D9).** D_rot with, in each rotated line, the letters within K_r stream units
     (letters and spaces) of the wrap-junction space excluded; K_r is that rotation's selected k.
6. **Call (line context; D5).** Pair differences are draw by draw: VOY-ALL's draws minus each NL text's independent
   draws.
   - **SURVIVES** iff all of these hold:
     - D_rot(VOY-ALL)'s interval lies above 0;
     - all six pair-difference intervals, D_rot(VOY-ALL) − D_rot(NL), lie above 0;
     - VOY-ALL__B agrees in direction (D17): D_rot(VOY-ALL__B) > 0 and above the largest NL point estimate. Its
       interval is reported and flagged as under-covering (8 test folios; D15).
   - **NOT REPRODUCED (opposite sign)** iff D_rot(VOY-ALL)'s interval lies below 0.
   - **NOT REPRODUCED** iff, otherwise, D_rot(VOY-ALL)'s interval reaches 0, or D_rot(VOY-ALL) is at or below the
     largest NL D_rot.
   - **PARTIAL** otherwise. The failing pairs, or the VOY-ALL__B disagreement, are named.

   **Raw-U contrast (descriptive, the same rule on U_pool):** it **holds** iff all six pair differences U_pool(VOY-ALL)
   − U_pool(NL) lie above 0.
7. **Power (D5).**
   - **Null spreads** (audit C5): the bootstrap SD of D_rot is 0.03–0.05 for VOY-ALL and 0.06–0.09 for NL. A pair
     difference therefore has an SD of about 0.07–0.10.
   - **What SURVIVES needs.** At the null, the largest of six NL values is about +0.08 to +0.10. SURVIVES needs
     D_rot(VOY-ALL) of roughly 0.25 or more for even odds.
   - **Detection of a planted effect** (audit C4). Planted line-initial vocabulary gave |D_rot| 0.21–0.25, with
     intervals excluding 0 in a single synthetic corpus.
   - K-fold cross-fitting was considered and declined (§11).
8. **Fidelity (D10), totals only.**
   - At KMAX 4 the wrapper forms no per-position bits. It must reproduce:
     - PHASE_810's (k, β), bits per letter (to 1e-9) and test-letter count on all eight corpora (`entropy810.json`);
     - PHASE_810 R3 on C2016's scoring set (`posthoc810_checks.json`).
   - It runs pre-lock as gate A1, and again in the locked run before any per-position scoring. If it fails there,
     arm A is not scored.

## 4. Arm B: statistic and call (`scripts/byt5_819.py`)
1. **Model and scoring.**
   - **Model.** `google/byt5-small`, commit 68377bdc18a2ffec8a0533fef03b1c513a4dd49d, from the local cache. Every
     snapshot file, weights included, is sha256-hashed at the lock (D19).
   - **Score.** PHASE_691's `compute_byt5_bpc`, imported unedited: a single pad token as the source, the line as the
     teacher-forced decoder target, bits per byte including EOS. One line per pass.
   - **Precision and device.** float32. CUDA if available, else CPU with 4 threads.
2. **Classes:**
   - **Voynich:** VOY-ALL; VOY-ALL__B as a descriptive (D17).
   - **Plain NL:** the six texts.
   - **Enciphered NL (D3).** The same 300 lines and the same permutations under a fixed seeded derangement of a–z per
     corpus (`random.Random(819800 + crc32(name) mod 100000)`), with word order and word boundaries kept.
3. **Conditions per line.**
   - **real**.
   - **within (PRIMARY).** Three uniform word permutations of the line (D12). Δ_within = bpc(real) − the mean of the
     three.
   - **rot (descriptive; D13).** One rotation by k ~ U{1..n−1}: edge placement changes, junctions are kept.
   - **across (descriptive; D16).** The pooled words, cut to the line's word count. It is not byte-matched.
   - Enciphered NL gets real and within only.
4. **Intervals (D12).** A unit (folio or block) bootstrap, 5,000 draws, for the call. Pair differences are draw by
   draw from independent unit bootstraps. A line bootstrap and a Wilcoxon signed-rank test are reported, not used.
5. **Positive controls (D14).** A plain-NL text passes iff its Δ_within interval lies below 0.
   - A text that fails makes its own comparison uninformative.
   - **At least 4 of 6 must pass for a call.**
6. **Call.**
   - **DESCRIPTIVE** iff fewer than 4 plain-NL controls pass.
   - **FAILS** iff, otherwise, Voynich Δ_within's interval reaches 0 or lies below it, or Voynich Δ_within is at or
     below the largest enciphered-NL Δ_within.
   - **HOLDS** iff, otherwise, all six pair differences, Voynich − enciphered NL, lie above 0.
   - **PARTIAL** otherwise; the unseparated texts are named.
   - **Edge-placement flag (D13).** The HOLDS reading names the edge-placement route unless |Δ_rot(VOY)| <
     0.5 × Δ_within(VOY).

## 5. Gates (before the lock; `scripts/cal819.py`; pass rules fixed here)
`run819.py` refuses to run unless `cal819.json` is non-smoke and every gate passed. No gate is re-run with a new seed
after a failure: a failure stops the phase for diagnosis and a logged revision.

| Gate | Data | Pass rule |
|---|---|---|
| **A1 fidelity** | the 8 PHASE_810 corpora and C2016's 3 scoring sets, real, **totals only** | every corpus at KMAX 4: (k, β) equal to the reference; \|bits per letter − reference\| ≤ 1e-9; test letters equal (`entropy810.json`; `posthoc810_checks.json` R3) |
| **A2 rotation null** | rot0 = one within-line rotation of each of the 7 primary corpora (seed 819600) | D_rot(rot0) against 10 rotations of rot0 (seed 819700), refitted with the locked code: the Bonferroni interval (|D_rot| ≤ 2.69 × the paired unit-bootstrap sd; family-wise 0.05 over the 7 corpora) covers 0 **in all 7** (v2.1; the all-seven rule on 95% intervals would fail by chance about 30% of the time, §11 item 1). The 95% interval is reported as a descriptive. Only D_rot and its interval are formed |
| **B1 sanity** | synthetic strings, 5 per group | mean bpc: repeated-word < random a–z < random printable ASCII |
| **B2 G0** (D11) | PHASE_691's own samplers, `voynich_lines(50)` and `shuffled_voynich(50)`, float32 | \|mean − 6.9608\| ≤ 0.05 and \|SD − 0.5201\| ≤ 0.05 (real); \|mean − 6.6491\| ≤ 0.05 and \|SD − 0.3324\| ≤ 0.05 (shuffled). SD is numpy's population SD, as `byt5_probe.py`. Aggregates only. A pass establishes instrument identity only and is never evidence for the original contrast. float16 on CUDA: descriptive |
| **B3 enciphered smoke** | 10 letter-shuffled lines of each NL corpus, enciphered | for every corpus: the key is a derangement of a–z; deciphering restores every string; byte counts are kept in every condition; every bpc is finite |

## 6. Expected outcome (written before any run)
- **Arm A: SURVIVES expected** (the user's expectation).
  - Voynich line edges carry their own vocabularies: C956 (192 of 334 tokens zone-exclusive, 2.72× shuffle) and C357.
    Rotation moves those words off the edges.
  - **Risk of a sign reversal (audit C4).** A distinct line-initial class can make edge letters *more* predictable,
    since the line-start context identifies it. That outcome is pre-written as "opposite sign".
- **Arm B: no expectation.** The original gap is explained by the samplers (§1). Whether ByT5 has an order preference
  for Voynich beyond what it shows for enciphered NL is open.

## 7. Pre-written readings
**Arm A** is read on two layers. The primary call speaks to C2016's line-position clause. The raw-U contrast, with the
like-for-like run, speaks to C2016's figure.

- **Layer 1, the D_rot call.**
  - **SURVIVES.**
    > "In every corpus fitted equally well (k chosen per corpus on an extended grid), Voynich's line edges cost more
    > cloze bits than a within-line word rotation of the same lines predicts (D_rot [CI]). The excess is larger than in
    > three structured-unit NL texts (LAT-691 and ENG-691 clause chunks, ITA-DANTE verse lines) and in three
    > arbitrary-cut texts (print-line fragments), and Currier B alone agrees in direction."

    - **Registry:** C2016 stays Tier 2, restated to this measurement, with a re-measurement note: the values, the
      estimator, the chosen k, the NL set by unit type, and the masked-junction result.
    - **Masked variant.** If it does not also separate Voynich from all six (`masked_holds` false), the note adds:
      "the excess depends partly on the letters next to the rotation's wrap junction (D9)".
    - **Wording limits:**
      - exceeding the arbitrary-cut texts is a floor;
      - the interpretive clauses stay Tier 3.
  - **PARTIAL.** A scope note on C2016 naming the unseparated texts (with unit type), or the Currier B disagreement;
    no tier change.
  - **NOT REPRODUCED.** The line-position clause goes to Tier 3 (null-driven):
    > "Under an equal fit, the line-edge excess over a rotation of the same lines is not larger in Voynich than in
    > natural language."
  - **NOT REPRODUCED (opposite sign).** The line-position clause goes to Tier 3:
    > "Voynich lines carry line-position structure that makes edge letters more predictable than a rotation predicts,
    > not less; C2016's U-shape is not a line-position excess."

    The opposite-sign result is recorded for follow-up and is not registered here.
- **Layer 2, C2016's figure** (the raw-U contrast, read with the like-for-like run).
  - **Raw U holds.** The figure stands as a Tier 2 measurement under an equal fit:
    > "Voynich's line-edge letters cost more cloze bits, relative to mid-line letters, than NL's."
  - **Raw U holds and layer 1 is NOT REPRODUCED: "U holds, D_rot does not".**
    > "C2016's U-shape figure holds under an equal fit, but it is carried by word edges and context (what a rotation
    > keeps), not by line-position vocabulary."

    C2016 is restated to the figure; its "position-conditional / line architecture" clause goes to Tier 3.
  - **Raw U does not hold.** The cause is read from the like-for-like run:
    - **"Not reproduced on C2016's own corpora"** (on its own lines, U_pool(VOY-691) ≤ the larger of LAT-691-orig and
      ENG-691-orig): **the estimator.** The figure goes to Tier 3 on the named flaw, unequal fit (null-driven). Route
      back: a transformer re-run with a fit gate.
    - **"Reproduced on C2016's own corpora"** (both pair intervals above 0): **only against the new NL texts, not the
      estimator.** The figure goes to Tier 3 on its comparison class: the contrast does not extend to four more NL
      texts. "Unequal fit" is not cited.
    - **"Unresolved"** (otherwise): Tier 3, with the cause not attributed.
- **If both layers fail,** C2016 goes to Tier 3 as a whole.

**Arm B.**
- **Under every outcome** (D2):
  - Leg 3's 6.96 against 6.65 and leg 2's 67% are recorded as void (§1): a broken baseline, shown on shuffled data
    by this phase's v1 smoke.
  - Leg 3's evidence is replaced by the paired measurement.
  - The tier decision on leg 2 is the user's.
  - No reading keeps C2022 on the old legs. C2022's core is at most leg 1, which has no shuffled or equal-fit
    control (D20).
- **HOLDS.**
  > "Under ByT5-small, real Voynich lines cost more bits per byte than the same lines word-shuffled (Δ [CI], n 300).
  > The excess is larger than for every NL text enciphered by letter substitution (pair intervals) and opposite to
  > plain NL (k of 6 positive controls)."

  - **Registry:** the NL-contrast clause rests on this measurement alone, restated: "real Voynich word order is less
    expected than its own shuffle under ByT5's pretrained priors, unlike plain NL and unlike letter-substituted NL".
    It becomes Tier 2 at bookkeeping with the user's word.
  - **Edge-placement route.** If the flag (§4.6) is set, add: "the excess may come from which words stand at the line
    edges (the rotation shows a comparable Δ), not from word junctions".
  - **Wording limits:** never "alien to natural language" or "constructed notation".
- **PARTIAL.** Voynich Δ exceeds every enciphered-NL point estimate but is not separated from [named].
  - **Registry:** the NL-contrast clause goes to Tier 3. The old evidence is void, and the new measurement does not
    separate Voynich from letter-substituted NL. The result is recorded as the route back (more lines).
- **FAILS.**
  - **Voynich within the enciphered range.**
    > "ByT5 shows no order preference for text it cannot read; this leg cannot separate Voynich from enciphered NL."
  - **Voynich Δ < 0 with its interval below 0.**
    > "ByT5 prefers Voynich's real order, as for readable text; the clause is contradicted."
  - **Registry:** the NL-contrast clause goes to Tier 3 on that ground (null-driven). C2022 is restated to at most
    leg 1.
  - **Rival-exclusion documents** (at bookkeeping): C2022 is removed from the basis of "natural language written one
    token per word: excluded" in STATUS_BRIEF §4, `CORE/frozen_conclusion.md`, `CORE/falsifications.md` and
    `CORE/model_boundary.md`. C132 remains.
- **DESCRIPTIVE (fewer than 4 of 6 positive controls).**
  > "ByT5's scoring shows no order sensitivity on enough NL texts; no call."

  - **Registry:** the NL-contrast clause goes to Tier 3 ("untested by a sensitive instrument"; the old evidence is
    void). C2022 is restated to at most leg 1, and the rival-exclusion documents are changed as under FAILS.

**Both arms.**
- Neither bears on the Tier-0 sentence.
- Registry changes are applied at bookkeeping with the user's word.

## 8. Locked descriptives (same run; no call)
- **Arm A:**
  - per corpus: U_pool, the rotated term, the bins with intervals, D_masked, D_rot(w20), k / β / KMAX for the real fit
    and for each rotation;
  - the stream-context D_rot (VOY-ALL, VOY-ALL__B, LAT-EBEN, LAT-PICC, GER-BR1500, ITA-DANTE);
  - the like-for-like U_pool (line bootstrap, because the PHASE_691 NL test lines share one folio id) against C2016's
    +0.281 / +0.091 / −0.066;
  - line lengths in words and letters.
- **Arm B:**
  - Δ_rot and Δ_across for every corpus (Δ_across is not byte-matched);
  - plain-NL pair differences;
  - VOY-ALL__B;
  - bpc levels;
  - per-line records;
  - line-bootstrap intervals and Wilcoxon p.

## 9. Exposure
- **Known before this phase:**
  - C2016's and C2022's figures, and `byt5_probe.json` in full;
  - PHASE_810's whole-split cloze figures, its (k, β) per corpus and its R3 totals.
- **Computed before the lock, by the audit** (letter shuffles, rotations, synthetic text; U levels of rotated or
  word-shuffled corpora not printed):
  - **C1, letter shuffles, full size, 3 seeds (D4).**
    - VOY-ALL U_pool −0.017 / −0.028 / −0.012; NL −0.030 to +0.073; VOY-ALL__B −0.027 to +0.034.
    - In VOY-ALL, r(log L, mean bits) is +0.25 to +0.28. The v1 smoke's +0.149 (and +0.055) was a 6-unit bootstrap
      artefact.
  - **C2, synthetic length slope.** U_pool moves by at most +0.02.
  - **C3 and C5, rotation nulls.** 22 of 22 intervals cover 0. Null bootstrap SD: VOY-ALL 0.03–0.05, NL 0.06–0.09.
  - **C4, synthetic world.** U +0.07 to +0.17 with no position effect; D_rot −0.06 and +0.02 there; a planted effect
    gave −0.25 and −0.21 (detected).
- **Computed before the lock, by this phase:**
  - line counts and lengths, and eligible counts;
  - the position-rule check;
  - CPU timing on synthetic strings;
  - fit timing and selected k on rotated corpora (no bits reported);
  - **v1 smokes** (letter shuffles): the G0 calibration fact (§1), and arm B Δ −0.18 to +0.02 at n 10;
  - **v2 smokes** (letter-shuffled quarter corpora; R 2; 10 lines per corpus):
    - gate code paths all ran; A1 matched entropy810.run; A2 covered 0 in 7 of 7; B1 3.53 < 7.16 < 10.35; B3 passed;
      B2 failed, as expected on letter-shuffled lines;
    - **arm A:** D_rot on shuffled VOY-ALL +0.143 [+0.066, +0.299] and VOY-ALL__B +0.334 [+0.074, +0.678], on 6 and 7
      units. This is the D15 under-coverage again; at full size the audit found 22 of 22 null intervals covering 0;
    - **arm B:** 1 of 6 plain-NL controls passed on unreadable shuffled text, so the call was DESCRIPTIVE (the rule
      working as intended).
- **Pre-lock gates touching real text (aggregates only):**
  - A1 forms totals already in PHASE_810's records;
  - B2 forms G0's means and SDs on PHASE_691's 100 sampler lines (D11, D18). No Δ is computed.
- **Not computed before the lock:**
  - per-position bits, U or D_rot of any real corpus;
  - any ByT5 score of the arm B lines.

## 10. Procedure
1. Confirmation pass (lean-expert) on v2.
2. Calibration (`cal819.py`): gates A1, A2, B1, B2 and B3. A failure leads to a logged revision, not a reseed.
3. Smoke: `PHASE819_SMOKE=1 run819.py`. Any non-empty value selects the smoke; "0" does too, harmlessly, because the
   smoke writes separate files.
4. Lock: `run819.py --write-checksums`, commit, tag `phase819-lock`. The checksum file covers:
   - the scripts, this file and `cal819.json`;
   - PHASE_810's eight corpora, `build_report.json`, `entropy810.py` / `.json`, `build_corpora810.py`,
     `diag810_p691.py`, `posthoc810_checks.py` / `.json`;
   - PHASE_691's `byt5_probe.py`, `code_lm_probe.py`, its Voynich, Latin and English corpus files and
     `byt5_probe.json`;
   - the environment line, and the sha256 of every cached model file.
5. One run (`run819.py`), then the raw results are committed, then a lean results check, then the write-up.

**Interpreter.** `C:\Users\epilectrik\AppData\Local\Programs\Python\Python311\python.exe` (Python 3.11.4, torch
2.2.1+cu121, transformers 4.31.0, numpy 1.26.3, scipy 1.12.0). It is the only install with transformers.

**Runtime and memory** (per-fit and per-string costs measured; totals extrapolated):
- **Costs.** A full-size fit takes about 5.5 s at KMAX 8 and about 13 s when it must extend to 10. ByT5 takes 25 ms per
  string on CUDA and 270 ms on CPU.
- **`cal819.py`.** About 13–15 minutes, almost all of it gate A2 (77 fits).
- **`run819.py`, arm A.** About 20–25 minutes: 88 primary fits, 66 stream fits, the like-for-like run and fidelity.
- **`run819.py`, arm B.** About 9–10 minutes for 21,600 strings on CUDA (about 100 minutes on CPU).
- **Peak memory.** About 3.3 GB host (the CUDA context) and 1.2 GB GPU. Arm A fits peak below 1.2 GB.

**Interruptions.**
- `run819.py` writes `run819.partial.json` after every corpus, and `run819.json` atomically after each call and at the
  end.
- If a run is cut off, its log and JSON are kept as `run819_cutoff_log.txt` and `run819_cutoff.json`; the run is
  repeated once with the same inputs and seeds, and both records are committed.

## 11. Remaining open questions (for the confirmation pass)
1. **Gate A2's all-seven rule.** With seven independent 95% intervals, the chance of at least one exclusion at the
   null is up to about 30%; the audit's 22 of 22 suggests the intervals run conservative. A failure stops the phase
   for diagnosis. Options: allow one exclusion, or use 99.3% intervals for the gate.
2. **Masked-junction variant.** It is descriptive here, per the coordinator; audit D9 asked for SURVIVES under both.
   The SURVIVES reading states the masked result either way.
3. **The KMAX ceiling of 16** could bind on some fit. It is recorded per fit, with no rule beyond that.
4. **VOY-ALL__B's 8 test folios.** Its interval under-covers (v2 smoke). Its role is direction only.
5. **K-fold cross-fitting (D5, optional): declined before calibration.** It would replace PHASE_810's split and fit
   gate, fidelity would cover only the original split, and it multiplies arm A's fits by 5. Power is stated in §3.7
   instead.
6. **Arm B details.** The within permutations are not derangements, and identical strings are counted. The enciphered
   texts keep word-pattern structure by design: same structure, unfamiliar surface.
7. **HOLDS would make a new measurement the clause's sole basis.** It is a model-relative measurement, not a
   mechanism. Its Tier 2 status is applied only with the user's word.

## Design audit of v1: disposition (`results/audit/lean_design_audit_v1.md`)
| Item | Severity | Disposition |
|---|---|---|
| D1 U does not measure line position | BLOCKING | Adopted: D_rot primary (R 10, pooled bins, paired unit bootstrap), raw U / rotated term / U_w20 beside it, the masked variant, gate A2, the split reading pre-written (§3.4–3.6, §5, §7) |
| D2 arm B readings keep void evidence | BLOCKING | Adopted: legs 2–3 void under every outcome as a calibration fact; Q-B is a new question; no reading keeps C2022 on the old legs; core at most leg 1 (§1, §7) |
| D3 no familiarity control | BLOCKING | Adopted: enciphered NL (fixed seeded derangement, same lines and permutations); the call is against it; three classes (§4) |
| D4 length-mix worry not borne out | SHOULD-FIX | Adopted: C1 recorded (§9); the v1 §11 Q1 threat dropped |
| D5 power; interval separation | SHOULD-FIX | Adopted: per-pair difference intervals; power statement (§3.7). Cross-fitting declined (§11 Q5) |
| D6 k grid binds | SHOULD-FIX | Adopted: KMAX 8, +2 while capped, ceiling 16, recorded per fit; fidelity at 4 |
| D7 arbitrary-cut NL | SHOULD-FIX | Adopted: unit-type table; readings name both groups; stream descriptive drops LAT-691 and ENG-691 |
| D8 NOT REPRODUCED cause | SHOULD-FIX | Adopted: like-for-like descriptive; three pre-written cause readings; "unequal fit" only in the first |
| D9 wrap junction | SHOULD-FIX | Adopted as a descriptive, per the coordinator; the SURVIVES note states it; the audit's "required under both" is §11 Q2 |
| D10 fidelity after per-position bits | SHOULD-FIX | Adopted: totals-only mode; pre-lock gate A1; repeated first in the run; arm A not scored on failure |
| D11 G0 rule | SHOULD-FIX | Adopted: ±0.05 on means and SDs, pre-lock (B2), aggregates only, identity only |
| D12 arm B clustering | SHOULD-FIX | Adopted: unit bootstrap for the call; 3 within-shuffles averaged; line bootstrap descriptive |
| D13 edge placement | SHOULD-FIX | Adopted: rotation condition; HOLDS names the route unless \|Δ_rot\| < 0.5 Δ_within |
| D14 NL Δ < 0 not guaranteed | SHOULD-FIX | Adopted: positive controls; at least 4 of 6 for a call |
| D15 test-sampling variance only | NOTE | Recorded; VOY-ALL__B flagged; seen again in the v2 smoke |
| D16 across-line not byte-matched | NOTE | Recorded in §4.3 and §8 |
| D17 VOY-ALL mixes A, B, AZC | NOTE | Adopted: VOY-ALL__B direction required for SURVIVES; added to arm B as a descriptive |
| D18 exposure and procedure | NOTE | Adopted: gates pre-lock; C1 taken from the audit's full-size run (k = 1 there, unaffected by the KMAX rule) |
| D19 code review | NOTE | Adopted: model files sha256 in the checksums; SMOKE trigger documented |
| D20 outside scope (leg 1) | NOTE | In the readings |
| D21 scored lines | NOTE | Tied by the like-for-like run (D8) |
