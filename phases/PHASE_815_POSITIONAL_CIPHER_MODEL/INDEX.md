# PHASE_815 — Can a decipherable verbose cipher with scribal conventions reproduce Currier B?

**Bookkeeping:** COMPLETE (v7.50, 2026-12-13). Registered as C2119 (Tier 2; family A NOT REPRODUCED, a placement label), with the headline turned to the placement-label direction ("Currier B is NOT REPRODUCED by …"); the registry entry below reads the other way round. C2080 scope note; STATUS_BRIEF §4 bullet added and its Untested entry changed to "verbose ciphers with nulls or other modifications". Tier 0 unchanged. The status lines below are as recorded at the run.

**Status:** RUN (2026-12-12). Written up after a lean-expert results check (`results/audit/lean_results_check.md`,
findings 1–12, all adopted). Bookkeeping awaits the user's word.
- **Lock.** Tag `phase815-lock` (b7dbb6a8): pre-registration v2 with the v2.1 grid extension and the v2.2 null-family
  refit.
  - Before the lock: a lean-expert design audit (D1–D20, five blocking), a confirmation pass, and a re-confirmation
    after v2.2 (nothing blocking). The scrambled smoke R1 passed (483d8f00).
- **Run.** Once, 4 workers, Idle priority; raw results committed before this write-up (60170403).
  - **Commit.** Made at be7cc1eb, one commit after the lock tag. That commit adds only PHASE_816 result files.
  - **Inputs.** The 32 checksummed inputs equalled the locked checksums at the start of the run (checked by the run)
    and after it (re-checked at the results check). The checksum file equals the tagged copy, and the B skeleton
    matched PHASE_813's hash. The run is therefore equivalent to a run at the tag.
  - **Runtime.** 7,998 s wall time. This includes 56 minutes during which the whole process tree was suspended at a
    peer session's request (about 4,600 s of computation). Members are seeded individually, so the suspension changes
    no value. All 6,000 members are present, with 0 errors.
- **Origin.** After PHASE_814 the user asked what fits if Currier B carries coherent information. The family named was
  an encoding in which one unit can be written several ways, with the choice tied to position. Its concrete form, a
  modified verbose or homophonic cipher, was an untested rival (STATUS_BRIEF §4; C2080's scope). The user agreed to build
  one ("go ahead", 2026-12-11).
- **Blindness.** Not blind on most statistics. Anticipated before the run (PRE_REGISTRATION §2): NOT REPRODUCED in
  family A on D3 (B above), on the single-occurrence share (B above) and on D5 (B below). D4 was the main open
  statistic; for types the direction was uncertain.

## Question

The Naibbe cipher (Greshko 2025; GV1 tables) is a decipherable verbose homophonic substitution cipher of real
plaintext. As published it is excluded (C2080). In such a cipher the encoder chooses freely among the homophones of each
chunk, and every choice decodes to the same letters.

Here the choice is steered by four scribal conventions, each a ratio taken from Currier B and raised to a fitted
strength:
- **J:** the first glyph suits the last glyph of the word before;
- **Z:** the first and last glyphs suit the line zone;
- **L:** a line's first glyph suits the first glyph of the line above;
- **D:** a line's first glyph avoids the first glyph of the line above.

Does any decipherable variant whose fitted targets are reached reproduce B on the statistics the conventions were not
built to produce?

## Design (PRE_REGISTRATION §3–§6)

- **Plaintexts.** PHASE_757's four:
  - P-REC (Latin recipe, Codicillus);
  - P-PHA (Latin pharmacy, Antidotarium Nicolai);
  - P-ITA (Italian, Dante's Inferno);
  - P-NH (Latin prose, Pliny's Natural History).

  Every member carries PHASE_757's H–F-matched transcription noise.
- **Cipher.** The published GV1 tables, with independent card draws and the stream layout poured into B's H-track
  skeleton (21,610 certain slots).
- **Fitting (pre-lock).** λJ on D2, λZ on D6, λL on PHASE_811's G2 z, λD on the same-start ratio. Verification on 50
  fresh members: B inside the members' 10–90% band on every fitted target.
  - Family A (no nulls): PASS on all four plaintexts, the same-start ratio included.
  - The null families B1 (one reserved null) and B3 (three) did not pass under v2.2, the final procedure: **FIT NOT
    REACHED, not run**.
- **Variants run** (1,000 members each):
  - BASE/P-REC (no steering; pipeline check only);
  - A/P-REC, A/P-PHA, A/P-ITA, A/P-NH;
  - A/P-REC/SR3 (A/P-REC's strengths, 3% space removal).
- **Roles of the statistics:**

  | Role | Statistics |
  |---|---|
  | fitted targets | D2, D6, G2 z, same-start ratio |
  | built in, not fitted | ASYM |
  | discriminating, held out | D3 (anticipated), D4, D5, types, single-occurrence type share |
  | guards (floors for this model class) | KOFF, G2L2, X_ROW_S |

- **Placement.** PHASE_812's `place`: outside at p2 ≤ 0.01, in band at 5–95%, otherwise tail.
- **Size check.** Members 0–49 each serve as pseudo-B. If the share that would read NOT REPRODUCED exceeds 0.15, the
  variant gets readings per statistic only.

## Result: NOT REPRODUCED (four variants as a reading; A/P-REC per statistic only)

**Gates.**
- BASE pipeline check PASS. BASE medians: D2 0.0078, D3 −0.77, D4 1.00, D5 0.075, D6 −0.00002, each within §5.1's
  ranges.
- Decipherability: any-parse recovery 1.0 in every variant (gate 0.999); first-parse recovery 0.987–0.989
  (descriptive).
- Bad members: 0 everywhere.

**Fitted targets.** Every variant reached them: D2, D6, G2 z and the same-start ratio, all in band (p2 ≥ 0.51). The SR3
variant uses A/P-REC's strengths. These were fitted, so reaching them is not evidence. ASYM, built in but not fitted, is
in band everywhere (p2 0.80–0.99).

**Guards.** In band everywhere (KOFF p2 0.96–0.995, G2L2 0.70–0.76, X_ROW_S 0.35–0.39), with no overshoot. They are floors
for this model class, since B and the model are both near null on them.

**The discriminating statistics** (B's values: D3 +0.015, D4 2.474, D5 0.036, types 4,640, single-occurrence share
0.669; each cell gives the members' median and the label):

| Variant | Size check | D3 | D4 | D5 | Types | Single-occurrence share | Reading |
|---|---|---|---|---|---|---|---|
| A/P-REC | **0.18** | −0.67 outside | 1.85 in band (p2 0.19) | 0.107 outside | 5,003 outside | 0.533 outside | **per statistic only** (size check above 0.15) |
| A/P-PHA | 0.10 | −0.66 outside | 1.10 **outside** (1 of 1,000 at or above B; p2 0.004) | 0.092 outside | 5,109 outside | 0.526 outside | NOT REPRODUCED on D3 (anticipated), D4, D5, types, single-occurrence share |
| A/P-ITA | 0.08 | −0.52 outside | 1.51 tail (p2 0.034) | 0.106 outside | 4,959 outside | 0.507 outside | NOT REPRODUCED on D3 (anticipated), D5, types, single-occurrence share |
| A/P-NH | 0.08 | −0.67 outside | 1.35 tail (p2 0.012) | 0.090 outside | 5,111 outside | 0.530 outside | NOT REPRODUCED on D3 (anticipated), D5, types, single-occurrence share |
| A/P-REC/SR3 | 0.10 | −0.68 outside | 1.61 tail (p2 0.10) | 0.097 outside | 5,556 outside | 0.589 outside | NOT REPRODUCED on D3 (anticipated), D5, types, single-occurrence share |

Every "outside" in the D3, D5, types and single-occurrence columns has B beyond all 1,000 members (p2 0.002):
- B above on D3 and the single-occurrence share;
- B below on D5 and types.

**A/P-REC.** A/P-REC's size check is 0.18, above the 0.15 limit of §5.4, so this variant gets placements per statistic
and no variant reading.
- B lies outside the members on D3 (anticipated; B above; 0 of 1,000 members at or above B), D5 (B below; 0 of 1,000 at
  or below), types (B below; 0 of 1,000) and the single-occurrence type share (B above; 0 of 1,000).
- B is within the members' 5–95% band on D4 (p2 0.19), on every fitted target, on ASYM (built in) and on the three
  guards.
- The excess in the size check is spread over seven statistics, and D4 accounts for one hit. With all 1,000 members
  as pseudo-B the share is 0.075, so members 0–49 were a high draw (P ≈ 0.017 under the expected 0.08). The
  pre-registered rule still applies.
- **Code gap.** `run815.py` computes the size check but does not apply its consequence. Its JSON and log therefore
  still carry a NOT REPRODUCED string for A/P-REC, which is not A/P-REC's reading. The raw files stay as committed.

**What the labels rest on** (results check, finding 4):
- D3's outcome was anticipated (§2). The steering moved D3's median from −0.77 (BASE/P-REC) to −0.67 (A/P-REC), and
  family A spans −0.52 to −0.68. Every member stays below B (A/P-REC's maximum −0.26).
- D5 was certified only by a control that builds it in (PHASE_757's M1).
- Types and the single-occurrence share were never certified. B's own with-replacement resamplers also fall below B on
  the single-occurrence share (PHASE_778, control C2). That share therefore separates B from generators without B's
  long tail, not specifically from this cipher.
- D4 is the only decision-bearing statistic that was both certified by controls that do not build it in and open in
  advance. B lies outside the members on it in the P-PHA variant only (1 of 1,000 at or above B, p2 0.004). It is in the
  upper tail in three variants (p2 0.012–0.10) and in band in A/P-REC (p2 0.19). B is above the members' median in all
  five.

### Pre-written readings (PRE_REGISTRATION §7)

**Scope of every reading.**
- The guards are floors for this model class.
- The model carries B's J, Z and L tables and fitted strengths.
- The GV1 tables were tuned on B by their author.

**Adjacent repetition (D3), family A.** "NOT REPRODUCED on D3 (anticipated) adds only one thing to C2080: these
conventions do not change the cipher's suppression of adjacent repeats."

**Per variant.**
- **A/P-PHA:** "A decipherable verbose homophonic cipher of Latin pharmacy text (Antidotarium Nicolai), with its
  homophone choice steered by junction, line-zone, line-state and avoidance conventions fitted to Currier B, is outside
  B on D4, D5, types and the single-occurrence type share (and on D3, anticipated)."
- **A/P-ITA, A/P-NH, A/P-REC/SR3:** "A decipherable verbose homophonic cipher of [Italian (Dante's Inferno) / Latin prose
  (Pliny's Natural History) / Latin recipe text with 3% space removal], with its homophone choice steered by junction,
  line-zone, line-state and avoidance conventions fitted to Currier B, is outside B on D5, types and the
  single-occurrence type share (and on D3, anticipated). On D4, B lies in the members' upper tail (p2 0.034 / 0.012 /
  0.10), not outside."
- **A/P-REC:** per statistic, as above.

**D3 and D5 in every decipherable variant (triggered).**
- "B's D3 lies outside every tested decipherable cipher of real plaintext with these conventions and without nulls (B
  above)."
- "B's D5 lies outside every tested decipherable cipher of real plaintext with these conventions and without nulls (B
  below). In PHASE_757's framing: B carries less token-to-token order information than these decodable encryptions of
  real text. Scoped to this family and these conventions."
- The run contains no null variant, so these sentences cover family A only; D3 with nulls is untested.
- D5 was certified only by a control that builds it in (PHASE_757's M1).
- In A/P-REC these rest on per-statistic placements (size check 0.18).

**Null families (pre-lock record).** "The pre-registered fitting procedure (v2.2) did not reach B's [targets] with
[one / three] reserved nulls within the stated grids (λ ≤ 6, λD ≤ 8, ν ≤ 0.50; section 4.4). This is not an
expressibility limit, and the null designs are untested on every held-out statistic." Targets not reached, from the
§4.4 v2.2 table:
- B1/P-REC: D6, D3;
- B1/P-NH: D2, D6, G2, D3;
- B3/P-REC: D2, D6, D3;
- B3/P-NH: D3.

The same-start ratio was not a verification target in v2.2.

**Every reading.** "This is a measurement about one cipher family with conventions fitted to B. It is not evidence about
what produced B, and supports no reading of B's content."

### Comparison with PHASE_757/778's exclusion rule (§5.4; a comparison, not a reading)

PHASE_757/778's locked exclusion rule is met in all five variants, reported for comparison with C2080 and C2096 only:
- D3 (z +3.6 to +4.2) and D5 (z −4.8 to −11.1) are outside, with B beyond every member;
- D4 lies inside the members' range in every variant (z +1.1 to +1.9).

In this phase that is a comparison, not a reading: NOT REPRODUCED is a placement label, and no variant is called
excluded. The rule is met only through D3, whose outcome was anticipated. Without D3, D5 alone could not meet the rule's
"D3 or D4" clause.

## Descriptive (not decision-bearing)

- **Steering effect.** It moved D5 away from B (BASE median 0.075 → family A 0.089–0.107) and D4 toward B (BASE/P-REC
  1.00 → A/P-REC 1.85). Both directions were anticipated in §2.
- **Zipf slope.** B −1.051 is steeper than every member in all five variants (medians −0.875 to −0.911).
- **Mean token length.** B 5.169 is shorter than the members (medians 5.20–5.43; outside in all five; A/P-ITA closest,
  p2 0.006).
- **Maximum identical run.** B 4, member median 2. Outside in A/P-ITA, A/P-NH and SR3 (SR3 exactly at the bound); tail in
  A/P-REC and A/P-PHA. B's value is a single run.
- **Other statistics.** Top-token share is in band except in A/P-NH (tail, B high). ASYM_TRIM, G2 per-pair excess and
  K1OFF are in band everywhere.
- **B's reference values in this run.** G2 z 6.46, D5 0.036, KOFF +0.0002, D4 2.474. They differ slightly from values
  cited before the run (the pre-registration's §10 D2 row gives G2 6.31 "at the run's" seed, and §2 gives D5 0.040),
  because `measure_all` passes one random stream to the panel statistics before the line-start statistics. Every
  placement is unchanged.

## Rule check (pre-lock; PRE_REGISTRATION §6)

- **R1, scrambled smoke:** pipeline and finiteness passed (483d8f00).
- **R2, fit verification:** a gate; family A passed, the null families did not (§4.4).
- **R3, BASE pipeline check:** PASS in the run.
- **R4, size check:** 0.08–0.10 in four variants and 0.18 in A/P-REC (per statistic only).
- **R5, outside thresholds:** the members' 0.4% and 99.6% quantiles per statistic, in `run815.json` (`outside_thresholds`).

## What this does not show (PRE_REGISTRATION §8; results check 9)

- **One form tested.** One table family (Greshko's, tuned on Currier B by its author), one respacing rule, the stream
  layout only, four plaintexts, independent card draws instead of a deck. The SR3 variant reuses the P-REC fit.
- **Conventions.** Only those defined here (first and last glyph ratios, line-start avoidance). Other conventions, other
  units (syllables, words) and other null designs are untested.
- **Nulls.** Ciphers with nulls are untested on every held-out statistic, adjacent repetition included. The one- and
  three-null designs did not pass fit verification under v2.2; they are untested, not shown incapable. The 66-null set
  is recorded at its grid edge only.
- **Not tested:** word-level codebooks, syllable codebooks with spelling variation, other verbose ciphers, and
  position-keyed word tables.
- **Not an exclusion.** NOT REPRODUCED is a placement label. Two of its deciding statistics were never certified, and
  one was certified only by a control that builds it in.
- **Not about B's origin or content.** The result says nothing about what produced B or whether B carries content.
  Sentences such as "the conventions reproduce B's line organisation" (those targets were fitted) or "B is not a
  cipher" (beyond one family with these conventions) are outside its scope.

## Registry entry (decided 2026-12-12 under the user's 2026-12-10 delegation; entered at the next bookkeeping)

**New Tier-2 row** (a measurement about a generator family; next free number at the bookkeeping).

> **A decipherable verbose homophonic cipher (Naibbe GV1 tables, independent card draws, stream layout, H–F-matched
> noise), its homophone choice steered by junction, line-zone, line-state and line-start-avoidance conventions with
> Currier B's own tables and strengths fitted to B, without nulls, is NOT REPRODUCED by Currier B. NOT REPRODUCED is a
> placement label, not an exclusion (PHASE_815; pre-registered, locked at phase815-lock; anticipated on D3, D5 and the
> single-occurrence share).**
>
> - **Fitted targets.** On four plaintexts, and on P-REC with 3% space removal, the cipher reaches its fitted targets
>   (D2, D6, G2 z, same-start ratio) by construction.
> - **Placements.**
>   - B lies outside all five variants on D3 (anticipated), D5 (certified only by a control that builds it in), types
>     and the single-occurrence type share (both never certified).
>   - B lies outside the pharmacy variant on D4 (upper tail in three others, in band in one).
>   - The guards are at the floor.
> - A/P-REC is given per statistic only (size check 0.18).
> - PHASE_757/778's exclusion rule is met in all five, only through the anticipated D3 (a comparison).
> - The one- and three-null designs did not pass fit verification (v2.2). They are untested, not shown incapable.
> - Not evidence about what produced B; no reading of B's content.

**C2080 scope note.** "[Scope (PHASE_815): one modified form tested.
- The form: GV1 tables with independent card draws and the stream layout. Homophone choice is steered by B-fitted
  junction, line-zone, line-state and avoidance conventions, with no nulls.
- The result: NOT REPRODUCED on D3 (anticipated), D5, types and the single-occurrence share, and on D4 for the pharmacy
  plaintext. This is a placement label, not an exclusion.
- Designs with one or three reserved nulls did not pass fit verification (v2.2) and are untested.
- Other modifications are untested.]"

**STATUS_BRIEF §4.**
- Change "Untested: … modified verbose ciphers" to "verbose ciphers with nulls or other modifications".
- Add a bullet worded as the row, saying NOT REPRODUCED, not excluded.

**No Tier-0 change.** The Tier-0 sentence names "the Naibbe cipher as published". Extending it to a modified Naibbe
would need the user's sign-off, and it is not proposed: the deciding statistics are anticipated or uncertified, and
nulls are untested.

## Files

| File | Role |
|---|---|
| `PRE_REGISTRATION.md` | v2 with the v2.1/v2.2 fit records; design audit, confirmation pass and re-confirmation dispositions (§10) |
| `scripts/lsq815.py` | cipher options, null sets, B's convention tables, encoder, decipherability, the G2 fit statistic |
| `scripts/fit815.py` | the fitting (§4.4) |
| `scripts/run815.py` | the locked run (`PHASE815_SMOKE=1`: the scrambled smoke) and the checksum step |
| `scripts/audit/test815.py`, `scripts/audit/lean815_*.py` | structural tests; the design audit's checks |
| `results/fit815.json`, `fit815_log.txt`, `fit815_stdout.txt` | the v2.2 fit record (family A resumed from v2.1) |
| `results/input_checksums815.json` | the lock checksums (32 files) |
| `results/run815.json`, `run815_log.txt`, `run815_stdout.txt`, `run815_members.json` | the locked run (raw; the A/P-REC reading string is superseded by the size-check rule, see above) |
| `results/audit/lean_design_audit.md`, `lean_confirmation_pass.md`, `lean_reconfirmation_v2_2.md` | the pre-lock audits |
| `results/audit/lean_results_check.md` | the results check (findings 1–12) |
| `results/audit/fit815_v1*`, `fit815_v2_partial*`, `fit815_v2_1*` | earlier fit records |
| `results/audit/smoke_run815*` | the scrambled smoke |
