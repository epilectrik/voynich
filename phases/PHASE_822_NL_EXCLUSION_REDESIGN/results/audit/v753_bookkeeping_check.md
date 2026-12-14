# PHASE_822 — lean check of the v7.53 bookkeeping

**Reviewer:** lean-expert (constraints, statistics, discipline priors; no interpretive layer).
**Checked:** the uncommitted diff of CLAUDE.md, README.md, WHAT_WE_CLAIM.md, context/CLAIMS/INDEX.md,
context/CLAUDE_INDEX.md, context/CORE/{falsifications, frozen_conclusion, model_boundary}.md,
context/SYSTEM/{CHANGELOG, RESEARCH_AGENDA, STATUS_BRIEF, REGISTRY_INTEGRITY_REPORT}.md, context/CONSTRAINT_TABLE.txt
and phases/PHASE_822_NL_EXCLUSION_REDESIGN/INDEX.md.
**Source of truth:** the phase INDEX (E1–E13 applied), `results/audit/lean_results_check.md` (§3, §6) and
`PRE_REGISTRATION.md` v2.2 (§4, §6).
**Also read (unchanged files, for item 5):** organization.md, tier0_core.md, CRAZY_EXPERT_STANCE.md, MODEL_CONTEXT.md,
PROJECT_SYNTHESIS.md, STOP_CONDITIONS.md, PENDING_TESTS.md, INTERPRETATION_SUMMARY.md, GUIDE.md, TIERS.md,
PAPER_NOTES.md, currierB.bcsc.yaml, MAPS/phase_index.md, the regenerated agents, and the new memory note
`feedback_real_text_power_pilot_before_freeze.md`. The two excluded files were not opened.

## Verdict: FIX FIRST

- **What is right.**
  - The registry decision is correct: no row, no tier change. C132 gets a pointer, as the results check (§6)
    recommends.
  - No withdrawn wording is reintroduced. "Method ceiling" appears only as a disclaimer. There is no "not an
    instrument fault" as a general claim, no general claim about natural language, and no "full positional code" or
    "typical text".
  - Every figure matches the INDEX and pre-registration (§2 below).
  - The live counts match the generated table.
- **What must be fixed.** Seven required edits. Two are stale version and phase-count stamps that the bookkeeping
  missed (R1, R2). Three are wording precision in the restated diagnosis, where the summaries drop qualifiers that the
  results check made the INDEX carry (R3–R5). Two are on agenda item 1d: one overstates what PHASE_822 achieved (R6),
  and the parking rationale is partly unsupported and leaves the "impossible" reading open (R7).

## 1. Statements about PHASE_822 against the corrected stop record

| Place | Statement | Status |
|---|---|---|
| C132 pointer (INDEX row = table) | checks passed; no class reached the pre-registered power; none callable; B not placed; "a power failure of the selection rule under frozen design choices (case-kept comparators, a pooled bound model, z against high-spread texts, the plant on lower-half hosts), not a finding about natural language or about B" | ✓ E10/E11 wording; the parenthetical is E11's scope list |
| STATUS_BRIEF §3 row and §4 bullet | "checks passed, but no class reached the pre-registered power; B not placed"; "two pre-registered line-edge tests ... stopped at calibration without placing B" | ✓ |
| falsifications.md, frozen_conclusion.md, model_boundary.md, CLAUDE_INDEX l. 248, README, WHAT_WE_CLAIM, CLAUDE.md | "PHASE_821 and its redesign PHASE_822 stopped at calibration without placing B / measuring Voynich" | ✓ |
| Registry findings section | the five binding factors | ✓ list matches the INDEX; the **post hoc label is missing** (R5); "case-folding" (R3) and "the run-on class" (R4) |
| CHANGELOG "Why" | labelled post hoc, unranked, five factors; "not a finding about NL or B; no method ceiling claimed" | ✓, except R3 and R4 |
| RESEARCH_AGENDA 1d | "met those four needs ... a rule selected by power on plants" | **overstated (R6)**; R3 and R4 apply; parking (R7) |

**Withdrawn-wording grep over the added lines:** no hits for "full positional code", "typical", "instrument fault"
or "between-language spread in natural language". "Ceiling" appears only in the CHANGELOG disclaimer. "Cannot" and
"impossible" have no hits.

## 2. Figures

| Figure | Source | Status |
|---|---|---|
| 31 texts, 10 languages; 15 verse / 5 no-split run-on / 11 split-marked | INDEX; count_callable 15/8/8, 5/4/3, 11/5/6 | ✓ |
| Best full-label power at p = 1.0: L 0, N 0, S 0.33 | INDEX power table | ✓ |
| τ̂² 0.0169 (case kept) → 0.0032 (folded) on 18 texts | INDEX §3 | ✓ figures; attribution R3 |
| S bound 0.239; per-class S bound 0.078 | INDEX §3 | ✓; 0.078 lacks "descriptive, size not checked" (recommended N2) |
| Class S: 11 texts, 7 with P5 < 8 | INDEX "What changed" | ✓ |
| Hartebok and Runtinger as the high-spread texts | INDEX | ✓ |
| N = 1,800; nested menu R1 ⊂ R2′ ⊂ R3′; leave-one-out and model-based size | PRE_REGISTRATION §5, §6 | ✓ |
| "predicts line-initial and line-final position from word identity beyond line length, every type shrunk toward zero" | §4: logit P = logit(1/n_i) + β_t, β_t ~ N(0, s²) | ✓ |
| "a within-line permutation null paired before resampling" | §4: tokens permuted within each line before resampling, so duplicated lines stay paired | garbled; recommended N4 |
| Runtime 2,652 s, 4 workers | INDEX | ✓ ("at Idle": the parent ran at Idle priority; acceptable) |
| 185d200e (agent-reload note) under v7.53 | `git log`: committed after 5cd8e15b (v7.52) | ✓ belongs to v7.53 |
| New feedback memory | present: `feedback_real_text_power_pilot_before_freeze.md`; embedded in the regenerated agents | ✓; see N7 |

## 3. Registry pointer and section

- **Pointer.** It sits on C132, the governing row, and is placed newest-first, before the v7.52 note, which is the
  project convention. It is dated and concise, and it adds no claim beyond the INDEX. Proportionate.
- **Findings section.** It is placed after PHASE_821's section and before Navigation, which is chronological, and
  its disposition table is correct. Required: R3, R4 and R5.
- **C119.** The only other registry row that cites PHASE_821's stop is C119's v7.52 pointer ("(PHASE_821 stopped at
  calibration)"). It is dated and points through C132, so leaving it is acceptable (optional O1).

## 4. "Parked" for agenda item 1d

- **Parking is justified as a scheduling call.** The results check (§6) says "Do not queue a successor as a rescue.
  Any successor is NL-unblind on G_EB." "Not queued" is that recommendation. It is a living-document decision, not a
  verdict, so it needs no sign-off.
- **Two problems with the stated reasons** (agenda "Why parked"; the CHANGELOG registry decision repeats the second).
  - **"Its best fixes, homogeneous or case-folded panels, narrow what an OUTSIDE would cover."** This is not in the
    source, and half of it runs against the source.
    - Case-folded comparators are on the results check's list of successor design facts, "given B's caseless script".
      They make the comparison like-for-like with B rather than narrowing it.
    - Per-class variance components shrink the bounds, which is a size risk (N's τ̂² is 0.000 from one language's
      spread), not a coverage loss.
    - Only a homogeneous panel (fewer languages) narrows coverage, and that is not on the results check's list.
  - **"Weaker evidence, because it is designed after seeing the NL values twice."** This is true only if the design is
    calibrated and size-checked on the same panel. The results check's remedy (a power pilot on held-out real texts not
    in the decisive panel) addresses it, and the agenda itself lists that remedy.
- **Reading risk.** The block ends with "Removing a basis is not evidence for natural language", so the
  evidence-for-NL reading is blocked. The "impossible" reading is not: nothing in 1d says the stop is design-specific
  or that a design with other choices is untested, and the INDEX says both. R7 adds that sentence.

## 5. Other documents citing PHASE_821's stop, C132's status or the NL-exclusion route

| File | Citation | Needs PHASE_822? |
|---|---|---|
| CLAUDE_INDEX.md l. 3 and l. 300–301 | version 7.52, phases 821, "818–821", date | **yes, stale stamps (R1)** |
| README.md l. 100–101 | "v7.52", "Research phases 821" | **yes (R2)** |
| CLAIMS/organization.md (C173), tier0_core.md, CRAZY_EXPERT_STANCE.md, MODEL_CONTEXT.md l. 30 and l. 1219, PROJECT_SYNTHESIS.md l. 19, CLAUDE_INDEX l. 23, model_boundary l. 55 | "C132 ... Tier 3 since v7.52, PHASE_821" | no: provenance of the demotion, still accurate |
| registry C119 pointer (v7.52) | "(PHASE_821 stopped at calibration)" | optional (O1) |
| STOP_CONDITIONS.md l. 71 | "Reopen only through a new pre-registered test (RESEARCH_AGENDA 1d)" | recommended (N5): 1d is now parked |
| PENDING_TESTS, INTERPRETATION_SUMMARY, TIERS, PAPER_NOTES, currierB.bcsc.yaml, MAPS/phase_index | C132 Tier 3 (v7.52) annotations | no |
| GUIDE.md l. 377 | cites C132 (and the 49 rigid classes and 17 transitions) as current support for "isn't a language" | pre-existing since v7.52, outside this bookkeeping; separate cleanup (O3) |

The C132 citations in the two excluded files were not checked, as instructed.

## 6. Counts

- **The generated table** has 1,919 rows: T1 37, T2 1,700, T3 178, T4 4, and no T0. The rows sum to the header, and
  the header matches CLAUDE.md, the CHANGELOG "Live" line, CLAUDE_INDEX and README.
- **The phase count** is 822 by the highest-number convention (`phases/PHASE_822_NL_EXCLUSION_REDESIGN` exists).
  CLAUDE.md and the CHANGELOG say 822. CLAUDE_INDEX and README still say 821 (R1, R2).
- **The integrity report** was regenerated (2,795 citations, 31 unannotated, all in the two excluded files). It is
  computed on the working tree, including the excluded files' uncommitted third-party edits. If those edits are not
  committed, the committed report will describe a slightly different tree (N6).

## 7. Required edits (old → new)

**R1. context/CLAUDE_INDEX.md: stale header and Current State table.**
- l. 3 old: `**Version:** 7.52 | ... | **Phases:** 821 (784, 790, 797, 798, 800–806, 808, 810, 818–821: phase records
  without rows) | **Date:** 2026-12-13`
- new: `**Version:** 7.53 | ... | **Phases:** 822 (784, 790, 797, 798, 800–806, 808, 810, 818–822: phase records
  without rows) | **Date:** 2026-12-14`
- l. 300 old: `| Live constraints (generated table, v7.52) |` → new: `| Live constraints (generated table, v7.53) |`
- l. 301 old: `| Completed phases | 821 |` → new: `| Completed phases | 822 |`

**R2. README.md Status table.**
- old: `| Live constraints | 1,919 (Tier 0: 0, Tier 1: 37, Tier 2: 1,700, Tier 3: 178, Tier 4: 4; v7.52) |`
- new: `... Tier 4: 4; v7.53) |`
- old: `| Research phases | 821 |` → new: `| Research phases | 822 |`

**R3. The case-folding attribution (registry findings section, CHANGELOG "Why", RESEARCH_AGENDA 1d).** The C4 variant
is case-folded **and** fillers-dropped, and the INDEX says case and fillers are not separated. The summaries also
present the 18-text figures as if they were the pooled model's τ̂² (0.0116 on 31 texts).
- Registry, old: `the pooled bound model's between-language variance, which is mostly convention-dependent
  (case-folding cuts it from 0.0169 to 0.0032 on 18 texts);`
- new: `the pooled bound model's between-language variance, which is mostly convention-dependent on the 18 texts with a
  case-folded, fillers-dropped variant (the same REML gives τ̂² 0.0169 with case kept and 0.0032 folded; case and
  fillers not separated);`
- CHANGELOG and RESEARCH_AGENDA, old: `mostly convention-dependent (case-folding cuts τ̂² from 0.0169 to 0.0032 on 18
  texts);`
- new: `mostly convention-dependent on the 18 texts with a case-folded, fillers-dropped variant (τ̂² 0.0169 with case
  kept, 0.0032 folded; case and fillers not separated);`

**R4. "The run-on class" is ambiguous (registry section, CHANGELOG, RESEARCH_AGENDA).** Two run-on classes are defined
in the same paragraph, and the figures (0.239, 0.078) are the split-marked class's.
- Registry, old: `shared variance components that set the run-on class's bound from verse's spread;`
- new: `shared variance components that set the split-marked run-on class's (S's) bound from verse's spread;`
- CHANGELOG, old: `shared variance components setting the run-on class's bound from verse's spread;`
- new: `shared variance components setting the split-marked run-on class's (S's) bound from verse's spread;`
- RESEARCH_AGENDA, old: `shared variance components, which set the run-on class's bound (0.239) from verse's
  spread (its own would be 0.078);`
- new: `shared variance components, which set the split-marked run-on class's (S's) bound (0.239) from verse's spread
  (fitted on S alone it would be 0.078; descriptive, size not checked);`

**R5. Registry findings section: label the diagnosis.** The results check (§3) found that the diagnosis's conclusions
reappeared unlabelled. The CHANGELOG and agenda carry the label; the registry does not.
- old: `A lean-expert results check (ACCEPT WITH EDITS) placed the cause in frozen design choices, without ranking them:`
- new: `The phase's post hoc diagnosis (NL only, not pre-registered; corrected by a lean-expert results check, ACCEPT
  WITH EDITS) places the cause in frozen design choices that bind together, unranked:`

**R6. RESEARCH_AGENDA 1d: PHASE_822 did not "meet" the power need.** No rule was selected (selected null in every
class), and power was 0–0.33.
- old: `**PHASE_822 (the redesign, v7.53)** met those four needs. It used an empirical-Bayes type-level edge gain (G_EB),
  a rule selected by power on plants, the plant as a sensitivity report, and a split-marked run-on class`
- new: `**PHASE_822 (the redesign, v7.53)** was designed to meet those four needs. It used an empirical-Bayes type-level
  edge gain (G_EB), a rule to be selected by measured power on plants (none qualified), the plant as a power
  measurement rather than a code check, and a split-marked run-on class`

**R7. Parking: reasons and the "impossible" reading (RESEARCH_AGENDA 1d; CHANGELOG registry decision).**
- RESEARCH_AGENDA l. 63, old: `**Parked** (v7.53): not queued for a third design.`
- new: `**Parked** (v7.53): not queued for a third design. This is a scheduling decision, not a finding: the stop is
  specific to the frozen design, and whether a design with other choices could call is untested.`
- RESEARCH_AGENDA "Why parked", old: `A third line-edge design would be weaker evidence, because it is designed after
  seeing the NL values twice. Its best fixes, homogeneous or case-folded panels, narrow what an OUTSIDE would cover.`
- new: `The results check advises against queuing a successor as a rescue. A third line-edge design would be NL-unblind
  on both statistics, so it would carry weight only if calibrated and size-checked on held-out real NL texts outside
  the decisive panel. Some fixes have costs of their own: a more homogeneous panel narrows what an OUTSIDE covers, and
  per-class variance components estimated from four or five languages risk size.`
- CHANGELOG, old: `RESEARCH_AGENDA Tier A 1d is parked: a third line-edge design would be NL-unblind on both statistics, and its
  likely fixes narrow coverage.`
- new: `RESEARCH_AGENDA Tier A 1d is parked (not queued as a rescue): a third line-edge design would be NL-unblind on
  both statistics and would need held-out real NL texts. Parking is not a finding that the exclusion cannot be
  established.`

## 8. Recommended edits

- **N1. Scope the z factor** (registry section, CHANGELOG, RESEARCH_AGENDA):
  `z against two high window-spread texts` → `for R1 and R2′ in L and N, z against two high window-spread texts`.
  R3′'s z part is only "above every class median".
- **N2.** The R4 replacement already adds "descriptive, size not checked" to 0.078. Keep it if R4 is applied in
  another form.
- **N3. The PHASE_821 stop trigger** (RESEARCH_AGENDA successor list; CHANGELOG Methodology row). PHASE_821's formal
  trigger was its failed C3 code check, so "stopped on an unchecked power expectation" is stronger than the INDEX's
  E12.
  - Agenda, old: `Both stops came from a power expectation that was not checked on real texts.`
  - new: `In both phases a power expectation formed before the freeze did not hold on real texts (PHASE_821's formal
    trigger was its failed code check).`
  - CHANGELOG, old: `(both PHASE_821 and PHASE_822 stopped on an unchecked power expectation)`
  - new: `(in both PHASE_821 and PHASE_822 a power expectation formed before the freeze did not hold on real texts)`
- **N4. CHANGELOG, the null.**
  - old: `a within-line permutation null paired before resampling`
  - new: `a null that permutes each line's tokens before resampling, so duplicated lines stay paired`
- **N5. STOP_CONDITIONS.md l. 71.**
  - old: `Reopen only through a new pre-registered test (RESEARCH_AGENDA 1d).`
  - new: `Reopen only through a new pre-registered test (RESEARCH_AGENDA 1d, parked v7.53 after PHASE_821 and PHASE_822
    stopped at calibration; design facts for any successor are listed there).`
- **N6. Commit message.** State that REGISTRY_INTEGRITY_REPORT.md was generated on a working tree that includes
  uncommitted third-party edits in engineered_substrate_triad.md and the untracked ATOM_RELATIONAL_DEFINITIONS.md.
- **N7. The new memory note, then regenerate the agents** (the note is embedded in all three).
  - "Case convention dominated the spread" overstates the INDEX. Make it "the case-folded, fillers-dropped variant
    removed most of the between-language τ² on 18 texts (0.0169 → 0.0032; case and fillers not separated)".
  - "the run-on class's bound" → "the split-marked run-on class's (S's) bound".
- **N8. PHASE_822 INDEX Files.**
  - old: `audit/ (design audit, confirmation pass with diff check)`
  - new: `audit/ (design audit, confirmation pass with diff check, results check, v7.53 bookkeeping check)`

## 9. Optional

- **O1. C119's v7.52 pointer.** It can stay as dated history, since C132's row carries the current state. Or append
  "; PHASE_822 (v7.53) also stopped at calibration".
- **O2. Line wrapping.** The edited lines in frozen_conclusion.md (l. 117) and RESEARCH_AGENDA (l. 63, l. 100) run
  past the file's wrap width. Cosmetic.
- **O3. GUIDE.md l. 377.** It still cites C132, "49 rigid classes" and "17 disfavored transitions" as current support.
  This is stale since v7.52 and v7.49, not since v7.53, and needs a separate cleanup.
