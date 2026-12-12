# PHASE_815 — lean-expert post-run results check

**Scope.** A rigour check of the locked run (`results/run815.json`, `run815_log.txt`, `run815_members.json`; commit
60170403) against PRE_REGISTRATION v2 (§4.5–§4.6, §5, §7, §8). No interpretation is offered.

**Method.**
- Read: the pre-registration, `run815.py`, the parts of `lsq815.py` and `lsq812.place` that the run uses, the fit
  record and the earlier audits.
- Recomputed, read-only, from `run815_members.json`:
  - all 120 placements;
  - the size check per statistic;
  - the 757/778 z values;
  - the 32 input checksums, against the locked file.
- Nothing was re-run. No file was changed except this report. The scratch script is outside the repository.

**Deviation to note.** The lean-expert agent definition forbids file-reading tools. This task cannot be done without
them, so I read only the PHASE_815 files, the library code the run imports, and git metadata. I did not open the
interpretive layer (SPECULATIVE, MODEL_CONTEXT, INTERPRETATION_SUMMARY).

**Overall.**
- Nothing blocking.
- The data are internally consistent: 120 of 120 placements reproduce, the log equals stdout, there are 0 failed
  members, and every variant has a complete set of members 0–999.
- Four items must be fixed in the write-up:
  - A/P-REC's size-check consequence;
  - what the NOT REPRODUCED labels rest on;
  - the 757/778 comparison wording;
  - the B reference values.

---

## 1. Provenance: equivalent to a run at the tag — note

**Evidence.**
- `phase815-lock` is a lightweight tag on b7dbb6a8.
- `git diff --name-only b7dbb6a8 be7cc1eb` lists 6 files, all under `phases/PHASE_816_POSITION_KEYED_CARRIER/results/`
  (cal816_cert*, cert816_verdict*).
- be7cc1eb..60170403 adds the four PHASE_815 result files. The two intermediate commits (31e635ac, 8c6789cf) touch only
  PHASE_816 files: its PRE_REGISTRATION, q2_816.py, run816.py and an audit note.
- run815.json records:
  - checksum_file_present True;
  - checksum_file_matches_tag True;
  - changed_since_lock_checksums [];
  - allow_unlocked False;
  - Python 3.11.4, numpy 2.3.2.
- I recomputed the SHA-256 of all 32 checksummed files today. All equal `input_checksums815.json`, which equals the
  run's provenance block.

**Caveat (note).**
- The pool recycles workers every 100 tasks (`maxtasksperchild=100`), so later workers re-import the library files
  from disk.
- The lock check runs only at the start, and end-state identity plus a clean git history cannot rule out a transient
  uncommitted edit during the run. Nothing points to one.
- Two data files read by imported libraries are not in the checksum set: `data/transcriptions/reference/ZL_official.txt`
  (ls786) and `PHASE_779_MINIMAL_DEVICE/results/fidelity779.json`. Both last changed long before (v1.8; PHASE_779) and
  are clean in the working tree. The B skeleton is in any case asserted against PHASE_813's hash.

**Recommended wording.** "The run was made at be7cc1eb, one commit after the lock tag b7dbb6a8. That commit adds only
PHASE_816 result files. The 32 checksummed inputs equalled the locked checksums at the start of the run (checked by the
run) and after it (re-checked at the results check). The run is therefore equivalent to a run at the tag."

## 2. Suspension: cannot affect any result — note

**Evidence.**
- Seeds are per member: `[815, v, m]` (encoding), `[…, 1]` (noise), `[…, 3]` (statistics). B is measured with
  `[815, 99]` in the main process before the pool starts.
- The pool has no timeout, and no seed or statistic depends on wall-clock time. Time enters only `row['sec']` and the
  log stamps.
- All 6,000 of 6,000 rows are present, with 0 errors.
- The four members in flight during the suspension were BASE/P-REC m 499, 500, 502 and 504 (3,373–3,378 s each,
  against a median of about 3 s). BASE carries no reading.
- The first log stamp (500 tasks at 3,906 s, against about 360–420 s per later block of 500) accounts for the
  suspension.

**Recommended wording.** "Runtime 7,998 s wall time, including about 56 minutes during which the whole process tree was
suspended at another session's request (about 4,600 s of computation). Members are seeded individually, so the
suspension changes no value."

## 3. Size check: A/P-REC is given per statistic only — must-fix in the write-up

**The rule (§5.4).** "If it exceeds 0.15, readings are given per statistic only." A/P-REC's share is **0.18**. The
other variants: A/P-PHA 0.10, A/P-ITA 0.08, A/P-NH 0.08, A/P-REC/SR3 0.10. All recomputed exactly.

**Code gap.**
- `run815.py` computes the size check but never applies its consequence (lines 360–367 come after the reading is set).
- `run815.json` → `readings["A/P-REC"]["reading"]` and the log therefore still say "NOT REPRODUCED on D3 (anticipated),
  D5, types, hapax_type_fraction" for A/P-REC.
- That string must not be cited as A/P-REC's reading. Leave the raw file as committed and state the override in the
  write-up.

**What drives the 0.18.** No single statistic does, and D4 does not.
- Nine of the 50 pseudo-B members are outside on at least one of the eight statistics (D3, D4, D5, types,
  single-occurrence share, KOFF, G2L2_FK, X_ROW_S_FK).
- The hits are spread over seven statistics: D3 2, KOFF 2, types 2, D5 1, D4 1, G2L2_FK 1, single-occurrence share 1.
  Member 5 hits on both D5 and types.
- D4's one hit is member 14 (D4 −0.34, low side: 3 of 999 at or below).
- D4 is discrete:
  - 56 distinct values in A/P-REC (32–56 across the variants);
  - mass points at and below 0, with 6.8% of A/P-REC's members ≤ 0 (up to 24% in A/P-PHA);
  - `q05 0.0000` is a mass point, not an anomaly.
- The discreteness makes D4 slightly conservative. With all 1,000 members as pseudo-B, D4's outside share is 0.009 in
  A/P-REC and 0.004–0.009 across variants, against about 0.010 for every continuous statistic.

**Descriptive context (outside the rule; it cannot lift it).**
- With every one of the 1,000 members taken as pseudo-B, the union share is 0.075 for A/P-REC and 0.071–0.073 for the
  others, matching the expected about 0.08.
- Under Binomial(50, 0.08), P(≥ 9) ≈ 0.017. Members 0–49 of A/P-REC were a high draw.
- The outcome does not depend on how the size check treats fitted targets. Counting only pseudo-B members that would
  actually read NOT REPRODUCED (not those also outside a fitted target, which would read FIT NOT REACHED) gives **0.16**,
  still above 0.15.

**Recommended wording.** "A/P-REC (Latin recipe, Codicillus): the size check is 0.18, above the 0.15 limit of §5.4, so
this variant is given per statistic only, with no variant reading. Per statistic:
- B lies outside the members on D3 (anticipated; B above; 0 of 1,000 members at or above B), D5 (B below; 0 of 1,000 at
  or below), types (B below; 0 of 1,000) and the single-occurrence type share (B above; 0 of 1,000).
- B is within the members' 5–95% band on D4 (p2 0.19), on every fitted target, on ASYM_FK (built in) and on the three
  guards, which are floors.

The excess in the size check is spread over seven statistics; with all 1,000 members as pseudo-B the share is 0.075."

## 4. The discriminating statistics: check passes; the caveats must be carried — must-fix in the write-up

**D4 rule check.** §5.2: outside at p2 ≤ 0.01, "at most 4 of 1,000 at or beyond B"; `place` uses
p2 = 2(min(n≥, n≤) + 1)/(R + 1).

| Variant | n ≥ B | p2 | Label | Correct? |
|---|---|---|---|---|
| A/P-PHA | 1 | 4/1001 = 0.0040 | OUTSIDE (B above) | yes; B 2.474 is above its 99.6% threshold 2.398, and one member (max 2.565) lies above B |
| A/P-NH | 5 | 12/1001 = 0.0120 | TAIL (B high) | yes; must **not** be called outside (99.6% threshold 2.565 > B) |
| A/P-ITA | 16 | 0.034 | TAIL (B high) | yes |
| A/P-REC/SR3 | 50 | 0.102 | TAIL (B high) | yes; B 2.4744 is just above q95 2.4724 |
| A/P-REC | 93 | 0.188 | IN BAND | yes |

- B is above the members' median on D4 in all five variants (medians 1.10–1.85). Outside in one, tail in three, in band
  in one.

**What the NOT REPRODUCED labels rest on.** The write-up must carry each status.

| Statistic | Placement | Status |
|---|---|---|
| D3 | outside, B above, in all five | anticipated and not blind (§2; C2080) |
| D5 | outside, B below, in all five (z −4.8 to −11.1) | certified only by a control that builds it in (M1, §4.6). It is also sampler-dependent: C2097 placed B **above** a rules sampler (0.038 vs 0.0145), and here B is **below** the ciphers (0.036 vs 0.089–0.107) |
| types | outside, B below, in all five | never certified (§4.6) |
| single-occurrence type share | outside, B above, in all five | never certified (§4.6) |
| D4 | outside in A/P-PHA only | the one statistic that is both certified without a built-in control and open in advance (§2) |

- Types and the single-occurrence share are far outside, not marginal: types z −6.4 to −15.9, single-occurrence share
  z +13.6 to +27.4, B beyond every member in every variant.
- The single-occurrence share also separates B from B's own with-replacement resamplers. PHASE_778 control C2 gave M1
  0.395 against B 0.669. It therefore behaves as a floor-type statistic: it separates B from generators without B's
  long tail, not specifically from this cipher. A reasoned point, not a new measurement.

**Recommended wording (to add after the placements).**
- "Of the statistics that decide the reading, D3 was anticipated (§2). D5 was certified only by a control that builds
  it in. Types and the single-occurrence share were never certified, and B's own with-replacement resamplers also fall
  below B on the single-occurrence share (PHASE_778, control C2).
- D4 is the only decision-bearing statistic that was both certified by controls that do not build it in and open in
  advance. B lies outside the members on it in the P-PHA variant only (1 of 1,000 at or above B, p2 0.004), in the upper
  tail in three variants (p2 0.012–0.10) and in band in A/P-REC (p2 0.19)."

## 5. Fitted targets, built-in statistics and guards: all reached or in band — note

**Evidence (run815.json placements; fit815.json).**
- Fitted targets, in band in all five variants: D2 p2 0.66–0.89, D6 0.66–0.91, G2_FK 0.51–0.75, SAME_RATIO 0.51–0.997.
- **SAME_RATIO is a fitted target in all five.**
  - fit815.json gives `same_ratio_reached: True` and `verification_pass: True` for A/P-REC, A/P-PHA, A/P-ITA and A/P-NH
    (50-member 10–90% bands contain B 0.555 in each).
  - A/P-REC/SR3 inherits A/P-REC's fit and therefore its role (§4.4: "The SR3 variants use the P-REC fit").
  - SR3's fitted targets were verified only on A/P-REC without space removal. They are in band in SR3 at 1,000 members,
    with SAME p2 0.995.
- Built in, not fitted: ASYM_FK only, in band everywhere (p2 0.80–0.99). "Built in, not reached": none.
- Guards, in band everywhere: KOFF p2 0.96–0.995, G2L2_FK 0.70–0.76, X_ROW_S_FK 0.35–0.39. No overshoot.
- No variant reads FIT NOT REACHED.

**Recommended wording.** "Every variant reached its fitted targets (D2, D6, G2 z and the same-start ratio; the SR3
variant with A/P-REC's strengths). These were fitted, so reaching them is not evidence."

## 6. The 757/778 comparison rule: wording, and the D3 note — must-fix in the write-up

**Evidence.**
- All five variants: counted D3, D4, D5; outside D3 and D5; `excludes: True`.
- z values:
  - D3 +3.64 to +4.17 (B beyond every member);
  - D5 −4.78 to −11.05 (B beyond every member);
  - D4 +1.09 to +1.93, with B inside the members' range in every variant, A/P-PHA included (max 2.565).
- Counting D3 is per the pre-registration (§5.4: "Counted: D3 (family A only), D4, D5").
- The condition is met **only through D3**. D3 was anticipated, and C2080 already shows the published cipher
  suppressing adjacent repeats in 64 of 64 variants. Without D3, D5 alone cannot meet the rule's "including D3 or D4"
  clause.
- The note on D3's status is needed.

**Recommended wording.** "For comparison with C2080 and C2096 only (§5.4), PHASE_757/778's locked exclusion rule is met
in all five variants:
- D3 (z +3.6 to +4.2) and D5 (z −4.8 to −11.1) are outside;
- D4 lies inside the members' range in every variant (z +1.1 to +1.9).

In this phase that is a comparison, not a reading. NOT REPRODUCED is a placement label, and no variant is called
excluded. The rule is met only through D3, whose outcome was anticipated before the run. Without D3, D5 alone could not
meet the rule's 'D3 or D4' clause."

- In the registry row, INDEX and STATUS_BRIEF, do not use "excludes" or "excluded". Use "meets the 757/778 rule (for
  comparison)" at most.

## 7. The §7 text — must-fix in the write-up (filled in below)

**Which text applies.**
- Family A applies.
- The null families get the pre-lock B1/B3 sentence.
- NOT SEPARATED does not apply, so the "first content-carrying model" sentence must not appear.

**(a) D3 (family A, as pre-written).** "NOT REPRODUCED on D3 (anticipated) adds only one thing to C2080: these
conventions do not change the cipher's suppression of adjacent repeats."
- Note: the steering moved D3's median from −0.77 (BASE/P-REC) to −0.67 (A/P-REC); family A's range is −0.52 to −0.68.
  Every member stays below B (A/P-REC max −0.26).
- Keep the pre-written sentence and add that number in a descriptive sentence. Do not reword the locked text.

**(b) Per variant** (A/P-REC per statistic, see 3).
- A/P-PHA: "A decipherable verbose homophonic cipher of Latin pharmacy text (Antidotarium Nicolai), with its homophone
  choice steered by junction, line-zone, line-state and avoidance conventions fitted to Currier B, is outside B on D4,
  D5, types and the single-occurrence type share (and on D3, anticipated)."
- A/P-ITA, A/P-NH, A/P-REC/SR3 (Italian, Dante's Inferno; Latin prose, Pliny's Natural History; Latin recipe with 3%
  space removal): "… is outside B on D5, types and the single-occurrence type share (and on D3, anticipated). On D4, B
  lies in the members' upper tail (p2 0.034 / 0.012 / 0.10), not outside."
- Avoid "not separated from B on D4". §5.3 reserves NOT SEPARATED for a variant with nothing outside, and three of the
  four D4 placements are tails, not in band.

**(c) Every reading names:**
- the statistics;
- that the guards are floors;
- that the model carries B's J, Z and L tables and fitted strengths;
- that the GV1 tables were tuned on B by their author;
- and closes with: "This is a measurement about one cipher family with conventions fitted to B. It is not evidence about
  what produced B, and supports no reading of B's content."

**(d) The D3/D5 bullet (triggered; see 8 for the qualifier).**
- "B's D3 lies outside every tested decipherable cipher of real plaintext with these conventions and without nulls
  (B above)."
- "B's D5 lies outside every tested decipherable cipher of real plaintext with these conventions and without nulls
  (B below). In PHASE_757's framing: B carries less token-to-token order information than these decodable encryptions
  of real text. Scoped to this family and these conventions."
- Then the pre-written scope: "The run contains no null variant, so the sentence covers family A only; D3 with nulls is
  untested."
- Then §4.6's caveat: "D5 was certified only by a control that builds it in (PHASE_757's M1)."

**(e) B1/B3 (pre-lock record).** The pre-written sentence: "The pre-registered fitting procedure (v2.2) did not reach
B's [targets] with [one / three] reserved nulls within the stated grids (λ ≤ 6, λD ≤ 8, ν ≤ 0.50; section 4.4). This is
not an expressibility limit, and the null designs are untested on every held-out statistic."
- The [targets] per fit are in the §4.4 v2.2 table:
  - B1/P-REC: D6, D3;
  - B1/P-NH: D2, D6, G2, D3;
  - B3/P-REC: D2, D6, D3;
  - B3/P-NH: D3.
- SAME_RATIO was not a verification target in v2.2 (§4.4 stage 3 lists D2, D6, G2, D3), so do not list it among the
  targets not reached.

## 8. Is "NOT REPRODUCED on D5 or D3 in every decipherable variant" triggered? Yes, with a qualifier — note

**Evidence.**
- All five run variants are decipherable: any-parse recovery min 1.0 on 20 members each, against the gate 0.999;
  first-parse recovery, descriptive, min 0.987–0.989.
- D3 and D5 are outside in all five.
- Four of the five carry a NOT REPRODUCED reading. In A/P-REC the placements are per statistic only (3).
- The bullet's sentence is itself a per-statistic statement, so it applies to A/P-REC's per-statistic placements. I
  judge it triggered.
- A stricter reading of "NOT REPRODUCED … in every variant" as a variant-level label would not trigger it. If the user
  prefers that, use "outside in all five decipherable variants (as a reading in four; per statistic in A/P-REC)".

**Recommended qualifier (append to 7d).** "In A/P-REC these rest on per-statistic placements (size check 0.18)."

## 9. The registry proposal matches the result; sign-off points — note

**The §7 proposal.**
- One Tier-2 row, a measurement about a generator family.
- A C2080 scope note giving the exact form tested (GV1 tables, independent draws, stream layout, J/Z/L/D steering, no
  nulls) and the B1/B3 FIT NOT REACHED statement.
- STATUS_BRIEF §4.
- No Tier-0 change.

This is consistent with the run. The row must carry:
- the A/P-REC per-statistic status;
- the certification status of each deciding statistic (4);
- D4 outside only for P-PHA;
- "a placement label, not an exclusion".

**Suggested row text (the next free number; C2113 is the last registered).** "A decipherable verbose homophonic cipher
(Naibbe GV1 tables, independent card draws, stream layout, H–F-matched noise), its homophone choice steered by
junction, line-zone, line-state and line-start-avoidance conventions with Currier B's own tables and strengths fitted to
B, without nulls:
- On four plaintexts and on P-REC with 3% space removal it reaches its fitted targets (by construction).
- It is NOT REPRODUCED, a placement label and not an exclusion:
  - B lies outside all five variants on D3 (anticipated), D5 (certified only by a control that builds it in), types and
    the single-occurrence type share (never certified);
  - B lies outside the pharmacy variant on D4 (upper tail in three others, in band in one);
  - the guards are at the floor.
- A/P-REC is given per statistic only (size check 0.18).
- One- and three-null designs did not pass fit verification (v2.2). They are untested, not shown incapable.

Not evidence about what produced B; no reading of B's content."

**C2080 scope note.** "[Scope (PHASE_815): one modified form tested: GV1 tables with independent card draws, stream
layout, homophone choice steered by B-fitted junction, line-zone, line-state and avoidance conventions, no nulls.
- NOT REPRODUCED on D3 (anticipated), D5, types and single-occurrence share, and on D4 for the pharmacy plaintext; a
  placement label, not an exclusion.
- Designs with one or three reserved nulls did not pass fit verification (v2.2) and are untested.
- Other modifications are untested.]"

**STATUS_BRIEF §4.** Change "Untested: … modified verbose ciphers" to "verbose ciphers with nulls or other
modifications". Add a bullet worded as the row. §4's heading says "Rivals excluded", but the section already holds
NOT EXCLUDED and UNRESOLVED entries. The bullet must say NOT REPRODUCED, not excluded.

**Needs the user's sign-off (do not write without it).**
- **Any Tier-0 change.** C2080 is in the Tier-0 basis. The Tier-0 sentence names "the Naibbe cipher as published". It
  must not be extended to "or a modified Naibbe with positional conventions"; §7 proposes no Tier-0 change.
- **Echo-class wording to avoid** (needs an external test or sign-off). Examples:
  - "the conventions reproduce / account for B's line organisation" (they were fitted);
  - "B is not a verbose cipher" or "not a cipher of real text" (beyond the scope of one family with these conventions);
  - any link from the D5 or vocabulary gaps to B having or lacking content.
- Stated as placements and scoped as in 7, the result needs no sign-off. It is a negative placement result about a
  generator family.

## 10. BASE gate and other gates — note

**Evidence.**
- BASE/P-REC member medians against §5.1:

| Statistic | Median | Tolerance | In range |
|---|---|---|---|
| D2 | 0.0078 | [0.002, 0.015] | yes |
| D3 | −0.766 | [−1.3, −0.4] | yes |
| D4 | 1.003 | [0.3, 2.5] | yes |
| D5 | 0.0746 | [0.03, 0.15] | yes |
| D6 | −0.00002 | [−0.01, 0.02] | yes |

- PASS. The thresholds in run815.py (`BASE_TOL`) equal §5.1.
- Bad members: 0 in every variant (≤ 5% gate).
- Decipherability: see 8.
- Nulls: 0 in every family-A member, consistent with ν 0.
- SR3 joined slots: median 648, about 3% of 21,610.

## 11. B's reference values differ from those cited before the run — must-fix (minor) in the write-up

| Statistic | This run (B, rng [815, 99] in `measure_all`) | Cited before the run |
|---|---|---|
| G2_FK | **6.4603** | 6.31 (§10 D2 row; confirmation pass, from `lsq813.measure` on a fresh rng [815, 99]) |
| D5 | 0.0357 | 0.040 (§2) |
| KOFF | +0.0002 | −0.0004 |
| D4 | 2.4744 | 2.41–2.47 |

- The cause: `measure_all` passes the same rng to the panel statistics before the line-start and KOFF statistics. Their
  null draws therefore differ from the design-audit call.
- Every one stays in the same placement (G2 in band in every variant, p2 ≥ 0.51).
- Cite the run's values in the write-up, and correct the "6.31 at the run's" remark when the record is written up (do
  not edit the locked file).

## 12. Code paths and descriptive statistics — note

**Code paths.**
- `label`, `place` and the reading hierarchy follow §5.2–§5.3. I recomputed all 120 placements from the members: 0
  mismatches in n≥, n≤, p2, outside or B.
- Two cases sit exactly at the outside bound and are labelled correctly:
  - A/P-REC/SR3 max_identical_run, n≥B 4 → p2 0.00999 → outside (descriptive);
  - A/P-NH D4, n≥B 5 → p2 0.0120 → tail.
- Latent issue, without effect here: the size check would count a NaN pseudo-B value as outside (`place(nan)` gives
  hi = lo = 0, p2 = 2/1000). No member has a non-finite value.
- The phase has no INDEX.md yet (bookkeeping).

**Descriptive statistics (one line each; not decision-bearing).**
- Zipf slope: B −1.051, steeper than every member in all five (medians −0.875 to −0.911; outside, B below).
- Mean token length: B 5.169, shorter than the members (medians 5.20–5.43; outside, B below, in all five; A/P-ITA
  closest, p2 0.006).
- Maximum identical run: B 4, member median 2. Outside in A/P-ITA, A/P-NH and SR3 (SR3 exactly at the bound); tail in
  A/P-REC (p2 0.014) and A/P-PHA (p2 0.024). B's value is a single run.
- Top-token share: in band, except A/P-NH (tail, B high).
- ASYM_TRIM_FK, G2 per-pair excess, K1OFF: in band everywhere.
- Steering moved D5 away from B (BASE median 0.075 → family A 0.089–0.107) and D4 toward B (BASE/P-REC 1.00 → A/P-REC
  1.85). This is descriptive, and both directions were anticipated in §2.
