# PHASE_822 — lean results check of the stop record

**Reviewer:** lean-expert (constraints, statistics, discipline priors; no interpretive layer).
**Checked:** `INDEX.md` at 01db662b (stop record b8622c13 plus the C1 name fix) against `PRE_REGISTRATION.md` v2.2
(unchanged since `phase822-freeze`; `git diff phase822-freeze -- PRE_REGISTRATION.md` is empty), `scripts/cal822.py`,
`scripts/run822.py`, `results/cal822.json`, `cal822_log.txt`, `cal822_reps.jsonl.gz`, `diag822_power.json`
(`scripts/post/diag822_power.py`), and PHASE_821's INDEX as precedent.
**B:** not loaded, not placed. `run822.py` not run. Every recomputation below uses committed NL outputs only:
host replicates streamed from `cal822_reps.jsonl.gz`, `g822.panel_model` and `rule_parts` imported, no B path touched.
Scratch scripts are outside the repository.

## Verdict: ACCEPT WITH EDITS

- **The stop is the pre-registered consequence.** The chain is: no class callable, so the feasibility gate fails, so
  `all_gates_pass` is false, so `run822` refuses. There is no lock and no placement. No fallback path was left untaken.
- **The numbers mostly match.** The headline figures (gates, power table, size, panel, REML, bounds, rises, self-detection
  list, Spearman) match the JSON. Recomputed host power reproduces the stored full-label and main-rule-only values
  exactly. There are five small factual mismatches (E3–E5, E7, E8).
- **The post hoc diagnosis is labelled, but its conclusions overreach.**
  - The record names one cause, "between-language spread in natural language". The data show at least four binding
    factors that act together.
  - For L and N, the z part against the two widest texts binds before the bound does.
  - For S, the bound comes from the verse class's variance, imported through the shared components (D9). The P5 subset
    rule also costs one host.
  - On the 18 texts that have a case-folded variant, most of the between-language variance disappears when case is
    folded and fillers are dropped.
  - The "full positional code" and "typical text" wording also overstates what was measured. The plant was a fixed
    per-type edge variant, and the hosts were lower-half texts.
- **The registry consequence is correct.** No row, C132 unchanged. Two pointers are owed at the next bookkeeping (see the
  last section).

## 1. Is the stop the pre-registered consequence?

**Yes.**

| Step | Frozen text | Code | Output |
|---|---|---|---|
| Selection | §6: the most stringent rule with pooled full-label power ≥ 0.80 at p = 0.4 and size within the criteria; else ≥ 0.80 at p = 1.0 (low-power); "Otherwise the class is not callable." | `select_rules`: tries p0.4, then p1.0, else `selected None` | L, N, S: `selected null`; best p1.0 power S R2′/R3′ 0.333 |
| Count minimums | §2: ≥ 5 texts, 3 languages, 3 power hosts | `count_callable` | all three pass (15/8/8, 5/4/3, 11/5/6) |
| Feasibility | §6 "Feasibility [A4] also requires at least one callable class"; §11 A4 | `feas['pass']` needs `any_class_callable` | `callable_classes []`, `pass false` |
| All gates | §8 guard: "non-smoke calibration with every gate passed" | `all_gates_pass` = C1, C2, C5, C6, P1, C4, feasibility | `false` |
| Run | §8: lock tag, then B once | `run822.guard()`: refuses if `not cal.get('all_gates_pass')`; also refuses without `phase822-lock` | no lock tag exists; only `run822_smoke_*` outputs, whose B is synthetic (`B_source: SYNTHETIC`) |

**The fallback path was taken and failed.** The p = 1.0 low-power fallback was evaluated: L 0, N 0, S 0.33, all
below 0.80. No other route to callability exists in §6, §7 or §11.

**Two points that are not contradictions but should be recorded:**
- **The declared power expectation was contradicted.** §6 states "Power at p = 1.0 is near 1 for every rule on the main
  panel, so the fallback is usually R1". On real hosts it was 0–0.33. The pre-registration did not make this a gate,
  so nothing is violated, but the record should say that the design assumption failed (E12). This is the second phase
  in a row whose power expectation was not checked on real texts before the freeze.
- **The INDEX cites the wrong section.** It cites §2 for "at least one callable class". That condition is in §6
  (Feasibility [A4]) and §11 A4; §2 holds the count minimums (E1).

The scripts are unchanged since the freeze, except for the added `scripts/post/diag822_power.py` (committed with the
stop). `cal822.json` and the replicate log are committed.

## 2. Figures against the outputs

| INDEX figure | Output | Status |
|---|---|---|
| Runtime 2,652 s | 2652.4 | ✓ |
| C1 medians −0.002, −0.003, +0.000 (Teseida, hsms_SEC, Kaufmann) | −0.0020, −0.0031, +0.0001; all intervals cover 0 | ✓ |
| C5 shortfall ≤ 7.6e-10, g ≤ 2.0e-4 | 7.60e-10; 1.98e-4 | ✓ |
| C6 ≤ 1.9e-4 | 1.91e-4 | ✓ |
| P1 every text | all true | ✓ |
| C4 +0.200 vs +0.057, diff 0.143, margin 0.074 | 0.2003, 0.0574, 0.1428, 0.0741 | ✓ |
| LOO own-class size 0, every rule and class | 0 for all | ✓ |
| Five verse texts OUTSIDE_S under R2′, R3′ | Erec, Havelok, mvn_bs, mvn_vds, Ring | ✓ (under R1, Havelok alone; not mentioned) |
| Power table (full label; main rule only) | identical; recomputed identically from the replicates | ✓ |
| Hosts 8 / 3 / 6 | ✓ | ✓ |
| p_B power 0 everywhere | ✓ | ✓ |
| Feasibility 31 texts, 10 languages, 30 hands, 7 genres, 6 compilations | ✓ (compilations from PHASE_821 only, declared A7) | ✓ |
| Range 0.007 (Ayenbite)–0.493 (Hartebok) | 0.0067, 0.4925 | ✓ |
| Class ranges and medians (L 0.091–0.493, 0.292; N 0.013–0.384, 0.063; S 0.007–0.074, 0.036) | ✓ | ✓ |
| High end Hartebok 0.49, Havelok 0.45, mvn_bs 0.44, Erec 0.44, mvn_vds 0.43, Ring 0.40 | ✓ | ✓ |
| "Low end … Latin and Italian **HTR** verse: 0.09–0.15" | values ✓; RVF (0.091, the minimum) is the Petrarchive TEI edition, not HTR (PHASE_821 CORPUS_SPEC §2.4) | **mismatch (E3)** |
| SD Hartebok 0.115, Runtinger 0.152, panel median 0.024 | 0.1148, 0.1524, 0.0243 | ✓; but "two texts vary widely" conflicts with "the three high-variance texts Spieghel, Runtinger and Hartebok" later (Spieghel 0.056, then ALX 0.051, Ayenbite 0.045) (E4) |
| τ̂² 0.0116, σ̂² 0.0044 | 0.01163, 0.00444 | ✓ |
| "predictive SD about 0.134 in every class" | L 0.1335, N 0.1391, S 0.1341 | **N is 0.139 (E5)** |
| t(0.95, 7) = 1.895 | 1.8946 | ✓ |
| "bound about 0.25 above each class mean" | bound95 − REML μ: 0.253, 0.264, 0.254; but the REML μ are L 0.280, N 0.121, **S −0.015** (below every S text), not the class means | **wording (E5)** |
| bound95 0.533 / 0.384 / 0.239; bound99 0.681 / 0.538 / 0.387; class maxima 0.493 / 0.384 / 0.074 | ✓ | ✓ |
| S bound "about 0.16 above S's highest text" | 0.165 | ✓ |
| Rises L +0.013 to +0.296, N +0.120 to +0.339, S +0.167 to +0.490 | ✓ | ✓ |
| Hosts above bound: 1/8, 0/3, 3/6 | ✓ on the **median vs the full-panel bound**, which is not the rule's criterion (the planted 2.5th percentile vs the bound refitted without the host) | **label (E7)** |
| "Märterbuch, 0.587, which still fails on z" | planted median 0.587 ✓; under the rule it also fails the bound: planted 2.5th percentile 0.531 (seed 0) against the leave-host-out bound95 0.544; z_min +0.80 | **mismatch (E7)** |
| S: 3 of 6 above bound, but full-label power 0.33 | unexplained in the INDEX: 3 hosts clear the bound and z, and ren_nd_apok_tf then fails the P5 subset rule (also Alexander under R1) | **gap (E7)** |
| Self-detection < 0.8 in 8 of 31, with the listed values | ✓ (ALX 0.09, Ovid 0.15, RVF 0.21, Medea 0.30, mvn_bs 0.49, Spieghel 0.64, Runtinger 0.65, Hartebok 0.65) | ✓ |
| "At p = 0.4 … 0.54–1.00 in 8 of 11" | 10 of 11 are in 0.54–1.00 (only Ayenbite, 0.07, is below); 8 of 11 are ≥ 0.80 | **mismatch (E8)** |
| "verse stays near the false-positive rate" | 10 of 15 verse texts at 0.00–0.03; 5 at 0.15–0.26 (Baena, Dante, Rimado, Teseida, Märterbuch) | **overstated (E8)** |
| Spearman ρ −0.16, p 0.39, n 31 | −0.1606, 0.388, 31 | ✓ |

## 3. The diagnosis: what holds and what overreaches

The section is labelled post hoc and NL-only. Its conclusions, though, reach past what its own table shows. Its key
sentences also reappear unlabelled in "Consequence" (the method-ceiling paragraph).

### Factors the record should name (all computed from committed NL outputs; descriptive, post hoc)

1. **The z part binds before the bound for R1 and R2′ in L and N (window spread of single texts).**
   - With B's variance at the floor, z_min > 1.96 needs a planted median of about **0.72 in L** (set by Hartebok,
     SD 0.115) and **0.63 in N** (set by Runtinger, SD 0.152).
   - Both requirements exceed the classes' 99% bounds (0.681, 0.538).
   - Without those two texts, the requirement would be 0.53 and 0.50.
   - Every L and N host at p = 1.0 fails z and the bound together, Märterbuch included.
   - The record mentions this only as a parenthetical for Märterbuch.
2. **The shared variance components (D9) set S's bound.**
   - The pooled additive model (class fixed, language random) puts S's REML mean at −0.015, below every S text. This is
     a sign of class × language misfit: in the same languages, L texts are high and S texts are low.
   - Its τ̂² is the verse class's. Fitted per class (descriptive only, size not checked): τ̂² is 0.020 for L, 0.000 for N
     (N's spread is within one language, Middle Low German: Spieghel 0.384 vs Veckinchusen 0.063) and 0.0003 for S.
     S's own 95% bound would then be 0.078.
   - All six S hosts' planted 2.5th percentiles at p = 1.0 (about 0.12–0.47) lie above 0.078.
   - So for S the non-callability is a consequence of the frozen bound model. A between-language spread within S is not
     the cause. This is not a rescue: D9 was pre-registered, and changing it now is forbidden, as the record correctly
     says.
3. **The P5 subset rule (df 3) costs S one host.**
   - ren_nd_apok_tf passes the main rule under R2′ and R3′ at p = 1.0 and fails the subset rule.
   - ren_alexander_helmst fails the subset rule under R1.
   - Without this, S's R2′ power would be 0.50, still below 0.80.
4. **Most of the between-language variance is convention-dependent.**
   - The case-folded, fillers-dropped variant (C4) exists for the 15 L texts and the 3 pure run-on N texts.
   - On those 18 texts the same REML gives τ̂² 0.0169 with case kept and 0.0032 folded (σ̂² 0.0057 and 0.0011).
   - Folding halves the six highest verse texts (0.40–0.49 → 0.20–0.26) and Spieghel (0.384 → 0.214). It leaves
     Latin, Italian and Castilian verse about unchanged.
   - "case_kept" is true for every verse text, so "case-kept" does not separate the high from the low verse. What folding
     removes is not separated between case and fillers. Line-initial capitals are a candidate, not shown.
5. **The plant is a fixed per-type edge variant, measured on lower-half hosts.**
   - At p = 1.0, three lower-half verse hosts (RVF, Medea, Ovid) gain only +0.013 to +0.045.
   - Within verse, self-detection is not associated with the text's own G_EB (ρ +0.06, n 15, p 0.83). The sentence
     "texts that already carry strong edge structure (verse) gain least" is therefore not supported: the least-detected
     verse texts include the three lowest-G verse texts.
   - Renaming edge occurrences adds nothing where edge tokens are of types that already occur only at that edge. This is
     an untested candidate. Either way, "full positional code" overstates what p = 1.0 is.
   - Power on upper-half texts was not measured. Lower-half hosts were declared pessimistic.
6. **The t multiplier at df 7 is not binding.**
   - Replacing t by z lowers the bounds by about 0.03–0.035 (L 0.500, N 0.350, S 0.205).
   - Every class stays uncallable: L and N hosts fail z, and S's three bound-failing hosts have planted 2.5th
     percentiles of about 0.12–0.17.

### The three statements the task asked about

- **"Unlike PHASE_821, this is not an instrument fault."**
  - True in the narrow sense that no pre-registered check failed.
  - As a general statement it overreaches. Sensitivity is uneven: 6 of 15 verse texts self-detect below 0.8 even at
    p = 1.0, and verse at p = 0.4 is at the false-positive rate in 10 of 15 texts.
  - Rewrite it as "no pre-registered check failed; the stop is a power failure of the selection rule".
- **"The between-language spread of line-edge type dependence in natural language is as large as what a full
  positional code adds to a typical text, so no rule can certify 'outside the class' with power."**
  - Not supported as worded, on four counts:
    - **"in natural language":** the spread is this panel's, and on the C4 texts mostly convention-dependent.
    - **"between-language":** for L and N, the R1 and R2′ failures are set by within-text window spread; for S, by
      another class's variance.
    - **"full positional code":** what was measured is this plant.
    - **"a typical text":** the hosts were lower-half texts.
  - **"no rule":** only the three menu rules, under the frozen bound model, were tested.
  - In S the rise (+0.17 to +0.49) is larger than S's whole range. The statement holds only for L and N, and only in the
    sense of the bound part.
- **The "method ceiling" paragraph.**
  - "Ceiling" implies the family of designs cannot work. The diagnosis shows design-specific binding factors instead:
    the shared variance components, case-kept comparators, z against high-spread texts, the P5 subset rule and the plant
    on lower-half hosts.
  - "The second has the sensitivity" overstates the verse case.
  - Scope it to the two designs as frozen, label it post hoc, and drop the word "ceiling" (E11).

### Is the "Never" list complete?

No. Add:
- any general statement about natural language from this panel ("NL varies more between languages than a positional
  code adds");
- "G_EB (or line-edge statistics) cannot detect positional codes";
- "method ceiling" without its scope;
- "PHASE_822 supports or weakens C132";
- computing B on G_EB, G_edge or their variants outside a new frozen pre-registration.

## 4. Required edits (old text → replacement)

**E1. Section cited for the feasibility condition (Status).**
- Old: "the feasibility gate (at least one callable class; §2, §11 A4) fails"
- New: "the feasibility gate (at least one callable class; §6 Feasibility and §11 A4; §2 holds the per-class count
  minimums, which all three classes meet) fails"

**E2. Registry wording (Status, "Phase record only").**
- Old: "C132 stays at Tier 3 as restated in v7.52 (§9: nothing is registered without a placement)."
- New: "C132 stays at Tier 3 as restated in v7.52. Every outcome §9 pre-writes follows a placement; a calibration stop is
  not one of them, so nothing is registered (as in PHASE_821)."

**E3. The low end of the verse class (§2 of the findings).**
- Old: "- **The low end of the verse class is Latin and Italian HTR verse:** 0.09–0.15."
- New: "- **The low end of the verse class is Latin and Italian verse:** 0.09–0.15 (HTR ground truth for Ovid, *Medea*,
  Dante and Teseida; the Petrarchive edition for RVF, the minimum at 0.091)."

**E4. Window spread (§2 of the findings, then the self-detection bullet).**
- Old: "- **Two texts vary widely across windows:** Hartebok (replicate SD 0.115) and Runtinger (0.152). The panel's
  median replicate SD is 0.024."
- New: "- **Window spread:** Runtinger (replicate SD 0.152) and Hartebok (0.115) vary most across windows, then Spieghel
  (0.056), *Libro de Alexandre* (0.051) and Ayenbite (0.045). The panel's median replicate SD is 0.024."
- Old: "the three high-variance texts Spieghel, Runtinger and Hartebok, 0.64–0.65"
- New: "Spieghel, Runtinger and Hartebok (the three widest across windows), 0.64–0.65"

**E5. REML figures (§3 of the findings).**
- Old: "so the new-language predictive SD is about 0.134 bits in every class."
- New: "so the new-language predictive SD is 0.134–0.139 bits (L 0.134, N 0.139, S 0.134)."
- Old: "the 95% bound sits about 0.25 above each class mean"
- New: "the 95% bound sits about 0.25 above each class's REML mean (L 0.280, N 0.121, S −0.015; S's lies below every S
  text, a sign that the additive class + language model does not fit S)"

**E6. Shared components and case (append to the bullet ending "which is about 0.16 above S's highest text.").**
- Add:
  - "Fitted per class (descriptive, post hoc; not a rescue, size not checked), τ̂² is 0.020 for L, 0.000 for N and
    0.0003 for S, and S's 95% bound would be 0.078. The pooled τ̂² is the verse class's."
  - "On the 18 texts with a case-folded, fillers-dropped variant (C4), the same REML gives τ̂² 0.0169 with case kept and
    0.0032 folded. Folding roughly halves the six highest verse texts and Spieghel, and leaves Latin, Italian and
    Castilian verse about unchanged. Most of the spread that sets the bounds is therefore convention-dependent; case and
    fillers are not separated, and it is not shown to be linguistic."

**E7. Rise table label, Märterbuch, S, and the z part (§3 of the findings).**
- Old: "A full-strength code does not lift a typical lower-half host past those bounds."
- New: "A full-strength plant lifts few lower-half hosts past those bounds."
- Old column head: "Hosts whose median exceeds the class's 95% bound"
- New column head: "Hosts whose planted median exceeds the full-panel 95% bound (descriptive; the rule uses the planted
  2.5th percentile and the bound refitted without the host)"
- Old: "1 of 8 (Märterbuch, 0.587, which still fails on z against Hartebok's wide replicate spread)"
- New: "1 of 8 (Märterbuch, 0.587; under the rule it fails both parts: its 2.5th percentile, 0.53, is below the bound
  refitted without it, 0.544, and its z_min is +0.8, against Hartebok)"
- S row, old: "3 of 6"
- S row, new: "3 of 6 (under the rule, too; ren_nd_apok_tf then fails the P5 subset rule, so full-label power is 2 of 6)"
- Add after the table: "For R1 and R2′ in L and N the z part binds first. Against Hartebok, a planted L text needs a
  median of about 0.72; against Runtinger, an N text needs about 0.63 (B's variance at the floor). Both are above the
  classes' 99% bounds (0.681, 0.538). Without those two texts the requirements are 0.53 and 0.50."

**E8. Self-detection at p = 0.4.**
- Old: "At p = 0.4 the split-marked run-on texts detect the plant (0.54–1.00 in 8 of 11), while verse stays near the
  false-positive rate."
- New: "At p = 0.4 the split-marked run-on texts detect the plant (≥ 0.80 in 8 of 11; 0.54–1.00 in 10 of 11; Ayenbite
  0.07). Verse stays at 0.00–0.03 in 10 of 15 texts and reaches 0.15–0.26 in five (Baena, Dante, Rimado, Teseida,
  Märterbuch)."

**E9. The unsupported mechanism sentence.**
- Old: "Self-detection is not explained by the window hapax share (Spearman ρ = −0.16, p = 0.39, n = 31). The texts that
  already carry strong edge structure (verse) gain least."
- New: "Self-detection shows no detectable association with the window hapax share (Spearman ρ = −0.16, p = 0.39,
  n = 31). Within verse it shows none with the text's own G_EB either (ρ +0.06, n 15). The three lowest verse texts
  (RVF, *Medea*, Ovid; G_EB 0.09–0.12) are among the least detected (0.15–0.30) and gain least as hosts (+0.01 to
  +0.05). Why the plant adds so little there is not identified. One untested candidate: renaming edge occurrences
  cannot add information where edge tokens are of types that already occur only at that edge."

**E10. Replace the bullet beginning "**Unlike PHASE_821, this is not an instrument fault.**" (through "with power.").**
- New:
  - "**No pre-registered check failed (unlike PHASE_821); the stop is a power failure of the selection rule.** Several
    frozen design features bind together, and this diagnosis does not rank them:
    1. the pooled REML's between-language variance, which is the verse class's and is mostly convention-dependent on the
       C4 texts;
    2. the shared variance components (D9), which set S's bound at three times S's own range;
    3. for R1 and R2′ in L and N, the z part against Hartebok and Runtinger, which is stricter than the 99% bounds;
    4. the P5 subset rule, which costs S one host;
    5. a plant that adds little to some lower-half verse hosts.
  - The t multiplier at df 7 is not binding: z instead of t lowers the bounds by about 0.03 and leaves every class
    uncallable. Power on upper-half texts was not measured."

**E11. Replace "**Method ceiling, scoped (PHASE_821 + PHASE_822).**" and its three sub-bullets.**
- New:
  - "**What the two stops show (scoped; post hoc).** Two line-edge word-identity statistics did not reach a call against
    this cross-language manuscript panel under their pre-registered rules. One is band-pooled (PHASE_821) and one is
    empirical-Bayes (PHASE_822).
  - PHASE_821's instrument lacked sensitivity to codes on rare words, and a code check failed.
  - PHASE_822's instrument passed its checks. Its rule had no power on lower-half hosts, for the design reasons listed
    above.
  - This scopes to the two designs as frozen: case-kept comparators, a pooled class-fixed, language-random bound model,
    z against every class text, and a fixed per-type edge-variant plant on lower-half hosts. It is not a limit on
    line-edge statistics in general. It is not a statement that line position cannot distinguish B from natural
    language, and not a statement about B. Whether a design with other choices could call is untested, and any such
    design is now NL-unblind on G_EB as well as on G_edge."

**E12. Add to "Why the phase stops", after "The rule.".**
- "The pre-registration expected the opposite (§6: "Power at p = 1.0 is near 1 for every rule on the main panel, so the
  fallback is usually R1"). On real lower-half hosts it was 0–0.33. As in PHASE_821, a power expectation not checked on
  real texts before the freeze did not hold."

**E13. Extend "Never".**
- "NL varies more between languages than a positional code adds", or any general claim about natural language from this
  panel. The spread was measured on this panel, with case kept, under this bound model.
- "G_EB (or line-edge statistics) cannot detect positional codes." The plant was detected against the text's own
  baseline in 23 of 31 texts at p = 1.0.
- "Method ceiling" without its scope.
- "PHASE_822 supports (or weakens) C132." No call was made.
- No B value on G_EB, G_edge or their variants outside a new frozen pre-registration.

## 5. Optional notes

- **Size.** Report that under R1 one verse text (Havelok) reads OUTSIDE_S, and that model-based own-class sizes are at
  most 0.0084 (R2′/R3′, S), which is within 0.05. The latter is a consistency check by construction (§6 CP-S1).
- **Ŝ boundary.** The log's `hit3` is 0.000 for every main text. If that field is the share of replicates at the
  original grid boundary (log s = 3), §4's boundary-share report can be stated as zero.
- **Sensitivity panel.** The S split-boundary sensitivity panel was computed (`texts_s_sens`). It enters no label here.
- **Methodology memory candidate.** PHASE_821 and PHASE_822 both stopped because a power expectation formed before the
  freeze failed on real texts: first the synthetic Zipf smoke, now "p = 1.0 near 1". For NL-unblind designs, a power
  pilot on held-out real texts that are not in the decisive panel should precede the freeze. A related rule: check the
  per-class variance components before pooling classes into one bound model, since a shared τ² imports one class's
  spread into another's bound.

## 6. Next bookkeeping

- **No registry row; C132 unchanged at Tier 3.** This follows from §9, whose consequences all presuppose a placement, and
  matches PHASE_821. No tier change, so no human sign-off is needed for the row itself.
- **Pointer on C132.** Add one, as bookkeeping only: "[Pointer (v7.53): PHASE_822, a redesigned pre-registered NL-contrast
  test (G_EB; classes L, N, S), stopped at calibration: no class callable, B not placed. C132 unchanged.]" The row
  currently records PHASE_821's stop only.
- **STATUS_BRIEF.** In the §3 C132 row and the first §4 bullet ("PHASE_821's pre-registered line-edge test stopped at
  calibration"), add that PHASE_822's redesign also stopped at calibration without placing B.
- **RESEARCH_AGENDA (the C132 / Tier A item).**
  - Record the stop and the binding design factors (E10) as design facts for any successor.
  - Do not queue a successor as a rescue. Any successor is NL-unblind on G_EB.
  - Successor design facts:
    - case-folded comparators, given B's caseless script;
    - class-specific or interaction variance components;
    - a treatment of high window-spread texts in the z part;
    - hosts beyond the lower half;
    - a real-text power pilot before the freeze.
- **Routine updates.** Update the CLAUDE.md Quick Reference (phase count 822, with PHASE_822 in the parenthetical) and add
  a CHANGELOG v7.53 entry.
- **Optional.** Add the methodology memory in §5.
