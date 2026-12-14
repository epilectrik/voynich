# PHASE_822 pre-registration (v2.2: v2 after the design audit; v2.1 implementation amendments; v2.2 confirmation-pass fixes)

**Status:** FROZEN v2.2 (2026-12-13) at tag `phase822-freeze`, after the confirmation pass and its diff check (FREEZE). Any later change is a declared deviation.
- **History.** v1 (74bc655c); then the design audit (`results/audit/lean_design_audit_v1.md`: REVISE; D1–D5
  blocking, D6–D12 should, D13–D16 notes); then v2, which adopts all of them (each marked [Dn]). The class-S build is
  in `results/build822_report.md` and `CORPUS_SPEC_S.md`.
- **v2.1 (pre-freeze, no NL statistic of §4 and no B statistic computed).** The code was implemented to v2 and
  smoke-tested on synthetic texts only. Its implementation found seven points, adopted as amendments A1–A7 (each marked
  [An]; summary in §11).
- **v2.2 (pre-freeze).** The lean-expert confirmation pass (`results/audit/lean_confirmation_pass.md`: FIX FIRST; two
  blocking items, eight should items) is adopted in full (each marked [CP-xn]; summary in §12).
- **Origin.** PHASE_821 stopped at calibration and C132 was demoted to Tier 3 (v7.52). The user said "do it" to the
  redesign (2026-12-13).
- **Tags.**
  - `phase822-freeze`: after a confirmation pass, before any NL statistic of §4.
  - `phase822-lock`: after calibration, before B. B is placed once.

## 0. Blindness and anticipation (declared)
- **NL-unblind.** PHASE_821's calibration showed G_edge on its 20 decisive texts (0.007–0.380 bits per token; verse
  and case-kept texts highest). The §4 statistic has not been computed on any text.
- **B-blind on this axis.** B has never been placed on G_edge or on G_EB.
- **B's direction is partly anticipated [D8].**
  - G_EB rewards any frequency class with an edge excess, hapaxes included.
  - That component is close to C803 (rare words at B's line edges, 1.68× and 1.74× above three line controls).
  - Other related B values: first unit × zone 0.234 bits (PHASE_782); line-start avoidance (C2101–C2103); zone
    exclusivity (C956); edge carriers (C1417, C1486, C2089).
- **Duplication amplifies the frequency-class component [CP-S4].** About a third of every sample is repeated units
  (§5). Under the null the paired permutation keeps e centred, but under an edge effect a duplicated edge hapax becomes
  a count-2 type at the edge twice, so an edge-hapax excess (the C803-like component) partly reads as type consistency.
  This applies to every text and to B alike, and it strengthens B's anticipated direction.
- **B's high type-token ratio (C2085) works against B** on G_EB. Long lines are disadvantaged; Ĝ_EB corrects this only
  in part.
- **The claim** is a placement on an axis chosen knowing B's values and designed knowing PHASE_821's NL values.

## 1. Rival, scope, and what each class covers
- **R_NL, "word" and the measured exclusions** are as in PHASE_821 §1. The measured exclusions are C2091 (P5 ≥ 8) and
  C2114 (topical text; random or page-profile-steered codes with up to four spellings per word).
- **The open part:** P5 < 8, and either non-topical or outside C2114's tested codes and power.
- **Coverage by class [D4].**

  | Class | What an OUTSIDE against it covers |
  |---|---|
  | **N** | Nothing in the open part beyond C2091, since all its texts are phrase-repeating. It is a second axis only. |
  | **L** | P5 < 8 verse |
  | **S** | P5 < 8 run-on text written with line-end splitting (§2) |

## 2. Corpus
**Classes L and N.** PHASE_821's 20 decisive texts, as built and hashed: CORPUS_SPEC; eleven judgement calls; L is 15
texts in 8 languages, N is 5 texts in 4 languages.

**Class S [D3].**
- **Definition.** Run-on text, prose or verse, written with line-end word splitting, with the splits marked in the
  transcription and rejoined onto the line where the word begins.
- **The panel:** `results/build822_report.json` `decisive_S`, 11 texts in 5 languages (German, Middle Low German,
  Castilian, Middle English, Middle Dutch), all 14th–15th century. 7 of them, in 3 languages, have P5 < 8.
- **The language cap is per class** (a declared judgement call, made on counts). Across classes, German and Middle Low
  German each hold 6 texts.
- **Twelve S judgement calls** are in CORPUS_SPEC_S §3, including that hbsr (Heber-Serrure) is run-on verse whose split
  marks are partly editorial.
- **Split screen.** S texts pass at ≤ 0.01 lexically detected unmarked splits per line. The lexical rule's recall is
  0.42, so the recall-corrected bound is about 0.024 true unmarked splits per line.
- **Direction of the rejoin artefact (declared).**
  - Rejoining puts long, rarer split words at line ends. A scribe who does not split, as B's does not, pushes them to
    the next line's start.
  - S's layout therefore makes type-at-edge structure opposite to a no-split rendering. The likely effect is a higher
    e_fin for S, which is conservative for OUTSIDE_S and makes INSIDE_S uninterpretable.
- **Sensitivity (pre-registered).** The S variant drops every line that ends in a rejoined split, and the line after it.
  An S label counts only if the main and the sensitivity panel give it alike; otherwise S is UNRESOLVED. INSIDE_S is
  reported, never registered.
  - **[CP-S3]** Counted before the freeze (structure counts only): the variants hold 1,645–36,701 readable tokens.
    `ren_nd_apok_tf`'s variant (1,645) is below N and is resampled from the whole text, as any text with a single
    feasible window is (§5). It is kept, so the two S panels differ only by the rejoin treatment.

**Panel-wide feasibility gate [D15]:**
- at least 20 decisive texts, 6 languages, 12 hands and 3 genres;
- at least one compilation;
- a class is callable with at least 5 texts in 3 languages and at least 3 power hosts.

**Excluded as before:** RASAM Arabic, Corpus Middelnederlands, Penn 909 and Bodmer 168. Their alternates are
descriptive (§8).

**Frozen [D10]:**
- both build reports (`decisive_final`, `decisive_S`, N) are hashed at the freeze;
- N = 1,800 is asserted;
- the panel list must equal this section's.

## 3. Lines and tokens
As PHASE_821 §3, unchanged. B is ZL Currier B paragraph text, loaded only through `units821.py` (with its
alternative-reading edge rule) and `core782.load_b`, whose files are hashed at the freeze. `run822` asserts 1,235 lines,
11,796 tokens and 11,770 analysable (readable) tokens [A6]. A wrong constant would refuse the run after B is loaded;
both were counted before the freeze (§11 A6).

## 4. Statistic: G_EB
For one sample and one target y ∈ {init, fin}:
- **Model.** logit P(y_i = 1) = logit(1/n_i) + β_t(i), where n_i is the number of readable tokens in token i's line
  [D6] (L still governs retention). β_t ~ N(0, s²), for every readable type.
- **ŝ** maximises the Laplace-approximated marginal likelihood.
  - Grid: log s from −5 to +3 in steps of 0.5, then 14 golden-section steps in the cells either side of the grid
    maximum, with Newton warm starts.
  - If the maximum is at the upper boundary, the grid is extended upward in steps of 0.5 up to log s = 8. Every extension
    is logged [D5]. The run report states the share of replicates that hit the original boundary per text.
- **Gain [D7].** At ŝ, log ML is computed by adaptive Gauss–Hermite quadrature: 20 nodes per type, centred at the
  Laplace mode and scale, vectorised over types. Then g = max(log ML_AGH(ŝ) − log ML(0), 0) per scored token, in bits.
  When g truncates to 0, ŝ is recorded as 0 [D5].
- **Null.** The readable tokens of each line are permuted among their own slots **before** resampling, so duplicated
  lines stay paired. g_null is computed the same way.
- **Excess:** e = g − g_null, per target.
- **Decisive:** G_EB = e_init + e_fin, and Ĝ_EB = G_EB / H_base [D13: the conjunct mainly rescales line length].
- **Map invariance:** exact.
- **Logged per replicate:** Newton iterations, the maximum |gradient| at exit, boundary flags, ŝ for the real and null
  copies, and the window and units.

## 5. Samples and replicates
As in v1:
- matched N = 1,800;
- windows, with 20-line units when a window holds fewer than 10 pages;
- units (pages, or 20-line blocks) resampled with replacement until N readable tokens, the last unit cut at a line
  boundary; lines are never split or resampled singly. About a third of a sample is repeated units [CP-S4];
- a text or variant with fewer than N readable tokens is resampled from the whole text [CP-S3];
- plants before the null permutation;
- R = 1,000 for each text and B;
- seeds `SeedSequence([text_index, replicate, arm])`, with B as index 0;
- PYTHONHASHSEED=0 required.

## 6. Calibration (after the freeze; NL and plants only; B is not placed)
- **Code checks.** A failure stops the phase before B.
  - C1: a permuted copy of the smallest, median and largest text gives a G_EB interval covering 0 (R = 200).
  - C2: a one-to-one map leaves replicates unchanged, bit for bit (three texts).
  - C5 [D5, A2]: on three texts, on every replicate of 20, the optimiser's maximised Laplace objective falls short of
    a fine grid's maximum (log s step 0.02) by at most 1e-4 bits per scored token, and the two give g within 1e-3 bits
    per token. ŝ differences are reported.
  - C6 [D7]: on three texts, adaptive Gauss–Hermite with 20 and with 40 nodes gives G_EB within 0.002 bits per token.
  - P1: at p = 1.0 the both arm's planted median exceeds the unplanted median in every text.
- **Power curves (report).**
  - Fixed per-type edge variants at p ∈ {0.05, 0.1, 0.2, 0.4, 1.0}, in the init, fin and both arms, R = 100.
  - Reported: the detection rate (planted G_EB above the unplanted 97.5th percentile) and p80.
- **Size [D1].** For every rule:
  - **Leave-one-out.** Every decisive text's R = 1,000 summary is treated as "B" and judged against the rest.
    - size_c is the share of class-c texts labelled OUTSIDE_c; it must be 0.
    - **[A1]** A text of another class labelled OUTSIDE_c (a verse text read OUTSIDE_N, say) is a correct statement
      that it is not of class c, so it is not a false alarm for class c. Those shares are reported and do not gate.
      v2's family-wise count included them; with the declared spread (§0) it would have made N and S uncallable by
      construction, and one high verse text could block every class.
    - The overall OUTSIDE label requires every class callable and OUTSIDE (§7), so an NL text of class c reads
      overall OUTSIDE only by reading OUTSIDE_c. The family-wise false-OUTSIDE rate is therefore bounded by the
      own-class sizes, and the leave-one-out share of overall OUTSIDE labels is asserted to be 0.
    - Judged on the rule over G_EB and Ĝ_EB; it omits the P5 subset rule and the S agreement, so it is an upper bound
      for the full label [A4].
  - **Model-based [CP-S1].** 10,000 new-language observed medians are drawn from N(μ̂_c, τ̂² + σ̂² + v) on G_EB, v the
    panel's median replicate variance; each gets variance v, with normal percentiles, and is judged against the panel.
    - size_c (class-c draws labelled OUTSIDE_c) must be ≤ 0.05. **This is a consistency check, not evidence of size:**
      under the fitted normal model it cannot exceed 0.05 for any rule (t ≥ 1.645 at every df). Size rests on the
      leave-one-out check: 15, 5 and 11 held-out texts for L, N and S, so N's evidence is thin.
    - **[A3]** the union and cross-class shares are reported and do not gate, for the reason in A1;
    - judged on G_EB alone, this is an upper bound for the G_EB-and-Ĝ_EB conjunction.
- **Power [D1].**
  - Hosts are each class's texts at or below the class median; at least 3 hosts are needed.
  - Plants: both arms, at p = 0.4, p = 1.0 and B-matched (init 0.14, fin 0.20); 3 seeds per host; R = 200, against
    B's R = 1,000 (declared).
  - Power is reported per host and pooled. It is pessimistic (lower-half hosts), and the effective n is the number of
    hosts.
  - **Full-label power [CP-S2].** A host's planted replicate counts as detected only if the rule holds on the main
    panel and, where the P5 subset rule applies to its class (§7), on the subset too, with the host removed from the
    subset if it belongs to it. Selection uses full-label power. Main-rule-only power is reported. The S agreement is
    not in power (the S sensitivity panel has no planted hosts) [A4].
- **Selection.**
  - The nested menu [D2], R1 ⊂ R2′ ⊂ R3′:
    - **R1:** min_j z_j > 1.96 and B's 2.5th percentile above the 99% bound;
    - **R2′:** min_j z_j > 1.96 and above the 95% bound;
    - **R3′:** min_j z_j > 0 (B's median above every class text's median) and above the 95% bound.
  - The selected rule per class is the most stringent with pooled full-label power ≥ 0.80 at p = 0.4 and size within
    the size criteria. Otherwise, the most stringent with power ≥ 0.80 at p = 1.0 and size within the criteria, flagged
    **low-power** [D16]. Otherwise the class is not callable. (Power at p = 1.0 is near 1 for every rule on the main
    panel, so the fallback is usually R1.)
  - Definitions: z_j = (B median − text median) / sqrt(max(var_B, v_floor) + max(var_j, v_floor)). v_floor is the
    median replicate variance of the texts judged against. **[CP-S5]** B is floored as the texts are: if var_B <
    v_floor, B's 2.5th and 97.5th percentiles are widened to at least median ∓ 1.96·sqrt(v_floor) for every bound,
    INSIDE and BELOW test; otherwise B's own percentiles are used. var_B / v_floor is reported. The same applies to
    every summary judged as "B" (leave-one-out texts and power hosts). The bounds come from one REML model over all decisive texts (S included;
    class fixed effect; language random effect; linear scale), using t(q, I − K), where K is the number of classes.
    S enters the shared variance components even when it is not callable [D9].
- **S sensitivity panel.** The S texts' split-boundary variant is computed at R = 1,000, for the §7 agreement rule.
- **Feasibility [A4]** also requires at least one callable class.
- **C4 (gate) [D11].**
  - On the case-folded, fillers-dropped variant, the median G_EB of the L texts must exceed the median of the pure
    run-on texts (`ren_spieghel`, `ren_veckinchusen`, `syr_onb1_gospels`) by more than twice the larger of the two
    groups' median replicate SDs. R = 400.
  - e_init and e_fin are recorded.
- **Run-once and restart [D10].**
  - The guard is on `cal822.json` only, and per-task results are written as they finish.
  - One deterministic restart, with the same seeds, is allowed after a crash.
  - Determinism: a smoke run with `--workers 1` and with `--workers 4` must give identical outputs.

## 7. Labels (selected rule per class)
- **OUTSIDE_c:** the rule holds on G_EB and on Ĝ_EB. For S, the sensitivity panel must agree. An OUTSIDE never
  coexists with INSIDE (asserted).
- **BELOW [D9]** (judged on G_EB on the main panel; it takes precedence): B's 97.5th percentile is below every text's
  median, in every class.
- **INSIDE_c:** B's 97.5th percentile is below the median of some class-c text. INSIDE is a union over texts, so a false
  INSIDE is inflated.
- **UNRESOLVED_c:** otherwise. This includes a class that is not callable, even when B is below one of its texts
  (the raw INSIDE condition is reported) [A4], and S when the two S panels disagree.
- **Low-power flag.** Carried into the label; under the fallback, INSIDE and UNRESOLVED are uninformative.
- **Overall:**
  - OUTSIDE if every class (L, N and S) is callable and OUTSIDE [A1; v2 read "every callable class is OUTSIDE and at
    least two classes are callable"];
  - otherwise "OUTSIDE FOR CLASS c[+c′]; INSIDE c″" (naming any INSIDE class);
  - otherwise INSIDE or UNRESOLVED, or BELOW.
- **P5 subset rule [D4].** The selected rule must also hold on the P5 < 8 subset (classes pooled, class effect kept)
  when that subset holds at least 10 texts in 5 languages. Otherwise the subset is report-only.
  - **[A5]** By the build reports' P5 values the subset is 13 texts in 5 languages, so the rule binds for L and S. Its
    REML has I = 5 and K = 2, so df = 3 (t99 4.54, t95 2.35).
  - **[CP-S7]** The rule applies only to classes with texts in the subset; a subset model error fails those classes
    only.
    Class N has no P5 < 8 text, so the rule does not apply to it (consistent with §1: N covers nothing beyond C2091).
  - The subset rule enters power and selection (§6, CP-S2).

## 8. Run (after `phase822-lock`)
- **The guard carries PHASE_821's in full [D10]:**
  - lock tag; non-smoke calibration with every gate passed;
  - no run output (run once);
  - ZL_official.txt, the B loaders, both build reports and every built JSON match their hashes;
  - scripts and `cal822.json` unchanged since the lock; no untracked files in `scripts/`;
  - PYTHONHASHSEED;
  - an exposure guard (no B statistic before the lock);
  - the asserted B counts;
  - **[CP-S6]** PRE_REGISTRATION.md unchanged since `phase822-freeze`, and `phase822-freeze` an ancestor of
    `phase822-lock`; `--desc` also checks the scripts and calibration against the lock;
  - **[CP-B1]** the Python, numpy and scipy versions recorded in `cal822.json` (the fidelity check is bit-exact).
- **Re-run before B [CP-B1].** The decisive invocation first recomputes the NL summaries and checks them against the
  calibration (fidelity). A crash, or a fidelity failure, before B is loaded may be re-run: B is not loaded, and the
  scripts, seeds and calibration are locked, so a re-run reproduces the same replicates. A fidelity failure is written
  to `run822_fidelity_failure.json`. Once `run822_B_reps.jsonl` or `run822_decisive.json` exists there is no re-run.
  If the placement step raised after `run822_B_reps.jsonl` was written, the labels are computed from that file with
  the locked code (B is neither reloaded nor recomputed), and the step is reported.
- **The decisive placement** is written first (`run822_decisive.json`). The descriptives are a second invocation.
- **Descriptives** (they cannot change the call):
  - B on H, and the ZL–H agreeing-edge lines [D15]; per section; Currier A;
  - e_init and e_fin;
  - the labels under every menu rule; ŝ;
  - B on PHASE_821's G_edge: its summary and rank among PHASE_821's panel medians only, tagged uncalibrated (that
    instrument failed its code check C3), with no labels [CP-S8];
  - the case-folded and fillers-dropped panel;
  - the split-boundary variant for class N [D15];
  - labels with Penn 909 and Bodmer 168 admitted, and with Vanden Stock removed [D15];
  - G_EB on types with count ≥ 2 against all types [D8], counts taken in the window before resampling [CP-S4];
  - per text: types per N, hapax share (in the window [CP-S4]), mean L, interval width and distinct units [D15];
  - B against the panel's relation between G_EB and type-token ratio and mean L [D8];
  - the in-period ordering.

## 9. Outcomes and registry consequences (pre-written) [D4]
- **OUTSIDE, or OUTSIDE FOR CLASS c:**
  - A new Tier-2 measurement row: "Currier B's type-level line-edge gain (G_EB, N = 1,800, ZL) lies outside [classes]
    against [n] NL manuscript texts in [I] languages under the power-selected rule [R]."
  - The row also states:
    - the rule's measured power and size; the low-power flag;
    - the coverage per class (§1);
    - the P5 composition and subset result;
    - the composition (verse share; Latin and French as verse only; class N at the minimum; S written with
      splitting);
    - the period mix, the word-division criterion and case per source;
    - "an axis chosen knowing B's values; designed knowing PHASE_821's NL values";
    - the frequency-class component (§0).
  - C132's annotation records the scoped re-establishment, using PHASE_821 §8's wording: "R_NL excluded for NL with a
    fixed spelling and the panel's line conventions [scope]", for the classes called and with any INSIDE class named
    (INSIDE_S excepted). It is never unscoped. **Any change to C132's tier needs human sign-off.**
  - **[CP-B2] Class N.** An OUTSIDE in N alone gives the measurement row and no change to C132's annotation. When N is
    called with L or S, the annotation's coverage is that of L or S (§1).
  - **[CP-B2] INSIDE_S** appears in the row as "S: INSIDE (reported only; uninterpretable, rejoin artefact §2)" and is
    never named in C132's annotation.
  - **[CP-B2]** An OUTSIDE FOR CLASS c is compatible with B being an NL text of a class not named.
  - An S-only OUTSIDE supports a row scoped to "run-on texts written with marked splits, rejoined". It does not
    re-establish the exclusion for prose.
- **INSIDE, UNRESOLVED or BELOW:**
  - A measurement row records the placement. **[CP-B2]** An INSIDE carried only by S counts as UNRESOLVED for every
    registry purpose; the row reports the raw S label. (`run822` writes this registry view next to the raw labels.)
  - C132 stays Tier 3.
  - Never write "B is NL-like" or "inside the NL range" for BELOW.
  - This is not evidence for natural language.
- **Never** (carried from PHASE_821): "B is NL-like", "the NL exclusion is refuted", "line position cannot distinguish
  B".
- **In every outcome:** Tier 0 is unchanged, and no reading of what B encodes is licensed.

## 10. Compute and coordination [D12]
- 4 worker processes, started from an Idle-priority parent (children inherit Idle on Windows), under 4 GB in total.
- **[A7]** About 127,000 replicates in calibration with class S (v2's 95,000 predated it): roughly 50–80 minutes on 4
  workers. `run822`'s decisive invocation recomputes the 42,000 NL main and S-sensitivity replicates as a fidelity
  check (about 20–30 minutes); `--desc` is about 10 minutes.
- Announced to the coordinator with an until-when. Nothing runs during a hold.
- Not taken: averaging 2–4 nulls per replicate [D14]. Declared.

## 11. Pre-freeze amendments (v2.1)
Found while implementing v2 in code, on synthetic smokes only; no NL statistic of §4 and no B statistic had been
computed.
- **A1 (size counts own-class false alarms).** See §6 Size and §7 Overall.
- **A2 (C5 tests the optimiser's objective).** ŝ maximises the Laplace objective, and g is then evaluated by AGH at ŝ,
  so a fine grid's own ±0.01 resolution in log s moves g slightly even when the optimiser is right (a synthetic
  case-kept text failed at 1.07e-4 bits on g with the Laplace objective agreeing to 3e-6). C5 now checks the objective
  (1e-4) and g at a working tolerance (1e-3, about 5% of a typical replicate SD).
- **A3 (model-based union reported).** Follows from A1. v2 did not say what to do if the union exceeded 0.05.
- **A4 (implementation choices made explicit).** Non-callable classes read UNRESOLVED; leave-one-out size is an
  upper bound; power and BELOW are judged on the main panel; C5 and C6 use the first 20 main replicates of the three
  code-check texts (smallest, median and largest by retained tokens); feasibility needs a callable class.
- **A5 (P5 subset binds).** 13 texts in 5 languages; class N has none.
- **A6 (B count).** v2 wrote 11,796 as the analysable count. That figure is PHASE_821's count of all retained tokens
  (`g821.retain` counts every token); 11,770 are readable (26 interior unreadable tokens), counted on 2026-12-13 as
  the non-null tokens of `g821.retain`'s output on `units821.build_b` (a structure count; no statistic of §4).
  `run822` asserts both, through `g822.retain`'s readable and all-token counters.
- **A7 (compute and minor).** Replicate count and runtimes (§10). `freeze822.py` also hashes the ZL and H transcript
  files, `g821.py`, `cal821.py`, `run821.py`, `cal821.json` and both build-hash files. Descriptive R is 200 for
  whole-panel variants and 1,000 for the class-N split and alternates panels. The S build carries no compilation
  field, so the compilation count is PHASE_821's. The smoke-only hooks `--crash-after` and `--resume` are refused
  outside smoke mode.

## 12. Confirmation-pass changes (v2.2)
From `results/audit/lean_confirmation_pass.md` (FIX FIRST). No NL statistic of §4 and no B statistic had been
computed; the S-variant counts (CP-S3) are structure counts.
- **CP-B1.** run822 could block itself for good on a crash or a fidelity failure before B was loaded. The exposure guard
  now covers only the B-touching outputs, the log appends, a fidelity failure has its own file, and the environment
  is recorded at calibration and checked at the run (§8).
- **CP-B2.** §9 now matches §1–§2 for N-only OUTSIDE, INSIDE_S, and an INSIDE carried by S alone; scoping sentence
  added.
- **CP-S1.** The model-based size check is declared a consistency check; its draws include the replicate variance.
- **CP-S2.** Full-label power (with the P5 subset rule) is computed from the existing host replicates and used for
  selection.
- **CP-S3.** S-variant sizes counted; the one below N is declared.
- **CP-S4.** Duplication declared (§0, §5); the D8 decomposition and hapax shares use window counts.
- **CP-S5.** B's replicate variance floored as the texts' are.
- **CP-S6.** Run guard: PRE_REGISTRATION.md against the freeze tag, tag ancestry, and the lock check under `--desc`.
- **CP-S7.** The P5 subset rule applies only to classes present in the subset.
- **CP-S8.** B on G_edge reported without labels.
- **Notes adopted.** §5 wording on unit resampling; subset df stated; the fallback is usually R1; A6's provenance
  stated; the status line changes at the freeze.
- **Diff check (e0bbd744): FREEZE.** Its three optional notes are adopted: `--desc` also checks the calibration's
  replicate log against the lock; the run log carries the registry view; labels from stored B replicates if the
  placement step raised (§8).
