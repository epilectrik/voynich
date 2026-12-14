# Consolidated Falsifications (Tier 1)

**Status:** CLOSED | **Tier:** 1

---

## Purpose

These hypotheses have been **explicitly tested and rejected**. Each has documented falsifying evidence. Do not retry these approaches.

> **Status note (v7.25, 2026-09-28).** `SYSTEM/STATUS_BRIEF.md` §4 and the generated `CONSTRAINT_TABLE.txt` outrank
> this page. Each exclusion holds only at the layer, direction and null it was tested with (see **Rule** below and
> `SYSTEM/NEGATIVE_AUDIT.md`). Items that relied on withdrawn constructs (kernel, hazard topology, LINK, convergence,
> closed-loop control) are annotated where they occur.

---

## Rivals Excluded — current scope (pointers to STATUS_BRIEF §4; no new claims)

| Rival | Scope of the exclusion | Registry |
|---|---|---|
| Natural language | Written one token per word: excluded only for phrase-repeating text written one spelling per word (C2091) and topical text under a word code with up to four spellings per word (C2114). The general claim (C132) is Tier 3 since v7.52: its documented legs do not stand (C130's 0.19% tainted; C2015 and C2022 Tier 3), and two pre-registered tests (PHASE_821 and its redesign PHASE_822) stopped at calibration without placing B | C2091, C2114 (C132 Tier 3) |
| Word code, several spellings | Topical text written as a word code with up to four random or page-profile-steered spellings per word (herbal, recipe, regimen and treatise works in five languages; assuming topical content); codes at B-matched spelling counts (8–32) not excluded | C2114 |
| Word codes / ciphers | Token ≈ word codes, atom-level polyalphabetic ciphers, three published decipherments | C1976, C2017 |
| Naibbe cipher | Greshko's verbose homophonic substitution cipher **as published** (all 64 declared variants excluded); other verbose/homophonic designs untested | C2080 |
| Timm & Schinner | Self-citation / copy-and-modify generation, as a complete account of Currier B | C2077 |
| Table walk | Token = coordinate into a lookup table, read by moving to neighbouring cells (adjacent-token scope) | C2079 |
| Plain syllable writing | Syllable writing, or a syllable codebook, with one spelling per syllable and a space after each: B's unit inventory is too large in every tested language (Mandarin Pinyin, Vietnamese, Lahu Si, five syllabified European texts) | C2085 |
| **Tested, not excluded** | A Naibbe-table cipher with B-fitted scribal conventions, without nulls (NOT REPRODUCED, a placement label); position-keyed and running-word-count carriers (not PRESENT at measured sensitivity); the Rugg grille's fitted variants (NOT EXCLUDED; the published configuration's partial fits are excluded) | C2119, C2120, C2121, C2096 |
| **Untested** | Syllables written with spelling variation (including homophonic syllable codebooks); morpheme-sized units; word-level codebooks with more than four spellings per word; verbose ciphers with nulls or other modifications; grilles with boundary or line-position rules; position-keyed tables that vary only token edges; running-word-count keys with count slips, on part of the tokens, at P < 5 or P > 120; running line-count keys; improvisation in a practised script at book scale | — |

Excluding a rival is not evidence for the working interpretation (STATUS_BRIEF §1, §4).

---

## Major Falsifications

### Language Encoding
**Status:** NOT ESTABLISHED as a general exclusion (C132 Tier 3 since v7.52); excluded by measurement in two cases
(C2091, C2114)
**Evidence:** ~~Phase X.5 found 0.19% reference rate~~ — tainted statistic, not relied on (X.5 is the C131-retracted phase; NEGATIVE_AUDIT Disposition 1). C2015 (Tier 3, v7.50) and C2022 (Tier 3, v7.51) no longer support it. PHASE_821's pre-registered word-level line-edge test against 20 NL manuscript texts stopped at calibration (a code check failed; B was not placed). Its redesign, PHASE_822 (v7.53; an empirical-Bayes statistic against 31 texts in three classes), also stopped at calibration: the checks passed, but no class reached the pre-registered power, and B was not placed. Measured exclusions: C2091 (one-spelling-per-word rendering of phrase-repeating text) and C2114 (topical text, word code with up to four spellings per word).
**Meaning:** In the two measured cases (phrase-repeating text written one spelling per word; topical text under a word code with up to four spellings per word), tokens do not behave like the words of a natural language written one token per word. In general this is not established (C132 Tier 3, v7.52). [Scope 2026-09-28: absence of reference is not established — C171 is demoted to Tier 3, plain syllable writing is excluded on unit inventory (C2085), and syllables written with spelling variation and word-level codebooks are untested (STATUS_BRIEF §4).]

### Cipher Encoding
**Status:** FALSIFIED (scoped to the cipher classes tested — see "Rivals Excluded" above)
**Evidence:** Phase G showed cipher transforms DECREASE mutual information; token ≈ word codes, atom-level polyalphabetic ciphers and three published decipherments excluded (C1976, C2017); Naibbe as published excluded (C2080)
**Meaning:** If this were cipher, decryption would increase structure. The opposite happens. [Scope: plain syllable writing is excluded on unit inventory (C2085); syllables written with spelling variation, word-level codebooks and modified verbose ciphers are untested — STATUS_BRIEF §4.]

### Glyph-Level Semantics
**Status:** FALSIFIED
**Evidence:** Phase 19 found 0 identifier tokens
**Meaning:** Individual glyphs don't carry meaning. Tokens are the minimal unit.
[Scope: this concerns meaning, not structure — glyph-level structure is measured (boundary glyph coupling C1212/C1563; word-ending routing C2082). Where the same "no identifier tokens" evidence is used against herbarium/taxonomy, NEGATIVE_AUDIT Disposition 1 rates it SUSPECT (unstated threshold).]

### Illustration-Dependent Logic
**Status:** FALSIFIED
**Evidence:** Phase ILL showed swap invariance p=1.0; Phase ILL-TOP-1 tested 8 hypotheses (topology, order, quire, scaffolding, geometry) - all failed
**Meaning:** Swapping illustrations doesn't affect text analysis. Visual similarity does not predict constraint similarity at any level. Illustrations are epiphenomenal to grammar.

### Step-by-Step Recipe Format
**Status:** FALSIFIED (SCOPE-RESTRICTED 2026-06-05)
**Evidence:** Phase FSS showed families are emergent, not designed
**Meaning:** The text is not organized as a discrete recipe-BOOK (rigid step-1/step-2 blocks with
beginnings and endings). **This is a FORMAT claim only.** It does NOT eliminate recipe-derived
*content* or procedural correspondence — the project runs a live recipe-matching program
(f75r↔III.19, the SISMEL corpus). Do not cite this to foreclose recipe-content work. See
`SYSTEM/NEGATIVE_AUDIT.md` Disposition 1.

---

## Specific Claim Falsifications

| Claim | Evidence | Phase |
|-------|----------|-------|
| Fire degree predicts PP signature | Material class conflation, p>0.05 | PP_MULTICLASS_TEST |
| Bayesian posteriors valid for PP prediction | 0.9x enrichment in Bayesian-only records | PP_DILUTION_TEST |
| ~~Text encodes language~~ [not a falsification: the general claim is not established (C132 Tier 3, v7.52); natural language written one token per word is excluded only in the measured cases of C2091 and C2114] | 0.19% reference rate (tainted, not relied on — C130/C131; C2015 and C2022 Tier 3) | X.5 |
| Tokens have translatable meanings | 0 identifier tokens | 19 |
| Illustrations are instructional | Swap invariance p=1.0 | ILL |
| Illustrations organize constraints | 8/8 tests failed | ILL-TOP-1 |
| Plants indicate ingredients | Dual-use history (perfumery, medicine) | PCIP |
| Sections = apparatus configs | F-ratio 0.37 | PCS |
| Programs correlate with plant morphology | All p>>0.05 | PPC |
| 49-class grammar generalizes to full manuscript | 13.6% Currier A coverage | CAud |
| Hazard topology is universal | 5 violations in Currier A (historical — the hazard topology itself is now withdrawn, C2081) | CAud |
| "100% convergence to STATE-C" | Only 57.8% terminate in STATE-C (C074 is now occupancy only; no sequential convergence, C1401–C1403) | SEL-F |
| Procedural chaining (folios form macro-sequences) | Tests 1-6 falsified | SEL-F |
| STATE-C marks material-family boundaries | TEST 11 p=1.0 | SEL-F |
| Sharp material-family clustering | Silhouette=0.018 (highly overlapping) | SEL-F |
| Hazard "100% bidirectional" | 65% asymmetric (historical — hazard layer withdrawn) | SEL-D |
| Hazard "KERNEL_ADJACENT clustering" | 59% distant from kernel (historical — hazard layer and kernel withdrawn) | SEL-D |
| Human-track "7 coordinate functions" | Overfitting | SEL-E |
| HT 99.6% LINK-proximal | ρ=0.010, p=0.93 (decoupled) | HTD |
| Repetition encodes ratios/proportions | No cross-entry comparison, no reference frame | EXT-9B |
| Lifecycle domain progression (paragraphs span grow→harvest→prepare→distill) | rho=-0.068 p=0.052, 0/5 tests, ICC=0.393 folio-determined | LIFECYCLE_DOMAIN_TEST |

---

## Adversarial Audit Results

Eight attack vectors were tested against the model:

*[Status: the "Kernel Collapse" result is withdrawn as evidence — per the C089 row, its pass criterion does not depend on the data (the real corpus fails it too) and its nodes are EVA letters; C089 is superseded by C2082. The other rows are historical results against the pre-v7.24 model.]*

| Attack | Result |
|--------|--------|
| Kernel Collapse | ~~SURVIVES~~ uninformative (C089 → C2082) |
| Cycle Illusion | WEAKENED (documented) |
| Grammar Minimality | WEAKENED (documented) |
| Random Baseline | SURVIVES |
| Folio Independence | SURVIVES |
| Grammar Collapse | SURVIVES |
| DSL Discriminator | SURVIVES |
| Family Syntax | SURVIVES |

**Overall:** 6/8 attacks failed to falsify the model. 2/8 weakened specific claims (now documented with caveats).

---

## Purpose Classes Eliminated

**[Withdrawn v7.24/7.25 — historical; see SYSTEM/STATUS_BRIEF.md §3]** This list is C171, now Tier 3: all four legs
of the surviving "closed-loop" class (LINK monitoring, kernel intervention, hazard avoidance, convergence) are
withdrawn. Per NEGATIVE_AUDIT Disposition 1, only 2 of the 12 eliminations cite a discriminating test (cipher →
MI decrease; glassmaking/metallurgy → calcination negative control, which was framed as "wrong hazard topology" — a
layer now withdrawn); "encoded language" is a tainted citation; recipe/pharmacology and discrete batch are
over-generalized; five are absence-assertions (weak priors). Current rival exclusions are in "Rivals Excluded" above.

The following purpose classes were eliminated by structural incompatibility:

- Cipher/hoax
- Encoded language
- Recipe/pharmacology
- Herbarium/taxonomy
- Medical procedure
- Astronomical calculation
- Ritual/symbolic practice
- Educational text
- Discrete batch operations
- Fermentation
- Glassmaking/metallurgy
- Dyeing/mordanting

**Only surviving purpose class:** Continuous closed-loop process control [historical — C171 demoted to Tier 3 (2026-09-28); the working interpretation is now "procedural notation", which no current measurement distinguishes from other constrained notations]

---

## PP Analysis Falsifications (2026-01-23)

### Fire Degree as PP Axis (FALSIFIED)
**Hypothesis:** Fire degree (thermal tolerance from Brunschwig: 1=gentle, 2=standard, 3=moderate) predicts PP signature.
**Test:** Compared PP profiles across fire degree groups using material_class_priors.json mapping.
**Result:** Fire 1 conflates animals + flowers + fungi (all "gentle" thermal tolerance). The conflation dilutes PP signal. Only 1 PP ('ke') showed >2x enrichment, p=0.06 (not significant).
**Conclusion:** Thermal tolerance ≠ handling complexity. Material class (animal vs herb) is the relevant PP axis, not fire degree.
**Status:** Do not retry fire degree → PP mapping.

### Bayesian Class Posteriors for PP Prediction (FALSIFIED)
**Hypothesis:** Bayesian class posteriors (from material_class_priors.json) can identify material-class records for PP analysis.
**Test:** Compared PP enrichment in C505's 13 procedurally-identified animal records vs 40 Bayesian-identified "animal" records.
**Result:**
- C505 records: 15.8x, 8.7x, 5.1x enrichment for 'te', 'ho', 'ke'
- Bayesian records: 5.1x, 3.8x, 2.5x (diluted)
- Bayesian-only records (extra 27): 0.0x, 1.4x, 1.2x (baseline noise)
**Conclusion:** Bayesian posteriors identify taxonomically similar records, not procedurally equivalent records. The extra 27 records are false positives with baseline PP rates.
**Status:** Do not use Bayesian class posteriors for PP discrimination. Use procedural trace methodology (B→A via product-type-exclusive MIDDLEs).

### PP Composition Predicts B Class Survival (FALSIFIED)
**Hypothesis:** PP MIDDLE composition (which specific PPs are present) predicts B class survival count or composition.
**Test:** Compared 16 animal records (identified via RI MIDDLEs) to 1,563 baseline records.
**Results:**
- Survival count: Animal 30.7±10.4 vs Baseline 32.3±8.3 classes (t-test p=0.448, NS)
- Class composition: Cosine similarity = 0.995, JS divergence = 0.0019
- Per-class Fisher's exact: 0 of 49 classes significant at p<0.05
**Conclusion:** PP composition does NOT predict B-side behavior. PP is a capacity variable (count matters, r=0.72), not a routing variable (composition irrelevant). Material-class PP profile differences (C505) are A-side organizational markers that do not propagate to B execution.
**Status:** Do not test PP composition → B execution. PP functional role is now fully characterized.

### PP Profiles Select B-Side Tactics (FALSIFIED)
**Hypothesis:** Different PP profiles cause different operational strategies or grammar biases in B.
**Test:** Class composition analysis across PP profile groups.
**Result:** Cosine similarity = 0.995 between animal and baseline class profiles.
**Conclusion:** PP does not select tactics. It only widens the arena (capacity). This null result protects the semantic ceiling (C171, C469) — if PP encoded material-specific execution, it would violate the pure operational constraint. [C171 demoted to Tier 3 on 2026-09-28; "pure operational" (C120) is also Tier 3 — the negative part is carried by C119.]
**Status:** PP composition → B tactics pathway is closed.

---

## Lane Oscillation Falsifications (2026-02-10)

*[Status: the "hazard gate" and "post-hazard" conditions below are defined on the forbidden-transition layer, now withdrawn (C2081; STATUS_BRIEF §3). The falsifications themselves (no hidden accumulator, no drift, no 2nd-order gain) are statements about model fit and are not affected by that framing; C645 remains Tier 2 as registered.]*

### Hidden Lane Accumulator (FALSIFIED)
**Hypothesis:** EN lane oscillation requires a hidden accumulator or multi-line state memory beyond first-order Markov.
**Test:** 9-test generative battery (LANE_OSCILLATION_CONTROL_LAW phase). Assembled Markov, Markov+hazard, and full PHMC-CG models. Tested 2nd-order alternation correction.
**Result:** Section-specific first-order Markov + 1-token hazard gate (12 params) achieves composite deviation 0.975 on 8 valid metrics. No cross-line memory improves fidelity.
**Status:** Do not hypothesize hidden lane state. The system is first-order.

### Multi-Token Hazard Dampening (FALSIFIED)
**Hypothesis:** The post-hazard CHSH dominance (C645) decays gradually over multiple tokens.
**Test:** KL divergence and chi-squared at offsets +1 through +5 (T2).
**Result:** KL drops from 0.098 at offset +1 to 0.0005 at offset +2 (p=0.58, not significant). Gate is exactly 1 token.
**Status:** Do not model gradual hazard recovery. It is a 1-step pulse.

### Intrinsic Within-Folio Drift (FALSIFIED)
**Hypothesis:** QO fraction drifts systematically within folios (e.g., toward CHSH in later lines).
**Test:** Spearman correlation of QO fraction vs quartile position, with partial correlation controlling EN density (T5).
**Result:** rho=0.059, p=0.292. Partial rho=0.030, p=0.590. No REGIME shows significant drift.
**Status:** Do not model within-folio drift. Apparent drift is emergent from composition.

### 2nd-Order Alternation Correction Improves Fidelity (FALSIFIED)
**Hypothesis:** Adding a post-SWITCH/post-STAY correction to the Markov model will close the generative gap.
**Test:** Estimated epsilon=+0.062, delta=-0.067 from T8 second-order data. Applied in T9 generative simulation.
**Result:** Composite deviation worsened from 1.427 to 1.495. Fixes QO runs but breaks CHSH runs (asymmetric effect).
**Status:** Do not add alternation correction. First-order markov_haz is the structural optimum.

---

## Thermal Plant Simulation Falsifications (2026-02-11)

### Analog Thermal Physics Necessarily Produces Voynich Topology (FALSIFIED)
**Hypothesis:** A minimal reflux distillation simulation, governed only by thermodynamics and proportional control, necessarily produces Voynich-like macro-state grammar topology.
**Test:** 100 LHS-randomized parameterizations × 10 runs. P-controller with 3-step delay. GMM+BIC state extraction. Scored against 10 quantitative Voynich targets. Two null models (batch still, open heating) for discrimination.
**Result:** Median 3/10 hits (STRUCTURAL_DIVERGENCE). Spectral gap 1% hit rate. Forbidden pairs 4%. Post-overshoot cooling 2%. Null models score equally or higher (batch=3, open=4).
**Status:** Do not assume continuous thermal dynamics produce Voynich-like discrete structure. The grammar's topology (6-state hub-spoke, spectral gap 0.894, 17 forbidden pairs) requires a discrete encoding layer. [The "17 forbidden pairs" target is withdrawn — zero bigrams reduce to composition, zones and boundary coupling (C2081).]

### Reflux-Specific Dynamics Improve Voynich Fidelity Over Generic Control (FALSIFIED)
**Hypothesis:** Reflux-specific physics (vaporization + condensation cycling) produces better Voynich fidelity than simpler thermal models.
**Test:** Compared reflux model (full α, β) against Batch Still (β=0, no reflux return) and Open Heating (α=0, no phase transition).
**Result:** Reflux median=3, Batch Still median=3, Open Heating median=4. No reflux advantage. Open heating actually scores higher.
**Status:** Do not claim reflux-specific dynamics are necessary for Voynich topology. The matching features (oscillation variation, buffer rate) come from generic P-controller dynamics.

---

## Categorical Discretization Falsifications (2026-02-11)

### Categorical Discretization Bridges Voynich Topology Gap (FALSIFIED)
**Hypothesis:** Discretizing continuous thermal plant simulation data into categorical states (using physically-motivated binning strategies) bridges the gap between analog dynamics and Voynich grammar topology.
**Test:** 5 physical strategies + 1 random null across 100 LHS-randomized parameterizations. Direction-of-movement scoring against continuous baseline (C998). BIC-emergent K. Legality imposition layer.
**Result:** Best physical strategy (lane_temp) moves 3/9 metrics toward Voynich — identical to random binning (3/9). Zero forbidden transitions from any strategy [the forbidden-transition target is withdrawn — C2081]. Hub mass degrades under all strategies.
**Status:** Do not attempt to derive Voynich topology from physical simulation + discretization (FORWARD direction). The encoding layer is designed, not emergent.

> **SCOPE-RESTRICTION (2026-06-05, see `SYSTEM/NEGATIVE_AUDIT.md` Disposition 3).** These nulls
> tested the FORWARD direction (does analog physics GENERATE the topology — no). They do **not**
> test, and must **not** be cited to foreclose, the INVERSE direction: does the *fixed designed
> topology* map isomorphically to a physical process state-machine? "Designed, not emergent" is
> *compatible with* the inverse — a control instruction-set designed for a process should be
> isomorphic to it. The architectural-isomorphism / physical-reconstruction path is **re-opened**
> (scoped to architectural/physical matching; text-statistical corpus matching stays exhausted at
> the Latin-subdomain level, C2052).

### Physical Discretization Outperforms Random Binning (FALSIFIED)
**Hypothesis:** Physically-motivated state definitions (lane × temperature, operational regime, Q-action × phase) produce better Voynich fidelity than random label assignment.
**Test:** Compared 5 physics-based strategies against random null (K matched to best physical).
**Result:** All physical strategies score 2-3/9 metrics toward Voynich. Random scores 3/9. No physical advantage. Spectral gap from random (0.940) exceeds Voynich target (0.894).
**Status:** Do not claim physical binning has discriminative advantage for Voynich topology. The structure is in the encoding rules, not the bin definitions.

---

## Rule

**Do not retry falsified approaches *at the same layer, same direction, with the same null*.**

> **NEGATIVE-AUDIT REVISION (2026-06-05, see `SYSTEM/NEGATIVE_AUDIT.md`).** The old self-sealing
> clause ("if you still disagree you are likely misunderstanding the scope") is retired — it
> institutionalized the asymmetry whereby positives are audited and negatives never are. A
> falsification may foreclose a NEW hypothesis ONLY if it meets the same bar as a registered
> positive: **powered** (states the effect it could have detected), **correct null**,
> **reproducible**, and **scope-locked to the exact hypothesis / layer / direction tested.** A
> falsification of FORMAT does not eliminate a DOMAIN; a FORWARD-generation null does not foreclose
> the INVERSE direction; an underpowered null is absence-of-evidence, not evidence-of-absence. If a
> new hypothesis differs in layer, direction, or carries an external test the prior death never
> reached, the falsification does **not** apply — propose it.

---

## Navigation

← [model_boundary.md](model_boundary.md) | ↑ [../CLAUDE_INDEX.md](../CLAUDE_INDEX.md)
