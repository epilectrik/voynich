# PHASE_819 confirmation pass (lean-expert): rigor only

**Reviewed:**
- PRE_REGISTRATION.md v2.1 (commit 9080b052, 10:55:36);
- `scripts/pos819.py`, `byt5_819.py`, `cal819.py` and `run819.py` (unchanged since 9080b052; the working tree is clean);
- `results/cal819.json`, `cal819_log.txt` and `cal819_stdout.txt` (commit 2fd5d967, 11:08:04);
- the keys and calls of the v2 smoke JSONs;
- `results/audit/lean_design_audit_v1.md`;
- the C2016 and C2022 rows (C2015 from the embedded registry).

Reads were limited to the phase folder, the PHASE_810/691 functions it imports, and those rows. No interpretive documents
were read.

**Blindness kept.**
- Nothing was computed on a real comparison: no per-position bits, U or D_rot on unrotated corpora, and no ByT5
  score.
- GPU and ByT5 were not used.
- The only computations were sha256 comparisons of files, and a z / χ² summary of the gate A2 values already in
  cal819.json.

**Scope.** Rigor, nulls, calls, readings and bookkeeping. No clean-fit or mechanism verdict is given.

**Verdict: FIX FIRST.** There are three blocking items, all of them text in PRE_REGISTRATION.md. No script changes, so
the five gates stay valid and nothing needs recalibrating. After the edits, re-run the smoke (N8), then
`--write-checksums`, commit and tag.

---

## 1. Audit items D1–D21: implementation check

| Item | Implemented as the disposition says? | Notes |
|---|---|---|
| D1 D_rot | **Yes.** `d_rot` (pos819.py:324–388): the real fit and R = 10 rotations of every line of every split, each refitted and reselected (KMAX rule); the same test lines are asserted (l.341); D_rot = U(ΣS) − mean_r U(ΣS^r) (l.363); the same unit draws are applied to the real and rotated terms (l.356–361); U is checked against the verbatim `u_shape_signal` (l.333). Gate A2 is in place; the split reading is pre-written. | Rotation seed index is r = 0..9 in code, r = 1..R in the text (N7). The §3.4 exactness claim needs a qualifier (N9). |
| D2 legs 2–3 void | **Yes** (§1 l.46–54; §7 l.265–271). | Leg numbering differs from the C2022 row's item numbering (N6). |
| D3 enciphered control | **Yes.** `cipher_for` is a seeded derangement; the enciphered strings use the same lines and permutations (byt5_819.py:261–264, 287–293). The call is Voynich against enciphered NL (l.328–333). | The positive-control text conflicts with the coded call (B2). |
| D4 | Yes (§9). | |
| D5 per-pair intervals | **Yes.** Draw-by-draw differences of independent unit bootstraps (pos819.py:391–398; byt5_819.py:311–325; seeds are per corpus, so the bootstraps are independent). Power statement in §3.7, consistent with A2's null sds (VOY-ALL 0.031; NL 0.058–0.071). | |
| D6 k grid | **Yes.** It starts at 8, adds 2 while capped, up to 16; recorded per fit (pos819.py:254–264). Fidelity stays at 4. | ENG-691 rotations reached k 12 (KMAX 14) in A2; the ceiling is close (NOTE 5). |
| D7 | Yes: unit types; STREAM_DESC drops LAT-691 and ENG-691; both groups named. | |
| D8 like-for-like | **Yes.** The `like_for_like` status codes match §7 exactly (pos819.py:504–509). | The cause reading needs a pair condition (N3). |
| D9 masked variant | Descriptive, per the coordinator (recorded as §11 Q2). | See NOTE 1: the variant is not comparable across corpora. |
| D10 | **Yes.** A totals-only mode (`_score`, `totals_only`); gate A1 exact; the run repeats it first (run819.py:142–152) and skips arm A on failure. | No reading for a locked-run fidelity failure (NOTE 4). |
| D11 G0 placement | **Yes.** Pre-lock in cal819 (B2), aggregates only, ±0.05 on means and SDs; float16 descriptive. Passed: 6.975 / 6.664, SDs 0.520 / 0.333. | float16 reproduces 6.961 / 6.649 exactly, so PHASE_691 probably ran in float16. Arm B's float32 is unaffected (paired). Record it (N5). |
| D12 | **Yes.** Unit bootstrap of 5,000 draws for the call; 3 within-shuffles averaged; the line bootstrap and Wilcoxon are descriptive. | |
| D13 | **Yes.** The rotation condition; the flag is coded exactly as §4.6 (byt5_819.py:341). | |
| D14 | **Yes.** At least 4 of 6 controls; DESCRIPTIVE otherwise (l.326–327). | |
| D15–D18 | Yes. | |
| D19 | **Yes.** The model snapshot files are sha256-hashed into the checksums (run819.py:72, byt5_819.py:104–116); the SMOKE trigger is documented. | |
| D20–D21 | Yes. | |

**The calls match the code.**
- `call_a` (pos819.py:395–417) and `call_b` (byt5_819.py:316–341) implement §3.6 and §4.6 exactly, in order.
- Each is exhaustive and mutually exclusive: arm A tests opposite sign, then NOT REPRODUCED, then SURVIVES, else
  PARTIAL; arm B tests DESCRIPTIVE, then FAILS, then HOLDS, else PARTIAL.
- SURVIVES requires Currier B's direction (D_rot(B) > 0 and above the largest NL point) on top of all six pair
  intervals.
- If fewer than 4 plain-NL controls pass, the call is DESCRIPTIVE. Its registry consequence is written (Tier 3 for the
  NL-contrast clause, which is null-driven because the old evidence is void), and so are the changes to the
  rival-exclusion documents.

**The lock mechanics are correct** (run819.py:54–115).
- **Checksums cover:**
  - the four scripts, the pre-registration and cal819.json;
  - PHASE_810's eight corpora, build_report.json, entropy810.py / .json, build_corpora810.py, diag810_p691.py and
    posthoc810_checks.py / .json;
  - PHASE_691's two probe scripts, nine corpus files and byt5_probe.json;
  - every loaded module under `phases/`;
  - the environment line;
  - the sha256 of every model file.
- **Upstream imports.** entropy810, diag810_p691 and posthoc810_checks import nothing outside `phases/` and the
  standard library.
- **Run-once.** The run refuses if `run819.json` or `run819_log.txt` exists. The log is opened only after every check
  passes, so a failed check does not block the true run.
- **Atomic writes.** tmp + `os.replace`.
- **Gates.** The run refuses if cal819.json is a smoke file, `all_passed` is false, or any gate failed. cal819's
  `all_passed` also requires all five gates.
- **Lock tag.** The tag must exist, and the checksum file at the tag must equal the current file and the current
  hashes.
- **Smoke switch.** Any non-empty value selects the smoke, which writes separate files and uses shuffled data only.

---

## 2. Findings

### BLOCKING (text only)

**B1. Arm A: C2016's registry consequence is not fixed for every combination of layer 1 and layer 2**
(PRE_REGISTRATION.md:236–262)

What is missing:
- **PARTIAL with raw U not holding.** Layer 1 says "no tier change", while layer 2 sends the figure to Tier 3. The
  row's tier is then undetermined.
- **"Both layers fail" (l.262) is undefined.** It does not say whether PARTIAL counts as a fail.
- **"U holds, D_rot does not" (l.249) covers NOT REPRODUCED only**, not the opposite sign.

**Fix:** insert after l.262:

> **Combined registry consequence for C2016** (this table governs every case §7's bullets leave open):
>
> | Layer 1 \ Layer 2 | Raw U holds | Raw U does not hold |
> |---|---|---|
> | SURVIVES | Tier 2, restated to the D_rot measurement; the equal-fit U figure reported beside it | Tier 2, restated to the D_rot measurement only; the U figure goes to Tier 3 with its cause read from the like-for-like run |
> | PARTIAL | Tier 2, restated to the equal-fit U figure, with a scope note naming the texts D_rot does not separate (with unit type) or the Currier B disagreement | Tier 3 as a whole: neither layer separates Voynich from every NL text; the D_rot result is recorded as the route back |
> | NOT REPRODUCED, either form | Tier 2, restated to the equal-fit U figure ("U holds, D_rot does not"); the line-position clause goes to Tier 3; under the opposite sign the opposite-sign sentence is added | Tier 3 as a whole |
>
> "Both layers fail" means the two cells marked "Tier 3 as a whole".

- Also change the PARTIAL bullet (l.236–237) to end "...; no tier change when raw U holds (see the table)".
- If the coordinator prefers to keep C2016 at Tier 2 on a partial D_rot in the PARTIAL × raw-U-fails cell, that choice
  must be written before the lock. I recommend Tier 3: C2016's claim is distinctness from NL, and in that cell neither
  layer establishes it.

**B2. Arm B: the positive-control rule contradicts the coded call** (PRE_REGISTRATION.md:186; byt5_819.py:322–333)
- §4.5 says "A text that fails makes its own comparison uninformative".
- `call_b` uses all six Voynich − enciphered-NL pairs (and the enciphered maximum) whatever the plain-NL control shows.
- After the run, a reader could argue that an unseparated text with a failed control should be dropped, turning
  PARTIAL into HOLDS.
- **Fix:** make the text match the code. Changing the code would mean re-running the gates. Replace l.186 with:

> - A text that fails is not read as a plain-NL reference: its Voynich − plain-NL difference (descriptive, §8) is marked
>   uninformative. The call's comparisons with enciphered NL use all six texts whatever their positive-control result,
>   as `call_b` computes them.

**B3. Arm B: no rival-exclusion consequence under PARTIAL or HOLDS** (PRE_REGISTRATION.md:272–285)
- Legs 2–3 are void under every outcome, and they were the only NL-comparison basis for C2022's place in "natural
  language written one token per word: excluded" (audit D20).
- FAILS and DESCRIPTIVE say what changes in STATUS_BRIEF §4 and the CORE documents. PARTIAL and HOLDS say nothing.
- **Fix.** Add to PARTIAL's registry line: "Rival-exclusion documents: changed as under FAILS." Add to HOLDS's registry
  line:

> Rival-exclusion documents: the old evidence is removed from the basis; C2022 stays in it only restated to the new
> measurement and scoped to the form it tests (natural word order under letter substitution, as judged by ByT5-small).
> The user decides at bookkeeping whether the scoped entry stays; without that sign-off it is removed as under FAILS.
> C132 remains.

### NON-BLOCKING (text; do before the lock)

**N1. The layer-1 wording over-states what D_rot measures** (§1 l.55–56; §7 l.224–227 and l.242–243)
- D_rot compares the edge-minus-middle contrast between real and rotated lines, so a change in the middle bins can
  carry it.
- "Line edges cost more" and "makes edge letters more predictable" do not follow.
- **Replacements.**
  - **Q-A:** "In each corpus fitted equally well, is Voynich's edge-minus-middle cloze contrast (C2016's U) larger in
    its real lines than in within-line word rotations of the same lines (D_rot), by more than in each NL text?"
  - **SURVIVES:**
    > "In every corpus, fitted on an extended k grid, the contrast between line-edge and mid-line cloze bits (C2016's
    > U) is larger in Voynich's real lines than in within-line word rotations of the same lines (D_rot [CI]). The
    > difference is larger than in three structured-unit NL texts (LAT-691 and ENG-691 clause chunks, ITA-DANTE verse
    > lines) and in three arbitrary-cut texts (print-line fragments), and Currier B alone agrees in direction."
  - **Opposite sign:**
    > "In Voynich the edge-minus-middle contrast is smaller in the real lines than in within-line word rotations of them
    > (D_rot < 0): word placement in the line changes it, in the direction opposite to C2016's reading. C2016's U-shape
    > is not a line-position excess."
- If the KMAX ceiling (16) binds for any fit, drop "fitted on an extended k grid" and name the fit.

**N2. "U holds, D_rot does not" over-claims** (l.250–251)
- The arithmetic, U = rotated term + D_rot, shows only that the *Voynich-over-NL excess* sits in the rotated term.
- Voynich may still have D_rot > 0 of its own.
- **Replacement:**

> "C2016's U-shape contrast with NL holds under an equal fit, but the Voynich-over-NL excess lies in what a within-line
> rotation keeps (word-edge composition, context truncation at the line edges), not in which words stand at the line
> edges (D_rot not above NL)."

**N3. The raw-U-fails cause reading needs a pair condition** (l.258–260)
- "Reproduced on own corpora → only against the new NL texts" does not check which raw-U pairs failed.
- LAT-691 and ENG-691 (PHASE_810's builds of the same texts, scored on all test lines) can fail while PHASE_691's
  first 300 lines reproduce.
- **Replacement for l.258:**

> "Reproduced on C2016's own corpora" (both pair intervals above 0) **and every failing raw-U pair is among LAT-EBEN,
> LAT-PICC, GER-BR1500 and ITA-DANTE**: only against the new NL texts ... [as now]. If LAT-691 or ENG-691 is among the
> failing pairs: the contrast does not carry from PHASE_691's builds and first 300 lines to PHASE_810's builds and all
> test lines; Tier 3, cause not attributed; "unequal fit" not cited.

**N4. Arm B: the FAILS sub-readings are not exhaustive, and three phrases over-claim** (l.277–290)
- **Missing case.** Voynich Δ's interval reaches 0 with its point above every enciphered-NL point. Add:

  > "No order preference for Voynich is detected under ByT5-small; this leg does not separate Voynich from enciphered
  > NL."

- **"For text it cannot read" (l.288)** is false if any enciphered Δ interval excludes 0. Replace with:

  > "Voynich's Δ lies within the range ByT5-small gives NL under letter substitution; this leg cannot separate Voynich
  > from enciphered NL."

- **"As for readable text" (l.290).** Replace with:

  > "ByT5-small scores Voynich's real word order as more expected than its shuffles, as it does plain NL; the clause is
  > contradicted."

- **HOLDS registry (l.277–278).** Write "under ByT5-small, unlike plain NL and **more so than** letter-substituted NL".
  "Unlike" is wrong if enciphered Δ is also positive. Drop "pretrained priors".

**N5. Record gate A2's rule history and the calibration in the locked text**
(§5 l.204; §9; §11 item 1; the status line l.3; §10 l.357–358)

Under the v2 rule (all seven 95% intervals) the gate would have failed on GER-BR1500 (95% [−0.2835, −0.0025]). The
timeline is consistent with the change being fixed before the non-smoke run:
- v2.1 was committed at 10:55:36;
- cal819's 717-second run was committed at 11:08:04;
- the 10:48 smoke had covered 0 in 7 of 7 under the 95% rule;
- §11 item 1 raised the issue in v2.

The locked document should still say so. Add to §9:

> - **Calibration** (cal819.json, commit 2fd5d967; the v2.1 gate A2 rule was committed in 9080b052 at 10:55:36, before the
>   non-smoke run): A1 exact on 11 sets (|diff| ≤ 1.1e-14). A2 Bonferroni 7 of 7: D_rot(rot0) VOY-ALL +0.009, LAT-691
>   +0.084, ENG-691 −0.022, LAT-EBEN −0.019, LAT-PICC −0.069, GER-BR1500 −0.137, ITA-DANTE +0.102 (z −1.93 to +1.60;
>   Σz² 9.4 on 7 df, p ≈ 0.23). Under the v2 rule (all seven 95% intervals) the gate would have failed on GER-BR1500
>   (95% [−0.2835, −0.0025]). B1 3.394 < 7.260 < 10.260. B2 float32 6.975 / 6.664, SDs 0.520 / 0.333; float16
>   (descriptive) 6.961 / 6.649 exactly, so PHASE_691 probably ran in float16. B3 passed.

Also:
- mark §11 item 1 as resolved (Bonferroni, z 2.69 = two-sided 0.05/7);
- update the status line to v2.1, gates passed;
- note that the confirmation pass followed calibration;
- in §3.4, replace "22 of 22" with "28 of 29 at 95% (audit C3/C5 and gate A2); 7 of 7 under Bonferroni".

**Is the Bonferroni change sound? Yes.**
- The gate asks whether the null D_rot is centred and roughly calibrated.
- An all-seven 95% rule fails a calibrated design about 30% of the time.
- A normal interval at z 2.69 holds the family-wise rate at 0.05.
- The seven null z-values are consistent with calibrated intervals (Σz² 9.4).

**Is GER-BR1500 a concern for the primary? No bias.**
- rot0 and its rotations are exchangeable, so −0.137 is a chance value.
- GER-BR1500 has the widest null sd (0.071; shortest lines, p50 31 letters; k 7–8). Its pair interval will be the
  widest, so it is the pair most likely to stay unseparated. A PARTIAL naming an arbitrary-cut text is the expected
  conservative outcome under D7.

**N6. Leg numbering against the C2022 row**
- The row numbers its items (1) base perplexity, (2) fine-tuning drop, (3) ByT5. Item (3) holds both the 67% / MWU
  p 0.003 classifier and the 6.96 against 6.65 contrast.
- The pre-registration's "legs 1, 2, 3" are fine-tuning, classifier and the 6.96 contrast. A bookkeeper mapping
  "legs 2–3 void" onto the row would void the fine-tuning item.
- **Add to §1:**

> In registry notes the legs are named by content: "void" applies to all of the row's item (3) (the ByT5 classifier, its
> MWU p, and 6.96 against 6.65); item (2), the fine-tuning drop, is not affected. Under every outcome the row's closing
> "combined evidence" sentence (C171, C2015, C2018; "rich constructed notation ... alien to natural language") is struck:
> C2015 and C171 are Tier 3.

**N7. The rotation seed text does not match the code** (§3.4 l.120–121; pos819.py:339)
- The code seeds with r = 0..9.
- **Fix the text:** "for r = 1..R, seed `default_rng((819500 + crc32(name) mod 100000, r − 1))`".

**N8. Re-run the smoke on the final scripts before `--write-checksums`**
- `run819_smoke.json` (10:51) records hashes for pos819.py and cal819.py that differ from the committed files.
- The JSON keys show the edit was confined to `gate_rotation_null`: d_rot's output keys are identical, and the smoke's
  A2 rows lack `bonf_half_width`.
- §10 step 3 (a smoke after calibration) has not been done yet. It needs the GPU, so run it after the benchmark.

**N9. §3.4's exactness claim is too strong** (l.124–126)
- "E[D_rot] = 0 with no line-position vocabulary" holds only for cyclically exchangeable lines, which is what gate A2
  tests.
- In real lines, the wrap junction joins two non-adjacent words. That adds a positive term that grows with boundary
  coupling, and Voynich's coupling is at or above the top of the NL range (C1212, C2108).
- Rough size: well under the ~0.25 that SURVIVES needs (audit D9: 0.01–0.03).
- **Replacement:**

> "E[D_rot] = 0 when a line's words are cyclically exchangeable, which gate A2 tests. For real lines the wrap junction
> adds a small positive term (D9) that grows with the corpus's boundary coupling (Voynich's is at the top of the NL
> range, C1212, C2108); it is reported, confounded, by the masked variant."

### NOTES

1. **The masked variant is not like-for-like across corpora.**
   - K_r is each rotation's own k: 2 for Voynich, 4–8 for NL. In NL about 1–1.5 words on each side are masked; in
     Voynich, parts of two words.
   - It also removes letters of the real edge words, which carry the signal, not only the junction cost.
   - `masked_holds` is therefore descriptive only. The current "depends partly on the letters next to the wrap
     junction" is suitably neutral; keep it, and do not strengthen it.
2. **Gate seed reuse.** rot0's offsets and gate A2's bootstrap draws come from the same seed sequence,
   `default_rng((name_seed(819600, name), 0))` (pos819.py:522 and 524 → 355). This is harmless and does not touch the
   locked run.
3. **Enciphered byte counts.** `run_corpus` does not assert byte counts for the enciphered strings. B3 verified the
   pipeline, and an a–z → a–z map keeps bytes. Do not change code after calibration.
4. **No reading for a fidelity failure in the locked run.** Add one: "arm A not scored; no registry change; the C2016
   flag stays OPEN; diagnosis logged."
5. **KMAX ceiling.** It is recorded only. If it binds, qualify "fitted equally well" (N1).
6. **Cut-off handling.**
   - The run-once guard does not enforce "repeated once".
   - A cut-off during arm B leaves a `run819.json` holding arm A's results. The renaming protocol in §10 relies on the
     operator. That is acceptable, but log the renaming.
7. **No power statement for arm B.** The positive-control rule carries the sensitivity question, and the v2 smoke
   showed it working (1 of 6 controls passed → DESCRIPTIVE).
8. **CPU fallback.** CUDA is not required. A CPU run differs only at float32 rounding and is recorded in
   `armB_model`.

---

**Verdict line: FIX FIRST.** The fixes are B1–B3, text only. Please also apply N1–N9 before the lock, then re-smoke
(N8), write the checksums, commit and tag.
