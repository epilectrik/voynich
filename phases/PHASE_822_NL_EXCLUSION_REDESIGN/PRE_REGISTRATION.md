# PHASE_822 pre-registration (v2, after the lean-expert design audit)

**Status:** DRAFT v2 (2026-12-13). Not frozen.
- **History.** v1 (74bc655c); then the design audit (`results/audit/lean_design_audit_v1.md`: REVISE; D1–D5
  blocking, D6–D12 should, D13–D16 notes); then v2, which adopts all of them (each marked [Dn]). The class-S build is
  in `results/build822_report.md` and `CORPUS_SPEC_S.md`.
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
alternative-reading edge rule) and `core782.load_b`, whose files are hashed at the freeze. `run822` asserts 1,235 lines
and 11,796 analysable tokens. Analysable tokens are the readable tokens.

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
- resampling with replacement, whole lines;
- plants before the null permutation;
- R = 1,000 for each text and B;
- seeds `SeedSequence([text_index, replicate, arm])`, with B as index 0;
- PYTHONHASHSEED=0 required.

## 6. Calibration (after the freeze; NL and plants only; B is not placed)
- **Code checks.** A failure stops the phase before B.
  - C1: a permuted copy of the smallest, median and largest text gives a G_EB interval covering 0 (R = 200).
  - C2: a one-to-one map leaves replicates unchanged, bit for bit (three texts).
  - C5 [D5]: on three texts, a fine grid (log s step 0.02) and the optimiser give g within 1e-4 bits per token on
    every replicate of 20.
  - C6 [D7]: on three texts, adaptive Gauss–Hermite with 20 and with 40 nodes gives G_EB within 0.002 bits per token.
  - P1: at p = 1.0 the both arm's planted median exceeds the unplanted median in every text.
- **Power curves (report).**
  - Fixed per-type edge variants at p ∈ {0.05, 0.1, 0.2, 0.4, 1.0}, in the init, fin and both arms, R = 100.
  - Reported: the detection rate (planted G_EB above the unplanted 97.5th percentile) and p80.
- **Size [D1].** For every rule:
  - **Leave-one-out.** Every decisive text's R = 1,000 summary is treated as "B" and judged against the rest.
    - size_c is the share of class-c texts labelled OUTSIDE_c;
    - the family-wise size is the share labelled OUTSIDE in any callable class;
    - both must be 0.
  - **Model-based.** 10,000 new-language texts are drawn from the fitted REML predictive N(μ̂_c, τ̂² + σ̂²) on G_EB.
    Each gets the panel's median replicate variance, with normal percentiles, and is judged against the panel.
    - size must be ≤ 0.05 per class and ≤ 0.05 for the union over callable classes;
    - judged on G_EB alone, this is an upper bound for the G_EB-and-Ĝ_EB conjunction.
- **Power [D1].**
  - Hosts are each class's texts at or below the class median; at least 3 hosts are needed.
  - Plants: both arms, at p = 0.4, p = 1.0 and B-matched (init 0.14, fin 0.20); 3 seeds per host; R = 200, against
    B's R = 1,000 (declared).
  - Power is reported per host and pooled. It is pessimistic (lower-half hosts), and the effective n is the number of
    hosts.
- **Selection.**
  - The nested menu [D2], R1 ⊂ R2′ ⊂ R3′:
    - **R1:** min_j z_j > 1.96 and B's 2.5th percentile above the 99% bound;
    - **R2′:** min_j z_j > 1.96 and above the 95% bound;
    - **R3′:** min_j z_j > 0 (B's median above every class text's median) and above the 95% bound.
  - The selected rule per class is the most stringent with pooled power ≥ 0.80 at p = 0.4 and size within the size
    criteria. Otherwise, the most stringent with power ≥ 0.80 at p = 1.0 and size within the criteria, flagged
    **low-power** [D16]. Otherwise the class is not callable.
  - Definitions: z_j = (B median − text median) / sqrt(var_B + max(var_j, v_floor)). v_floor is the median replicate
    variance of the texts judged against. The bounds come from one REML model over all decisive texts (S included;
    class fixed effect; language random effect; linear scale), using t(q, I − K), where K is the number of classes.
    S enters the shared variance components even when it is not callable [D9].
- **S sensitivity panel.** The S texts' split-boundary variant is computed at R = 1,000, for the §7 agreement rule.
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
- **BELOW [D9]** (judged on G_EB; it takes precedence): B's 97.5th percentile is below every text's median, in every
  class.
- **INSIDE_c:** B's 97.5th percentile is below the median of some class-c text. INSIDE is a union over texts, so a false
  INSIDE is inflated.
- **UNRESOLVED_c:** otherwise. This includes a class that is not callable, and S when the two S panels disagree.
- **Low-power flag.** Carried into the label; under the fallback, INSIDE and UNRESOLVED are uninformative.
- **Overall:**
  - OUTSIDE if every callable class is OUTSIDE and at least two classes are callable;
  - otherwise "OUTSIDE FOR CLASS c[+c′]; INSIDE c″" (naming any INSIDE class);
  - otherwise INSIDE or UNRESOLVED, or BELOW.
- **P5 subset rule [D4].** The selected rule must also hold on the P5 < 8 subset (classes pooled, class effect kept)
  when that subset holds at least 10 texts in 5 languages. Otherwise the subset is report-only.

## 8. Run (after `phase822-lock`)
- **The guard carries PHASE_821's in full [D10]:**
  - lock tag; non-smoke calibration with every gate passed;
  - no run output (run once);
  - ZL_official.txt, the B loaders, both build reports and every built JSON match their hashes;
  - scripts and `cal822.json` unchanged since the lock; no untracked files in `scripts/`;
  - PYTHONHASHSEED;
  - an exposure guard (no B statistic before the lock);
  - the asserted B counts.
- **The decisive placement** is written first (`run822_decisive.json`). The descriptives are a second invocation.
- **Descriptives** (they cannot change the call):
  - B on H, and the ZL–H agreeing-edge lines [D15]; per section; Currier A;
  - e_init and e_fin;
  - the labels under every menu rule; ŝ;
  - B on PHASE_821's G_edge;
  - the case-folded and fillers-dropped panel;
  - the split-boundary variant for class N [D15];
  - labels with Penn 909 and Bodmer 168 admitted, and with Vanden Stock removed [D15];
  - G_EB on types with count ≥ 2 against all types [D8];
  - per text: types per N, hapax share, mean L, interval width and distinct units [D15];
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
    fixed spelling and the panel's line conventions [scope]", for the classes called and with any INSIDE class named.
    It is never unscoped. **Any change to C132's tier needs human sign-off.**
  - An S-only OUTSIDE supports a row scoped to "run-on texts written with marked splits, rejoined". It does not
    re-establish the exclusion for prose.
- **INSIDE, UNRESOLVED or BELOW:**
  - A measurement row records the placement.
  - C132 stays Tier 3.
  - Never write "B is NL-like" or "inside the NL range" for BELOW.
  - This is not evidence for natural language.
- **Never** (carried from PHASE_821): "B is NL-like", "the NL exclusion is refuted", "line position cannot distinguish
  B".
- **In every outcome:** Tier 0 is unchanged, and no reading of what B encodes is licensed.

## 10. Compute and coordination [D12]
- 4 worker processes, started from an Idle-priority parent (children inherit Idle on Windows), under 4 GB in total.
- About 95,000 replicates in calibration, plus leave-one-out and the S sensitivity panel: roughly 60–90 minutes.
- Announced to the coordinator with an until-when. Nothing runs during a hold.
- Not taken: averaging 2–4 nulls per replicate [D14]. Declared.
