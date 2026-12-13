# PHASE_812 — Do the rival generators reproduce Currier B's line-start dependence (PHASE_811)?

**Bookkeeping:** COMPLETE (v7.50, 2026-12-13). Registered as C2116 (Tier 2), with PHASE_813's cross-reference and its not-tested list updated as PHASE_813 specifies. Scope note on C2096; cross-reference on C2115. No change to Tier 0, C2077 or C2080. The status lines below are as recorded at the run.

**Status:** RUN (2026-12-11). Written up after a lean-expert results check (`results/audit/lean_results_check.md`,
findings 1–12, all adopted). Bookkeeping awaits the user's word.
- **Lock.** Tag `phase812-lock` (3525fc19).
  - Two lean-expert audits came first: a design audit (D1–D14, 3 blocking) and a confirmation pass (E1–E10, 1
    blocking).
  - A rule check on nine plants built from B's own text ran on the final code (v3, 7 of 9 written expectations met).
  - A scrambled pool smoke followed (84 of 84 deterministic across workers).
- **Run.** The locked run ran once (3,534 s, 6 workers, Idle priority).
  - Provenance: HEAD = the lock tag; none of the 38 input checksums changed.
  - Raw results were committed before this write-up (7a56d3eb).
- **Origin.** Proposed to the user after PHASE_811 found the dependence. The user agreed on 2026-12-10.
- **Blindness.** B's values were known before the lock (PRE_REGISTRATION §2). No off-diagonal, directional, lag-2 or
  cross-position statistic had been computed on any unscrambled generated member. The generator side was blind.

## Question

PHASE_811 found that in Currier B paragraph interiors, a line's first glyph depends on the line above's, beyond the
same-start avoidance (C2101), and that the dependence is directional. On this phase's skeleton (H track, P placement;
494 interior start pairs) B gives:
- G2 z +5.95;
- ASYM z +3.15.

Does any of the project's rival generators produce this at B's magnitude?

## Result: all seven ensembles NOT REPRODUCED (B above)

There are 1,000 members per ensemble, each measured under PHASE_811's null N (lines permuted inside each paragraph,
same-start count kept). Labels come from G2 and ASYM in the FK coding (each corpus's 10 commonest start glyphs plus
OTHER), with PHASE_811's R15 coding as the scale check.

| Ensemble | Class | Measured | G2 z: median, max, n ≥ B | ASYM z: median, max, n ≥ B (p2) | Label |
|---|---|---|---|---|---|
| Timm self-citation port (C2077's locked fit) | informative | 1,000 | −0.09, +3.05, **0** | −0.11, +3.14, 0 (0.002) | NOT REPRODUCED (B above) |
| Naibbe GV1, P-REC, stream layout (C2080) | pipeline check | 999 | +0.00, +4.14, **0** | −0.01, +4.82, **6 (0.014)** | NOT REPRODUCED (B above) |
| Minimal device R2L (C2097) | pipeline check | 1,000 | −0.10, +4.09, **0** | −0.08, +3.17, 2 (0.006) | NOT REPRODUCED (B above) |
| Grille EXTENDED, continue (C2096, not excluded) | pipeline check | 1,000 | +0.02, +3.74, **0** | −0.06, +3.60, 1 (0.004) | NOT REPRODUCED (B above) |
| Grille STEELMAN chain, continue (C2096, not excluded) | pipeline check | 1,000 | +0.21, +4.13, **0** | −0.04, +3.44, 1 (0.004) | NOT REPRODUCED (B above) |
| Grille PUBLISHED, line reset (C2096, excluded) | informative | 998 | +0.02, +3.20, **0** | −0.11, +3.34, 1 (0.004) | NOT REPRODUCED (B above) |
| Grille EXTENDED, line reset | pipeline check | 998 | +0.06, +3.87, **0** | −0.19, +3.77, 2 (0.006) | NOT REPRODUCED (B above) |

**G2.** G2 carries every label.
- B's G2 z (+5.95) is above all 6,995 measured members of all seven ensembles.
- The largest member is +4.14 (Naibbe), 1.8 z below B.
- G2 p2 is 0.002 everywhere (0.006 for EXTENDED reset under the skip bound).

**ASYM** (the direction). B is outside six ensembles but not Naibbe.
- In six ensembles, at most 2 members are at or above B.
- Naibbe has 6 of 999 at or above B (p2 0.014).
- B's ASYM z is at or below the member maximum in 5 of 7 ensembles.
- So B is not "beyond every member" on direction.

**Guards.**
- **R15 coding.** It gives the same category everywhere, so the scale check did not fire.
- **Excess guard.** It did not fire. B's G2 excess (77.9, FK) lies above every member's (member maxima 41.5–62.5),
  and on ASYM the members' q95 is 11.5–14.6 against B's 23.2.
- **Skips.** 5 members were skipped by the sampler after a retry: Naibbe 1, PUBLISHED reset 2, EXTENDED reset 2.
  Under the skip bound no category changes. EXTENDED reset's ASYM is then at the edge (FK p2 0.00999; R15 0.012),
  and its label holds through G2.
- **Pipeline check.** All five null-like ensembles pass: member medians |G2 z| ≤ 0.21 and |ASYM z| ≤ 0.19.
- **Independent re-derivation.** The lean-expert re-derived all seven labels from the member file with an
  independent implementation of the locked rule (`scripts/audit/lean812_results_check.py`), and they agree.

**Reading** (pre-written, §7 "NOT REPRODUCED (B above)" and "Across ensembles").
- **Per generator.** Each of these generators, as configured, does not produce Currier B's start-to-start dependence
  at B's magnitude.
- **Across the ensembles.** The dependence lies outside every rival generator tested. This is a measurement about
  these generators. It does not support any reading of the dependence as a message, a plan or an operational
  structure; any such reading is echo-class and outside this phase.
- **Not seven independent results.**
  - The five null-like ensembles are pipeline checks. Their NOT REPRODUCED restates PHASE_811 against N, with
    generator start inventories.
  - The two informative ensembles are the Timm port and the PUBLISHED reset grille. Both turned out null-like on
    both statistics (medians |z| ≤ 0.11).
  - So neither mechanism with a plausible start link builds any detectable off-diagonal start → start dependence,
    not merely a weaker one than B's.
  - Every ensemble's median G2 z (−0.10 to +0.21) is below the median of the rule check's DIL_0.25 plant (+0.68).
    That plant is B with only a quarter of its interiors kept in order.
- **Not a multiplicity artefact.** Every ensemble has 0 members at or above B on G2. The labels are still not
  independent of each other.
- **What the reset start rule shows.** The rule (each line's start cell 1–3 rows below the previous one) appears only
  as a same-start excess: SAME_RATIO medians 1.18 for both reset grilles, against about 1.0 elsewhere. N conditions
  on that excess, and the design blanks the diagonal. This covers the one published-configuration reset grille and
  the one EXTENDED reset grille. It does not cover what a start-to-start table rule could do with other tables.

## Descriptive (not calls)

- **Same-start ratio.**
  - On these interiors B's same-start ratio is 0.555 (same-start pairs over their exact shuffle expectation). It is
    below every member of every ensemble: member range 0.685–1.469, medians 0.994–1.178.
  - This replicates PHASE_786 (C2101: B below all 10 members of each ensemble) at R = 1,000. It is not a new finding.
  - The population is interior lines on the H skeleton, not C2101's, so 0.555 is not C2101's ratio.
  - Members skipped by the sampler, which had high same-start counts, are not included. They would lie further from
    B.
- **The Timm port's link from the line above** (pre-written expectation, observed).
  - Its members carry a weak link from the words of the line above to the next line's start: X_ROW_S_FK median
    +1.63 (q05 −0.07, q95 +3.57), with 94% of members above 0.
  - They carry no start → start link: G2 median −0.09, with 46% of members above 0.
  - This is what PRE_REGISTRATION §2 expected from copying words from uniformly chosen positions of the line above.
    The rule check's COPY plant showed the same pattern.
  - B's X_ROW_S (+0.74) lies inside the Timm band (20th percentile). Nothing here says that B lacks this link. The
    confinement qualifier is not read for NOT REPRODUCED labels, and it did not fire.
- **STEELMAN chain** (described by its own mechanism; it does not copy text).
  - Its walk continues across the line break, with chain rows built from B's edge-glyph bigram table (C2096).
  - X_ROW_S median +1.20. It correlates with X_L_S (rank +0.48; others 0.08–0.27), which is consistent with a link
    carried mostly by the last word of the line above. §2 expected "at most an X_L_S link".
- **Excess deviance by ensemble** (post hoc selection, reported in full; no mechanism reading). STEELMAN's median was
  noticed after the medians were seen.

  | Ensemble | G2 excess median (FK; R15) | members above 0 (FK) |
  |---|---|---|
  | Timm port | −1.15; −0.76 | 46% |
  | Naibbe | 0.00; +0.12 | 50% |
  | Minimal device | −1.22; −1.04 | 46% |
  | EXTENDED continue | +0.28; −0.19 | 51% |
  | STEELMAN chain | +3.35; +3.68 | 58% |
  | PUBLISHED reset | +0.25; +0.60 | 51% |
  | EXTENDED reset | +0.75; +0.95 | 52% |
  | B | 77.9 | — |

  - STEELMAN's median is the largest of the seven, and 4% of B's.
  - Its chain rows come from B's own edge-glyph table, so a small link there is not independent of B.
  - In R15, one STEELMAN member's excess (78.1) exceeds B's (77.9). "B's excess above every member" holds in FK only.
    The guard is unaffected (R15 q95 35.1).
- **Not read.** The log lists N_B4 (G2_B4, ASYM_B4) and ASYM_TRIM as "B above" for every ensemble. Qualifiers are read
  only for REPRODUCED or TAIL labels. For NOT REPRODUCED they are near-restatements of the primary, and are never
  reported as "differs in N_B4 / at the interior ends".

## Rule check (pre-lock; PRE_REGISTRATION §6)

There were nine plants built from B's text, each with 1,000 members and expectations written first. In v3 (the final
code), the expectations met were:
- NEG: NOT REPRODUCED (B above);
- POS: REPRODUCED;
- the dilution ladder: 0, 0, 30 and 148 members at or above B, a monotone ladder;
- COPY: NOT REPRODUCED (B above), with the confinement qualifier firing on X_ROW_S, B below.

Two misses were recorded before the lock and left unchanged:
- **OVER.** A chain fitted to B reads TAIL (B low), not overshoot.
- **INFL.** The FK coding did not move the INFL plant in the direction expected.

The excess guard was exercised on the four NEG-type plants and correctly never fired.

## What this does not show (PRE_REGISTRATION §8; results check finding 11)

- **No exclusion.**
  - No generator or method is excluded, and no grounds are added to C2077, C2080 or C2096.
  - C2096's EXTENDED and STEELMAN fits stay NOT EXCLUDED under PHASE_778's locked rule, and NOT EXCLUDED remains no
    evidence of generation.
  - The Tier-0 negative clause is not strengthened by this design, which cannot exclude.
- **Not every setting.** It does not show that no setting of these methods could produce the dependence. No generator
  was fitted to line starts. A generator with line-start memory could produce it.
- **Not tested:**
  - vertical (aligned) copying (TimmAligned dropped before the lock, E5: its same-start excess stalls the exact
    sampler, and its exact copies fall on the blanked diagonal);
  - Timm & Schinner's published description (position-aware copying was not checked against the paper);
  - Naibbe's WRAP layout and its other 63 variants;
  - other grille fits and alternates.
- **Independence from the avoidance.** It does not show that the dependence and C2101's avoidance are independent
  measures.
- **Cell pattern.** Nothing about the cell pattern; it was not compared.
- **Hands and sections.** Nothing; the generators were not stratified.
- **Cause.** Nothing about what produces B's dependence.
- **Naming.** "The Timm port" is the C2077 locked fit of the self-citation generator, not Timm & Schinner's
  published method.

## Registry entry (decided 2026-12-11 under the user's 2026-12-10 delegation; entered at the next bookkeeping)

**New Tier-2 row** (measurement about generators). Not echo-class: it relates no feature to a referent. Precedent:
C2097. Wording from the results check, with the PUBLISHED reset count corrected (998 measured):

> **PHASE_811's line-start dependence is not reproduced by seven generator ensembles** (PHASE_812; measurement about
> generators; pre-registered and locked at `phase812-lock` after two lean-expert audits; rule checked on nine
> B-derived plants; B's values known, generator members measured blind).
>
> On Currier B's H-track P skeleton (494 interior start pairs), B's interior line starts give G2 z +5.95 and ASYM z
> +3.15 under PHASE_811's null N (FK coding; R15 agrees).
>
> The ensembles, 1,000 members each, all read NOT REPRODUCED (B above) in both codings:
> - the Timm self-citation port (C2077's locked fit);
> - Naibbe GV1 (P-REC, stream);
> - the minimal device R2L (C2097);
> - four table-and-grille variants (C2096: EXTENDED and STEELMAN continue, PUBLISHED and EXTENDED reset).
>
> The numbers:
> - **G2.** B's G2 z is above all 6,995 measured members (maximum +4.14; ensemble medians −0.10 to +0.21).
> - **ASYM.** B's ASYM z is outside six ensembles (at most 2 members at or above B) but not Naibbe's (6 of 999,
>   p2 0.014).
> - **Pipeline checks.** Five ensembles are null-like by mechanics and pass. The two informative ensembles (the Timm
>   port, the PUBLISHED reset grille) are null-like on both statistics (medians |z| ≤ 0.11).
> - **Reset grilles.** Their start rule appears only as a same-start excess (SAME_RATIO medians 1.18), which N
>   conditions away.
>
> **Scope.**
> - These generators as configured; none was fitted to line starts.
> - Not tested: vertical copying, Naibbe's WRAP layout and other variants, Timm & Schinner's published description,
>   other grille fits, and generators with line-start memory.
> - No exclusion is added and no label changes.
> - Not evidence about what produces B's dependence, and not support for any reading of it as a message, plan or
>   operational structure.

**Scope note on C2096:**

> [PHASE_812: on PHASE_811's line-start dependence (H skeleton, interior line starts), B lies above all measured
> members of the two variants not excluded here and of the published-configuration reset grille:
> - EXTENDED continue: 1,000 members;
> - STEELMAN continue: 1,000 members;
> - PUBLISHED reset: 998 members;
> - G2 z +5.95 against member maxima +3.74, +4.13 and +3.20.
>
> This is a descriptive fact beside PHASE_778's verdicts, not a re-decision. NOT EXCLUDED stands under PHASE_778's
> locked rule and remains no evidence of generation.]

**Cross-reference on PHASE_811's row** (when it enters):

> [PHASE_812: not reproduced by the Timm port, Naibbe GV1 (stream), the minimal device or four grille variants, none
> fitted to line starts; no exclusion added.]

**No change** to the Tier-0 sentence or its basis, to C2077 or to C2080. A C2097 note is not added. The device has no
line-start rule, so its result is a pipeline check.

**The registry must not say:**
- that any variant is excluded or "effectively excluded";
- that copying generation is excluded;
- "seven independent results";
- that B lies beyond every member on direction;
- that B lacks the Timm port's X_ROW_S link;
- anything about STEELMAN's excess beyond the post hoc descriptive;
- that the dependence and the avoidance are independent;
- any mechanism reading.

## Files

- `PRE_REGISTRATION.md`: the locked design (v3).
- `scripts/lsq812.py`: the library.
- `scripts/run812.py`: the run.
- `scripts/cal812.py`: the rule check.
- `scripts/audit/`: the smoke and audit scripts, and the lean-expert checks (`lean812_*.py`, including
  `lean812_results_check.py`).
- `results/run812.json`, `run812_members.json`, `run812_log.txt`: the locked run.
- `results/cal812*`: the rule check v3.
- `results/input_checksums812.json`: the lock checksums.
- `results/audit/`:
  - `lean_design_audit.md`, `lean_confirmation_pass.md`, `lean_results_check.md` (with its log);
  - the rule check v2 and the interrupted v3 log;
  - the smoke outputs.
