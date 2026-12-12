# PHASE_814 — lean-expert results check (after the locked run, before the write-up)

**Scope.** This checks rigor, statistics, bookkeeping and tier only. It does not interpret. Inputs read:
- the locked `PRE_REGISTRATION.md` (v3; all sections, 2, 4, 5, 6, 7, 8 and 10 in detail);
- `results/run814.json`, `run814_log.txt`, `run814_members.json`, `results/cal814_log.txt`, `results/cal814.json`
  (rows only), `results/input_checksums814.json`;
- `scripts/lsq814.py`, `scripts/run814.py`;
- `results/audit/lean_design_audit.md`, `lean_confirmation_pass.md`;
- for the Q2 recomputation, PHASE_813's committed `run813.json` and `run813_members.json`;
- git: tag `phase814-lock` (d2095811), HEAD (d9c8e325), and the v2 commit (3232b37d) for the rule-check comparison.

I read no interpretive document. I did not run `scripts/run814.py` in any mode and passed no argument to any phase
script. I ran no null draw and no plant.

**Recomputation.** `scripts/audit/lean814_results_check.py` runs at Idle priority. It writes
`results/audit/lean814_results_check_log.txt` and `lean814_results_check.json`. It does not import `run814.py`.
- **Own re-implementation of the locked rule:** rank placement (n ≥ B, n ≤ B, p2 = 2(min + 1)/(R + 1), outside at
  p2 ≤ 0.01, linear 5–95% band, side), the single-statistic label with the 5% bad-member rule, the section 5.3 main
  reading in the pre-registered order (tail sub-readings included), B's own test, the guard, the lexicon-sensitivity
  and K1OFF-concordance flags, and the drift/guard-qualification flags.
- **Arithmetic** of every stored row: excess = obs − null mean, z = excess / null SD, p2 from p_high/p_low, in both B
  blocks and all 10,000 member rows.
- **From the member rows:** copies and realised copy kin per copy reference, aligned-copy kin of the generator
  members, the run's decision thresholds (5th member from each side), and the NOCOPY exact-test property (members'
  null means against B's).
- **Provenance:** run HEAD against the tag, checksums (run record, file at the tag, file now, all 26 files re-hashed),
  files touched by d9c8e325, the five PHASE_813 generator files re-hashed (about 1 GB), the skeleton hash, and the
  committed rule check (v3) against the v2 commit's rows.
- **Design inputs:** stored values against the pre-registered ones, and a deterministic recomputation with
  `lsq814`'s composition helpers (`author_kin_targets`, `copier_copy_count`, `blocks`). From the observed order only,
  B's observed KOFF and K1OFF are recomputed from the kin matrices; no null.
- **Q2:** recomputed from PHASE_813's committed tables with my own Pearson correlation.

**Verdict.** No BLOCKING finding. Every stored decision reproduces exactly (0 mismatches over 40 placements, 20 labels,
the main reading, both sensitivity readings, B's test and the guard).
- **Main reading: GLYPH-LEVEL**, as anticipated in section 2. It is not lexicon-sensitive, and K1OFF is concordant.
- **B's own test:** NOT DETECTED. **The guard** does not fire.
- **The result is not borderline.** B's KOFF excess (−0.0004) sits at the no-copy centre: 477 of 1,000 NOCOPY members
  lie at or above it. It is 0.042 below COPY_C's 5th-smallest member.
- **SHOULD-FIX.** Six wording and guardrail items: findings 2, 3, 4, 5, 7 and 8.

---

## Findings

**1. Labels, reading, B's test, guard and provenance reproduce. NOTE.**
- **Placements and labels.** All 40 placements (10 references × 4 statistics) match `run814.json` field by field
  (ranks, p2, side, outside, band, q05, median, q95, min, max). All 20 labels match (KOFF and K1OFF codings). Every
  reference has 1,000 of 1,000 members with status ok; no UNRESOLVED.
- **Main reading.** In the section 5.3 order:
  - UNRESOLVED: no.
  - UNLIKE: no (NOCOPY REPRODUCED).
  - ABOVE COPY: no.
  - BETWEEN: no.
  - Upper-tail form: no (NOCOPY not TAIL).
  - **Result: GLYPH-LEVEL.** COPY_C_START gives GLYPH-LEVEL (changes False), and K1OFF gives GLYPH-LEVEL (concordant
    True). The drift clause does not apply, and the guard qualification is False.
- **B's own test.** On the record (5,000 draws): excess −0.0002, z −0.02, p2 0.997, so NOT DETECTED.
- **Guard.** KOFF_WL excess −0.0103, z −0.77, p2 0.44. Its sign is the same as KOFF's, but it is not significant at
  0.05, so it does not fire.
- **Arithmetic.** It holds in both B blocks and in all 10,000 member rows. Every plant member has B's pair counts
  (435 / 314 / 45 / 87 pairs; 809 scoreable, 591 exchangeable lines), so the glyph sequence was kept.
- **Observed order.** B's observed KOFF (0.006680) and K1OFF (0.289175), recomputed from the kin matrices of the
  observed order, equal the stored values.
- **Run HEAD.** The run ran at the tag commit itself (`git_head` = `phase814-lock` = d2095811); `allow_unlocked` False;
  smoke False; R 1,000; seed 814; NPERM 1,000; NREF 5,000.
- **Checksums.** `changed_since_lock_checksums` is empty. The run's 26 checksums equal `input_checksums814.json`, which
  equals its version at the tag. All 26 files re-hash identically now, including `PRE_REGISTRATION.md`.
- **The results commit.** d9c8e325 touched only `results/run814.json`, `run814_log.txt`, `run814_members.json` and
  `results/audit/run814_stdout.txt`.
- **Generator and skeleton.** The five PHASE_813 generator files re-hash to the values in `run813.json`, and the
  skeleton hash equals PHASE_813's.
- **Rule check.** The committed v3 `cal814.json` rows (4,280) have KOFF excesses identical to the v2 commit's. This
  supports the section 0 statement that the rule check reproduces exactly on the final code.
- **Disposition:** record it.

**2. B's value is lower than the direction prior, and how to set it beside C2102. SHOULD-FIX (wording).**
- **Section 2.** It anticipated GLYPH-LEVEL, and it anticipated the direction as "a small positive likeness" (C2102
  size, excess about +0.020).
  - The reading is the anticipated one.
  - The value is not: B's KOFF excess is −0.0004 (placement reference; −0.0002 on the record), at the no-copy centre.
  - The write-up must say both:
    - "GLYPH-LEVEL was the reading anticipated before the run";
    - "B's KOFF excess (−0.0004) is lower than the small positive value the direction prior suggested; the reading is
      the same".
- **Comparing with C2102, compare excess with excess.**
  - C2102's K: observed +0.012, null −0.008 ± 0.007, excess about +0.020, z +2.61, p 0.0088 (fragile). It was measured
    on ZL, all body lines, all pairs.
  - This phase's statistic of C2102's form on this population is **KALL**: excess +0.0116 (record +0.0119), z +0.83,
    p2 0.42. Here the null mean is −0.018, not −0.008.
  - The primary **KOFF** (pairs with different first glyphs only, lag 1 minus lag 2) has excess −0.0004.
  - Do not juxtapose C2102's *observed* +0.012 with this phase's *excess* +0.012. They are different quantities, and
    the numerical coincidence invites a false "replicates exactly".
- **The populations differ in four ways:**
  - transcription (H against ZL);
  - lines (interior 4..n−1 against all body lines);
  - pairs (KOFF uses different first glyphs only);
  - the exchange pool.

  So this phase neither replicates nor contradicts C2102.
- **Permitted wording:** "On H interior lines, the statistic of C2102's form (KALL) has excess +0.012 (z +0.8, not
  significant), the same sign as C2102's +0.020 on ZL, all lines. The primary KOFF, on pairs with different first
  glyphs, has excess −0.0004. The populations, transcriptions and pair sets differ, so this is not a re-test of C2102."
- **Not permitted:**
  - "C2102 not replicated";
  - "C2102's likeness lies in same-glyph pairs" (K1DIAG +0.048, z +1.38, p2 0.18, 45 pairs; descriptive only,
    finding 6);
  - any reading of why KOFF is lower than C2102's K.
- **Forking path.** Section 2 promised to tell the user what the D1 redefinition did. It moved an excess of C2102's
  size from v1's boundary to GLYPH-LEVEL.
  - At the observed value it did not decide the outcome. B is in GLYPH's band (505 of 1,000 at or above), and B is
    below all 1,000 COPY_CELLRATE members (v1's per-cell construction; minimum +0.0023). That pair of references gives
    GLYPH-LEVEL under the same rule.
  - **This check is post hoc.** The two references are pre-registered secondaries, but combining them into a reading
    is mine, and COPY_CELLRATE uses the B_POS base, not v1's GLYPH base.
  - It may be stated to the user as a post hoc remark. It is not a second reading.
- **Disposition:** use the permitted wording. State the forking-path effect, and add the post hoc remark labelled as
  such.

**3. The section 7 GLYPH-LEVEL reading, with every slot filled. SHOULD-FIX (apply exactly).**

Use this text in place of the pre-written template. The quoted sentences are the pre-registration's own; the bracketed
slots are filled from the run.

> **Main reading: GLYPH-LEVEL** (the reading anticipated before the run, from C2102's direction and size; section 2).
>
> "B's interior start pairs with different first glyphs (the pairs the link is measured on) are no more alike beneath
> their first glyph than in a no-copy version of B with B's own link, words and paragraphs, and less alike than with
> copies of the start above at the authors' copier's count (117 of 435 pairs), with the authors' kin distribution as
> far as B's vocabulary allows (realised mean kin 0.777) (B below all 1,000 COPY_C members). In the rule check, the
> decision falls near an excess of +0.035: copies on 80 pairs read GLYPH-LEVEL in 0.045 of worlds, on 40 pairs in
> 0.620, on 22 pairs in 0.915. So B's likeness lies below what roughly 40 to 80 copies with the authors' kin
> distribution would leave, and fewer copies are not excluded."

**Values stated with it (section 7: "every reading states ...")**

| Item | Value |
|---|---|
| Population | H skeleton, interior lines 4..n−1 of 82 paragraphs of 7+ lines; 435 lag-1 and 314 lag-2 pairs with different first glyphs |
| B, KOFF (placement reference, 1,000 draws) | excess −0.0004, z −0.03 |
| B's own test (record, 5,000 draws) | excess −0.0002, z −0.02, p2 0.997: **NOT DETECTED** |
| NOCOPY (primary) | REPRODUCED; members' median −0.0016 [q05 −0.0239, q95 +0.0228]; 477 of 1,000 at or above B; p2 0.955 |
| COPY_C (primary) | NOT REPRODUCED (B below); members' median +0.0821 [q05 +0.0569, q95 +0.1030]; minimum +0.0353; 0 of 1,000 at or below B; p2 0.002; copies median 117 [q05 103, q95 133]; realised copy kin 0.777 (members' q05–q95 0.748–0.802) against the authors' targets 0.840 |
| Guard KOFF_WL | excess −0.0103, z −0.77, p2 0.44: does not fire |
| Drift clause | does not apply to GLYPH-LEVEL (section 5.3) |
| Lexicon sensitivity | COPY_C_START (B's line-start types; realised kin 0.727): B below all 1,000 (median +0.0727 [+0.0478, +0.0988]); reading GLYPH-LEVEL; **not lexicon-sensitive** |
| K1OFF concordance | B +0.0071; NOCOPY in band (median −0.0014 [−0.0153, +0.0126], 173 at or above B); COPY_C B below all 1,000 (minimum +0.0533); reading GLYPH-LEVEL: **concordant** |

**The sentences that follow it, verbatim from section 7**
- **Implication.** "B's line-start link is not accompanied by the likeness that copies of the line above's first word
  leave at the copier's count and kin. This bears on aligned copying as the source of PHASE_811's link."
- **Also not covered.** "Heavier rewriting (copies at the copier's count with kin 0.60 read GLYPH-LEVEL in 0.090 of
  worlds); copies from other words of the line above; copies that coin words B does not use." The bound sentence
  already carries "fewer copies are not excluded"; keep it there.
- **With PHASE_813.** "On first glyphs (G2/ASYM) B's link does not separate B from aligned copying (PHASE_813). On the
  words beneath the first glyph, B's interior start pairs lack the likeness that copies of the start above leave at
  the authors' copier's count and kin (PHASE_814)." Add: "PHASE_813's fired implication stands as written for G2 and
  ASYM."
- **Every reading.** "This is a measurement of likeness beneath the first glyph. It is not evidence about what
  produced B, and supports no reading of the link as a message, plan or operational structure."

**The run's own thresholds (descriptive; may be added after the rule-check sentence, not in place of it)**
- B would have been outside NOCOPY above only for an excess above +0.031 (5th-largest member).
- B is outside COPY_C below for any excess under +0.042 (5th-smallest member).
- B's −0.0004 is 0.042 below the COPY_C threshold, about 2.9 NOCOPY SDs. Recording the result as "at the bar" would be
  wrong. The rule-check figure "+0.035" stays as written; it is the pre-run boundary on other seeds.

**Reconciling "bears on" with "not evidence about what produced B"**
- The two pre-written sentences are compatible only because the implication is confined to copies of the start above
  at the copier's count and kin.
- Do not shorten the implication to "bears on copying" or extend it to "argues against copy-and-modify generation"
  (finding 8).

- **Disposition:** apply the text and the table. Keep the three pre-written sentences verbatim.

**4. B's observed value against the rule-check worlds: do not turn "not covered" into "excluded". SHOULD-FIX
(guardrail).**
- **Post hoc numbers (mine).** B's −0.0004 placed against the rule check's R 200 worlds:
  - inside the 22-copy world's band (29 of 200 at or below B);
  - below the 40-copy world's 5% quantile (9 of 200 at or below);
  - below every member of the 80-copy, kin-0.60 (T60) and COPY_CELLRATE worlds.
- **What these numbers are.** The worlds are operating-characteristic devices on other seeds, not decision
  references. Their R is 200. The "outside" rule (at most 4 of 1,000) was never defined against them.
- **Not permitted:**
  - "copies on 40 pairs are excluded";
  - "heavier rewriting (kin 0.60) is also excluded" or "also does not fit";
  - "B has fewer than about 22–40 copies";
  - any copy count or share estimated for B.

  The pre-written "not covered" list and "fewer copies are not excluded" stand verbatim. Using B's observed value to
  shrink them after the run would be an asymmetric update.
- **Disposition:** omit these placements from the write-up. If they are mentioned, label them "post hoc, descriptive,
  R 200 rule-check worlds, not a decision", and draw no inference.

**5. Generator ensembles (secondary): what may be written. SHOULD-FIX (wording).**

| Ensemble | KOFF label | B against members (KOFF) | K1OFF label | Members' aligned copies (median), copy kin | Members' lag-1 off pairs (median) |
|---|---|---|---|---|---|
| ts_page | REPRODUCED | median +0.0001 [−0.0231, +0.0231]; 513 at or above B | REPRODUCED | 0 | 376 |
| ts_position | REPRODUCED | median +0.0046 [−0.0180, +0.0252]; 646 at or above | REPRODUCED | 0 | 397 |
| ts_align25 | REPRODUCED | median +0.0233 [−0.0008, +0.0467]; **52 at or below B** (lower band edge), p2 0.106 | REPRODUCED (86 at or below) | 31, 0.837 | 336 |
| ts_align50 | NOT REPRODUCED (B below) | median +0.0463 [+0.0205, +0.0718]; **1 of 1,000 at or below B** (minimum −0.0027), p2 0.004 | NOT REPRODUCED (0 at or below) | 64, 0.837 | 298 |
| ts_align100 | NOT REPRODUCED (B below) | median +0.1013 [+0.0744, +0.1276]; 0 at or below (minimum +0.0490), p2 0.002 | NOT REPRODUCED (0) | 136, 0.834 | 221 |

**Permitted (secondary, descriptive)**
- "The authors' released generator with the start of the line above offered at every line start (ts_align100, the
  setting that reproduced B's link on G2/ASYM in PHASE_813) leaves likeness beneath the first glyph that B lacks: B
  below all 1,000 members on KOFF and K1OFF."
- "At p 0.50, B lies below all but one of 1,000 members on KOFF (p2 0.004) and all 1,000 on K1OFF."
- "At p 0.25 and in the released settings, B is in band." For ts_align25, add "at the lower edge of the band (52 of
  1,000 members at or below B)".

**Caveats to state with them**
- The ensembles are secondary and do not change the main reading.
- Their vocabulary is not B's.
- Each member carries its own glyph sequence, so G2 and ASYM are not held at B's values. ts_page and ts_position have
  no link, per PHASE_813.
- They have fewer lag-1 off pairs than B's 435, so their KOFF is less precise.
- Members 0–999 had known G2/ASYM, cells and source shares before the lock. Their KOFF was not known.

**Not permitted**
- "ts_align50 is excluded" or "B lies beyond every ts_align50 member": one member is at or below B on KOFF.
- "B is like ts_align25", or any placement of B between doses.
- Any copying rate for B interpolated from the dose series. As in PHASE_813, no rate is estimated.

**Disposition:** report the table under the secondary results, with the caveats.

**6. Other secondaries and multiplicity. NOTE.**
- **GLYPH.** REPRODUCED; B at the centre (505 of 1,000 at or above).
- **COPY_CELLRATE.** NOT REPRODUCED (B below all 1,000; minimum +0.0023); copies median 80; realised kin 0.780.
  - Describe it as pre-registered: "copies at per-cell rates from B's raw positive cell excess; about 60 of its 80
    copies are what sampling noise alone produces".
  - It is not a test at the link's own rate.
- **COPY_C_START.** See the finding 3 table (realised kin 0.727).
- **KALL and K1OFF.** In band against every no-copy reference and against ts_align25. B is below the three copy plants
  and below ts_align50 and ts_align100 (outside on both).
- **K1DIAG** (lag-1 pairs with the same first glyph; 45 pairs; descriptive). B's excess is +0.048, z +1.38, p2 0.18.
  - In band against all five plants (NOCOPY: 111 of 1,000 at or above B).
  - TAIL, B high, against ts_page: 17 at or above B, p2 0.036.
  - TAIL, B low, against ts_align100: p2 0.084.
- **Multiplicity.** There are 38 secondary placements. Among the 15 that compare B with references without copies
  (NOCOPY's three secondaries; GLYPH, ts_page and ts_position × 4), none is outside, and one has p2 ≤ 0.05 (ts_page
  K1DIAG). About 0.75 such placements are expected by chance. The secondaries are uncorrected and carry no decision.
- **Disposition:** report K1DIAG as a descriptive placement with its numbers and the count of 15. Write no reading
  (for example "B's same-glyph pairs are more alike"), since against B's own no-copy reference it is in band. Omit the
  derived lag-2 off-pair excess I computed (K1OFF − KOFF: B +0.0076, NOCOPY 236 of 1,000 at or above; post hoc). If it
  is mentioned, mark it post hoc and in band, with no "drift" reading.

**7. Q2 is descriptive and post hoc; it reproduces. SHOULD-FIX (labelling).**
- **Recomputation.** My own Pearson correlation on PHASE_813's committed tables reproduces every stored value (B's r,
  members' LOO median and quantiles, n ≤ B). It equals the section 2 table, which was printed before the lock:
  - ts_page −0.079 (314 of 1,000 at or below B);
  - ts_position −0.046 (261);
  - ts_align25 +0.044 (122);
  - ts_align50 +0.021 (9);
  - ts_align100 +0.015 (0; members' median +0.742 [+0.570, +0.851]).
- **Labelling.** Report Q2 in its own section, labelled "descriptive, post hoc, seen before the lock (section 2;
  PHASE_813's committed tables)". It never qualifies Q1. Carry the pre-registered caveats:
  - B's cell vector is noise-dominated;
  - members have 176–276 off-diagonal pairs against B's 448, and this direction favours B correlating better under a
    shared process.
- **Not permitted:** "B's cells do not match the copier's", or any use of Q2 to strengthen the Q1 reading or
  PHASE_814's implication. PHASE_813 finding 9 named the same asymmetric-update risk.
- **Number inconsistency.** The pre-registration quotes B's positive cell-excess sum as 81.8 (section 2) and 81.4
  (section 7), both against 59.6 ± 5.3. The design audit's D1 gives 81.8 as the plant's expected copy count and 81.4
  as the value placed against the null. In the Q2 caveat use 81.4, the null-comparable value, with its source.
- **Disposition:** apply the label and caveats. Leave the locked text as it is and note the 81.8/81.4 difference in
  the write-up.

**8. What may not be written, anywhere. SHOULD-FIX (guardrail).**
- **"Copying excluded"** in any form: "aligned copying is excluded", "copy-and-modify generation is ruled out", or
  "PHASE_814 excludes the copier". Not covered: fewer copies, heavier rewriting, copies from other words or lines,
  and coined words.
- **The label as a mechanism.** "B's link is glyph-level" or "the link is made at the glyph level" as a statement of
  how it was produced. GLYPH-LEVEL is the name of a placement outcome: B in the no-copy band and below COPY_C. Section
  1's "a link made at the glyph level leaves no such likeness" does not license the converse.
- **PHASE_813.** That PHASE_814 reverses, overturns or "resolves" PHASE_813's fired implication. It stands as written
  for G2 and ASYM.
- **COPY_C as the copier.** That B differs from "the authors' copier" on the strength of COPY_C. COPY_C is a plant in
  B's vocabulary at the copier's count, with realised kin 0.777 against the authors' 0.840. Only the secondary
  ts_align100 placement is the copier itself (finding 5).
- **Copy counts.** Any copy count, share or rate estimated for B (finding 4).
- **The guard as a drift test.** That the guard's not firing shows "no drift in line endings" or "drift excluded". The
  guard qualifies copy-type readings only. Its value (−0.010, z −0.77) is reported, not read.
- **C2102.** That it is not replicated, or where its likeness lies (finding 2).
- **Q2.** As evidence (finding 7).
- **Tier 0.** That this phase supports the Tier-0 negative clause or belongs in its basis (Registry, below; the user's
  decision).
- **Meaning.** Any mechanism, message, plan or operational reading.
- **Disposition:** carry this list into the write-up's audit section and into the row's scope.

**9. Exact-test property of the NOCOPY placement, verified. NOTE.**
- NOCOPY members' KOFF null means average +0.00702, with SD 0.00050 across members. That equals B's null SD / √1,000
  (0.00050), as expected if every member shares B's X-orbit.
- B's own null mean (+0.00712 placement; +0.00692 record) lies within 0.4 Monte Carlo SD of that average.
- The copy references' null means are shifted (COPY_C +0.0377 ± 0.0078), because copies change the word multiset.
  Their placement on excess handles this.
- Section 5.2's claim holds: B's rank among NOCOPY members is an exact randomization test of exchangeability of
  interior first words within glyph, up to Monte Carlo error. It agrees with B's own test: NOCOPY p2 0.955; own test
  p2 0.997.
- **X-orbit exposure.** B's null mean equals the value exposed by the v2 smoke (+0.0069 ± 0.0160; record +0.0069 ±
  0.0159), as disclosed in section 2.
- **Disposition:** record it. The write-up may state the exact-test property, with these numbers.

**10. Design inputs and realised copy kin. NOTE.**
- **Stored design inputs equal the pre-registered values:**
  - copier count 117.15 per member over 40 timing members;
  - B's lag-1 off pairs 435;
  - COPY_RATE 0.26931 (= 117.15 / 435 exactly);
  - targets n 5,392, mean 0.840, median 1.000;
  - the copier's own off pairs 223 per member.
- **Recomputation.** Re-running `lsq814`'s composition helpers on the checksummed timing file gives the same values.
  It also gives B's lag-2 off pairs 314 and the guard's 389 / 343. The timing file's SHA-256 equals the lock-checksum
  entry.
- **Realised copy kin per copy reference** (mean of member means):
  - COPY_C 0.777 (q05–q95 0.748–0.802);
  - COPY_CELLRATE 0.780;
  - COPY_C_START 0.727;
  - against the authors' targets 0.840, and the generator members' own aligned copies 0.834–0.837.
- **Effect on the decision.** The plants' copies are less alike than the authors', which lowers COPY_C and makes "B
  below" harder to reach. The shortfall is conservative for GLYPH-LEVEL. The section 8 vocabulary limit ("about 0.77
  against 0.84") is confirmed by the run's 0.777.
- **Copies placed:** COPY_C median 117 [103, 133], mean 117.2; COPY_C_START 117; COPY_CELLRATE 80.
- **Disposition:** quote 0.777 in the reading (finding 3) and the three values in the methods.

**11. Which B value to quote. NOTE.**
- The placements use B's placement-reference excess (1,000 draws): −0.0004, z −0.03.
- B's own test uses the record (5,000 draws): −0.0002, z −0.02, p2 0.997.
- I re-placed every primary and copy reference on the record excess. The labels and the reading are identical.
- **Disposition:** state both values, each with its role.

**12. Bookkeeping details. NOTE.**
- **Stale docstring.** `lsq814.py`'s module docstring still describes the v1 plants (GLYPH as base; COPY_L, COPY_LT,
  COPY_LT_HALF) and not NOCOPY / COPY_C / COPY_CELLRATE / COPY_C_START. The code (`PLANTS`, `PLANT_SPECS`) is v2. The
  file is checksum-locked, so do not edit it; note it in the write-up.
- **Runtime.** Section 6 gives the rule check's runtime as 202 s. The committed `cal814_log.txt` (the v3 re-run) says
  192 s. The rows are identical (finding 1), so only the runtime differs. Note it.
- **This check's files.** `scripts/audit/lean814_results_check.py` sits in a folder that `run814.input_files()`
  globs. Any future call of its provenance step would list it as new. This is harmless, because the run is never
  repeated. The write-up should say the file was added after the run.
- **Disposition:** note all three in the write-up's audit record.

**13. Process note on this check. NOTE.**
- The lean-expert brief says not to read files. This task could not be done without the phase's own files, so I read
  only those listed under Scope, and no interpretive layer.
- I did not run `run814.py` in any mode, ran no null or plant, and passed no argument to any phase script.
- Importing `lsq814` for the composition recomputation changed no tracked file: `git status` shows only this check's
  three new files.

---

## Registry (rigor and tier only)

**Recommendation.**
- **New row.** Register PHASE_814 as one new Tier-2 row (a measurement), entered with the pending PHASE_811, PHASE_812
  and PHASE_813 rows.
- **Cross-references** on PHASE_811's and PHASE_813's rows (the paired sentence), and on C2102 and C2077, as section 7
  pre-registers.
- **Tier 0.** No change to the Tier-0 sentence or its basis.

**Why a row.**
- The result is pre-registered and locked, and it ran at the tag commit with clean checksums.
- The rule was checked on B-derived plants with expectations written first; G1–G3 passed.
- The primary placements are not borderline (findings 3, 11).
- It relates no feature to a referent, so it is not echo-class as a measurement. Its pre-written implication concerns
  a generation hypothesis (copying of the start above), and only the pre-written wording may be registered. Any
  extension needs the human.

**Why only Tier 2, with scope.**
- The references are plants in B's vocabulary, not a generator.
- The copy count is a design parameter (the copier's count; a share mapping would give about 228).
- The call was not blind in direction, and the reading was anticipated.
- The bound covers only copy counts above about 40–80 at the copier's kin (operating characteristics).

### Proposed new row (Tier 2)

> **On Currier B's interior start pairs with different first glyphs, the first words are no more alike beneath their
> first glyph than in a no-copy version of B with B's own link, words and paragraphs, and less alike than with copies
> of the start above at the authors' copier's count (PHASE_814; measurement; pre-registered, locked at
> phase814-lock; rule checked on B-derived plants, gates G1–G3 passed; not blind in direction (C2102); the reading
> GLYPH-LEVEL was anticipated).**
>
> **Population and statistic.** H skeleton, P placement, paragraphs of 7 or more lines, interior lines 4..n−1 (82
> paragraphs; 435 lag-1 and 314 lag-2 pairs whose first glyphs differ). Likeness is PHASE_787's kin: 1 − edit
> distance / longer length on glyph units, with one leading unit ignorable. KOFF is mean kin at lag 1 minus lag 2. The
> null X exchanges the first words of lines 2..n among lines with the same first glyph, so the start-glyph sequence,
> and with it PHASE_811's link, is held fixed.
>
> **B.** KOFF excess −0.0002 (z −0.02, p2 0.997; 5,000 draws): NOT DETECTED.
>
> **References.**
> - No-copy reference: B with its interior first words permuted within glyph among the interior lines, an exact
>   randomization test. B in band (−0.0004 against members' median −0.0016 [q05 −0.024, q95 +0.023]).
> - Copy reference: the no-copy version with each such pair made a copy of the start above with probability 117.15 /
>   435 = 0.269, the changed-glyph aligned-copy count of Timm & Schinner's released generator at its aligned stress
>   setting (PHASE_813). Copy kin is drawn toward the generator's distribution (realised mean 0.777 against 0.840).
>   B below all 1,000 members (median +0.082 [+0.057, +0.103]).
> - The same reading with copies drawn from B's line-start types (realised kin 0.727), and on lag 1 alone (K1OFF). The
>   last-word guard did not fire (z −0.77).
>
> **Bound (rule check).** Copies on 80 pairs read GLYPH-LEVEL in 0.045 of worlds, on 40 in 0.620, on 22 in 0.915;
> copies at the copier's count with kin 0.60 in 0.090.
>
> **Secondary.** The released generator with the start above offered at every line start: B below all 1,000 members
> (ts_align100), and all but one at p 0.50. At p 0.25 and in the released settings, B is in band.
>
> **Scope.**
> - Not covered: fewer copies, heavier rewriting, copies from other words of the line above or from further up, and
>   copies that coin words B does not use.
> - H interior lines only.
> - The references are plants in B's vocabulary. No copying rate is estimated, and no generator is excluded.
> - C2077 is not re-tested.
> - On first glyphs (G2/ASYM) B's link does not separate B from aligned copying (PHASE_813), and that implication
>   stands.
> - This is a measurement of likeness beneath the first glyph. It is not evidence about what produced B, and supports
>   no message, plan or operational reading.

### Cross-reference on PHASE_811's and PHASE_813's rows (when registered)

> [PHASE_814 (C2xxx): On first glyphs (G2/ASYM) B's link does not separate B from aligned copying (PHASE_813). On the
> words beneath the first glyph, B's interior start pairs lack the likeness that copies of the start above leave at
> the authors' copier's count and kin (117 of 435 pairs; realised kin 0.777; B below all 1,000 plant members). Fewer
> copies, heavier rewriting and other copy sources are not covered. PHASE_813's fired implication stands as written
> for G2 and ASYM.]

### Note on C2102

> [PHASE_814 (C2xxx): on H interior lines, the statistic of this row's form (KALL) has excess +0.012 (z +0.8, not
> significant). On pairs with different first glyphs (KOFF) it is −0.0004. The transcription, lines and pairs differ;
> this is not a re-test of this row.]

### Note on C2077

> [PHASE_814 (C2xxx): at line starts only, B's interior first words are less alike beneath the first glyph than
> plants with copies of the start above at the released generator's aligned-copy count (B below all 1,000). It
> re-tests neither K2 nor K4, and adds no kill to this row.]

### The registry must NOT say

- That copying, copy-and-modify generation, aligned copying or Timm & Schinner's method is excluded, ruled out or
  "effectively excluded".
- That B's link "is glyph-level" or "is made at the glyph level" as a mechanism.
- That PHASE_814 reverses or overrides PHASE_813's implication.
- Any copy count, share or rate for B. Nothing may be said beyond "fewer copies are not excluded".
- That 40 copies, or kin-0.60 copies, are excluded (finding 4).
- That ts_align50 is excluded, or that B lies beyond every ts_align50 member on KOFF.
- That C2102 is not replicated, or where its likeness lies.
- That the guard shows no drift.
- Q2 as evidence.
- That this phase supports the Tier-0 negative clause.
- Any mechanism, message or operational reading.

### Tier 0 (the user's decision)

- **The clause in question.** "Currier B is not reproduced by copy-and-modify generation" rests on C2077 (K2
  copy-explainability, K4 e-depth lag 1).
- **The pre-registration** puts any bearing of this phase on that clause to the user. The design audit (D14) and the
  confirmation pass (E10) recommend that no reading of this phase alone join its basis.
- **The result does not change that recommendation.**
  - B's value sits at the no-copy centre, far from the threshold.
  - The licensed statement is still bounded by the rule's operating characteristics (copies above about 40–80 at the
    copier's kin), in plants, not by B's observed value (finding 4).
  - The references are plants, not a generator. The copy count is a design parameter, and the call was not blind in
    direction.
- **Lean recommendation.**
  - Leave the Tier-0 sentence and its basis unchanged.
  - Add the C2077 cross-reference above.
  - Do not cite PHASE_814 in support of the negative clause in any document unless the user decides otherwise.
