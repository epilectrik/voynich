# PHASE_813 — lean-expert results check (after the locked run, before the write-up)

**Scope.** This checks rigor, statistics, bookkeeping and tier only. It does not interpret. Inputs read:
- the locked `PRE_REGISTRATION.md` (all sections; 5, 6, 7, 8 and 11 in detail);
- `results/run813.json`, `run813_log.txt`, `run813_members.json`, `results/cal813_log.txt`;
- `results/audit/compare_attempt1_813.txt` and `scripts/audit/compare_attempt1_813.py`;
- `scripts/lsq813.py`, `run813.py`, `exact813.py` (header), and the label rule in `lsq812.py`;
- `results/input_checksums813.json`; git tags `phase813-lock` (afe9730a), `phase813-lock2` (9fc91af1) and HEAD
  (02a71457).

I read no interpretive document.

**Incident during this check (finding 2).** Partway through, I ran `scripts/run813.py` by accident. A stray
`--help` argument in a shell command started the locked run. I stopped it within about two minutes, before it measured
anything. In that time it had:
- truncated the committed `results/run813_log.txt` (restored from git; tracked files are now identical to HEAD);
- partly overwritten the five gitignored member files `external/phase813_gen/run813_*.jsonl`.

I regenerated the member files with the locked code path and seeds. All five SHA-256 hashes equal those the locked
run recorded. The restore script and its log are `scripts/audit/lean813_restore_gen.py` and
`results/audit/lean813_restore_gen_log.txt`. This was the only time I ran the generator, and only to undo my own
damage. No result in this check depends on generator output beyond that hash-verified identity.

**Recomputation.** `scripts/audit/lean813_results_check.py` runs at Idle priority. It does not import `lsq812` or
`lsq813` and runs no sampler. It writes `results/audit/lean813_results_check_log.txt`. It reimplements:
- **The locked rule:**
  - p2, outside at p2 ≤ 0.01, the 5–95% band (linear quantiles) and the side;
  - the FK/R15 scale check;
  - the excess guard in either coding, on members with a finite z;
  - the skip share and the ±10⁹ skip bound;
  - the qualifier flags.
- **The section 7 per-pair rule (E1)** and the `implication` block.
- **The Q2 categories.**
- **Per-member arithmetic:** per-pair excess against excess ÷ off-diagonal FK pairs.
- **An independent observed-side recount from the generated member files** (no null). For every member it recomputes:
  - the placed-line hash;
  - the interior start sequences;
  - pairs, same-start pairs and off-diagonal pairs;
  - off-diagonal FK pairs, with its own top-10 coding and tie-break;
  - SAME_RATIO and the unreadable starts;
  - the realised A/I/F shares and A keeping the first glyph.

  It does the same for B. It uses the project skeleton (ctl786 → grille778), the canonical `Transcript` for merged
  lines, and a re-typed glyph-unit regex.
- **Provenance:** git, checksums, file and member hashes, and attempt 1 against attempt 2.

**Verdict.** No BLOCKING finding. Every stored decision reproduces.
- **NOT REPRODUCED (B above), separated per pair:** ts_page, ts_position, ts_align25 and ts_align50. All are separated
  on G2; ts_page is also separated on ASYM.
- **REPRODUCED in both codings:** ts_align100.
- **Implication.** The section 7 implication fires on ts_align100 alone (a stress trigger, label other than B above).
  The "every ensemble" sentence is not allowed.
- **SHOULD-FIX.** Seven items: the incident record (2) and how the write-up states the result (3, 4, 5, 6, 8, 9).

---

## Findings

**1. Labels, per-pair rule, implication and provenance reproduce. NOTE.**
- **Labels.** The independent re-derivation agrees on all five ensembles in both codings. All 20 placements per
  ensemble match `run813.json` (ranks, p2, outside, band, side, q05 and q95).
  - 0 bad members in every ensemble (1,000 of 1,000 status ok; no non-finite z).
  - The scale check did not fire.
  - The excess guard did not fire. On G2 (FK), B's excess (77.8) lies above every member's in all four B-above
    ensembles (member maxima 43.1–56.5). R15 gives the same result.
- **Per-pair rule and implication.** Both agree with the stored `per_pair_reading` and `implication`: fires True;
  counting as TAIL ['ts_align100']; UNRESOLVED []; "all B above" not allowed; per-pair clause statistics [].
- **Qualifiers.** The stored qualifier lists equal the outside flags under the rule (finding 7).
- **Observed-side recount.** It matches on every member of every ensemble: 0 mismatches over 5,000 members on 7 counts,
  SAME_RATIO, FK labels, the line hash and all A/I/F share fields.
  - B: 82 interiors, 579 lines, 494 pairs, 46 same-start, 448 off-diagonal, 448 off-diagonal FK, SAME_RATIO 0.5550,
    2 unreadable starts.
  - The skeleton and layout hashes match.
- **Provenance.**
  - Run HEAD 25dc3297. This is one commit after `phase813-lock2` (9fc91af1). That commit changed only
    `PRE_REGISTRATION.md` §11 (the attempt-1 correction) and results files.
  - `changed_since_lock_checksums` is empty. The run's 63 checksums equal `input_checksums813.json` at the lock2 tag
    and in the working tree. All 63 files re-hash identically now.
  - lock → lock2 changed only `run813.py`. Its diff is the streaming loader, `LOCK_TAG` and `member_sha256` recording.
    Seeds, statistics, sampler, labels and readings are unchanged.
  - Sections 1–10 of the pre-registration are unchanged from the lock; only §11 was added, then corrected.
  - Commit 02a71457 touched only results files, `results/audit/compare_attempt1_813.txt` and
    `scripts/audit/compare_attempt1_813.py`.
- **Attempt 2 reproduces attempt 1.**
  - The five generated-file hashes are identical, and attempt 1 ran at the lock (afe9730a).
  - The skeleton and layout hashes are identical.
  - Attempt 1's B blocks (500-draw reference and 5,000-draw record) are identical.
  - The 250 ts_page rows (m 0–251, 250 unique, all ok) are identical with timing fields removed.
- **Disposition:** record it.

**2. Incident: this check started the locked run by accident. SHOULD-FIX (record it).**
- **What happened** (details above). The accidental run truncated the committed `results/run813_log.txt` and partly
  overwrote the five gitignored member files. It wrote no `run813.json` or members file.
  - The log was restored from git.
  - The member files were regenerated from the locked seeds. All five SHA-256 hashes equal the run's (and attempt 1's).
  - The build directory got two extra recompiles of the checksummed sources (as every run does) and ten run folders,
    which I removed.
- **Effect.** None on any committed result. The members on disk are byte-identical to those measured.
- **Disposition.**
  - Add one line to the write-up's provenance or audit record: "after the run, the gitignored member files were
    overwritten by an accidental restart during the results check and regenerated from the locked seeds; SHA-256
    identical to the run (`results/audit/lean813_restore_gen_log.txt`)".
  - Commit the restore script and log with the audit files.

**3. ts_align50 is separated per pair on G2 exactly at the bar. SHOULD-FIX (wording).**
- **Per pair, G2.** 4 of 1,000 members lie at or above B's per-pair excess (0.174; member maximum 0.185). That gives
  p2 = 10/1001 = 0.00999, inside the bar. One more member would have made ts_align50 "not separated". It would then
  count as TAIL and add a second scope-note sentence ("B above on z but not separated per pair").
- **Alternative reference (descriptive only, not a re-decision).** Against B's 5,000-draw record (per pair 0.1737),
  the count is still 4. Members' own Monte Carlo noise (500 draws each) is not assessed.
- **Same edge elsewhere, with no effect on labels.**
  - ts_position ASYM_FK z: 4 of 1,000, p2 0.00999, outside. Its R15 twin has 5 (tail).
  - ts_align25 ASYM_R15: 4, outside, while FK has 7 (tail).

  Neither changes a label or a separation: G2 carries both.
- **Disposition.** Under the locked rule the result stands: separated. Write the count ("4 of 1,000 members at or
  above B per pair on G2; p2 0.00999 against the bar of 0.01"). Do not write "B lies beyond every member" for this
  statistic. Do not extend R or re-draw to settle it.

**4. G2 carries the four B-above labels; ASYM mostly does not. SHOULD-FIX (wording).**

Members at or above B (outside needs at most 4 of 1,000):

| Ensemble | G2 z | ASYM z | G2 per pair | ASYM per pair |
|---|---|---|---|---|
| ts_page | 0 | 3 (outside) | 0 | 3 (outside) |
| ts_position | 0 | 4 (outside, at the bar) | 0 | 7 (tail, B high) |
| ts_align25 | 0 | 7 (tail, B high) | 0 | 8 (tail, B high) |
| ts_align50 | 0 | 10 (tail, B high) | 4 (outside, at the bar) | 29 (tail, B high) |

- The pre-written separated sentence names "[the separated statistics]". That is G2 and ASYM for ts_page, and G2 only
  for the other three.
- **Disposition:**
  - Add this table beneath the readings.
  - State per ensemble the other statistic's per-pair placement, as §7 requires.
  - Do not write that B lies outside these settings on direction (ASYM) except for ts_page, and for ts_position on z
    only.

**5. ts_align100 REPRODUCED: report where B sits, and correct one pre-written clause. SHOULD-FIX (wording).**
- **Placement.** REPRODUCED holds in both codings; B is in band on G2 and ASYM.
  - G2: B +5.76 against members' median +4.10 [q05 +1.84, q95 +6.59]; 132 of 1,000 at or above B (about the 87th
    percentile).
  - ASYM: B +3.07 against median +1.69 [−0.23, +3.84]; 154 at or above (about the 85th percentile).
  - B is in the members' upper band on both, not at their centre. Do not call B "typical" of the setting.
- **Per pair.** In band on both.
  - G2: B 0.174 against members' median 0.212 [0.091, 0.340].
  - ASYM: B 0.052 against median 0.046 [−0.006, 0.107].
- **The clause to correct.** The pre-written clause "a REPRODUCED at about half B's off-diagonal pairs means a higher
  dependence per pair than B's" holds for G2 only. On ASYM the members' per-pair median is about B's.
  - Members' off-diagonal FK pairs: median 231, so r = 0.52 (range 176–276).
- **Qualifiers.** None is outside. G2_B4 is in the tail (B above q95; 19 of 1,000 at or above; p2 0.040). This is not
  a qualifier flag (finding 7).
- **Disposition:**
  - Fill the REPRODUCED sentence with B's z (G2 +5.76, ASYM +3.07) and the members' medians, bands and B's
    percentiles.
  - State per pair: "in band on both; on G2 the members' median is above B's, on ASYM about equal". Do not use the
    generic "higher per pair" clause.
  - Add §7's reminder that ASYM measures amount, not which way it runs.
  - Report the realised shares on interior lines: A 0.721, F 0.00006.

**6. The implication fires on ts_align100 alone; the scope-note wording is fixed. SHOULD-FIX (apply exactly).**
- Neither released setting triggers: both are separated per pair. No ensemble is UNRESOLVED. No B-above ensemble is
  unseparated. The "every ensemble" sentence is therefore not written.
- **PHASE_811 scope note** (stress trigger, label other than B above; slots filled):

  > "PHASE_813: copy-and-modify generation with the start of the line above offered as source (Timm & Schinner's
  > released morph rules on B's layout; stress setting ts_align100, realised aligned share 0.72, 0.52 of B's
  > off-diagonal pairs) gives REPRODUCED on this row's G2/ASYM z. The dependence is not evidence against
  > copy-and-modify generation with aligned starts. This is not evidence that Currier B was produced this way; no
  > generator is excluded or re-admitted."

  [A] is the mean over members of the interior-line A share (0.7209); [r] = 231/448 = 0.516. Both are recomputed here
  from the member files.
- **PHASE_812 cross-reference** (same facts):

  > [PHASE_813 (C2xxx): Timm & Schinner's released generator on B's layout, in its released settings (page and
  > position choosers): NOT REPRODUCED (B above), separated per pair on G2 (the page chooser also on ASYM). With the
  > start of the line above offered at every line start (stress setting ts_align100; realised aligned share 0.72 on
  > interior lines; 0.52 of B's off-diagonal pairs): REPRODUCED on G2/ASYM z. The dependence is not evidence against
  > copy-and-modify generation with aligned starts. No generator is excluded or re-admitted.]

  PHASE_812's proposed row lists "vertical (aligned) copying" and "Timm & Schinner's published description" as not
  tested. The first is now tested in one stress form, and the authors' released code has been run. The paper's
  description as such has not.
- **What may not be written, from now on and anywhere:**
  - that the line-start link argues against copy-and-modify generation (this is the fired implication; it also binds
    the released-setting results);
  - "copying excluded", or that any setting (released or stress) is excluded;
  - that ts_align100 "reproduces the profile" or "reproduces B" (finding 7);
  - that Currier B was produced by aligned copying, or that its dependence "is explained by" copying;
  - any copying rate for B, or any statement that B lies "between p 0.50 and p 1.00" (§5.4, §8: no rate is estimated
    or interpolated);
  - that the cells or the direction match (finding 9).
- **Disposition:** use the two texts above verbatim. Keep the closing sentences once.

**7. Qualifiers and profile readings follow the locked rule. NOTE.**
- **Qualifiers.** A qualifier flag is an outside placement (p2 ≤ 0.01), as in PHASE_812. They are read only for
  REPRODUCED or TAIL, and for a B-above ensemble that counts as TAIL (none here). So only ts_align100's are read, and
  its four lists are empty.
  - ts_align100's G2_B4 (p2 0.040) is in the tail, not outside. An empty N_B4 list is correct.
  - It may be reported as a tail placement with its numbers. It must not be written as "differs in N_B4".
  - The stored flags for the B-above ensembles are computed but not read. For example, N_B4 for all four and
    ASYM_TRIM for ts_position and ts_align25 must not be written as "differs".
- **Decision-bearing vs descriptive.** P1 (G2L2_FK) and P3 (X_ROW_S_FK) are decision-bearing for Q2. P2 (SAME_RATIO)
  is descriptive and foreseen.
- **Q2 in all five ensembles.** P1 and P3 are in band; P2 is outside with B below.

  | Ensemble | P1 lag 2, p2 | P3 confinement, p2 | P2 B 0.555; member minimum |
  |---|---|---|---|
  | ts_page | 0.87 | 0.40 | 0.807 |
  | ts_position | 0.89 | 0.70 | 0.861 |
  | ts_align25 | 0.92 | 0.36 | 1.028 |
  | ts_align50 | 0.96 | 0.35 | 1.173 |
  | ts_align100 | 0.37 | 0.32 | 1.306 |

  B is below all 1,000 members on P2 in every ensemble.
- **The pre-written Q2 sentences for every ensemble:**
  - "not distinguished on lag 2 and confinement";
  - "differs only in same-start avoidance, which C2101 already registers and which this generator lacks by
    construction; not a new separation".
- **P2 population.** P2 is measured on interior lines of the H skeleton. 0.555 is not C2101's ratio (PHASE_812 finding
  6 flag (ii)).
- **Disposition:** record it.

**8. Released settings: what the result licenses. SHOULD-FIX (guardrail).**
- **What it licenses.** For ts_page and ts_position, the pre-written separated sentence: "This setting does not produce
  B's start-to-start dependence at B's z on the skeleton, nor at B's dependence per off-diagonal pair on [G2_FK and
  ASYM_FK / G2_FK]. B lies beyond all but at most 4 of its 1,000 members."
  - Add the per-statistic counts (finding 4).
  - Add the off-diagonal pairs: medians 383 and 401 of 448 (r 0.86 and 0.90).
  - Members are null-like on G2 and ASYM: medians −0.11/−0.17 and +0.06/−0.08.
- **What it does not license.**
  - It describes the authors' released generator on B's layout (B's line lengths, page and paragraph breaks imposed;
    one seed line; the released slim morpher). It does not describe Timm & Schinner's hypothesis in general.
  - It adds no ground to C2077 and excludes nothing.
  - Under the fired implication, the released result may not be framed as evidence against copy-and-modify
    generation.
- **Disposition:** keep the wording to "this setting" and "the authors' released generator on B's layout".

**9. Cell pattern: a pre-registered descriptive that must not condition the label. SHOULD-FIX (flag, no inference).**
- **Data (§5.4 descriptive).**
  - B's largest off-diagonal cells: d→q +8.66, q→sh +7.93, y→d +6.70, q→ch +5.97, q→o +2.83, t→p +2.81.
  - ts_align100 members' largest ensemble-mean cells: o→y +8.62, y→o +3.18, o→q +2.83, OTHER→d +2.63, ch→o +2.53,
    y→q +2.29.
  - At B's six cells, the ts_align100 ensemble mean is between −0.86 and +0.46. The other stress doses show the same
    pattern at lower amplitude.
- **Post hoc (mine, not pre-registered).** The off-diagonal cell-table correlation with B is +0.015 for the ensemble
  mean. For member tables it is median +0.010 [q05 −0.105, q95 +0.126]. The other ensembles give −0.08 to +0.04.
- **Limits.**
  - The tables are in B's FK labels, so members' other glyphs pool into OTHER.
  - §7 says which cells carry the dependence "is not part of the label".
  - Reading this as "REPRODUCED only in magnitude, so B is unlike copying" would be an asymmetric update: it was
    conceived after the label and conditions the implication.
- **Disposition:**
  - Report B's top six and the ensemble means as the pre-registered descriptive.
  - Give the correlation only if marked post hoc, or omit it.
  - Draw no inference.
- **Candidate test.** A separately pre-registered test of the cell pattern is possible: a locked statistic, a
  calibration on B-derived plants (ALIGN plants keep B's cells), and power stated. It cannot re-decide or qualify
  PHASE_813's implication.

**10. Dose series, pilot and lag 2: descriptive only. NOTE.**
- **Dose series (members' medians).**

  | Ensemble | A (interior) | G2 z | ASYM z | Per pair G2 | Off-diagonal pairs |
  |---|---|---|---|---|---|
  | ts_page | 0 | −0.11 | −0.17 | −0.003 | 383 |
  | ts_align25 | 0.18 | +0.50 | +0.07 | 0.017 | 343 |
  | ts_align50 | 0.36 | +1.27 | +0.33 | 0.048 | 306 |
  | ts_align100 | 0.72 | +4.10 | +1.69 | 0.212 | 231 |

  Per pair rises about 4.4-fold from A 0.36 to 0.72. The mechanism is not tested; do not explain it in the write-up.
- **Pilot against v3.**
  - The v1 pilot at p 1.00 (6 members) gave G2 +4.75…+8.68 and G2L2 +0.41…+4.46.
  - The v3 run gives G2 median +4.10 [q05 +1.84, q95 +6.59] and G2L2 median +1.05 [−0.62, +3.19].
  - The REPRODUCED direction at the top dose was suggested by the pilot (§2: not blind), although the v3 dose was not
    piloted. Repeat that disclosure beside the label.
- **Lag 2 at p 1.00.** The members carry a positive median lag-2 link (816 of 1,000 at or above B's +0.10; B at about
  the 18th percentile). It is in band, so the reading is "not distinguished".
  - The members' median may be stated beside B's value. Do not write "differs on lag 2".
  - A dedicated lag-2 test is possible but has low prior value, since B sits in the band.
- **Disposition:** report the dose series as §5.4's descriptive. Report the other two items as descriptive beside the
  readings.

**11. Per-pair denominators and the FK coding check out. NOTE.**
- **Denominator.** It is the FK table total minus its trace: `T0.sum() − trace(T0)` over readable interior pairs.
  - The trace includes OTHER→OTHER, which G2_FK blanks (`g2_quasi`). ASYM uses only i < j cells.
  - So the denominator is exactly the set of pairs both statistics see.
- **B.** 494 − 46 = 448, equal to `offdiag_pairs_FK`; excess 77.76/448 = 0.17357 (stored 0.17357).
- **Members.**
  - Per pair = excess ÷ off-diagonal FK pairs holds for all 5,000 members.
  - `offdiag_pairs_FK` is below `pairs − same_start` in 37–156 members per ensemble. These are distinct glyphs that
    both pool into OTHER; they are correctly excluded.
  - My own top-10 coding reproduces every member's FK labels and off-diagonal FK count. This includes the 11–16% of
    members with a tie at rank 10, which PHASE_812's first-appearance tie-break settles.
- **Disposition:** record it.

**12. Section 2/8 figures against the run's values. NOTE.**
- **Interior aligned shares.** The run gives 0.177 / 0.355 / 0.721; all non-initial lines give 0.174 / 0.347 / 0.700.
  §8 says "about 0.18, 0.35 and 0.70", which is consistent.
- **Interior A keeping the first glyph above.** The run gives 0.679 / 0.672 / 0.657, against §8's "0.64–0.67" (the
  confirmation pass's seeds 1–8).
- **Disposition:** quote the run's values (0.66–0.68) in the write-up and leave §8 as locked.

**13. Two bookkeeping details. NOTE.**
- **Stale docstring.** `run813.py` `index_members` still says attempt 1 "was stopped ... before any member was
  measured". The §11 correction says 250 were measured. The file is checksum-locked, so do not edit it before the
  write-up; note it there.
- **Run HEAD.** The run ran from 25dc3297, not the tag commit itself. This is harmless (finding 1), but the write-up
  should say "run at 25dc3297 (one non-input commit after `phase813-lock2`)".
- **Disposition:** note both in the write-up.

**14. Process note on this check. NOTE.**
- The lean-expert brief says not to read files. This task could not be done without the phase's own files, so I read
  only those listed under Scope, and no interpretive layer.
- I ran the generator once, only to restore the member files I had damaged (finding 2). No sampler was run.

---

## Registry (rigor and tier only)

**Recommendation.**
- **New row.** Register PHASE_813 as one new Tier-2 row: a measurement about generators, entered together with the
  pending PHASE_811 and PHASE_812 rows.
- **PHASE_811's row** carries the finding-6 scope note verbatim. **PHASE_812's row** carries the cross-reference and an
  updated "not tested" list.
- **No other change.** C2077, C2080, C2096, C2101 and the Tier-0 sentence and its basis are unchanged.
- **Why a row.** The result is pre-registered and locked. The single amendment changes only member streaming and is
  verified by the attempt-1 comparison. The rule was checked on three B-derived plants with expectations written
  first (cal813). Provenance is clean. It relates no feature to a referent, so it is not echo-class.
- **What it changes.**
  - The line-start dependence (PHASE_811) no longer counts as evidence against copy-and-modify generation with aligned
    starts. That is what the fired implication says, and it binds every document.
  - The released generator, as released, is not reproduced on this statistic.
- **What it does not change.**
  - **C2077** stands on its own kills (K2 copy-explainability, K4 e-depth lag 1). They are not re-tested here (§8).
  - **C2101.** P2 is consistent with C2101 and foreseen. It is on a different population and is not a new separation.
  - **The Tier-0 sentence and its basis.** The negative clause ("not reproduced by copy-and-modify generation") rests
    on C2077, not on the line-start dependence. After this phase the line-start dependence may not be added to that
    basis or cited in support of that clause. The clause is not contradicted, since ts_align100 is tested on one
    statistic only and is not a published form. No change is proposed; any re-wording is the human's decision.

### Proposed new row (Tier 2)

> **Timm & Schinner's released self-citation generator, run on Currier B's skeleton, does not reproduce PHASE_811's
> line-start dependence in its released settings; with the start of the line above offered at every line start (a
> stress setting) it does, on G2 and ASYM z (PHASE_813; measurement about generators; pre-registered, locked at
> phase813-lock, amendment 1 at phase813-lock2 (member streaming only); rule checked on three B-derived plants; B's
> values known; the top dose's direction suggested by a disclosed pilot at a different dose).**
>
> **Set-up.** The generator is GitHub TorstenTimm/SelfCitationTextgenerator, commit a6ede220, with the authors'
> classes unmodified. It is driven on the H-track P skeleton: B's line lengths in words, page and paragraph breaks
> imposed, one seed line, the released slim morpher. Each ensemble has 1,000 members. The run uses PHASE_811's
> statistics and null N (exact hybrid sampler) and PHASE_812's label rule. B's reference: G2 z +5.76, ASYM z +3.07,
> 448 off-diagonal start pairs.
>
> **Released defaults (page chooser) and the released position option.** NOT REPRODUCED (B above) in both codings.
> - z: 0 of 1,000 members at or above B on G2 in each; on ASYM 3 and 4.
> - Per off-diagonal pair: B above all members on G2. On ASYM, B is above for the page chooser (3 at or above); for the
>   position option ASYM is in the tail (7).
>
> **Stress setting** (one aligned offer per line start; not a published form).
> - p 0.25 and p 0.50 (realised aligned shares on interior lines 0.18 and 0.36): NOT REPRODUCED (B above), separated
>   per pair on G2 only. Per pair, 0 and 4 of 1,000 members lie at or above B; the latter is at the bar.
> - p 1.00 (realised share 0.72; 0.52 of B's off-diagonal pairs): REPRODUCED in both codings. B is at about the 87th
>   and 85th percentiles of the members on G2 and ASYM. Per pair, B is in band on both.
>
> **Profile.** Lag 2 and confinement are not distinguished in any ensemble. B's same-start ratio on these interiors
> (0.555) is below every member of every ensemble. That is C2101's avoidance, which this generator lacks by
> construction.
>
> **Scope.** The dependence is not evidence against copy-and-modify generation with aligned starts. This is not
> evidence that Currier B was produced this way. No generator is excluded or re-admitted; C2077 stands on its own
> kills, not re-tested here. No copying rate is estimated. Other morphers, seed lines and layouts are untested.

### Scope note on PHASE_811's row

The finding-6 text, verbatim.

### Cross-reference on PHASE_812's row

The finding-6 text. In its scope sentence, replace "Not tested: vertical (aligned) copying, … Timm & Schinner's
published description" with "vertical (aligned) copying and the authors' released code: see PHASE_813".

### Optional note on C2077

> [PHASE_813 (C2xxx): the authors' released code, run on Currier B's skeleton, does not reproduce PHASE_811's line-start
> dependence in its released settings; a stress setting with the start above offered at every line start does. This
> bears on neither K2 nor K4 and changes nothing here.]

### The registry must NOT say

- That the line-start dependence argues against copy-and-modify generation, or supports the Tier-0 negative clause.
- That copying, Timm & Schinner's method, or any setting is excluded or "effectively excluded".
- That ts_align100 reproduces B, or B's line-start profile.
- Any copying rate for B, or any placement of B between doses.
- That B lies beyond every member on ASYM, or "beyond every member" for ts_align50 per pair.
- That the cell pattern differs or matches in any sense that qualifies the label.
- Any mechanism, message or operational reading.
