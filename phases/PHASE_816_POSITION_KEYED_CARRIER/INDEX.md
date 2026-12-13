# PHASE_816 — Is Currier B a position-keyed carrier? (rank decoding with position keys)

**Bookkeeping:** COMPLETE (v7.50, 2026-12-13). Registered as C2120 (Tier 2), with PHASE_817's scope note. Scope notes on C2093, C2095 and C2091; STATUS_BRIEF §4 bullet (not PRESENT, no exclusion claim). Tier 0 unchanged. The status lines below are as recorded at the run.

**Status:** RUN (2026-12-12). Written up after a lean-expert results check (`results/audit/lean_results_check.md`,
F1–F15, nothing blocking, all adopted). Bookkeeping awaits the user's word.
- **Lock.** Tag `phase816-lock` (49ce6366): pre-registration v1.4 with 69 input checksums and B's skeleton sha256.
  Before the lock:
  - a design consult and a lean-expert design audit of v1 (two blocking items, fixed);
  - the design calibration, then the thresholds (rules fixed before any design result was read);
  - the certification (306 runs, 0 errors), then a confirmation pass;
  - the smoke and the Q2 controls check (§10 step 5).
- **Run.** Once, at the tag, with every lock check True: checksums unchanged, the checksum file equal to the tagged
  copy, tracked inputs equal to the tag, every imported module covered, B's skeleton matching. Single process, Idle
  priority, 423 s. Raw results committed before this write-up (9e5d282e).
- **Q2.** Exploratory, run after the confirmatory run (fad0a6ea).
  - Its `--all` mode refuses unless the script's sha256 equals the checksum recorded by the locked run, and the run
    was locked. The guard passed.
  - `q2_816.json` records no provenance of its own. The record that the locked script was used is the guard together
    with git history.
- **Origin.** The user's "carrier wave" idea (2026-12-11): a rule system with a payload modulated on its free choices,
  as in Trithemius's *Polygraphia*. The user authorized this phase to follow PHASE_815 directly.
- **Anticipated reading:** not PRESENT (§1; C2093, C2094). The KZ arm was "half known": its K0 rescoring is C2093's
  quantity.

## Question

Earlier phases tested narrower carriers:
- a letter per word at a fixed glyph position (PHASE_777, C2095);
- a word code with one spelling per word (PHASE_774, C2091);
- a cipher keyed by the previous word's ending (PHASE_775, C2093).

The form targeted here is word tables keyed by the word's place in the line. The same message word gives different
tokens at different places, so PHASE_774's recurrence test cannot see it. Such a scheme would itself create
position-dependent vocabulary, which is B's strongest property (C956, C357).

**Q1 (confirmatory).** Does ranking B's tokens within their place in the line realign a hidden order? The test is a key
gain G above the certified threshold under the key-aligned exact edge-frame null EF-P.

## Design (PRE_REGISTRATION §2–§7)

**Rank decoding** (PHASE_775). Every certain token is replaced by its frequency rank within its context: ranks 1–20,
with 21 and above pooled. S is the plug-in mutual information of the decoded symbols of within-line pairs.

**Keys:**

| Key | Context | Role |
|---|---|---|
| K0 | none (global ranks) | reference |
| KZ | zone (first / last / other) | armed |
| KB | slot bands 0, 1, 2, 3–4, 5–6, 7–9, 10+ | armed until certification |
| KBL | KB with the last slot as its own context | armed |
| KI, KIL | exact slots 0..10, without and with the last-slot context | descriptive |

**Null EF-P_K.** PHASE_774's exact edge-frame permutation within folio × line type. Its cells are (group, zone, key
context, first glyph unit, last two glyph units), and K0 is rescored per key. G = dS_K − dS_K0, one-sided, with
R 5,000.

**Thresholds (§5).** From controls only:
- KZ τ +0.00739;
- KB τ +0.00276 (δ +0.00364);
- KBL τ +0.00271;
- α 0.0033;
- O_S 0.025.

**Certification (§6.1).** No arm passed R1–R3. Under the consequences fixed in advance:
- KZ and KBL are calls, one-sided, at measured rates of 5 of 8 and 14 of 16 in-scope word carriers;
- KB is descriptive, because a no-message MIN-D draw read PRESENT on it (R2);
- no arm carries lag wording (δ is undefined on KZ and KBL).

## Result: not PRESENT on KZ and KBL; KB without a call

| Arm | G (lag 1) | z | p_G | τ | Call |
|---|---|---|---|---|---|
| KZ | −0.00267 | −2.25 | 0.989 | +0.00739 | **not PRESENT** |
| KBL | −0.00058 | −0.39 | 0.649 | +0.00271 | **not PRESENT** |
| KB | +0.00012 | +0.08 | 0.460 | — | **DESCRIPTIVE** (certification R2 failed) |
| KI (descriptive) | −0.00230 | −1.70 | 0.957 | — | — |
| KIL (descriptive) | −0.00075 | −0.56 | 0.714 | — | — |

The calls were checked mechanically against τ, α and the certification consequences (results check F2). R1 was
recomputed from the raw certification runs.

### Pre-written reading (PRE_REGISTRATION §7, filled in)

> **not PRESENT on KZ and KBL.** Ranking within the place in the line (zone, KZ; slot band with the last slot as its
> own context, KBL) does not realign order among tokens that share their edges, zone, place context and folio × line
> type above the design threshold τ (KZ: G −0.00267, p_G 0.989, τ +0.00739; KBL: G −0.00058, p_G 0.649, τ +0.00271;
> α 0.0033, one-sided; R 5,000). Its sensitivity was measured, not certified. KZ detected 5 of 8 in-scope word
> carriers: it detected those at O 0.099–0.298 and missed those at O 0.092, 0.045 and 0.036. KBL detected 14 of 16: it
> missed both Turkish carriers (O 0.036).
> - **Edges.** EF-P holds every token's first unit and last two units, so a place-keyed table that varies only token
>   edges is invisible (the first unit is partly covered by C2095).
> - **Measured class.** Word units, one spelling per place, aligned tables, keys in TARGET (KZ ← KZ; KBL ← KIL, KBL).
>   - The power map gives the rest.
>   - Carriers like the missed ones are not covered, although their O is above O_S.
>   - Keyed habit streams (O 0.047–0.053): 0 of 4 on KZ and KBL. These streams were keyed KI and KB; none was keyed
>     KZ or KBL.
> - **KB** is reported without a call (G +0.00012, p 0.460). Its G, p and ordered index are not compared with τ_KB, α or
>   δ_KB.
> - **Fragmentation cost.** A key finer than the true structure gives G < 0, so a not-PRESENT with negative G does not
>   speak against keying at a coarser grain. Arms are one-sided, and G < 0 is never read as evidence against keying.
> - **Already outside the test.** Letter carriers at B's type count (h 32 and 42: 0 of 4 on the arms in
>   certification), and running-index keys.
> - **Per-place profiles** (§8 trigger, met; see below). B's per-place profiles differ from those of the certified
>   carrier class.
> - It is never "B is not a carrier".

No lag wording exists on either arm (δ is undefined).

### Why KZ's G is negative (post hoc, descriptive)

On KZ, G = dS_KZ − dS_K0, and dS_K0 is the K0 excess C2093 measured (+0.00453; §1). Ranking within zone gives dS_KZ
+0.00186, so G is negative.
- Across the 170 no-message control runs, KZ's G falls as dS_K0 rises (r −0.86).
- 21% of those runs lie at or below B's G, mostly B-fitted habit chains.
- This is the fragmentation cost named in §7. G < 0 is not read for or against zone keying.
- The same holds for KI's G, KZ's transfer gain and plain EF's keyed G values: none is read two-sided.

### Comparability with C2093 (descriptive)

- **Plain EF** (PHASE_775's arm): K0 dS +0.00451 (z +2.84) on the line_key skeleton. C2093 reported +0.00451 (z 2.9) on
  the (folio, line) skeleton.
- The observed S differs (0.06122 against 0.06117), so the agreement to five decimals is within Monte Carlo error, not
  an identity.
- On the KZ arm, EF-P's cell is this EF cell, so its dS_K0 (+0.00453) estimates the same quantity, as §1 anticipated.
- Under EF-K2-P, where the preceding token's ending is also fixed, dS_K0 is −0.00004 on KZ. Every arm's G lies within
  ±0.0010 (p ≥ 0.16). This is consistent with C2093 and C2094; it is not a test.

## Locked descriptives (§8; no call)

**Profile shape.**
- **The null.** The multinomial null lies above B and above every control: B z −50.6 on KZ, and all 25 design carriers
  and all 78 no-message runs fall below the null mean. So the comparison with the null is not read. §8's expectation,
  "above null", is met by no corpus, and the same wrong expectation in `key816.profile_shape`'s docstring (a locked
  file) is corrected here.
- **Placed among controls,** B's excess lies above every design carrier of the measured class on each armed key:
  - KZ −485 against at most −518 (5 carriers; a thin margin);
  - KB −494 against −641;
  - KBL −629 against −682.
- **Inside the no-message range.** The share of NEG runs at or below B is KZ 0.54, KB 0.28, KBL 0.14.
- **Consequence (§8, pre-registered):** the not-PRESENT scope adds that B's per-place profiles differ from those of the
  certified carrier class.
- **Scope of that sentence.** The reference carriers are stream-poured: P(unit | place) = P(unit). The sentence says
  nothing about carriers whose plaintext changes with place, and it is not "B's place vocabulary is not a carrier's".

**Transfer** (descriptive; §8 says transfer alone does not separate a carrier from a habit, and no scope follows from
it):

| Key | Transfer excess | Transfer gain |
|---|---|---|
| KZ | +0.00269 (z +1.10) | −0.00480 (z −2.26) |
| KB | +0.00369 (z +1.69, p 0.039) | −0.00058 |
| KBL | +0.00292 | −0.00167 |

- **Carriers above B on gain:** all 5 on KZ, 9 of 10 on KB, all 10 on KBL.
- **NEG at or below B on gain:** 0.14, 0.56 and 0.44.
- **The negative gain** is the same fragmentation arithmetic as on KZ's G.
- **B was not placed among the within-line twins.** Their descriptives exist in the design file, but no placement was
  made against them.

**Descriptive p-values not read as calls:**
- plain-EF K0 p 0.002 (at the R = 500 floor);
- KB transfer p 0.039 and KIL p 0.058;
- KB's EF-P p 0.46;
- EF-K2-P p 0.16–0.65;
- profile-shape p 1.000;
- the z values of about −1.7 to −2.3 on KZ, KI and transfer gain.

## Q2 — residual conditional entropy (exploratory; after the confirmatory run; not a capacity or payload bound)

**Model.** One smoothed back-off model of zone, slot band, previous two-unit ending, line type and folio, with lines
held out within folio. Under it B costs **10.95 bits per token**:
- 8.83 per in-vocabulary token (unigram 9.16);
- novel-type rate 0.155;
- 18.5 bits per novel token, in glyph units.

**Comparisons.**
- With its tokens permuted within folio, B costs 11.13 (in-vocabulary 9.05). Under this model B's within-folio order
  lowers the cost by 0.18 bits per token.
- The two MIN-D draws (PHASE_779's no-message device) cost 10.99 and 10.99 (in-vocabulary 8.88 and 8.88). Two draws give
  no spread, they use their own skeleton, and the difference from B is not tested.
- In the same direction as C2097's order-information shortfall (D5); not a test.

**Marginal reductions**, in bits per in-vocabulary token. Each is unigram bits minus a unigram-and-factor mixture;
the mixture definition was set before the lock, on comparators only.

| Factor | B | MIN-D (two draws) | B, folio shuffle |
|---|---|---|---|
| previous ending | 0.185 | 0.114 / 0.117 | 0.000 |
| zone | 0.180 | 0.151 / 0.143 | 0.000 |
| folio | 0.094 | 0.099 / 0.100 | 0.100 |
| band | 0.093 | 0.042 / 0.047 | 0.000 |
| line type | 0.042 | 0.040 / 0.044 | 0.000 |

- **B's unique reductions:** ending 0.060, folio 0.043, zone 0.032, band −0.009, line type −0.002. Band's marginal is
  shared with the other factors.
- **Other comparators.** In NL texts poured into B's skeleton, Naibbe and Timm, zone, band and line type carry ≤ 0.001.
  Gibberish carries 0.009 on zone and 0.012 on band.
- **Limits.**
  - Totals are compared only among B, its shuffle and MIN-D: NL texts and gibberish are in letters, and gibberish is a
    smaller corpus.
  - The chain expert's bits are not B's entropy.
  - Every comparator line is identical at full precision to the pre-lock controls file (same seed).

## What this does not show (PRE_REGISTRATION §7, §9; results check F14)

- **Not an exclusion.** The arms are not PRESENT at measured, not certified, sensitivity. It is never "B is not a
  carrier", "no payload", "no message" or "no hidden order".
- **Outside the test:**
  - tables that vary only token edges;
  - letter carriers at B's per-place type count;
  - running-index keys of unknown period (Trithemius's own scheme keys by a running ordinal, not by place in the line);
  - homophones, random and junction-steered tables beyond the power map;
  - carriers like the missed ones (O 0.036–0.092).
- **No capacity claim.** Q2 is a description under one model. It is not room for, or a bound on, a message.
- **KB has no call.** Neither KB, nor KI, nor KIL is compared with τ, α or δ.
- **No mechanism.** Neither the profile-shape placement nor Q2 says B's place vocabulary is rule-generated rather than
  message-carrying. Such a reading is echo-class and needs the user's sign-off.

## Registry entry (decided 2026-12-12 under the user's 2026-12-10 delegation; entered at the next bookkeeping)

**New Tier-2 row** (a measurement; next free number at the bookkeeping, after PHASE_808–815's pending rows).

> **Position-keyed rank decoding: not PRESENT on the zone and band-with-last arms; the slot-band arm has no call
> (PHASE_816; measurement; pre-registered, locked at phase816-lock; sensitivity measured, not certified).**
>
> PHASE_775's rank decoding was run with ranks taken within the word's place in the line: zone (KZ); slot band 0 | 1 |
> 2 | 3–4 | 5–6 | 7–9 | 10+ (KB); slot band with the last slot as its own context (KBL).
> - The null: a key-aligned exact edge-frame permutation (EF-P), within folio × line type, among positions that share
>   zone, place context, first glyph unit and last two units.
> - R 5,000; H track, P text, line_key skeleton (21,610 certain tokens, 2,321 lines).
> - The gain G = dS_K − dS_K0, one-sided.
>
> **Calls.**
> - KZ: G −0.00267 (p_G 0.989; τ +0.00739). KBL: G −0.00058 (p_G 0.649; τ +0.00271). α 0.0033. Both not PRESENT.
> - KB: no call. A no-message MIN-D draw read PRESENT on it in certification. G +0.00012 (descriptive).
>
> **Sensitivity (measured; R1 failed on both arms).**
> - KZ detected 5 of 8 in-scope word carriers (h 1, aligned tables, zone-keyed): detected at O 0.099–0.298; missed at
>   0.092, 0.045 and 0.036.
> - KBL detected 14 of 16; it missed both Turkish carriers (O 0.036).
> - No lag wording on either arm.
>
> **Limits.**
> - EF-P holds token edges, so tables that vary only edges are invisible.
> - Class covered: word units, one spelling per place, aligned tables. Homophones, random and junction-steered tables
>   are covered only as far as the power map shows.
> - Not covered: letter carriers at B's per-place type count, and running-index keys.
> - A negative G is the fragmentation cost of a key finer than the structure and is not read.
>
> **Descriptive.**
> - Plain-EF K0 dS +0.00451 (z +2.84; C2093's quantity, on the line_key skeleton).
> - Profile shape: the multinomial null lies above B and every control. Placed among controls, B's per-place
>   rank-frequency profiles are less alike than those of every design carrier of the measured class (stream-poured,
>   h 1, aligned word carriers) on each armed key, and lie inside the no-message range. So B's per-place profiles
>   differ from those of the certified carrier class.
>
> No exclusion claim; never "B is not a carrier".

Q2 stays in this phase record, not in the row: it is exploratory, and a row is where it would most likely be read as a
bound.

**Scope notes:**
- **C2093.** "[Scope (PHASE_816, C21xx): the same rank decoding with keys by place in the line (zone; slot band with
  the last slot as its own context), under a key-aligned exact edge-frame null, is not PRESENT on both armed arms at
  measured, not certified, sensitivity. The slot-band arm has no call. On the zone arm, the K0 rescoring estimates this
  row's dS_K0 (+0.00453; plain EF +0.00451, z +2.84, on the line_key skeleton).]"
- **C2095.** "[Scope (PHASE_816, C21xx): place-keyed word tables were scored under a null that fixes every token's
  first unit and last two units, so tables confined to token edges are invisible there. This row remains the test of
  a payload at the first or second glyph unit.]"
- **C2091.** "[Scope (PHASE_816, C21xx): the case this row cannot see, word tables keyed by the word's place in the line
  (one plaintext word gives different tokens at different places), was tested by place-keyed rank decoding. It is not
  PRESENT on the zone and band-with-last arms at measured sensitivity (word units, one spelling per place, aligned
  tables). No exclusion claim.]"
- **STATUS_BRIEF §4.** Take "position-keyed word tables" out of "Untested" and give it a bullet: "Position-keyed word
  tables (Trithemius-style; zone, or slot band with the last slot): tested, not PRESENT at measured, not certified,
  sensitivity (word units, one spelling per place, aligned tables). The slot-band arm has no call. Tables varying only
  token edges, letter carriers at B's per-place type count and running-index keys remain outside the test
  (PHASE_816)."
  - The bullet says "not PRESENT, no exclusion claim".
  - "Running-index keys" and "edge-only tables" stay in the Untested list.

**No Tier-0 change.** A sentence such as "nor by position-keyed tables" would need the user's sign-off and is not
supported: the result is a not-PRESENT, not an exclusion.

## Files

| File | Role |
|---|---|
| `PRE_REGISTRATION.md` | v1.4 as locked: design, thresholds, certification result, pre-written readings, dispositions, pre-lock checks |
| `DESIGN_NOTES.md` | the v0 design notes |
| `scripts/key816.py` | rank decoding with place keys; EF-P and EF-K2-P nulls; transfer and profile shape |
| `scripts/gen816.py`, `scripts/cal816.py` | controls and carriers; the design calibration and the certification |
| `scripts/derive816.py`, `scripts/certify816.py` | threshold rules; certification verdict |
| `scripts/run816.py` | the locked run (`PHASE816_SMOKE=1`: within-folio shuffle) and the checksum step |
| `scripts/q2_816.py` | Q2 (exploratory; `--controls`, `--all`) |
| `results/cal816_design*`, `thresholds816*` | the design calibration and the thresholds |
| `results/cal816_cert*`, `cert816_verdict*` | the certification and its verdict |
| `results/input_checksums816.json` | the lock checksums |
| `results/run816.json`, `run816_log.txt`, `run816_stdout.txt` | the locked run |
| `results/q2_816_controls*` | Q2 on the comparators before the lock (second pass) |
| `results/q2_816.json`, `q2_816_log.txt`, `q2_816_stdout.txt` | Q2 with B (exploratory) |
| `results/audit/run816_smoke*` | the smoke |
| `results/audit/q2_816_controls_v1*`, `q2_816_controls_stdout.txt` | the first Q2 controls pass, and the second pass's stdout |
| `results/audit/lean_design_consult.md`, `lean_design_audit_v1.md`, `lean_confirmation_pass.md` | the pre-lock reviews |
| `results/audit/lean_results_check.md` | the results check (F1–F15) |
