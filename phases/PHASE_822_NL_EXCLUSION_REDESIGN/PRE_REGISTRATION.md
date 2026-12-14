# PHASE_822 pre-registration (v1, draft for the lean-expert design audit)

**Status:** DRAFT v1 (2026-12-13). Not frozen. The user said "do it" (2026-12-13) after PHASE_821 stopped at
calibration and C132 was demoted to Tier 3 (v7.52).

**Purpose:** re-test whether Currier B lies outside natural language written one token per word, on a line-edge
statistic that can see positional conventions on rare words, with a decision rule whose power is measured before B is
placed.

**Two tags:**
- `phase822-freeze` comes after the design audit and confirmation pass, before any NL statistic of §4.
- `phase822-lock` comes after calibration, before B is placed. B is placed once.

## 0. Blindness (declared)
- **NL-unblind.** PHASE_821's calibration computed G_edge (a related held-out statistic) on the 20 PHASE_821 decisive
  texts: 0.007–0.380 bits per token, with verse and case-kept texts highest (`../PHASE_821_NL_EXCLUSION_BASIS/INDEX.md`).
  This design is made knowing those values. The new statistic (§4) has not been computed on any text.
- **B-blind on this axis.** B has never been placed on G_edge or on the §4 statistic.
- **B's values on related axes are known:**
  - first unit × zone 0.234 bits (PHASE_782);
  - line-start avoidance (C2101–C2103);
  - zone exclusivity (C956: 192 of 334 types);
  - edge carriers (C803, C1417, C1486, C2089).
- **The claim is a placement on a chosen axis.**

## 1. Rival and scope (as PHASE_821 §1)
- **R_NL.** A natural language written one token per word, with one fixed spelling per word: any one-to-one map from
  an NL text's written words to tokens.
- **Word.** The written form in the most diplomatic layer. Case is kept where the source documents it; fillers and
  numerals are kept; punctuation is removed, and the scope sentence says so.
- **Already measured:** C2091 (P5 ≥ 8) and C2114 (topical text, random or page-profile-steered codes with up to four
  spellings per word).
- **The open part:** P5 < 8 and non-topical text, or text outside C2114's tested codes and power. The new panel must
  contain low-repetition prose (§2), which PHASE_821's lacked.
- **P5 rule:** as PHASE_821 (C2091's pour into B's skeleton, threshold scaled for short texts).

## 2. Corpus
**Reused.** PHASE_821's 20 decisive texts, as built and hashed in `../PHASE_821_NL_EXCLUSION_BASIS/results/build821_hashes.json`,
with the same inclusion rules (CORPUS_SPEC, eleven judgement calls). Classes:
- **L:** verse, one or two verses per line (15 texts in 8 languages);
- **N:** run-on or entry text written with a line-end split rate of 0.03 or less (5 texts in 4 languages).

**New class S (prose with marked splits).**
- **What it is.** Run-on prose manuscripts whose line-end word splits are **completely marked** in the transcription
  (the documentation states it, and the build's lexical screen finds unmarked splits at 0.01 or less per line). Every
  split word is rejoined onto the line where it begins.
- **Why it is needed.** No-split prose of the period is rare, so this is the only way to reach low-repetition prose.
- **Inclusion:** the other PHASE_821 rules (manuscript lines, unexpanded or marked abbreviations, hand-corrected
  transcription, word division not editorial, at least 1,500 analysable tokens, one witness per work, at most 3 texts
  per language or hand cluster).
- **Sources:**
  - ReF, ReN and ReM prose (splits annotated);
  - LAEME *Ayenbite* and the MVN Heber-Serrure codex (splits marked, rejoinable; PHASE_821 descriptive texts, checked
    against the split rule at build);
  - any further low-repetition prose the build finds.
- **Target:** at least 5 S texts in at least 3 languages, as many with P5 < 8 as exist. All counts are recorded before
  the freeze.
- **Not like for like.** S texts were written with splitting, so their line ends follow a different convention from B
  (which splits none). S is reported as its own class and called separately.

**Excluded as before:**
- RASAM Arabic (transcriber word division);
- Corpus Middelnederlands (robots.txt);
- Penn 909 and Bodmer 168 (cremma-medieval word division).

## 3. Lines and tokens
As in PHASE_821 §3, unchanged:
- the visual unit rule; unit-first and unit-last lines dropped; L ≥ 5;
- interrupted, uncertain-edge and interior-gap lines dropped;
- labels, rubrics and margins excluded;
- interior unreadable tokens count in L and are not scored;
- B is ZL Currier B paragraph text, uncertain spaces merged, alternative-reading edges dropped (1,235 lines, 11,796
  analysable tokens); H is descriptive.
- Analysable tokens are readable tokens.

## 4. Statistic: G_EB (empirical-Bayes type-level line-edge gain)
For one sample (§5) and one target y ∈ {init, fin}, y_i = 1 if token i is line-initial (or line-final):

### 4.1 Model
- logit P(y_i = 1) = logit(1/L_i) + β_t(i). Every readable type t has its own β_t, hapaxes included: there is no
  identity cut-off and no frequency bands.
- β_t ~ N(0, s²), independent across types.
- Unreadable tokens count in L_i only.

### 4.2 Empirical Bayes
- s is chosen to maximise the sample's marginal likelihood
  ML(s) = Π_t ∫ Π_{i∈t} P(y_i | β) N(β; 0, s²) dβ.
- Each type's integral uses a Laplace approximation around its mode (1-D Newton per type, vectorised).
- log s is optimised over a grid from −4 to +2 in steps of 0.1, then refined by golden section. s = 0 is the
  baseline itself.

### 4.3 Gain, null and excess
- **Gain** in bits per scored token: g = [log2 ML(ŝ) − log2 ML(0)] / n_scored. ML(0) is the baseline P(y_i) = 1/L_i.
  g is ≥ 0 by construction, and it rewards types whose occurrences concentrate at the edge, rare types included, in
  proportion to the evidence.
- **Null.** The readable tokens of each line are permuted among their own slots (PHASE_821 permute_line). ŝ is
  re-estimated, giving g_null.
- **Excess:** e = g − g_null, per target.
- **Decisive statistic:** G_EB = e_init + e_fin. The normalised form is Ĝ_EB = Σ e / H_base, where H_base is the mean
  baseline log-loss of the scored tokens.
- **Map invariance.** G_EB depends only on the partition of tokens into types, so any one-to-one map leaves it
  unchanged exactly.
- **Not held-out.** The marginal likelihood penalises s through the integral, and the paired null removes the
  remaining in-sample optimism. C1 checks this.

## 5. Samples and replicates
- **N.** The same rule as PHASE_821: the smallest analysable count among the decisive L and N texts, floored to 100,
  between 1,500 and 6,000; S texts must hold at least N. Fixed at the freeze from counts (expected 1,800).
- **A replicate** (R = 1,000 for each text and for B):
  1. Draw a window: contiguous pages from a start uniform over feasible starts, ending once N analysable tokens are
     reached; a text used whole if only the first start is feasible.
  2. Units are pages, or 20-line blocks when the window holds fewer than 10 pages.
  3. Resample units with replacement, taking whole lines, until N analysable tokens.
  4. Apply plants, if any (calibration), then the paired null permutation.
  5. Compute e_init, e_fin, G_EB and Ĝ_EB.
- **Seeds:** `SeedSequence([text_index, replicate, arm])`, with B as index 0. PYTHONHASHSEED=0 is required.

## 6. Calibration (after the freeze; NL and plants only; B is not placed)
- **C1 (code check).** A permuted copy of the smallest, the median and the largest text gives a G_EB interval covering
  0 (R = 200).
- **C2 (code check).** A random one-to-one map leaves every replicate unchanged, bit for bit, on three texts.
- **Power curves (reported).**
  - Plants: on each decisive text, a fixed line-initial variant w^I and a fixed line-final variant w^F per type,
    applied to edge tokens with probability p ∈ {0.05, 0.1, 0.2, 0.4, 1.0}, in three arms: init, fin, both. R = 200.
  - Reported: the detection rate (planted G_EB above the unplanted 97.5th percentile) and p80, per text and arm.
  - This is a report, not a gate.
  - Code check: at p = 1.0 the both arm must exceed the unplanted median in every text. This is a weaker check than
    PHASE_821's. It verifies that the plant registers; it does not require it to exceed the text's own tail.
- **Rule selection (§7; decided here, on plants only, before B).**
- **C4 floor check (gate).** As PHASE_821: on the case-folded, fillers-dropped variant, the median G_EB of the L
  texts exceeds the median of the pure run-on texts (`ren_spieghel`, `ren_veckinchusen`, `syr_onb1_gospels`).
  Failure stops the phase.
- **Feasibility.** A class is callable with at least 5 texts in 3 languages. At least one class must be callable and
  have a selected rule, or the phase stops.

## 7. Decision rule: a menu, selected by measured power
**Candidate rules,** from most to least stringent. Each is evaluated per class and on both G_EB and Ĝ_EB:
- **R1 (PHASE_821's rule).** For every class text, z = (B median − text median)/sqrt(var_B + max(var_text, v_floor)) >
  1.96; and B's 2.5th percentile is above the class's 99% new-language prediction bound (REML, linear scale, class
  fixed effect, language random effect).
- **R2.** The difference test against every class text, without the prediction bound.
- **R3.** B's 2.5th percentile above the class's 95% new-language prediction bound, without the per-text test.

**Selection, per class, on plants only:**
- **Hosts.** Every class text whose unplanted median is at or below the class median.
- **Power.** Each host is planted (both arms, fixed per-type edge variants) at three strengths, with 3 plant seeds
  each and R = 200: p = 0.4 (a strong code), p = 1.0 (every edge token), and the B-matched strength (init 0.14 from
  C1417, fin 0.20 from C2089). Each planted host is judged against the rest of the panel. A rule's power at a strength
  is the share of planted runs it labels OUTSIDE on both G_EB and Ĝ_EB.
- **Size.** The unplanted hosts are judged against the rest of the panel; size is the share labelled OUTSIDE.
- **Choice.**
  - The selected rule is the most stringent with power ≥ 0.80 at p = 0.4 and size ≤ 0.05.
  - If none qualifies, the fallback is the most stringent rule with power ≥ 0.80 at p = 1.0 and size ≤ 0.05; the
    class is then flagged **low-power**.
  - If neither exists, the class is **not callable**: it is reported, and it cannot yield OUTSIDE.
- **Why the B-matched strength is reported, not used.** The synthetic smoke showed that at N = 1,800 a B-matched plant
  lifts a text only to about z 1.2, so no rule reaches 0.80 there. Selecting on it would make every class uncallable,
  which is PHASE_821's failure. B's own value decides the outcome; the selection only guarantees that the rule *can*
  return OUTSIDE.
- The selection and its full power and size table are recorded at the lock.

**Labels per class** (selected rule; both statistics must agree for OUTSIDE):
- **OUTSIDE_c:** the rule holds on G_EB and Ĝ_EB.
- **INSIDE_c:** B's 97.5th percentile is below the median of some class text.
- **UNRESOLVED_c:** otherwise, or the class is not callable.
- **Overall:**
  - OUTSIDE if every callable class is OUTSIDE and at least two classes are callable;
  - OUTSIDE FOR CLASS c if some but not all callable classes are, or only one class is callable;
  - otherwise INSIDE if any class is INSIDE, else UNRESOLVED.
  - BELOW is descriptive.

## 8. Run (after `phase822-lock`): B placed once
- `run822.py` refuses unless the lock tag exists, the calibration passed and is non-smoke, the hashes match, and the
  scripts are unchanged since the lock.
- The decisive placement is written first; descriptives come in a second invocation.
- **Descriptives** (cannot change the call):
  - B on H; per section; Currier A;
  - e_init and e_fin;
  - the labels under every menu rule;
  - ŝ for B and for each text;
  - B on PHASE_821's G_edge;
  - the case-folded and fillers-dropped NL panel;
  - the P5 < 8 subset;
  - the in-period ordering.

## 9. Outcomes and registry consequences (pre-written)
- **OUTSIDE or OUTSIDE FOR CLASS c:**
  - A new Tier-2 measurement row: "Currier B's type-level line-edge gain (G_EB, at N = [N], ZL) lies outside
    [classes], against [n] NL manuscript texts in [I] languages, under the power-selected rule [R]."
  - C132 is annotated. The NL exclusion is re-established for the classes called, at Tier 2 through the new row, with
    scope wording: panel, layouts, case kept, punctuation removed, the P5 composition, and "an axis chosen knowing B's
    values; designed knowing PHASE_821's NL values".
  - C132 itself stays Tier 3 as a general claim unless every class is OUTSIDE and the P5 < 8 subset holds at least 10
    texts in 5 languages.
- **INSIDE or UNRESOLVED:**
  - A measurement row records the placement.
  - C132 stays Tier 3, and the open part stands.
  - This is not evidence for natural language.
- **In every outcome:** Tier 0 is unchanged, and no reading of what B encodes is licensed.

## 10. Compute and coordination
- One process at Idle priority, under 4 GB.
- Calibration (power curves, rule selection) is expected to take 30–60 minutes, so it is announced to the coordinator
  with an until-when. Nothing runs during a hold.
