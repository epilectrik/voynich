# PHASE_823 lean-expert confirmation pass (2026-12-14) — on PRE_REGISTRATION v1 + scripts/run823.py

Reviewer: lean-expert (constraints + statistics + methodology priors; no interpretive layer). Read PRE_REGISTRATION v1,
run823.py, g823.py, gen823.py, pilot823.py, the pilot outputs (pilot823.json, pilot cache, log), decisive_counts823.json,
devcheck823.json, results/smoke_run/, and the v0 audit. Light single-process reads of existing result files only
(pilot cache, smoke outputs, PHASE_778 npz shapes); nothing computed on B, a decisive text or a survivor.

## Verdict: FREEZE WITH EDITS

Three BLOCKING edits (rule/readings text plus small code changes; no re-pilot needed: the evidence is already in the
pilot and smoke outputs, all B-blind). After the edits: re-run the SMOKE path for R4/R5 and a diff check, then freeze.

## Answers to the four checks (summary)
1. **Amendments.** A1–A8 are B-blind and none is tuned toward a B outcome.
   - A2 corrects a real familywise-error defect (12 checks at 5%/1%) and does not change the level: under A2's thresholds
     G-EDGE's S1–S3 mean z (2.3–2.5) would pass, but R2aL fails S1–S3 decisively (18–34% of members p < 0.05), so S4
     stands. The doc's rationale should say that (finding 11).
   - A3 removes a demonstrated positive bias. Its justification ("same variance as the bootstrap for a folio-averaged
     quantity") does not fit the statistic (finding 3).
   - A4 refines the grid; the target and the reading rule are unchanged. Legitimate.
   - A6 is coherent: certification uses B's window median, not detectability.
2. **Code against document.** Labels, B-null, order of computation, seeds against PHASE_757/778/815, the z* 3.48 and
   outside rule, and the placement-only generators match. Mismatches are listed in findings 6–10 (none changes a
   decisive number except finding 7).
3. **Statistics the pilot reveals.** R_xv cannot be placed among natural texts on B's script (finding 1). The
   half-sample CI is centred on an all-section mixture (finding 3). R's scale falls with stratum fineness
   (finding 4). The 13.3 operating characteristic covers 2 of the 6 required R variants (finding 5). C3's margin is
   adequate.
4. **Readings.** Three rows of 1.1 are now misleading (finding 2).

## Findings

### 1. BLOCKING — R_xv's Q2 label (and R_xv certification) is noise-determined on B's script
Evidence (pilot and smoke, B-blind):
- **Resolution on B's script.** Unplanted R2aL windows (B's units and composition, N = 8,000; P4 cache, 20 windows)
  give an R_xv window SD of 0.106 and a null SD of 0.104. In the natural pilot texts at N = 8,000 the R_xv window SD
  median is 0.011, the null SD median 0.014, and the between-text SD of medians (sd_b) 0.018.
  - P1's own criterion (sd_w ≤ 0.25 · sd_b) applied on B's script: R_xv 0.106 / 0.018 ≈ 5.8, against a bar of 0.25;
    R 0.0021 / 0.0102 = 0.21 (passes).
  - The smoke's G-EDGE stand-in shows it directly: R_xv window interval −0.10 to 0.11, half-sample CI −0.11 to 0.25.
    The union of all 22 pilot texts' window intervals is −0.042 to 0.088.
  - Cause: R_xv is a correlation of departure tables. Its noise scales with the number of effective (l1, l2, f) cells,
    and B's glyph-unit endings and starts give far fewer cells than letters.
  - B's median will land inside or outside ≥ 2 texts' narrow intervals mostly by chance. INSIDE/EDGE on R_xv, and so
    R_xv certification, would be a coin flip.
- **Not on one scale, and non-monotone.**
  - On B's units, the equivalent R_xv of the P4 plant is 0.07, 0.29, 0.45, 0.27, 0.15 for p 0.02, 0.05, 0.1, 0.2, 0.3.
    R_xv_raw saturates (0.93 at p 0.3) while the S4 null's mean of r rises (about 0.75).
  - R2L (B's two-unit routing built in) gives R_xv 0.81 at S2 and 0.41 at S4.
  - On natural letters the plant response is monotone (P3: 0.002 to 0.074).
  - So a B-vs-text comparison of R_xv magnitudes is not like for like.

Edits:
- **New amendment A9 (section 14):** "A9, R_xv descriptive in Q2. P1's resolution criterion applied on B's script
  (R2aL windows, pilot P4; B-blind): R 0.0021 / 0.0102 = 0.21 (passes); R_xv 0.106 / 0.018 ≈ 5.8 (fails). R_xv's
  scale depends on the unit inventory and is non-monotone in routing strength on B's units (P4: 0.07, 0.29, 0.45,
  0.27, 0.15). In Q2, R_xv is reported with B's window interval and CI, without a label, and carries no independent
  certification. Its role in Q1 is unchanged: there B and the survivors share skeleton and units, and R_xv guards
  against pair memory (P6)."
- **5.2:** replace "(separately for R and R_xv)" with "(for R; R_xv is descriptive, A9)". Strike the agreement line
  "For R_xv: raw, coarse and the orthographic normalisation" (keep these as reported values).
- **5.3:** strike "R_xv is independently certified on the same condition." Add "R_xv is not certified (A9)."
- **5.4:** label → "OUTSIDE ON R AND R_xv (direction: rival above or below B; R independently certified: yes / no)".
- **4.2, last sentence:** → "The word 'ending' in any reading rests on R_xv, and so appears only in Q1 readings."
- **run823.py:646–649:**
  ```python
  for stat in REQ:
      panel[stat]['status'] = ('LABEL' if callable_ and bnull[stat]['discriminator'] else 'DESCRIPTIVE')
  panel['Rxv']['status'] = 'DESCRIPTIVE (LOW-RESOLUTION, A9)'
  cert = {'R': bool(panel['R']['label'] == 'INSIDE' and bnull['R']['discriminator'])}
  ```
  (the B-null clause makes explicit that an undetected R is not certified; keep or drop, but state it in 5.3).
- **run823.py:772–773:**
  `both = 'yes' if cert['R'] else 'no'` and
  `e['label'] = f"OUTSIDE ON R AND R_xv ({dirs['R']}; R independently certified: {both})"`.

### 2. BLOCKING — readings table 1.1 rows now false or misleading
- The row "OUTSIDE …, not independently certified → only on a quantity no tested natural text reaches" is false
  whenever R's Q2 label is EDGE or SCALE-DEPENDENT.
  - EDGE is common for natural-like values: in the 13.3 leave-one-out (which reproduces from pilot823.json), raw R is
    INSIDE for 15/22 and both R and coarse R for 13/22.
  - Independent certification needs INSIDE on all six variants.
- The Q2 rows say "ending routing"; 4.2 says that word rests on R_xv.
- The INSIDE parenthetical "(the likely default if between-text spread is wide)" contradicts 13.3: the spread is wide
  relative to the windows (sd_w/sd_b 0.21), which makes EDGE common.

Exact replacements in 1.1:
- **Q1 certified row** — Outcome: "Q1: OUTSIDE on R and R_xv in the same direction, R independently certified".
  - Reading: "B lies outside the survivor's ensemble on R and on R_xv; natural texts reach B's R (INSIDE under every
    required variant). Direction reported. No exclusion wording without human sign-off."
  - Does not show: add "that R_xv's direction orders B and the rival by routing strength (R_xv is non-monotone on B's
    units, A9)".
- **Q1 not-certified row** — Outcome: "Q1: OUTSIDE on R and R_xv, R not independently certified".
  - Reading: "B lies outside the survivor's ensemble. If R's Q2 label is ABOVE or BELOW, no tested natural text
    reaches B's R. If it is EDGE or SCALE-DEPENDENT, whether natural texts reach it is not established (natural-like
    values get EDGE often, 13.3)."
  - Does not show: "as above; not usable toward an exclusion".
- **Q1 NOT OUTSIDE row:** append "Reported with the statistic(s) on which B is not outside. On R_xv, OUTSIDE needs B's
  R_xv beyond about 0.3–0.35 against PUBLISHED-like ensembles (P6 SD 0.07–0.09); R2L gives 0.41 (SD 0.04) at S4.
  NOT OUTSIDE on R_xv alone is expected for routing weaker than R2L's."
- **Q2 rows:** replace "B's ending routing" with "B's R (association of t's penultimate unit with t+1's first unit
  beyond t's last unit, first unit, zone, line type and page; it may include word-pair memory)".
  - INSIDE parenthetical: replace with "(not assured: a natural-like value is INSIDE on raw R in 15 of 22 pilot
    leave-one-out placements, on both R and coarse R in 13 of 22)".
  - EDGE / SCALE-DEPENDENT row, Reading column: "B's R is not placed; these outcomes are common for natural-like values
    and do not indicate an unusual value".
  - ABOVE and BELOW rows, "does not show": add "that routing per re-pairable pair differs (R's scale depends on the
    share of pairs in singleton strata, finding 4)".

### 3. BLOCKING — the half-sample CI is centred on an all-section mixture, B's median on contiguous windows
- A half-sample holds about 9,600 pairs, and a window takes 8,000 of them (≈ 83%). Each replicate value is therefore R
  of a mixture of folios drawn from every section. B's own windows are contiguous (8,000 of about 19,300 pairs, mostly
  one or two sections), as are every text's windows.
- Routing is section-parameterized (C1721, Tier 2). Mutual information is convex in the conditional distribution, so a
  mixture of differing routing tables tends to give R_mix below the section average, while the S4 null removes the
  between-page composition term. The CI can therefore sit below B's window median.
  - This would give a false BELOW (CI upper bound under every text's 2.5% while the median is not) or suppress ABOVE.
  - The smoke stand-in (G-EDGE, no section structure) cannot reveal this.
- A3's "same variance as the bootstrap for a folio-averaged quantity" does not apply: the statistic is a
  contiguous-window median, not a folio average.

Edits:
- **5.2:** ABOVE → "B's CI lower bound exceeds every labelled text's 97.5% window quantile, and B's window median lies
  inside its CI." BELOW mirror. Add "If B's window median lies outside its CI, ABOVE and BELOW are not issued (EDGE,
  flagged CI-MISCENTRED)." (With containment, the median is automatically beyond the texts' bounds.)
- **A3:** replace the variance sentence with "Each replicate's windows mix folios from every section, whereas B's own
  windows are contiguous; under section-dependent routing (C1721) replicate values can be centred away from B's window
  median. The CI is used only with the containment check of 5.2."
- **run823.py:598–605:**
  ```python
  lo, hi = bci
  inside_ci = lo <= bmed <= hi
  if inside_ci and lo > max(q[2] for q in tq.values()):
      return 'ABOVE', []
  if inside_ci and hi < min(q[0] for q in tq.values()):
      return 'BELOW', []
  ```
  Also write `inside_ci` into `per[var]` (line 634).
- **Optional B-blind check before freeze (light):** concatenate two pilot texts of different languages (about 19k
  pairs, builder pages as folios) and run t_boot-equivalent half-sampling and windows. Report whether the window median
  lies inside the CI. A miss confirms the edit is needed; no rule depends on it.

### 4. IMPORTANT — R's scale depends on stratum fineness; B sits at the coarse end
- **Singleton share at S4.** It is 0.26–0.27 on B-skeleton controls (full skeleton) and 0.25 on R2aL windows. In the
  natural pilot windows at N = 8,000 the medians run 0.246–0.581 (median about 0.39): letters give more L1 × F1(t)
  cells per page than glyph units do.
- **NL R falls with singleton share** across the 22 pilot texts (Spearman −0.50, p 0.018; descriptive, confounded
  with language).
- **S4 absorbs genuine global routing.** R2L: R 0.050 → 0.032, R_xv 0.81 → 0.41 from S2 to S4.
- So B's R is measured over a larger re-pairable share than most texts. An ABOVE could be partly mechanical; a BELOW
  is conservative.
- The run discards the diagnostic: window_values returns `singleton_share` and `n_strata`, but run823.py:559 keeps only
  WIN_KEYS, and R3 (584–588) never summarises them.

Edits:
- **4.5:** add "Singleton share and number of strata per window, for every text and for B (reported)."
- **Section 7:** add "That B and a text differ in routing per re-pairable pair: R counts only association the S4 null
  cannot reproduce, and the share of re-pairable pairs differs (B-skeleton controls about 0.26 in singleton strata,
  pilot texts 0.25–0.58)."
- **Descriptive Q2 addition:** B's R placement repeated among the labelled texts whose median singleton share is
  within 0.10 of B's (no label).
- **run823.py:559:** `if k in WIN_KEYS or k in ('singleton_share', 'n_strata'):`
- **run823.py:587:** add `'windows_diag': {k: qtrip([r[k] for r in wins]) for k in ('singleton_share', 'n_strata')},`

### 5. IMPORTANT — the label's operating characteristic is known for 2 of 6 required R variants; OC script missing
- The 13.3 leave-one-out figures reproduce from pilot823.json P1: R 15/22 INSIDE, R_coarse 18/22, R_xv 22/22,
  R_xv_coarse 21/22 (the doc omits the last), R and coarse both 13/22.
- No script or output in the phase holds them, and Rn, R_len3, R_x30 and orth were not evaluated. The joint
  six-variant INSIDE rate for a natural-like value is unknown and plausibly about 0.5.

Edits:
- Add the OC script and its output to the phase. Cite it in 13.3, with the R_xv_coarse 21/22.
- **5.2 (descriptive, stage R4, no B):** "Each labelled decisive text, its window median and window interval standing
  for B's median and CI, is placed among the other 19 under every required R variant and under the joint agreement
  rule; the counts are reported beside B's label."
- Implement in stage_R4 with q2_label on `{t: windows_q}` minus t. This adds about 20 × 6 label calls and no compute.

### 6. IMPORTANT — the NOT OUTSIDE label hides which statistic failed
- Already covered in 1.1 by finding 2. The code must carry it too.
- **run823.py:775:**
  `e['label'] = f"NOT OUTSIDE (R: {'outside' if pl['R']['outside'] else 'not outside'}; R_xv: {'outside' if pl['Rxv']['outside'] else 'not outside'}; directions {dirs['R']} / {dirs['Rxv']})"`

### 7. MINOR — class labels ignore C3 and B-null status (code ≠ 5.1/5.6)
- run823.py:644–648 sets `status` only on the panel.
- Edit: after building `classes`, for each class c with labels and each stat, set
  `classes[c][stat]['status'] = panel[stat]['status']`.

### 8. MINOR — regeneration check
- **run823.py:745** uses `np.nanmax`: a NaN in a regenerated D where the stored D is finite passes silently.
  - Edit: `ok = np.array_equal(np.isnan(a), np.isnan(b)) and np.nanmax(np.abs(a - b)) <= 1e-9` per member.
- Only offset 0 is checked, while Q1 pools both offsets. panel_raw778_offset5000000.npz holds vi 18 and 24 at their
  own vi index (shape 130 × 1000 × 5; checked).
  - Edit: add members m = 0–4 at offset 5,000,000 against that file. Amend 3.4 accordingly.

### 9. MINOR — reproducibility hygiene
- **PYTHONHASHSEED=0** is in the usage text but not enforced. Edit, at main(): if not SMOKE,
  `assert os.environ.get('PYTHONHASHSEED') == '0'`.
- **Seed reuse across members.**
  - t_size: the statistics rng `seed + 7` equals member m+7's generation seed.
  - t_c3: `seed + 1..3` equal members m+1..m+3's generation seeds.
  - These are the same numpy streams used for different purposes. The dependence is negligible but avoidable.
  - Edit: use tuple seeds, e.g. `np.random.default_rng([seed, 7])`. Declare it as an implementation detail, not a rule
    change.
- **Skeleton equality.** 3.4 says the PHASE_815 and PHASE_779 skeletons equal grille778's, but only Naibbe is asserted
  (run823.py:665). Edit:
  - in init_p815, assert `sk['B'] == grille778.skeleton()['lines']` and the same for folios;
  - in gen823.init_device, assert the same for the mind779 skeleton (R2aL C1 is placed on "= Q1").

### 10. MINOR — freeze coverage
freeze_inputs (run823.py:113–129) does not hash:
- the pilot texts C4 reads (`pilot_selection()[:5]` paths);
- the ZL transcription read by g764 for B_ZL;
- the Gaskell–Bowern data files;
- the Naibbe table, plaintext and noise-model files and PHASE_815's own inputs.

They feed C4 (gate-bearing) and the descriptives. Edit: add them, or at minimum the five C4 pilot texts.

### 11. MINOR — document wording
- **6 (P4):** "R2aL members on the primary skeleton" → "on the PHASE_779 (= Q1) skeleton" (gen823.py:115–118).
- **13.3:** "every unplanted window has R at p < 0.01" → "21 of 22 texts at 1.00, one at 0.98".
- **13.3:** "much of the natural texts' routing beyond the last letter is word-specific (pair memory) rather than a
  transferable rule" → "is not detected as transferring across predecessor halves; pair memory is one reading, not
  tested".
- **A2:** add "for R_xv the mean check flags a bias of about 0.025 (2.87 × member SD 0.12 / √200), about 0.2 null SD".
  - Replace "S4 passed them, and no finer level exists, so A2 does not change the level" with "under A2's thresholds
    G-EDGE's S1–S3 mean z (2.3–2.5) would pass, but R2aL fails S1–S3 decisively, so the level stays S4".
- **13.2/13.3:** add one line: "S4 absorbs part of genuine routing (R2L S2 → S4: R 0.050 → 0.032, R_xv 0.81 → 0.41)".

### 12. MINOR — report subset sizes for required variants
- R_len3 and R_x30 are required for agreement, but their pair counts (which differ between B and the texts) are not
  returned.
- Edit, run823.py:312–313: add `'n_len3': r['len3']['n_pairs'], 'n_x30': r['x30']['n_pairs']`. Summarise them like
  finding 4's diagnostics.

## What does not need changing
- **C3 margin.** Pilot 16/20 at an equivalent R of 0.0074, and 20/20 at 0.0192. The A4 grid will read near 0.010 with
  M = 100 (binomial SE about 0.04). Adequate.
- **Code against document.** The B-null rule, the Q2 INSIDE rule (≥ 2 texts, ≥ 2 languages, ≥ 2 classes), z* 3.48
  with beyond-range, the same-direction rule, the stage order and hashing, the stop gates, and the K values match the
  document:
  - K_WIN 200, K_BOOT 100, K_FULL 1,000, K_RIVAL 200;
  - M_SIZE 200, M_POW 200, M_C3 100.
- **Seeds.** The Naibbe (vi 0 = GV1/P-REC/STREAM/0/V0), Timm (757,930,000 + m) and PHASE_815 ([815, vi, m] and noise
  [815, vi, m, 1]) member seeds match their phases.
- **B-blindness.** The smoke used stand-ins and never scored real B or a decisive text.

## Diff check (2026-12-14, after the coordinator applied findings 1–12)

Read:
- PRE_REGISTRATION.md: 1.1, 3.4, 4.2, 4.5, 5.1–5.6, 6, 7, 13.2, 13.3, 13.8, 14 (A2, A3, A9, implementation details)
  and 15;
- run823.py: settings, freeze_inputs, boot/window/R1–R5 and main;
- gen823.init_device, oc823.py and oc823_pilot.json, hscheck823.py and hscheck823.json;
- the re-run smoke outputs: run823_R1–R6.json and the log.

Nothing was computed on B, on a decisive text or on a survivor.

### Verdict: FREEZE WITH EDITS
There is no BLOCKING item. One IMPORTANT edit is recommended before the freeze (D1). The rest are MINOR wording and
comment fixes (D2–D5). If D1 is declined, freezing as is is acceptable, with the risk stated in D1.

### (a) Finding 3 replacement: sound; containment is not required
- **The rule.** ABOVE now requires both B's half-sample CI lower bound and B's own contiguous 2.5% window quantile to
  exceed every labelled text's 97.5% window quantile. BELOW mirrors it. This is strictly more conservative than the
  CI-only rule.
- **Why it holds.**
  - The window clause treats B exactly as each text is treated, so a miscentred CI cannot by itself produce ABOVE or
    BELOW.
  - The wording now matches the reading in 1.1 ("exceeds every tested text's window range"); before, it did not.
- **The B-blind check supports dropping containment as a gate.** In one composite the contiguous median lies outside
  the CI (0.0251 against 0.0141–0.0245): the mixture value is centred below, as finding 3 expected. In the other it
  lies inside but off-centre.
  - A containment gate would mostly suppress labels for reasons unrelated to B's value.
  - In both composites B's window interval is wider than the CI (0.021 and 0.030 against 0.010 and 0.017), so the
    window clause binds.
- **The flag.** Reporting containment as a flag (`B_median_inside_ci`) is the right use of it.
- **Code.**
  - run823.py:620–639 implements this.
  - labels_for (660–668) passes B's windows for R_orth, the base R windows, correctly.
  - The OC (696–710) passes each text's interval as both CI and window interval. Under the new rule this reduces to
    the pilot OC's form, so the run OC and oc823 are comparable.
  - The smoke exercises the path: a G-EDGE stand-in reads BELOW on 5 variants with the CI flag true, and EDGE on R_x30
    (smoke-sized CI), giving SCALE-DEPENDENT.

### (b) Implementation of findings 1–12: correct
| # | Check |
|---|---|
| 1 | A9 is present. In the R4 code R_xv has only descriptive output: B median, window interval, CI, texts containing it, texts' range (675–682). Certification covers R only and needs B-null (693). The Q1 tag is R-only (853–854). 4.2's "ending" sentence restricts the word to Q1 readings. 5.2–5.4 agree. |
| 2 | The 1.1 rows match the proposed text, including R's definition, the OC frequencies, R_xv's Q1 power and the NOT OUTSIDE detail. |
| 3 | See (a). A3 is rewritten with the hscheck figures. |
| 4 | DIAG_KEYS are carried in R2 (580) and R3 (610). The singleton-matched placement (712–717) and the section 7 limit are present. |
| 5 | oc823.py reproduces 15/18/22/21 and joint 13/22. The decisive-text OC runs at R4 under every variant and jointly. |
| 6 | The NOT OUTSIDE label names each statistic and both directions (855–858). |
| 7 | Class labels carry the panel status (690). |
| 8 | The NaN pattern and 1e-9 checks run per member. Offset 5,000,000 members 0–4 are added (814–829). |
| 9 | The PYTHONHASHSEED assert, tuple seeds and skeleton asserts are present (gen823 init_device, init_p815). In t_c3 the plant seeds [seed, 50..100] do not collide with [seed, 1..3]. |
| 10 | The freeze list covers every item named. All the added paths exist, and PHASE_815's input list is read from input_checksums815.json. |
| 11–12 | The wording fixes and the n_len3 / n_x30 diagnostics are present. |

### (c) New items
- **D1. IMPORTANT: move the survivor regeneration check into stage 1.**
  - The new offset-5,000,000 path is not exercised by the smoke (N_REGEN_RERUN = 0 there, because vi 40/41 have no
    rerun).
  - At stage 5 it runs after B's Q2 values are written. Any mismatch would stop Q1 after B has been seen, and Q1 could
    then not be re-registered blind.
  - The check computes only D2–D6, which are already exposed (section 2). Running it in stage 1 costs about 50 member
    generations and leaves R/R_xv blindness intact.
  - Edit: in 5.5, step 1 becomes "C1–C4 at the frozen settings, and the survivor regeneration check (3.4)"; step 5
    becomes "the rivals and placements". In run823.py, move the R5_regen block (814–833) into stage_R1, add its pass
    flag to `out['gate']['continue']`, and keep the stored rows in R1's output.
  - Equivalent alternative: the coordinator runs t_regen alone for (18, 24) × {m 0–19 at offset 0, m 0–4 at offset
    5,000,000} before the freeze and records the result in 13.8.
- **D2. MINOR: run823.py:296.** The boot_corpus docstring still says "Half-sampling has the bootstrap's variance for
  folio-averaged quantities". Replace it with A3's current wording (replicates mix sections; the CI is used only
  together with B's window interval).
- **D3. MINOR: section 7, singleton share.**
  - "About 0.26 of pairs sit in singleton strata on B-skeleton controls" holds for R2aL, which uses B's page stocks
    (full skeleton 0.26, windows 0.25).
  - The smoke's G-EDGE stand-in windows sit at 0.37–0.43: generators without page stocks have more diverse
    predecessors per page.
  - Edit: "on R2aL, which keeps B's page stocks (about 0.25–0.26; the run reports B's own value)".
- **D4. MINOR: section 1, Q2 question.** "Where does B's ending routing sit…" → "Where does B's R (routing beyond t's
  last unit) sit…", to match 4.2's restriction of "ending" to Q1.
- **D5. MINOR: oc823.py.** `label()` still carries the containment-gated rule. It gives identical results there,
  because the stand-in CI is the window interval, but a one-line comment saying so would prevent confusion.

No other change is needed. After D1 (or its alternative) and the wording fixes, freeze.
