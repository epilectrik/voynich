# PHASE_812 — lean-expert results check (after the locked run, before the write-up)

**Scope.** This checks rigor, statistics, bookkeeping and tier only; it does not interpret. Inputs read: the locked
`PRE_REGISTRATION.md` (sections 5–8), `results/run812.json`, `run812_log.txt`, `run812_members.json`,
`results/cal812_log.txt`, `scripts/lsq812.py` and `scripts/run812.py`. I read no interpretive document.

**Recomputation.** `scripts/audit/lean812_results_check.py` (Idle priority, no generator or sampler, does not import
`lsq812`). It writes `results/audit/lean812_results_check_log.txt`. It reimplements the locked rule independently:
- p2, outside at p2 ≤ 0.01, and the 5–95% band;
- the FK/R15 scale check;
- the excess guard in either coding, on the members with a finite z;
- the skip share and the ±10⁹ skip bound, run in both codings.

It then compares the result with the stored labels.

**Verdict.** No BLOCKING finding. All seven labels reproduce. The result is NOT REPRODUCED (B above) for every
ensemble. Five SHOULD-FIX items concern how the write-up states the result.

---

## Findings

**1. Labels reproduce; provenance is clean. NOTE.**
- **Labels.** The independent re-derivation gives NOT REPRODUCED (B above) for all seven ensembles in both codings,
  identical to `run812.json` (AGREE on 7 of 7).
  - The scale check did not fire.
  - The excess guard did not fire. On G2 (FK), B's excess (77.9) lies above every member's, with member maxima
    41.5–62.5. On ASYM the members' q95 is 11.5–14.6 against B's 23.2.
  - The skip bound does not change any category (detail in finding 3).
- **Provenance.**
  - Run HEAD = `phase812-lock` = 3525fc19.
  - `changed_since_lock_checksums` is empty.
  - The run's 38 checksums equal `input_checksums812.json` as committed at the tag, and all 38 input files are
    unchanged in the working tree.
  - Commit 7a56d3eb touched only `run812.json`, `run812_log.txt` and `run812_members.json`.
  - Bad members: 5 in total (Naibbe 1, PUBLISHED reset 2, EXTENDED reset 2), all sampler skips after retry; no
    generator errors and no non-finite z.
  - B's reference values are stable. With 500 draws: G2 +5.949, ASYM +3.149. With 5,000 draws (record): +5.996,
    +3.168.
- **Disposition:** record it.

**2. Naibbe is outside on G2 only, not on direction. SHOULD-FIX (wording).**
- Naibbe ASYM_FK: 6 of 999 members at or above B (p2 0.014; R15 p2 0.012). Its label rests on G2 alone (0 of 999).
- The pre-written per-ensemble sentence ("does not produce Currier B's *directional* start-to-start dependence at
  B's magnitude") is literally satisfied, because the rule needs outside on either statistic. Read plainly, though,
  it suggests B lies outside on direction too.
- **Disposition:**
  - Report per statistic: B outside on G2 in 7 of 7 ensembles, and on ASYM in 6 of 7 (all except Naibbe).
  - Keep the pre-written sentence and add a per-statistic table beneath it.

**3. G2 carries the result; ASYM sits near the members' extremes. NOTE.**
- **G2.** B's G2 z (+5.95) is above all 6,995 measured members of all seven ensembles. The largest member is +4.14
  (Naibbe), a margin of 1.8 z.
- **ASYM.** B's ASYM z (+3.15) is at or below the member maximum in 5 of 7 ensembles.
  - Pooled, 13 of 6,995 members are at or above B on ASYM. A normal distribution would give about 5.7; ASYM's
    member distribution has a heavier right tail.
  - The rank-based rule handles this, but "B lies beyond every member" must not be written for ASYM.
- **Skip bound.** For EXTENDED reset, with both skips filled at +10⁹, ASYM (FK) has 4 members at or above B, p2
  0.00999: still outside, but at the edge. In R15 the same fill gives 5 (p2 0.012, not outside). The category does
  not change in either coding, because G2 stays outside (p2 0.006).
- **Disposition:** name G2 as the statistic that carries the label in every ensemble, and give ASYM counts per
  ensemble.

**4. "All seven" is two informative results plus five pipeline checks. SHOULD-FIX (framing).**
- Section 7 already says this. The write-up and any row must not count seven independent results.
- The five null-like ensembles pass the pipeline check (member medians |G2| ≤ 0.21, |ASYM| ≤ 0.19). Their NOT
  REPRODUCED restates PHASE_811 against N with generator start inventories; it matches the NEG plant's outcome
  (median −0.02).
- Both informative ensembles (the Timm port and PUBLISHED reset) also turned out null-like on the primary statistics:
  medians G2 −0.09 and +0.02, ASYM −0.11 and −0.11.
- What the phase adds is therefore this:
  - Neither of the two mechanisms with a plausible start link produces any detectable start → start off-diagonal
    dependence. This is not merely "less than B's".
  - Every ensemble's member median G2 z (−0.10 to +0.21) is below that of the rule check's DIL_0.25 plant (+0.68).
    That plant is B with only a quarter of its interiors kept in order.
  - The DIL_0.25 comparison is against a pre-registered plant, so it may be stated as a descriptive.
- **Disposition:** state "2 informative + 5 pipeline checks (passed)". Do not write "seven-fold" or anything similar.

**5. In PUBLISHED reset the start rule shows only on the diagonal. NOTE, with a wording constraint.**
- Section 2 expected that "some start → start dependence is plausible" for PUBLISHED reset. It did not appear.
- The reset grilles' start rule appears only as a same-start excess:
  - SAME_RATIO medians 1.178 and 1.177;
  - minima 0.947 and 0.893;
  - 20 retried and 4 skipped members, the sampler stalling on high same-start counts.
- N conditions on the same-start count, and the design blanks the diagonal. The same reason was given for dropping
  TimmAligned (E5).
- So the result shows only that this one restricted-table reset configuration builds no off-diagonal start link. It
  does not show what a start-to-start table rule can do with other tables (section 8: "other grille fits and
  alternates" not tested).
- **Disposition:** say exactly that. Do not generalise to "reset rules".

**6. Intended observation (a): SAME_RATIO. Correctly stated. NOTE: report it with three flags.**
- **Check.** B's 0.555 is below every member of every ensemble: 0 members at or below B in each; overall member
  minimum 0.685 (STEELMAN); medians 0.994–1.178.
- **Flag (i): pre-exposed and not blind.** PHASE_786 had shown it on 10 members per ensemble (C2101: B below all ten
  members of each of seven ensembles). Here it is the same descriptive at R = 1,000. It is not a new finding.
- **Flag (ii): different population.** The population is interior lines (lines 4 to n−1 of paragraphs with at least
  7 lines; 494 pairs; H skeleton). It is not C2101's (all adjacent paragraph lines, ZL). 0.555 is not C2101's ratio
  and must not be quoted as such.
- **Flag (iii): skipped members excluded.** Members the sampler skipped (high same-start counts) are not in the member
  distribution. They would lie further from B, so the direction is unaffected.
- **Log label.** The log's SAME_RATIO line prints the member [min, max] in the brackets that hold [q05, q95] on every
  other line. Say "member range" in the write-up.
- **Disposition:** report it as a descriptive replication of PHASE_786 at R = 1,000 on the interior population.

**7. Intended observation (b): X_ROW_S. Partly mis-stated. SHOULD-FIX.**
- **Timm: correct as a description of its members.**
  - X_ROW_S_FK median +1.63 (q05 −0.07, q95 +3.57); 94% of members above 0.
  - G2 median −0.09, with 46% of members above 0, so no start → start link.
  - This matches section 2's pre-written expectation ("links from every position of the line above (X_ROW_S above
    zero)"). It is the expectation borne out, not a post hoc pattern, and may be said so.
- **STEELMAN does not "copy from earlier text".**
  - It is a grille walk that continues across the line break, with chain rows built from B's adjacent edge-glyph
    bigram table (C2096).
  - Its X_ROW_S (median +1.20) has a rank correlation of +0.48 with X_L_S (Timm +0.27, the other ensembles
    0.08–0.15). That is consistent with the link being carried mostly by the line's last word (section 2 expected "at
    most an X_L_S link").
  - "Generators that copy from earlier text" covers only the Timm port.
- **"No start → start link" is false for STEELMAN.**
  - G2 median +0.21; 57.9% of members above 0, against 46–52% in the other six; X_S_S median +0.33.
  - This contradicts (b) as worded and is the subject of (c).
- **Comparison with B.**
  - B's X_ROW_S (+0.74) lies inside both bands: Timm's 20th percentile (p2 0.41) and STEELMAN's 38th (p2 0.76).
  - Write nothing that implies B lacks the link these generators have, or that B differs from them on confinement.
    The confinement qualifier is not read for NOT REPRODUCED labels, and it did not fire.
- **Disposition:**
  - Report Timm's X_ROW_S as the pre-written expectation, observed.
  - Describe STEELMAN by its own mechanism; do not group it with copying.
  - Drop "no start → start link" for STEELMAN.
  - Make no B-versus-generator statement on X_ROW_S.

**8. Intended observation (c): STEELMAN's G2 excess. Post hoc. SHOULD-FIX: report it in a full table, flagged.**
- **Numbers.**
  - STEELMAN's G2_FK excess: median +3.35, 4.3% of B's 77.9 (B's record value 77.6); R15 +3.68.
  - It is the largest of the seven excess medians. The others: −1.22 (minimal device), −1.15 (Timm), 0.00 (Naibbe),
    +0.25 (PUBLISHED reset), +0.28 (EXTENDED continue), +0.75 (EXTENDED reset).
- **Post hoc.** It was singled out after the medians were seen. Section 4 lists the excess as a descriptive, so it may
  be reported, but only with every ensemble's value and the selection stated.
- **Not independent of B.** STEELMAN's chain rows come from B's own edge-glyph bigram table, so any small link it
  carries is not independent of B.
- **Guard detail.** In R15 one STEELMAN member's G2 excess (78.1) exceeds B's (77.9). So "B's excess above every
  member" holds in FK only. The guard is unaffected (R15 q95 35.1).
- **Disposition:**
  - Report a seven-row table of excess medians (FK and R15) with member shares above 0, marked post hoc and
    descriptive.
  - Do not single out STEELMAN in prose beyond "the largest; 4% of B's", and give no mechanism reading.
  - Alternatively drop it. It does not change any label.

**9. The qualifier flags in the log are not read. NOTE.**
- The log lists N_B4 (G2_B4, ASYM_B4) and ASYM_TRIM as "B above" for every ensemble.
- Under section 5, qualifiers are read only for REPRODUCED or TAIL. For NOT REPRODUCED these statistics are
  near-restatements of the primary.
- **Disposition:** report the values if wanted, but never as "differs in N_B4 / interior ends".

**10. Error rates and multiplicity: no family-wise risk. NOTE.**
- **Single ensemble.** If B were a typical member, a false NOT REPRODUCED has probability at most 0.02; across seven,
  at most 0.14 expected.
- **Observed margins.** Every ensemble has 0 members at or above B on G2, and the pooled maximum is 1.8 z below B. No
  multiplicity correction comes near this.
- **Common-mode risks:**
  - The shared B reference: checked, stable with 5,000 draws.
  - The shared instrument and skeleton: the rule check shows that a B-like ensemble reads REPRODUCED (POS) and that
    partial structure moves the label (the DIL ladder).
- **Disposition:** state that the labels are not a multiplicity artefact. State that they are not independent
  results either (finding 4).

**11. Not to be over-read. SHOULD-FIX (write-up guardrails), from sections 7 and 8.**

What NOT REPRODUCED (B above) licenses:
- "This generator, as configured, does not produce B's start-to-start dependence at B's magnitude."
- "The dependence lies outside every rival generator tested", allowed because all seven read B above. It must carry
  the pre-written qualifier: a measurement about these generators, not support for any reading as a message, plan or
  operational structure.

What it does not license:
- **Exclusion.** No exclusion of any generator or method; no new grounds added to C2077, C2080 or C2096.
- **Other settings.** It does not show that no setting of a method could produce the dependence. No generator was
  fitted to line starts.
- **Copying.** It does not exclude copying generation. Vertical (aligned) copying was dropped (E5) and is untested;
  the Timm port copies from uniformly chosen positions; Timm & Schinner's published description was not checked.
- **Naibbe.** It does not cover Naibbe's WRAP layout or the other 63 variants.
- **Independence.** It does not show that the dependence and C2101's avoidance are independent measures.
- **Cell pattern.** No statement about the cell pattern; it was not compared.
- **Hands and sections.** None; the generators were not stratified.
- **Mechanism.** Nothing about what produces B's dependence.

Naming:
- Write "the Timm self-citation port (C2077's locked fit)", never "Timm & Schinner's method".
- Write "the published-configuration reset grille", never "reset rules" (finding 5).
- Use the skeleton values (G2 z +5.95, ASYM z +3.15). The ZL values (+6.38, +3.76) belong to PHASE_811.

**12. Process note on this check. NOTE.** The lean-expert brief says not to read files. This task could not be done
without the phase's own files, so I read only those (listed at the top) and no interpretive layer.

---

## Registry (rigor and tier only)

**Recommendation.** Add one new Tier-2 row (a measurement about generators). Add a scope note on C2096 and a
cross-reference on PHASE_811's row when it enters. A note on C2097 is optional. Make no change to the Tier-0 sentence
or its basis, and none to C2077 or C2080.

**Why a row.** The result is pre-registered and locked, rule-checked on nine B-derived plants with expectations
written first, and its provenance is clean. Precedent: C2097 registered NOT REPRODUCED outcomes as Tier-2
measurements. It is not an echo-class claim, since it relates no feature to a referent.

**Why not the Tier-0 basis.** Section 7 says the result "adds no exclusion". Adding it to the basis of "not reproduced
by copy-and-modify generation or by the Naibbe cipher as published" would update asymmetrically on a design that
cannot exclude. The published forms are already excluded on other grounds (C2077, C2080), and vertical copying and
Naibbe WRAP are untested.

### Proposed new row (Tier 2)

> **PHASE_811's line-start dependence is not reproduced by seven generator ensembles (PHASE_812; measurement about
> generators; pre-registered, locked at phase812-lock after two lean-expert audits; rule checked on nine B-derived
> plants; B's values known, generator members measured blind).**
>
> On Currier B's H-track P skeleton (494 interior start pairs), B's interior line starts give G2 z +5.95 and ASYM z
> +3.15 under PHASE_811's null N. Coding (FK): each corpus's 10 most frequent start glyphs plus OTHER; PHASE_811's
> R15 coding agrees.
>
> Ensembles, 1,000 members each:
> - the Timm self-citation port (C2077's locked fit);
> - Naibbe GV1 (P-REC, stream layout);
> - the minimal device R2L (C2097);
> - four table-and-grille variants (C2096): EXTENDED and STEELMAN continue, PUBLISHED and EXTENDED reset.
>
> Every ensemble reads NOT REPRODUCED (B above) in both codings:
> - **G2.** B's G2 z is above all 6,995 measured members (member maximum +4.14; ensemble medians −0.10 to +0.21).
> - **ASYM.** B's ASYM z is outside six ensembles (at most 2 of about 1,000 members at or above B), but not Naibbe's
>   (6 of 999, p2 0.014).
> - **Guards.** The excess guard did not fire: B's G2 excess (FK) of 77.9 lies above every member's. The 5 skipped
>   members change no label.
>
> Five ensembles are null-like by their mechanics. They are pipeline checks and all pass. The two informative
> ensembles, the Timm port and the PUBLISHED reset grille, are null-like on both statistics (medians |z| ≤ 0.11).
> The reset grilles' start rule appears only as a same-start excess (SAME_RATIO medians 1.18), which N conditions
> away.
>
> **Descriptive.**
> - On these interiors, B's same-start ratio (0.555) is below every member of every ensemble (member minimum 0.685).
>   PHASE_786 had shown this on 10 members each. The population differs from C2101's.
> - The Timm port's members carry a weak link from the line above's words to the next start (X_ROW_S median +1.63),
>   as expected from its copying. B's value (+0.74) lies inside that ensemble's band.
>
> **Scope.** These generators as configured; none was fitted to line starts. Not tested: vertical (aligned) copying,
> Naibbe's WRAP layout and other variants, Timm & Schinner's published description, other grille fits, and
> generators with line-start memory.
>
> **No exclusion is added and no label changes.** C2077 and C2080 rest on other grounds. C2096's EXTENDED and
> STEELMAN fits stay NOT EXCLUDED under PHASE_778's rule. This is not evidence about what produces B's dependence,
> and not support for any reading of it as a message, plan or operational structure.

### Scope note on C2096

> [Scope (PHASE_812, C2xxx): on PHASE_811's line-start dependence (H skeleton, interior line starts), B lies above all
> 1,000 members of the two variants not excluded here (EXTENDED and STEELMAN continue; G2 z +5.95 against member maxima
> +3.74 and +4.13) and of the published-configuration reset grille. This is a descriptive fact beside PHASE_778's
> verdicts, not a re-decision. NOT EXCLUDED stands under PHASE_778's locked rule and remains no evidence of
> generation.]

### Cross-reference on PHASE_811's row (when it enters)

> [PHASE_812 (C2xxx): not reproduced by the Timm port, Naibbe GV1 (stream), the minimal device or four grille
> variants, none fitted to line starts; no exclusion added.]

### Optional note on C2097

> [PHASE_812 (C2xxx): B's line-start dependence (G2 z +5.95) lies above all 1,000 R2L members (median −0.10). The
> device has no line-start rule, so this was expected; a pipeline check, not a new test of the three rules.]

### The registry must NOT say

- That C2096's EXTENDED or STEELMAN variants are now excluded, "effectively excluded", or that they "fail" a
  registered property in any sense that re-decides PHASE_778.
- That copying generation is excluded, or that the Tier-0 negative clause is strengthened.
- "Seven independent results" or "seven-fold".
- That B lies beyond every member on direction (ASYM).
- That B "lacks" the Timm port's X_ROW_S link.
- Anything about STEELMAN's small G2 excess beyond a flagged post hoc descriptive.
- That the line-start dependence and C2101's avoidance are independent.
- Any mechanism, message or operational reading.
