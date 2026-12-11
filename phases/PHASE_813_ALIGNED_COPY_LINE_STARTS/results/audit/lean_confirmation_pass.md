# PHASE_813 — lean-expert confirmation pass on pre-registration v2 (pre-lock)

Reviewer: lean-expert (constraints, statistics and discipline priors only; no interpretive layer). My agent definition
forbids file reads; this pass cannot be done without reading code, so, as in the design audit, I read only the phase's
own files (`PRE_REGISTRATION.md` v2, `java/`, `scripts/`, `results/`), `lsq811.py` / `lsq812.py` / `ctl786.py` /
`grille778.py` on the data and statistics path, and the authors' `Config`, `PageSourceGroupChooser` and
`ChooserHelper`.

## Blindness record for this pass

**Not computed on any generated member:** G2, ASYM, ASYM_TRIM, G2L2, X_*, SAME_RATIO, per-pair excess, any null draw.

**Computed on generated members** (v2 driver, seeds 1–8, outside the run's range; composition only):
- one-offer invariants from the driver's own `src` / `calls` records;
- realised A/I/F shares and the share of A starts that keep the first glyph unit above, on interior lines and on all
  lines that are not paragraph-initial;
- readable interior pairs and off-diagonal pairs (raw glyphs and each member's FK coding: table total and trace only).

**Computed on B only:** B's reference under `lsq812.measure` and `lsq813.measure` at the run's seed (values known).

**B-derived:** the real-run reporting block executed on rows made by `run813.one` from scrambled Currier B lines.

**New exposures to add to §2** (E8): v2 interior shares, v2 interior "keeps the first glyph" share, v2 off-diagonal
pair counts (numbers in E2 and E8).

**Checks** (each can be repeated after the lock):

| Script | Checks | Log |
|---|---|---|
| `scripts/audit/lean813c_generator_v2.py WORK_DIR` | K1 one-offer invariants, K2 per-seed reset, K3 shares by population, K4 pair counts | `results/audit/lean813c_generator_v2_log.txt` |
| `scripts/audit/lean813c_reading_path.py SCRATCH_DIR` | R1 B-reference identity, R2 real-run reporting block on B-derived rows | `results/audit/lean813c_reading_path_log.txt` |
| `scripts/audit/lean813c_per_pair_cases.py` | P every branch of `per_pair_reading`; D `predicted_dp_size` against the DP's memo | `results/audit/lean813c_per_pair_cases_log.txt` |

Everything ran at Idle priority, one Python process (plus one JVM at a time). Nothing was written under `external/`.

---

## Part 1 — the D items

| Item | Fixed? | Comment |
|---|---|---|
| D1 | yes | §5.1 cites C and D beside T1–T4. |
| D2 | yes | Re-verified with the adaptive budget at the run's seed: `lsq812.measure` and `lsq813.measure` on B give identical values on 20 of 20 statistics, 0 exact paragraphs (R1). |
| D3 | yes | The AlignStartChooser comment now says a copy is kept when a split fails. |
| D4 | yes | One offer per line start, verified (K1, K2; E9). Forced starts 0.0001–0.0003. Sources recorded; §2, §4, §8 and `LABEL` reworded. |
| D5 | **partly** | (a)–(c) done; the denominator is correct (E9). (d) is implemented as I wrote it, and my wording was too narrow: E1. |
| D6 | yes, for the labels | The per-label readings follow PHASE_812. The trigger is complete only once E1 is fixed. Scope-note variants: E3. |
| D7 | yes | |
| D8 | yes | |
| D9 | yes | |
| D10 | yes | cal813 run. Disclosure points in E7. |
| D11 | n/a | The v2 p 1.00 dose is weaker than the piloted one (E8 d). |
| D12 | **partly** | The "keeps the first glyph" number comes from the wrong population (E2). Scope-note variants: E3. |
| D13 | yes | (a)–(d) done. The adaptive budget stays exact (E9). Memory note: E11 b. |
| D14 | yes | (a) `grille778.py` is checksummed and the skeleton and layout are hashed. (b) `ALLOW_UNLOCKED` is recorded. (c) `Throwable` is caught. (d) UNRESOLVED ensembles print no profile. (e) done. |
| D15 | yes | |

---

## Part 2 — findings

### E1 — BLOCKING: the per-pair guard treats per-pair tail, per-pair "B below" and per-pair mixed as separation

**What the code does.** `lsq813.per_pair_reading`, and §7 with it, has three branches for a NOT REPRODUCED (B above)
label:
- every z-outside statistic in band per pair: counts as TAIL;
- every z-outside statistic outside (B above) per pair: separation;
- anything else: "partly distinguished". The label stands and the implication does not fire.

**Evidence** (log P, synthetic placements). Five of eight cases fall in "partly" and do not count as TAIL. Among them:

| Per-pair placement | Reading |
|---|---|
| G2 per pair **outside, B below** (the setting exceeds B per pair; B's z lead is purely the pair count) | partly, no trigger |
| G2 per pair in the tail, B high | partly, no trigger |
| G2 in band, ASYM in the tail (no statistic separated per pair) | partly, no trigger |
| G2 outside B above, ASYM outside B below (mixed per pair) | partly, no trigger |

**Why it blocks.**
- This is the non-conservative direction that D5 exists to close. It contradicts D6's principle that separation needs
  "outside".
- It is a realistic outcome, not a corner case:
  - ALIGN_25 in cal813 shows exactly the per-pair tail pattern (G2 per pair p2 0.04, B high).
  - At v2 pair counts (p 0.25: 71–85% of B's off-diagonal pairs; p 0.50: 66–74%; K4), a z label outside (B above)
    with B in the per-pair upper tail is a likely combination.
- The cause is my D5 d wording ("inside the members' 5th–95th percentiles"). I had in-band as the only exit, which was
  too narrow.

**Fix** (before the lock; no re-measurement needed):
1. **The rule.** For a NOT REPRODUCED (B above) label, the separation stands for the §7 implication only if both hold:
   - at least one of G2_FK and ASYM_FK is outside (B above) on z **and** its per-pair excess is outside (B above);
   - neither statistic's per-pair excess is outside (B below), whether or not it is outside on z.

   Otherwise the ensemble counts as TAIL for the implication; the label itself is unchanged.
2. **The reading.** It states each statistic's per-pair placement. When a per-pair excess is outside or in the tail
   with B below, add: "per pair, the setting's dependence is at or above B's on X; B's lead in z reflects the pair
   count."
3. **The code.** Have `per_pair_reading` return a structured result (`separated`, `counts_as_tail`, text). Log it, and
   store it in `run813.json` (see E4).
4. **§7.** Rewrite the three NOT REPRODUCED (B above) sub-cases. The current order also puts "Otherwise" before the
   in-band case it should exclude.
5. **cal813.** Recompute its readings from `cal813.json`'s saved placements. The substance does not change:
   - SUB_35 and ALIGN_25 are TAIL labels anyway;
   - ALIGN_50's separation stands (G2 outside B above on z and per pair; ASYM per pair in band).

   Record this as a reading-only revision (E7).

### E2 — SHOULD-FIX: "53% of aligned copies keep the first glyph" is measured on the wrong lines

K3 (seeds 1–8), aligned starts that keep the first glyph unit above:

| Ensemble | All lines that are not paragraph-initial | Interior lines (what G2/ASYM see) |
|---|---|---|
| ts_align25 | 0.528 | 0.649 |
| ts_align50 | 0.525 | 0.665 |
| ts_align100 | 0.519 | 0.642 |

- **Why the populations differ.** The extra lines include each paragraph's second line, whose source is the
  paragraph-initial line. That line often starts with a gallows, which the source strips.
- **Shares.** The realised A shares are the same in both populations (interior 0.174 / 0.345 / 0.710).
- **What §8 should say.** About two thirds of interior aligned copies fall on the diagonal, which N holds fixed; G2
  and ASYM see about a third.
- **Fix:**
  - correct §2's table and §8;
  - have `source_shares` report the interior-line figures (lines 4 to n−1 of kept paragraphs, `lsq812.paragraphs`'
    rule), or both populations.

### E3 — SHOULD-FIX: the pre-written scope note needs variants, and one sentence

The note's single template misreads in three likely situations:
- **(a) A B-above label counted as TAIL per pair.** "[label]" would print "NOT REPRODUCED (B above)" next to "The
  dependence is not evidence against …". Pre-write: "… gives NOT REPRODUCED (B above) on z at [r] of B's off-diagonal
  pairs, with B's dependence per pair not separated from the setting's (G2 [placement], ASYM [placement]) …".
- **(b) A released ensemble triggers.** "With the start of the line above offered as source … stress setting"
  misdescribes it. Pre-write a released variant ("Timm & Schinner's released generator, [setting], on B's layout"),
  with the implication "does not by itself separate B from that generator".
- **(c) Several ensembles trigger.** Name each, with its label.

Add to every variant:
- the off-diagonal pair ratio (§7 requires it for every stress reading);
- the sentence "This is not evidence that Currier B was produced this way; no generator is excluded or re-admitted."
  Rows are quoted without §8.

### E4 — SHOULD-FIX: run813 should compute the §7 implication, not leave it to the write-up

**The gap.** `run813.py` logs the labels and the per-pair string. The trigger, the "counts as TAIL" rule and the
"all B above" sentence are then applied by hand after the results are seen.

**Fix.** Compute in code, log and store:
- per ensemble, `counts_as_tail_for_implication`: the label is not NOT REPRODUCED (B above) or UNRESOLVED, or E1's
  separation fails;
- `implication_fires` (any ensemble);
- `all_b_above_sentence_allowed` (every ensemble separated and none UNRESOLVED).

This fits naturally into the E1 change.

### E5 — SHOULD-FIX: a failure in descriptive code makes the member "bad" and can move the label

`run813.one` calls `T.source_shares` inside the measurement `try`. If it raises, the member becomes an error row. That
row counts under the skip rule (±10⁹ fills, UNRESOLVED above 5%), so a descriptive bug could change a label.

The chance is low: there were 0 failures in 200 timing, 60 smoke and my 32 members. Still, the label must not depend on
descriptive code. **Fix:** give `source_shares` its own `try` and record `shares_error` in the row.

### E6 — SHOULD-FIX: re-run the scrambled smoke and the reporting-path check on the final code

**Code changed after the smoke.**
- `smoke_run813*` (11:08) predates the last edits to `lsq813.py` and `run813.py` (11:29).
- E1, E4 and E5 will change them again.
- T1–T4 were re-run after the last sampler change (log 11:47) and pass.

**The smoke cannot see the reporting block.** It `continue`s before line 275, so the real-run reporting block is never
exercised by it. R2 executed that block verbatim with `SMOKE` off, on rows `run813.one` made from scrambled Currier B
lines. It runs to the end:
- with all rows ok;
- with one error row per ensemble, which exercises the skip rule and the UNRESOLVED branch.

**Fix.** After the edits, before the lock:
- re-run `PHASE813_SMOKE=1` (pipeline check, F2 and the measurement determinism);
- re-run `scripts/audit/lean813c_reading_path.py`.

### E7 — NOTE: cal813 is reported faithfully; four disclosure details

1. **The v1 reading.**
   - Placements are identical between v1 and v2; a diff of the logs shows only timings.
   - The v1 reading for ALIGN_50 was "B above per pair too", although ASYM per pair was in band. The *logic* of
     `per_pair_reading` changed, not only its text. Say so.
   - The rerun is acceptable: the plants are B-derived, the placements are unchanged, and the change went in the
     conservative direction.
   - E1 changes the logic once more; record that as a reading-only v3.
2. **Order of edits.** `cal813.py` was modified after the v1 run (11:29:46 against v1 output 11:29:00), and the phase
   directory is not committed. So "expectations written before the first run" cannot be checked from git.
   - State that the docstring's expectations were not edited, or show the diff.
   - Commit `cal813.py` with the v1 outputs in the lock commit.
3. **Different "outside" at R 200.** At R = 200, "outside" means B beyond every member (p2 = 2/201). At the run's
   R 1,000 it allows up to 4 members at or beyond B. Note this in §6.
4. **SUB_35 as evidence for D5.** A pure subset of B, with 20–52% of B's off-diagonal pairs, puts B's G2 z above all
   200 members on FK. Only the R15 scale check stopped a B-above label. The per-pair guard is therefore load-bearing
   whenever that check does not fire. §6's reading sentence says this in substance; keep it.

### E8 — NOTE: blindness, and §2's exposure list

**(a) Timing smoke.** It is acceptable as run:
- members 5000–5039 lie outside the run's range;
- nothing was printed or written;
- `run813` asserts that no `z` or `excess` leaves a worker.

But §2's "no statistic written" reads as "none computed". Write instead: "the full measurement ran in the workers and
was discarded; only seconds, exact-branch use, DP size, memory and source shares were written".

**(b) Missing exposures:**
- the design audit's log GD: same-start ratios of the four most glyph-diverse long interiors per ensemble (a P2-type
  quantity, v1 wrapper), and per-paragraph DP sizes;
- the timing smoke's per-member exact-paragraph counts and DP sizes, which indicate same-start excess;
- this pass, seeds 1–8:
  - interior A shares 0.174 / 0.345 / 0.710;
  - interior keep-first-glyph shares 0.649 / 0.665 / 0.642;
  - off-diagonal FK pairs (B: 448):

    | Ensemble | Off-diagonal FK pairs | Share of B's |
    |---|---|---|
    | ts_page | 375–402 | 84–90% |
    | ts_align25 | 319–379 | 71–85% |
    | ts_align50 | 294–332 | 66–74% |
    | ts_align100 | 228–251 | 51–56% |

**(c) The smoke used run seeds.** The header says "Nothing in section 5 has been run on the run's seeds". The scrambled
smoke used the run's members 0–11 (`M0 = 0`); its member file holds their generator-side source shares. Add "except
the scrambled smoke".

**(d) The pilot's p 1.00 is not v2's p 1.00.**

| p 1.00 | Aligned A | Forced F | Off-diagonal pairs, share of B's |
|---|---|---|---|
| v1 (piloted) | 0.89 | 0.11 | 0.32–0.40 |
| v2 (this run) | 0.70 | ≈ 0 | 0.51–0.56 |

§2's "at p 1.00, B lies inside the members' range" describes the v1 dose. Say so, and say that the v2 dose is
unpiloted.

### E9 — NOTE: confirmed correct

- **One offer per line start** (K1, all doses):
  - every A line took exactly 1 chooser call;
  - no paragraph-initial line is A;
  - at p 1.00, every other line is A (1 call) or I/F with at least 2 calls.

  There were 0 violations. `offeredForLine`, keyed on `generatedLinesList.size()`, is constant within a line, because
  the driver appends to `lineArrays` only after the line ends. It changes at the next line.
- **Reset per seed.**
  - The authors' `Config.init()` calls `sourceGroupChooser.setRandomNumberGenerator` once per seed. It creates the
    chooser only in `readConfig`, so the wrapper persists and is reset.
  - K2: seed 5 run alone equals seed 5 run after seeds 1–4.
  - Without the reset, F2's reverse-order check would likely have caught it too, on the seeds that change position
    relative to the JVM's first seed.
- **A/I/F recording.**
  - `aligned` is read immediately after the call; `forced` is set only after 100 calls; an aligned offer exists only on
    call 1, so the two cannot coincide.
  - `lastSource` is set when the line's first group is accepted.
  - `removeInitialGallow` replaces list elements, so it never mutates the line above in `lineArrays`.
- **Adaptive budget.**
  - It depends only on the observed paragraph's composition and k, never on draws, so it stays exact.
  - `predicted_dp_size` was never below the actual memo size in 800 random cases, with and without unreadable slots
    (log D).
  - Under the run's seed the B reference is bit-identical to PHASE_812's instrument (R1).
- **Per-pair denominator.** It is correct:
  - `g2_quasi` masks the whole diagonal, including OTHER→OTHER;
  - `asym` uses only i ≠ j cells;
  - so both see the table total minus its trace.

  In members, raw and FK off-diagonal counts differ by at most 1 (K4), so null draws that move OTHER→OTHER pairs off
  the diagonal are negligible.
- **cal813's reporting.** §6's table matches `cal813_log.txt` in every cell. SUB_35's "Label: partly" accurately
  describes the R15 scale check turning the FK B-above into TAIL.

### E10 — NOTE: what the one-offer dose means (add to §8)

- **(a) The dose is selective.** At p 1.00, about 30% of aligned offers are rejected, and not at random:
  - the start above is long (more than 5 tokens) or a COMBINE result;
  - or the morph fails the can-follow or repeat checks.

  Realised copies are enriched for "copyable" starts above. This is the authors' own acceptance logic, not an
  artefact, but it is part of what the dose is.
- **(b) "I" also contains aligned copies.**
  - It includes the page chooser's own same-position copies of the line above (line-initial same-position chance about
    15%; the source line is the line above for lines 2–3 of a page).
  - A therefore understates "sourced from the start above" by a small amount.
- **(c) The aligned offer bypasses the page chooser's suggestion mode on the first call.** This is as in v1, and
  suggestion pressure moves to later words. Nothing new.

### E11 — NOTE: run robustness

- **(a) Checksum file.** No code writes `results/input_checksums813.json`.
  - Without it the locked run aborts, which is safe.
  - Put the exact command in §9, or add a write mode.
- **(b) Memory.**
  - There is no memory guard. On Windows a failed allocation raises MemoryError: a bad member, counted, not a hang.
  - Consider `Pool(..., maxtasksperchild=50)`, so a worker's high-water memory after a 2 M+ state DP is released.
  - Timing peak: 775 MB.
- **(c) Per-pair coding.** The per-pair excess is FK only, while the excess guard fires on either coding. Optionally
  place per-pair in R15 as well and use "either coding", which is more conservative.
- **(d) UNRESOLVED ensembles in the JSON.** They still store `profile` and `SAME_RATIO` placements. They are not
  printed; the write-up must not read them (§7 says so).

### E12 — NOTE: small §7 text points

- **(a) The "all B above" sentence.** "… nor B's dependence per pair" should name the statistic(s) that are separated per
  pair.
- **(b) UNRESOLVED ensembles.** State that if any ensemble is UNRESOLVED, the "all B above" sentence is not written and
  the others are read individually.
- **(c) Qualifiers.** For a B-above label counted as TAIL per pair, say whether the qualifiers are read.
  `ensemble_label` sets `qualifiers_read` to False for every NOT REPRODUCED label.
- **(d) Per-pair placements in every reading.** State them in the REPRODUCED and TAIL readings too. They are logged
  anyway, and a REPRODUCED at about half B's pairs means a higher dependence per pair.

---

## Verdict

v2 fixes D4 and D6 correctly, and fixes D5 except for its pre-written per-pair rule. The one-offer wrapper, its
records, the adaptive budget, the per-pair denominator and the B reference are correct (E9). The rule check is reported
faithfully, and its rerun is acceptable with the disclosure in E7.

v2 is ready to lock once E1 is fixed. These are not blocking but should be done before the lock, because each is cheap
and a later fix would change the checksums:
- E2: the keep-first-glyph number and its population;
- E3: the scope-note variants and the "not evidence of generation" sentence;
- E4: compute the implication in code, folded into E1;
- E5: a separate `try` for source shares;
- E6: re-run the scrambled smoke and `lean813c_reading_path.py` on the final code;
- E7 and E8: the disclosure lines.

## Blocking items

1. **E1.** The §7 per-pair guard and `lsq813.per_pair_reading` must count a NOT REPRODUCED (B above) ensemble as TAIL
   for the implication unless both hold:
   - at least one of G2_FK and ASYM_FK is outside (B above) on z **and** outside (B above) per pair;
   - neither statistic's per-pair excess is outside (B below).

   The fix covers the rewritten §7 sub-cases, a structured result logged and stored by `run813.py`, and the cal813
   readings recomputed from the saved placements and disclosed as a reading-only revision.
