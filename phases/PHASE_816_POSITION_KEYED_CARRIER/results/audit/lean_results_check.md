# PHASE_816 results check (lean-expert), after the locked run and Q2

**What was read:**
- inside the phase directory: the pre-registration v1.4, every script, `run816.json` and its log, `q2_816.json` and its
  log, both Q2 controls passes, `thresholds816.json`, `cert816_verdict.json`, `cal816_design.json`,
  `cal816_cert.json` and the smoke files;
- outside it: PHASE_775's `run_log.txt` and `phase775_results.json`, and the highest constraint number in `INDEX.md`.

**What was not done:** nothing was re-run. Every recomputation below is arithmetic on the committed JSON files. No
interpretive file was read.

**Overall.** No blocking finding. The calls follow the locked rules mechanically, and every number the user quoted is
right.

Seven items need the write-up's wording to change:
- F3: §7's text, filled in, with one precision addition;
- F4: negative G;
- F5: the C2093 "same value";
- F6: profile shape, where the trigger is met but the null's direction is the opposite of what §8 says;
- F7: transfer;
- F9: descriptive p-values;
- F11: Q2 units and MIN-D.

---

## F1. Provenance and once-only: verified (note on Q2's record)

**Lock checks.** `run816.json` provenance:
- `git_head` = `lock_tag` = 49ce6366 (the `phase816-lock` tag);
- `checksum_file_present` True;
- `changed_since_lock_checksums` [];
- `checksum_file_matches_tag` True;
- `tracked_inputs_match_tag` True;
- `junction_modules_missing` [];
- skeleton sha256 c64086f5…110e, equal to `input_checksums816.json`.

The run used R 5,000 and seed 816816816; `smoke` is False.

**Inputs unchanged.**
- All 69 checksums in the run's provenance equal `input_checksums816.json`, which equals the tagged copy.
- Between the tag and HEAD only six result files were added: the run816 and q2_816 json, log and stdout files.
- `run816.py`, `key816.py`, `gen816.py` and `cal816.py` have not changed since 8c6789cf.

**Once only.**
- `run816.json` and `run816_log.txt` first appear in 9e5d282e. No earlier version exists in any branch.
- Timing: tag 15:51:13; runtime 423 s; json written 15:58; commit 15:58:39.
- The log equals stdout byte for byte.

**Smoke kept apart.**
- The guard checks only `results/run816.json` and `run816_log.txt`. The smoke wrote under the stem `run816_smoke`, and
  its files sit in `audit/` in the tagged tree.
- The smoke's provenance: `smoke` True, `git_head` 60170403, lock fields None.
- Its statistics come from the shuffle, not from B:

  | Statistic | Smoke | B |
  |---|---|---|
  | S_K0 | 0.0217 | 0.0612 |
  | KZ profile excess | −566 | −485 |

  So no B statistic existed before the lock.

**Q2 read the locked script.**
- sha256(`q2_816.py`) = 83283cda…5d17. This equals the checksum in `run816.json` provenance, the tagged file and
  HEAD; the script has not changed since 5023030d.
- The `--all` guard computes the same key: `HERE.parents[2]` is the repository root, so the key is
  `phases/PHASE_816_…/scripts/q2_816.py`. The guard refuses on a mismatch.
- The log has a B line, so the guard passed.

**Note (no action needed for validity):**
- `q2_816.json` records no provenance of its own (no git head, no sha).
- `--all` has no run-once guard.

The only record that the locked script was used is indirect: the guard plus git history, which shows one commit,
fad0a6ea. Say so in the write-up, in one sentence.

## F2. Calls against §6–§7: verified mechanically

| Arm | G (lag 1) | τ | p_G | α | R2 | Call |
|---|---|---|---|---|---|---|
| KZ | −0.002665 | +0.007386 | 0.9892 | 0.00333 | pass | not PRESENT (G < τ and p > α) |
| KBL | −0.000578 | +0.002709 | 0.6487 | 0.00333 | pass | not PRESENT |
| KB | +0.000116 | — | 0.4595 | — | FAIL | DESCRIPTIVE (`call_available` False) |

- `lag_wording_certified` is False on every arm. KB's `lag_wording` is True in the certification record, but its call
  was withdrawn, so the run's field is correctly False.
- α stays 0.0033 after KB's withdrawal, as §6 R2 says. It cannot matter here.

**R1, recomputed from the raw certification runs** (in scope: words, h 1, aligned tables, key in TARGET, O ≥ 0.025):
- **KZ 5 of 8.** Detected at O 0.099, 0.160, 0.168, 0.262 and 0.298. Missed:
  - LAT_sismel (O 0.092): G +0.00687, p 0.0005;
  - LAT_rec (O 0.045): G +0.00451;
  - TUR_nt (O 0.036): G −0.00197.
- **KBL 14 of 16.** It missed the KIL- and KBL-keyed TUR_nt carriers (G −0.00094 and −0.00074).
- **KB 12 of 16.**

**R4.** The columns attached to the calls match the §6.1 table, and their orientation is right (carrier key × arm).
§7 asks for R4 only with a PRESENT, so the write-up need not quote it for not-PRESENT calls. Attaching it is harmless.

Every EF-P number in the log matches the JSON at full precision: G, z, p, dS_K, dS_K0, lags, ordered index and
movability. Movability equals §9: KZ 0.644 / 0.522, KB 0.406 / 0.302, KBL 0.421 / 0.314.

## F3. The §7 not-PRESENT text, filled in (must-fix: use this text)

> **not PRESENT on KZ and KBL.** Ranking within the place in the line (zone, KZ; slot band with the last slot as its own
> context, KBL) does not realign order among tokens that share their edges, zone, place context and folio × line type
> above the design threshold τ (KZ: G −0.00267, p_G 0.989, τ +0.00739; KBL: G −0.00058, p_G 0.649, τ +0.00271;
> α 0.0033, one-sided; R 5,000). Its sensitivity was measured, not certified. KZ detected 5 of 8 in-scope word
> carriers: it detected those at O 0.099–0.298 and missed those at O 0.092, 0.045 and 0.036. KBL detected 14 of 16: it
> missed both Turkish carriers (O 0.036).
> - **Edges.** EF-P holds every token's first unit and last two units, so a place-keyed table that varies only token
>   edges is invisible (the first unit is partly covered by C2095).
> - **Measured class.** Word units, one spelling per place, aligned tables, keys in TARGET (KZ ← KZ; KBL ← KIL, KBL);
>   the power map gives the rest. Carriers like the missed ones are not covered, although their O is above O_S. Keyed
>   habit streams (O 0.047–0.053): 0 of 4 on KZ and KBL (these streams were keyed KI and KB; none was keyed KZ or
>   KBL).
> - **KB** is reported without a call (G +0.00012, p 0.460). Its G, p and ordered index are not compared with τ_KB, α or
>   δ_KB.
> - **Fragmentation cost.** A key finer than the true structure gives G < 0, so a not-PRESENT with negative G does not
>   speak against keying at a coarser grain. Arms are one-sided and G < 0 is never read as evidence against keying.
> - **Already outside the test.** Letter carriers at B's type count (h 32 and 42: 0 of 4 on the arms in certification)
>   and running-index keys.
> - **Per-place profiles (§8 trigger, met; F6).** B's per-place profiles differ from those of the certified carrier
>   class.
> - It is never "B is not a carrier".

The parenthesis on the keyed habit streams is my addition and is a precision fix.
- The pre-registered sentence is mechanically true: 0/4 on both arms.
- But the four streams carry keys KI, KI, KB and KB, none of them in TARGET[KZ] or TARGET[KBL]. Without the
  parenthesis, a reader would take it as a low-O sensitivity check on those two arms. It is not one.
- The streams' O values (0.051, 0.049, 0.047, 0.053) are within the quoted range.

You may add "No lag wording exists on either arm (δ undefined)". It is true, but not required in a not-PRESENT.

## F4. KZ's negative G (must-fix in the wording; one descriptive sentence recommended)

**May be said:**
- KZ G −0.00267 (z −2.25, p_G 0.989). The arm is one-sided, so this is a not-PRESENT and nothing more.
- Why G is negative, as arithmetic labelled post hoc (below).

**May not be said:**
- that z −2.25 is significant, or any two-sided reading (it would be about p 0.02);
- "B's order runs against zone keying", "zone keying is disfavoured, excluded or contradicted";
- "evidence against position-keyed tables";
- "anti-keyed", "B is less ordered by place than by chance".

The same applies to:
- KZ's transfer gain (z −2.26), which shows the same arithmetic;
- KI's G (−0.00230, z −1.70);
- plain EF's KZ, KI and KIL G (p 0.94–0.98).

**Is the negative sign expected? Yes, from the construction.**
- G = dS_KZ − dS_K0. On this arm, dS_K0 is C2093's K0 excess: +0.00453 (F5).
- Re-ranking within zone gives dS_KZ +0.00186, below that.
- Across the 170 no-message runs (design and certification NEG), KZ's G falls as dS_K0 rises: r −0.86, slope −0.27.
  The within-folio twins, whose dS_K0 is about 0, sit near G 0 (KZ twin G −0.0018 to +0.0036).
- 21% of the NEG runs (36 of 170) lie at or below B's G. Mostly they are B-fitted habit chains (habit3, habit3b,
  habit, habit2, M1).
- The same anti-correlation holds on every arm (r −0.86 to −0.94).

**Recommended sentence (post hoc, descriptive):**
> On KZ, G = dS_KZ − dS_K0, and dS_K0 is the K0 excess C2093 measured (+0.00453; §1). Ranking within zone gives
> dS_KZ +0.00186, so G is negative. Across the 170 no-message control runs, KZ's G falls as dS_K0 rises (r −0.86), and
> 21% of them lie at or below B's G (post hoc). This is the fragmentation cost named in §7; G < 0 is not read for or
> against zone keying.

Do not quote a residual against the NEG regression. I computed one (KZ −1.6 residual SD; KB +1.4; KBL +0.8). It is a
new post-hoc statistic, and its KB value invites reading a descriptive arm.

## F5. The KZ arm is "half known", and the C2093 "same value" is a coincidence (must-fix wording)

- **The cells are identical.** EF-P_KZ's cell (group, zone, KZ context = zone, first unit, last two units) is PHASE_775's
  EF cell. Both the EF-P KZ arm and the plain-EF arm report 11,124 cells, with movable share 0.6438.
- **So dS_K0 on KZ and the plain-EF K0 dS are two independent Monte Carlo estimates of one quantity:**
  - EF-P: +0.004527 (R 5,000);
  - plain EF: +0.004511 (R 500, z +2.84, p 0.002, the floor at R 500).
- **§1's anticipation is met.**
- **"The same as C2093's +0.00451" holds to five decimals only by chance.** PHASE_775 (R 1,000, (folio, line)
  skeleton, 11,122 cells) has:

  | Quantity | PHASE_775 | PHASE_816 |
  |---|---|---|
  | S | 0.06117 | 0.061217 |
  | Null mean | 0.05666 | 0.056706 |
  | dS | +0.004513 | +0.004511 |

  Both S and the null mean moved by about +0.00005 with the skeleton change. Their difference agreeing to 2 × 10⁻⁶ is
  well inside the Monte Carlo error of the null mean (about 0.00007 here).

**Wording:**
> Plain EF (PHASE_775's arm, descriptive): K0 dS +0.00451 (z +2.84) on the line_key skeleton; C2093 reported +0.00451
> (z 2.9) on the (folio, line) skeleton. The observed S differs (0.06122 against 0.06117), so the agreement to five
> decimals is within Monte Carlo error, not an identity. On the KZ arm, EF-P's cell is this EF cell, so its dS_K0
> (+0.00453) estimates the same quantity, as §1 anticipated.

**Optional descriptive line (consistent with C2093 and C2094; not a test):**
> Under EF-K2-P, where the preceding token's ending is also fixed, dS_K0 is −0.00004 on KZ, and every arm's G lies
> within ±0.0010 (p ≥ 0.16).

## F6. Profile shape: the §8 trigger is met; the null's direction is the opposite of what §8 says (must-fix)

**What "above" means.**
- D = Σ_c n_c · JSD(place c's sorted shares, pooled sorted profile). Higher D means the places' rank-frequency shapes
  differ more from one another.
- The run places B's excess (D minus the null mean) among the design controls' values. `share_at_or_below_B` = 1.0
  means every carrier is at or below B.
- So "B lies above every carrier" means B's excess is numerically the greatest. The direction is consistent with the
  intent: B's places differ in shape more than the carriers' places do.

**The trigger is met on every armed key, strictly:**

| Key | B | Nearest carrier | Margin | Carriers |
|---|---|---|---|---|
| KZ | −485.4 | −518.1 (NT_la) | 33 | 5; range −518 to −1,681 |
| KB | −493.9 | −640.8 (SISMEL, KI-keyed) | 147 | 10 |
| KBL | −628.8 | −682.1 (SISMEL, KIL-keyed) | 53 | 10 |

- B's null SD is about 10 to 16 units, so the margins are 3 or more null SDs. The carriers' own spread is wide: it
  tracks the plaintext's vocabulary, with Mesue and Rupescissa lowest.
- KZ's margin over the nearest carrier is thin, and KZ has only 5 carriers (3 in scope). Say so.
- The pre-written sentence attaches to the not-PRESENT scope of KZ and KBL. On KB it is a placement only, since KB has
  no call.

**The null is the opposite of what §8 says.** §8 (and `key816.profile_shape`'s docstring) state:
- "carriers of real text also sit above it";
- "a bijective carrier … sits inside the null".

In fact every corpus sits far below the null mean:
- B: obs 426 against a null mean 912 (z −50.6, −36.5, −38.8, −41.8, −38.3 on the five keys; p 1.000);
- all 25 reference carriers: excess −518 to −1,681;
- all 78 NEG runs: maximum −135.

The multinomial draw from the averaged sorted profile is noisier than any real place, so its D is inflated. §8's
expectation, "above null, given C803", is met by no corpus.

**Must-fix wording:**
> Profile shape (descriptive). The multinomial null lies above B and above every control (B z −50.6 on KZ; all 25
> design carriers and all 78 no-message runs below the null mean), so the comparison with the null is not read and
> §8's expectation "above null" is not met for any corpus. Placed among controls, B's excess lies above every design
> carrier of the measured class on each armed key (KZ −485 against at most −518; KB −494 against −641; KBL −629 against
> −682) and inside the no-message range (share of NEG at or below B: KZ 0.54, KB 0.28, KBL 0.14). Per §8's
> pre-registered rule, the not-PRESENT scope therefore adds that B's per-place profiles differ from those of the
> certified carrier class.

**Scope of the sentence, to state with it.**
- The reference carriers are stream-poured: P(unit | place) = P(unit). Line-aligned pours carry no descriptives and
  are not in the reference.
- So the sentence says nothing about carriers whose plaintext changes with place.
- It must not be extended to "B's place vocabulary is not a carrier's".

**Audit support, post hoc, not for the write-up unless labelled.** The pre-lock smoke scored B's tokens shuffled within
folio: B's own vocabulary without place. Its excess (KZ −566, KB −598, KBL −642) falls among the carriers and below B.
So B's higher value comes with the true placement, not with B's type inventory.

## F7. Transfer: no pre-registered consequence, so report numbers only (must-fix)

**B's values:**

| Key | Transfer excess | Transfer gain |
|---|---|---|
| KZ | +0.00269 (z +1.10) | −0.00480 (z −2.26) |
| KB | +0.00369 (z +1.69, p 0.039) | −0.00058 |
| KBL | +0.00292 | −0.00167 |

**Placement among design controls:**
- Carriers above B on gain: all 5 on KZ, all 10 on KBL, 9 of 10 on KB.
- NEG at or below B on gain: 0.14, 0.56, 0.44.

§8 states that transfer alone does not separate a carrier from a habit, and it pre-registered no scope addition for
transfer. If the write-up turns "B transfers less than every carrier" into further scope against carriers, that is an
asymmetric update after the fact. Give the placement numbers, label them descriptive, and add nothing to the
not-PRESENT scope. The negative gain is the same fragmentation arithmetic as F4.

## F8. Reference sets (note)

- `derive816.py` builds the reference descriptives from two groups only: in-scope design carriers, and NEG.
- The within-line twins have descriptives in the design file (10 runs), but B was not placed among them. §3 says the
  references are computed on twins too. The computation is true; the placement is not. Do not write that B was placed
  among twins.
- The "carriers" set includes the two low-O texts (Mesue, Rupescissa), because in_scope() does not apply O_S. Name it
  "design carriers of the measured class (h 1, aligned, word units, target keys; KZ 5, KB 10, KBL 10)".
- KI and KIL have no reference placement.

## F9. Descriptive p-values that must not be read as calls (must-fix, check)

| Value | Why it must not be read |
|---|---|
| Plain-EF K0 p 0.002 | at the R = 500 floor |
| KB transfer excess p 0.039; KIL 0.058 | nominal |
| KB EF-P G p 0.46 | KB has no call |
| EF-K2-P p 0.16–0.65 | descriptive arm |
| Profile shape p 1.000 everywhere | see F6 |
| KZ, KI and transfer-gain z values of about −1.7 to −2.3 | see F4 |

None is compared with α or τ. None is combined with the confirmatory arms (§7, audit N9).

## F10. Q2: the change made before the lock is sound (note)

- **The diff** (8c6789cf → 5023030d) is exactly what §8 v1.4 records:
  - a `uni+{factor}` two-expert mixture whose EM weights are fitted on the inner split;
  - `marginal_reduction` redefined against it;
  - the old value kept as `single_expert_reduction`;
  - a log column added.
- **The full mixture and the unique reductions are untouched.** The first and second controls passes agree on
  in-vocabulary bits, totals and unique reductions; checked on NL_LAT_rec and NL_NT_la.
- **The change was made on comparators only and before the lock.** No B data was involved.
- **Two small properties, the same for every corpus:**
  - The weights are fitted with experts trained on three folds and applied to experts trained on four. A factor's
    expert improves with more data, so the weights lean slightly towards the unigram. The marginal is therefore a
    little conservative.
  - Values of about −0.000 occur for uninformative factors.

  Neither needs action.

## F11. Q2 numbers and safe sentences (must-fix in wording)

**Verified from `q2_816.json`:**

| Corpus | Total bits/token | In-vocabulary bits | Unigram | Novel rate | Spelling bits/novel |
|---|---|---|---|---|---|
| B | 10.949 | 8.828 | 9.156 | 0.155 | 18.52 |
| B, folio shuffle | 11.131 | 9.050 | — | — | — |
| MIN-D draw 1 | 10.995 | 8.884 | — | 0.155 | — |
| MIN-D draw 2 | 10.987 | 8.878 | — | 0.155 | — |

The novel rate is the same in all three because MIN-D draws B's page stocks without replacement, so the composition is
identical.

Marginal reductions, in bits per in-vocabulary token:

| Factor | B | MIN-D | Folio shuffle |
|---|---|---|---|
| Ending | 0.185 | 0.114 / 0.117 | 0.000 |
| Zone | 0.180 | 0.151 / 0.143 | 0.000 |
| Folio | 0.094 | 0.099 / 0.100 | 0.100 |
| Band | 0.093 | 0.042 / 0.047 | 0.000 |
| Line type | 0.042 | 0.040 / 0.044 | 0.000 |

- B's unique reductions: ending 0.060, folio 0.043, zone 0.032, band −0.009, line type −0.002. Band's marginal is shared
  with the other factors.
- NL texts, Naibbe and Timm: ≤ 0.001 on zone, band and line type. Gibberish: 0.009 on zone, 0.012 on band.

**Limits that must be stated:**
- **Totals across unit systems are not comparable.** NL texts and gibberish are in letters, and the spelling model
  runs the glyph-unit regex over them. Gibberish is also a smaller corpus (9,558 tokens, 38 folios). Compare totals
  only among B, its shuffle and MIN-D.
- **MIN-D gives two draws on its own 2,299-line skeleton.** There is no spread estimate (the draws differ by 0.006
  in-vocabulary and 0.008 in total), and the folds differ from B's. B's 0.05 lower in-vocabulary bits are descriptive
  and not tested.
- **The chain expert's bits** (B 11.82, worse than the unigram) are not B's entropy; do not cite them.

**Safe sentences:**
> Exploratory and descriptive: run after the confirmatory run; not a capacity or payload bound (§8, consult E1). Under
> one smoothed back-off model (zone, slot band, previous two-unit ending, line type, folio; lines held out within
> folio), B costs 10.95 bits per token: 8.83 per in-vocabulary token (unigram 9.16), novel-type rate 0.155, 18.5 bits
> per novel token in glyph units. With its tokens permuted within folio, B costs 11.13 (in-vocabulary 9.05), so under
> this model B's within-folio order lowers the cost by 0.18 bits per token. The two MIN-D draws cost 10.99 and 10.99
> (in-vocabulary 8.88 and 8.88); two draws give no spread, and the difference from B is not tested. B's largest
> marginal reductions are the previous ending (0.185 bits) and zone (0.180); in the MIN-D draws 0.11–0.12 and
> 0.14–0.15; in NL texts poured into B's skeleton, Naibbe and Timm, zone and band carry ≤ 0.001.

You may say: "in the same direction as C2097's order-information shortfall (D5); not a test". Nothing stronger.

**Unsafe** (avoid):
- "capacity", "room for a payload", "bits available for a message", "upper bound on the message";
- "the rules explain N% of B's information" (the rest is not a message channel);
- "MIN-D reproduces B" or "B is more structured than MIN-D", stated as a finding;
- any B-against-NL comparison of totals;
- reading Naibbe's total (10.80, below B's) as cipher-likeness.

## F12. Q2 spot-check: comparators identical (verified)

All 13 comparators are identical, at full precision, between `q2_816_controls.json` (second pass) and `q2_816.json`.
This covers every field compared:
- in-vocabulary, total, novel, flag, spelling and unigram bits;
- all three reduction dictionaries.

The seed (8162000) and the order are the same. The controls file was written at 15:49, before the docstring-only edit
at 15:50; the identity confirms that edit changed nothing functional.

## F13. Registry proposal (Tier 2, a measurement)

**Number.** The next free number at bookkeeping. INDEX.md ends at C2113. Check whether PHASE_808–815's pending rows
take C2114 onward first.

**Draft row:**
> **Position-keyed rank decoding: not PRESENT on the zone and band-with-last arms; the slot-band arm has no call
> (PHASE_816; measurement; pre-registered, locked at phase816-lock; sensitivity measured, not certified).**
>
> PHASE_775's rank decoding was run with ranks taken within the word's place in the line:
> - zone, KZ;
> - slot band 0 | 1 | 2 | 3–4 | 5–6 | 7–9 | 10+, KB;
> - slot band with the last slot as its own context, KBL.
>
> The null was a key-aligned exact edge-frame permutation (EF-P): within folio × line type, among positions that share
> zone, place context, first glyph unit and last two units. R 5,000; H track, P text, line_key skeleton (21,610
> certain tokens, 2,321 lines). The gain is G = dS_K − dS_K0, one-sided.
>
> - KZ: G −0.00267 (p_G 0.989; τ +0.00739). KBL: G −0.00058 (p_G 0.649; τ +0.00271). α 0.0033. Both not PRESENT.
> - Measured sensitivity (R1 failed on both arms):
>   - KZ detected 5 of 8 in-scope word carriers (h 1, aligned tables, zone-keyed; detected at O 0.099–0.298, missed at
>     0.092, 0.045 and 0.036);
>   - KBL detected 14 of 16 (missed both Turkish carriers, O 0.036).
>   - No lag wording on either arm.
> - KB: no call. A no-message MIN-D draw read PRESENT on it in certification. G +0.00012 (descriptive).
>
> Limits:
> - EF-P holds token edges, so tables varying only edges are invisible.
> - Class covered: word units, one spelling per place, aligned tables. Homophones h ≥ 2, random and junction-steered
>   tables are covered only as far as the power map shows.
> - Not covered: letter carriers at B's per-place type count (0 of 4 in certification) and running-index keys.
> - A negative G is the fragmentation cost of a key finer than the structure and is not read.
>
> Descriptive:
> - Plain-EF K0 dS +0.00451 (z +2.84; C2093's quantity on the line_key skeleton).
> - Profile shape: the multinomial null lies above B and every control. Placed among controls, B's per-place
>   rank-frequency profiles are less alike than those of every design carrier of the measured class on each armed key,
>   and lie inside the no-message range; B's per-place profiles differ from those of the certified carrier class.
> - Exploratory (Q2, after the run): under a back-off model of zone, band, previous ending, line type and folio, B
>   costs 10.95 bits per token (8.83 per in-vocabulary token). This is not a capacity or payload bound.
>
> No exclusion claim; never "B is not a carrier".

If you prefer, keep Q2 out of the row and in the phase record. It is exploratory, and a row is the place a reader
would most likely mistake it for a bound.

**Scope notes:**
- **C2093:** "[Scope (PHASE_816, C21xx): the same rank decoding with keys by place in the line (zone; slot band with the
  last slot as its own context) under a key-aligned exact edge-frame null is not PRESENT on both armed arms at
  measured, not certified, sensitivity. The slot-band arm has no call. On the zone arm, the K0 rescoring estimates this
  row's dS_K0 (+0.00453; plain EF +0.00451, z +2.84, on the line_key skeleton).]"
- **C2095:** "[Scope (PHASE_816, C21xx): place-keyed word tables were scored under a null that fixes every token's first
  unit and last two units, so tables confined to token edges are invisible there. This row remains the test of a
  payload at the first or second glyph unit.]"
- **C2091:** "[Scope (PHASE_816, C21xx): the case this row cannot see, word tables keyed by the word's place in the line
  (one plaintext word gives different tokens at different places), was tested by place-keyed rank decoding. It is not
  PRESENT on the zone and band-with-last arms at measured sensitivity (word units, one spelling per place, aligned
  tables). No exclusion claim.]"
- **C2092:** no note needed. The phase added no merge result.
- **STATUS_BRIEF §4.** Take "position-keyed word tables" out of "Untested" and give it its own bullet:
  "Position-keyed word tables (Trithemius-style; zone, or slot band with the last slot): tested, not PRESENT at
  measured, not certified, sensitivity (word units, one spelling per place, aligned tables). The slot-band arm has no
  call. Tables varying only token edges, letter carriers at B's per-place type count and running-index keys remain
  outside the test (PHASE_816)."
  - §4 is headed "Rivals excluded". The bullet must say "not PRESENT, no exclusion claim", like the "tested, NOT
    EXCLUDED" entries there.
  - Keep "running-index keys" and "edge-only tables" in the Untested list.

**Needs the user's sign-off (not proposed here):**
- Any statement that B's place-dependent vocabulary is rule-generated rather than message-carrying, or any reading of
  the profile-shape result as a mechanism. These are echo-class.
- Any change to the Tier-0 sentence, for example adding "nor by position-keyed tables". The result is a not-PRESENT,
  not an exclusion, and does not support it.

The row as drafted needs no sign-off: it is a measurement, and its scope is pre-registered.

## F14. Wording to avoid (write-up, row, STATUS_BRIEF, commit message)

- "B is not a carrier", "no position-keyed cipher", "position-keyed tables excluded or ruled out".
- "No payload", "no message", "no hidden order".
- Any capacity in bits; "room for", "bound on" or "at most N bits of" a message (Q2).
- "Certified" for the sensitivity. It was measured: R1 failed.
- "Significantly negative", "evidence against zone keying", two-sided p for KZ, KI or transfer gain.
- "KB not PRESENT", "KB below τ", or any KB comparison with τ, α or δ.
- ORDERED, CLUSTERED, or any lag wording.
- "B above the profile-shape null", "as expected from C803". B is far below the null, like every corpus.
- "Identical to C2093" without the skeleton caveat (F5).
- "Unlike any carrier" or "unlike carriers" without "of the certified class (stream-poured, h 1, aligned word
  carriers)".
- "Transfer shows B is not carrier-like" (F7).

## F15. Other items (notes)

- `key816.profile_shape`'s docstring repeats the wrong null expectation from §8 (F6). This is a locked file, so leave
  it unchanged. State the correction in the write-up.
- In `audit/`, `q2_816_controls_stdout.txt` is the second pass's stdout, while that pass's json and log are in
  `results/`. This is housekeeping only.
- `share_at_or_below_B` uses ≤. No ties occur in the reported placements.
- The certification rates cited in §6.1 and §7 all reproduce from `cal816_cert.json`. Keep the denominators apart:
  - R1 = in-scope (O ≥ O_S): KZ 5/8, KBL 14/16;
  - R4 = all nine segments: KZ arm, KZ-keyed carriers 5/9.

  Do not mix them in one sentence.
