# PHASE_822 pre-registration v1: lean-expert design audit (2026-12-13)

**Verdict: REVISE.** Five BLOCKING items (D1–D5) must land before `phase822-freeze`. None needs a new statistic or a
new panel:
- D1 and D2 change the rule menu and its size check;
- D3 scopes class S and adds a sensitivity for it;
- D4 corrects the pre-written consequences;
- D5 reconciles code with text.

The SHOULD items (D6–D12) also belong in v2, because after the freeze every change is a declared deviation.

**Scope.** I read the following:
- PRE_REGISTRATION v1, INDEX, `g822.py`, `cal822.py` and the cal822 smoke log;
- for PHASE_821: INDEX, PRE_REGISTRATION v2.3, CORPUS_SPEC §2.6 (MVN), my design audit v1 and my confirmation pass;
- `g821.py`, for the functions g822 copies.

I computed nothing on any NL text or on B, and ran no phase script. My agent definition forbids reading files. I read
only these phase files and no interpretive documents, because the task cannot be done otherwise.

## Checked and sound
- **Null pairing.** `replicate()` permutes every window unit before `resample()`, and the real and null samples are
  read from the same (unit, line) picks, so duplicated lines stay paired. Plants are applied before the permutation,
  so the null scrambles the planted variants. Correct.
- **Map invariance.** Types are indexed by first occurrence and summed in that order, so the result is bit-identical
  under any one-to-one map (C2 passes in the smoke). It holds for partition-preserving maps only, which is R_NL's
  scope.
- **g ≥ 0.** `max(·, 0)` is the s = 0 boundary of the maximisation (ML(0) is the baseline and is attainable), not an
  artificial truncation.
- **Null validity.** Under H0, real and null samples are exchangeable, so e is centred whatever the approximation
  (Laplace, grid). C1 is therefore a code check, as declared. The in-sample optimism of one parameter (s) is mirrored
  in the null.
- **Rule selection is free of B.** It uses NL texts and plants only. g822 and cal822 never load B, and the p_B
  strengths are reported, not used in the choice. The menu was designed after seeing NL values, which is declared.
- **Inherited functions.** `retain`, `permute_line`, `draw_window` and `as_units` are identical to g821's, except that
  `retain` now counts readable tokens (PHASE_821 B2).
- **Seeds and determinism.** Seed arms are disjoint: main 0, c1 1, c2 2, c4 3, curves 10–24, hosts 100–122. The
  PYTHONHASHSEED refusal uses `sys.exit`, not `execv`, as recommended. Each task builds its own SeedSequence and
  `ex.map` is ordered, so results do not depend on the worker count.
- **Ĝ.** H_base is identical for the real and null samples (same slots), so Ĝ_EB = G_EB / H_base.

---

## BLOCKING

### D1. The size check cannot fail, and there is no family-wise control
- **The check runs on the wrong texts.** `cal822` computes size only on the unplanted *hosts*, which are texts at or
  below the class median, each judged against the rest of the panel.
  - A lower-half text essentially never reads OUTSIDE against a panel that contains the upper half, so size ≤ 0.05
    holds by construction. In a 5-text class that is 0 of 3 hosts.
  - The texts that could be falsely OUTSIDE, each class's top texts, are never tested.
- **It interacts with power.** Lower-half hosts make power pessimistic, which pushes the selection toward the least
  stringent rule, the rule whose size is least likely to be controlled.
- **"OUTSIDE FOR CLASS c" is a union over up to three classes,** so a per-class size of 0.05 allows about 0.15
  family-wise.
- **The effective n is the number of hosts.** The 3 plant seeds per host differ only in replicate draws. In a 5-text
  class, power rests on 3 hosts.
- **Change.**
  1. **Leave-one-out size, per rule.** Take every decisive text in every class, use its R = 1,000 main summary as "B"
     and judge it against the rest.
     - size_c is the share of class-c held-out texts labelled OUTSIDE_c.
     - The family-wise size is the share of all held-out texts labelled OUTSIDE in any callable class.
     - Require 0 false OUTSIDE for both. With at most about 25 texts, "≤ 0.05" can only mean 0.
  2. **Model-based size, per rule and class.** Draw 10,000 new-language texts from the fitted REML predictive
     (μ̂_c, τ̂², σ̂²), give each the panel's median replicate variance with normal percentiles, and apply the rule
     against the panel. Require ≤ 0.05 per class and ≤ 0.05 for the union over callable classes.
  3. **Power.** Keep lower-half hosts for power and declare that this is pessimistic. Report power per host, state
     that the effective n is the number of hosts, and require at least 3 hosts per class.
  4. Record both size tables with the selection at the lock.

### D2. The menu reopens PHASE_821 D2 and is not ordered by stringency
- **R2 has no population bound.** It tests "B above each panel text", not "B outside the NL population". With 5 texts,
  a new NL text exceeds all of them with probability of about 1/6; this was BLOCKING in the PHASE_821 design audit
  (D2). If R2 were selected on power, an OUTSIDE could rest on the panel maximum.
- **R3 does not require B to be above the class texts.** Suppose a class text lies above its own class's 95% bound,
  for example a case-kept text whose line-initial words are all capitalised, which G_EB scores as separated types.
  Then B can read OUTSIDE_c while INSIDE_c also holds, and `labels()` gives OUTSIDE precedence.
- **R2 and R3 are not nested,** so "most stringent" is undefined.
- **Change.** Use a nested menu in which every rule has a bound and requires B above every class text:
  - R1: min z > 1.96, and B's 2.5th percentile above the 99% bound (unchanged);
  - R2′: min z > 1.96, and B's 2.5th percentile above the 95% bound;
  - R3′: min z > 0 (B's median above every class text's median), and B's 2.5th percentile above the 95% bound.

  Then R1 ⊂ R2′ ⊂ R3′. Update `RULES` and `rule_holds`, and assert in `labels()` that OUTSIDE never coexists with
  INSIDE.

### D3. Class S does not match B's way of writing, and its scope, bias and eligibility are undeclared
- **The bias direction.** Rejoining puts each split word, which is long and typically rarer, at the end of the line
  where it begins, and removes its continuation from the next line's start.
  - A scribe who does not split, as B's scribe does not (PHASE_820: 0 of 4,675 line pairs flagged), pushes long words
    to the next line's start instead.
  - So S's layout produces type-at-edge structure, which is what G_EB measures, in the opposite direction to a no-split
    rendering of the same text. S is like neither B nor no-split prose.
  - The likely effect is a higher e_fin for S: conservative for OUTSIDE_S, and it makes INSIDE_S uninterpretable. It
    is not shown.
- **Eligibility.** PHASE_821's cap of at most 3 texts per language (MHG and ENHG count as German; Middle Low German is
  separate) is already full for German (F069, F002, F024) and for Middle Low German (Hartebok, Spieghel, Veckinchusen).
  - If the cap is panel-wide, ReF, ReM and ReN can add no S texts, and S cannot reach 3 languages.
  - If it is per class, say so: a judgement call made on counts.
  - Check "one witness per work" against the works already in the panel.
- **The class is not all prose.** hbsr (Gent UB 1374, the "Heber-Serrure codex") is run-on verse (CORPUS_SPEC §2.6),
  and 753 of its 1,393 split marks are supplied by the editor. S is defined by split rate, not genre.
- **The split screen understates unmarked splits.** PHASE_820's lexical rule recalled 0.42 of marked breaks, so
  "≤ 0.01 found per line" allows about 0.024 true unmarked splits per line. State the recall-corrected bound.
- **Change.**
  1. **§2.** Define S as run-on text, prose or verse, written with line-end splitting, all splits marked in the
     transcription and rejoined onto the starting line. Declare the expected direction of the rejoin artefact.
  2. **Pre-register a sensitivity.** Drop every line that ends in a rejoined split, and the line after it (PHASE_821's
     split-boundary variant). An S label counts only if both variants give it; otherwise S is UNRESOLVED.
  3. **INSIDE_S** is reported, never registered as "B inside NL prose".
  4. Declare the cap's scope and the language unit before the S build ends.
  5. **§9.** An S-only OUTSIDE supports a measurement row scoped to "run-on texts written with marked splits,
     rejoined". It cannot annotate C132 as re-established for prose.

### D4. §9 overclaims and drops PHASE_821's P5 rule
- **The general-claim route depends on panel composition only.** The condition "every class OUTSIDE and the P5 < 8
  subset holds at least 10 texts in 5 languages" is a property of the panel; B is never required to lie outside that
  subset.
  - PHASE_821 (§1, design audit D7) required rule (b) on the subset once it reached that size; v1 moves the subset to
    the descriptives.
  - One axis, chosen knowing B's values, cannot carry an unscoped general claim.
- **Coverage.** C2091 already excludes R_NL for P5 ≥ 8, and all of class N is phrase-repeating (PHASE_821 B5). So
  OUTSIDE_N adds a second axis, not coverage of the open part. Only the P5 < 8 texts (6 verse texts, plus S) bear on
  the open part.
- **Change.**
  1. **Restore the subset rule.** The selected rule must also hold on the P5 < 8 subset (classes pooled, class effect
     kept) when the subset holds at least 10 texts in 5 languages; otherwise it is report-only.
  2. **Replace the general-claim clause.** C132 is restated with scope, following PHASE_821 §8 ("R_NL excluded for NL
     with a fixed spelling and the panel's line conventions [scope]"), and never unscoped. Any change to C132's tier
     needs human sign-off.
  3. **State coverage per class** in the row and the annotation:
     - N: nothing beyond C2091 (a second axis);
     - L: P5 < 8 verse;
     - S: P5 < 8 run-on text written with splitting (D3).
  4. **Carry PHASE_821 §8's scope items:** composition, P5, class N at the minimum, the period mix, the word-division
     criterion, case per source. Add:
     - the selected rule, with its measured power and size;
     - the low-power flag;
     - N and the ZL track;
     - "designed knowing PHASE_821's NL values";
     - the frequency-class component of G_EB (D8).

### D5. Code and text disagree; the optimiser's upper boundary is unflagged
- **The grid.** The text says log s runs from −4 to +2 in steps of 0.1. The code (`LOGS_GRID`) runs from −3.0 to 1.8
  in steps of 0.4 (13 points), then golden section within the neighbouring cells.
- **The power curves.** The text says R = 200 (§6); the code has `R_CURVE = 100`. C4's R = 400 is not in the text.
- **The guard freezes both,** so the freeze would lock a contradiction.
- **A silent cap on ŝ.** If the grid maximum is the top point, golden section searches [1.4, 1.8], and ŝ is capped at
  e^1.8 ≈ 6.05 without a flag.
  - The texts most likely to reach the cap have separated edge types: case-kept verse with line-initial capitals (F069,
    Havelok).
  - Those are the class maxima that bind R1 and R2′, so capping them low is anti-conservative.
- **ŝ when g = 0.** When g truncates to 0, ŝ is logged as the grid value, not 0.
- **Change.**
  1. Use one grid in both code and text, for example −5 to +3 in steps of 0.25, then golden section. Set R_CURVE and
     C4's R in both as well.
  2. Log a boundary flag per replicate, and log ŝ = 0 when g truncates.
  3. Declare now: if the upper boundary is hit in more than 1% of any text's or B's replicates, that text is re-run
     with the upper limit raised by 2.
  4. Add a code check C5: on three texts, a fine grid (step 0.02) and the optimiser agree within 1e-4 bits per token
     on every replicate. This also covers unimodality.

---

## SHOULD

### D6. Baseline offset
- `encode` uses logit(1/L), with L including interior unreadable tokens. Edge tokens are always readable (by
  retention), so in each line the baseline edge probabilities of the scored tokens sum to n_read/L < 1.
- The zero-mean prior absorbs this deficit through s, mostly through hapaxes, because E[σ(o + β)] > σ(o) for o < 0.
  The null shares the deficit to first order, but it adds variance and a text-dependent component.
- **Change:** use logit(1/n_read) for the scored tokens, keeping L for retention, for B and NL alike. Or keep 1/L and
  declare it.

### D7. Laplace accuracy and Newton logging
- **Why it matters.** Under H0 the approximation cannot bias e. Under H1 its error depends on the y pattern and on ŝ.
  By a hand calculation for an interior hapax at L ≈ 10, the error is about +0.003 nats at s = 1 and about +0.04 at
  s = 6.
  - So the error does not cancel between real and null samples, and it varies with hapax share and ŝ.
  - The test rests on comparing texts with different hapax shares and ŝ.
- **Change.**
  - Compute each type's integral by adaptive Gauss–Hermite quadrature (at least 20 nodes, centred at the Laplace mode
    and scale, vectorised over types). Or keep Laplace and add a code check: quadrature and Laplace give G within
    0.002 bits per token on three texts.
  - Log per replicate the Newton iterations and the maximum |gradient| at exit. PHASE_821 logged non-convergence.

### D8. Declare what G_EB measures
- **Frequency classes, not only types.** The mean-zero prior on β_t gives a gain, through s, to any frequency class
  with an edge excess, such as hapaxes as a group. With one occurrence per hapax, identity and frequency class cannot
  be separated.
  - That component is close to C803's statistic: rare words at line edges, 1.68× and 1.74× in B, above three line
    controls.
  - So B's direction on G_EB is partly anticipated. §0 lists C803, but does not say this.
- **Type-token ratio and line length.** Capacity rises with repetition and falls with L.
  - B's high type-token ratio (C2085) works against B.
  - Long-line texts are disadvantaged on G_EB; Ĝ_EB corrects this only partly.
- **Change.**
  - §0 states the anticipation.
  - Descriptives add, per text: types per N, hapax share and mean L.
  - They add B's placement against the panel's relation between G_EB and type-token ratio and mean L.
  - They add a decomposition: G_EB on types with count ≥ 2 against all types.

### D9. Labels and outcomes (§7, §9)
- **BELOW.** B's 97.5th percentile below every text's median also satisfies INSIDE, so BELOW is labelled INSIDE, and
  §9 has no BELOW consequence.
  - Make BELOW (judged on G_EB) a label of its own that takes precedence over INSIDE.
  - Its consequence: a measurement row, no exclusion claim, never "inside the NL range".
- **MIXED.** The overall label reads "OUTSIDE FOR CLASS c" even when another callable class is INSIDE (the code's
  `elif outs`). Report "OUTSIDE FOR CLASS c; INSIDE c′", and name the INSIDE class in any C132 annotation.
- **Low power.** Carry the flag into the class label and the §9 row. Under the fallback, INSIDE and UNRESOLVED are
  uninformative; say so.
- **Carry from PHASE_821:** its "Never" list, and the statement that INSIDE is a union over texts (false INSIDE is
  inflated).
- **Definitions for §7:**
  - v_floor = the median replicate variance of the texts the rule is computed against (as in the code);
  - the prediction bound uses t(q, I − K), where K is the number of classes in the REML model;
  - S enters the shared τ² and σ² even when it is not callable, so it moves the L and N bounds. Declare this.

### D10. Guards and run-once (inherited)
- **A crash blocks calibration for good.** `cal822` opens `cal822_log.txt` and the reps file at the start and refuses
  to run if the log exists, and host results are written only at the end.
  - Guard on `cal822.json` only.
  - Declare one deterministic restart after a crash, with the same seeds.
  - Write per-task results as they finish.
- **Files that define the panel are unguarded.** The freeze guard checks the scripts and PRE_REGISTRATION.md, but not
  `results/build822_report.json` (`decisive_S`) or PHASE_821's `build821_report.json` (`decisive_final`, N).
  - Hash both at the freeze, and check them.
  - Assert N = 1,800, and that the panel list equals the list written in §2.
  - Refuse if `scripts/` holds untracked files (`git status --porcelain`).
- **§8 run guard: carry PHASE_821's in full.**
  - No run output exists (run once).
  - ZL_official.txt matches its hash.
  - `cal822.json` and the scripts are unchanged since the lock.
  - The PYTHONHASHSEED refusal.
  - B is loaded only through a named loader (PHASE_821's `units821.py` with the alternative-reading edge rule, and
    `core782.load_b`), whose files are hashed at the freeze.
  - An exposure guard: no B statistic before the lock.
  - `run822` asserts §3's B counts (1,235 lines, 11,796 tokens) before placing B.

### D11. C4
- **The gate can pass by noise.** It uses a strict ">" between the median of 15 L texts and the median of 3 run-on
  texts, and on G_EB's skewed, boundary-heavy distribution that comparison can come out either way by chance.
- **Change:**
  - Either declare a margin (for example, L's median exceeds the run-on median by more than twice the larger median
    replicate SD of the two groups), or call C4 a direction check only.
  - Record e_init and e_fin for C4, as PHASE_821 required; `cal822` summarises only G.

### D12. Compute and determinism (§10)
- **The text and code disagree.** The text says one process; `cal822` runs 4 spawned workers.
- **Change §10 to:**
  - 4 worker processes, started from an Idle-priority parent (on Windows, children inherit the Idle class), under 4 GB
    in total;
  - about 95,000 replicates: 25,000 main, 37,500 curves, about 25,200 hosts (14 hosts × 3 levels × 3 seeds × 200),
    7,200 for C4, and C1/C2. At the smoke's rate that is roughly 45–60 minutes.
- **A determinism check.** A smoke run with `--workers 1` and `--workers 4` must give identical `cal822_smoke.json`,
  runtime excluded.
- **Host replicates.** Hosts run at R = 200 and B at 1,000, so a planted host's 2.5th percentile is noisier than B's.
  Use R = 1,000 for hosts at p = 0.4 (about +33,600 replicates), or declare the difference.

---

## NOTE
- **D13.** Ĝ_EB = G_EB / H_base exactly, so the conjunction mainly adds a line-length rescaling. Fine; declare it.
- **D14.** Optional: average 2–4 null permutations per replicate to reduce e's variance (the PHASE_821 D11 option).
- **D15. Dropped from PHASE_821 without a declaration.** Re-add each, or declare it dropped:
  - the panel-wide feasibility gate (20 texts, 6 languages, 12 hands, 3 genres, a compilation);
  - the ZL–H agreeing-edge B variant;
  - the split-boundary variant for class N;
  - the labels with alternates admitted (Penn 909, Bodmer 168) and with Vanden Stock removed;
  - the report of interval width and distinct units per replicate (design audit D16, confirmation pass S4).
- **D16.** The p = 1.0 fallback is acceptable when flagged. A rule that has power only when every edge token is
  recoded has power against near-total codes only; an OUTSIDE under it is valid if size is controlled (D1).

## Before the freeze
1. D1–D5.
2. D6–D12.
3. Re-run both smokes, including the workers 1-versus-4 check.
4. A diff check.
5. Commit with the hashes, including both build reports.
