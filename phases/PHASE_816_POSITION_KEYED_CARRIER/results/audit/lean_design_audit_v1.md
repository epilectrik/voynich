# PHASE_816 — lean-expert design audit of pre-registration v1 (formal; before calibration)

**Scope.** This audit covers:
- PRE_REGISTRATION.md v1;
- `scripts/key816.py`, `gen816.py`, `cal816.py`, `derive816.py`, `certify816.py` and `run816.py`;
- the parts of `key775.py`, `gen775.py`, `ef774.py`, `gen774.py`, `hr768.py`, `hr768v2.py`, `mind779.py`, `lsq815.py`,
  `fit815.py`, `naibbe_harness.py` and PHASE_786's `ctl786.py` that these scripts call.

It checks v1 against the v0 consult (`lean_design_consult.md`).

**What was not done, and what was seen.**
- Nothing was run and no module was imported.
- Three light reads were made:
  - `wc -w` on three plaintext source files;
  - a JSON read of `fit815.json`'s family-A `final` values;
  - a grep of `cal816_design_log.txt` for errors.
- That grep printed one line of the design log by accident: the KZ-keyed NT_la word carrier gives KZ G +0.0127 and
  KB G −0.0054 (z −4.5). It is a control, not B. No NEG value was seen, and no recommendation below depends on it
  (it is cited once, in N5, as an illustration).
- No statistic of Currier B was computed or read.
- Constraint facts come from the embedded registry.

**Overall.** The core machinery is correct:
- EF-P_K, the lookup decoding, the per-key K0 rescoring and EF-K2-P (item 1);
- the switch to banded slots, a legitimate use of the pre-written fallback (item 2).

Calibration should not start (or, since the design run has begun, should restart) until the two BLOCKING items below
are fixed:
- the pipeline drops failed control runs silently, and the four real-text controls will very probably fail on an
  import;
- the line- and paragraph-latent no-message controls that consult A3(c) asked for are not calibrated to B and are
  weaker than B's own structure.

The rest are SHOULD-FIX (mostly wording, vacuous passes and provenance) or NOTE.

**The design results so far.** The design log already holds 4 completed POS runs from the current code. Discard them
and re-run the design in full after the fixes. The fixes are to control code and to the error policy, not to the
threshold rules in `derive816.py` (commit 2e23f76c), and none of them is informed by design results.

---

## 1. The null and the lookup decoding — correct

### 1a. NOTE — SymTable is right
Under EF-P_K a sample permutes tokens only within cells (`key816.py:164-173`), and every cell lies inside one key
context (`extra` in the cell key, `:167`). It follows that:
- per-context token counts, global counts and the vocabulary (hence token ids) are unchanged;
- so each token's within-context rank, with ties broken by global count and then token id (`key775.py:107`), is a
  function of (token, context) alone;
- and so the lookup `T[tok, ctx]` (`key816.py:197-203`) equals a full decode.

Two runtime guards support this:
- the `-999` sentinel catches any sample that leaves its cell context;
- the `check=j < n_check` comparison (`:206`, `:233`) verifies the claim on the first two samples of every run.

### 1b. NOTE — per-key K0 rescoring is right
- `run()` builds one PCorpus per key (`key816.py:221`) and scores D0 (global ranks) and Dk on the same samples
  (`:231-233`).
- G_K = (S_K − S_K0) − mean over samples of (S_K − S_K0) (`:234-236`), and p_G is the exact one-sided count (`:242`).
- This is consult A1/C9 as asked.

### 1c. NOTE — EF-K2-P is exact
- `prev_e` (`key816.py:156-163`) is the previous position's last two units, and `'^'` at a line start or after a
  blocker.
- Every position keeps its own signature (first unit, last two units), so the previous position's last two units are
  fixed per position, and so are line boundaries and blockers. The cells therefore stay exact.
- The joined-string encoding of the two units is a function of the unit tuple, so at worst it coarsens; it does not
  break exactness.

### 1d. NOTE — EF-P_KZ is plain EF, so the KZ arm is only half blind
- `key_context` returns zeros for KZ (`key816.py:130-131`), so the KZ cell is (group, zone, signature), PHASE_775's
  cell.
- So dS_K0 on the KZ arm is C2093's quantity (+0.0045 under EF), up to the line_key skeleton change.
- §1 should state this, as consult F1 asked. §8 says it only for the plain-EF descriptive.

### 1e. NOTE — the within-band pooling term remains
EF-P_KB holds the band marginal, not the slot marginal inside a band (slots 3–4, 5–6, 7–9, 10+). Consult A1's pooling
term therefore persists within bands.
- It is bounded only by the NEG controls that carry slot-level composition: poschain and register keyed KI, and the
  KI-place scrambles (`gen816.py:398`, default `key='KI'`).
- This is adequate. Keep those KI-keyed NEG runs, and say in §2 that they, not the null, carry the within-band term.

---

## 2. The banded-key switch — legitimate

### 2a. NOTE — a legitimate use of the fallback
- **The trigger.** The fallback was pre-written: "effective movable < ~0.30 → bands 0|1|2|3–4|5–6|7–9|10+; key
  contexts and null cells the same bands". B's exact-slot effective movability is 0.222 / 0.237.
  - It is a structural count. It depends on B's token composition within (folio × line type, zone, slot, signature)
    cells, not on adjacency, so it reveals no order statistic.
  - The bands are the consult's own example, not tuned. That they land at 0.302 / 0.314, just above 0.30, does not
    matter: the rule is triggered by the exact-slot value.
- **The 50-sample carrier check** (KB z +9.4 against KI z +6.3) is power selection on a control. It cannot raise the
  false-PRESENT rate, because thresholds and certification come afterwards.
- **Declare in §9:**
  - which carrier the check used (plaintext, segment, seed) and that it lies in the design ranges;
  - the EF-K2-P movability check (0.04; G +0.0079 → +0.0020) and its carrier;
  - the R = 20 smoke values the `cal816.py` docstring cites (MIN-D+P7 and shuffled 815 at +0.002 to +0.003), which
    were seen before `derive816.py` was written.

### 2b. NOTE — TARGET is sound; one gap
- KB ← {KI, KB} certifies the band arm on exact-slot tables as well as band tables, which is the honest scope after the
  switch.
- KBL ← {KIL} has no KBL-keyed carriers at all: the word carriers use keys KZ, KI, KIL and KB (`cal816.py:70`).
- **Fix.** Add KBL to the word-carrier keys in both roles (h = 1, aligned), and TARGET['KBL'] = ('KIL', 'KBL').
  Otherwise the arm "built for" band+last tables is certified only on exact-slot+last tables.

---

## 3. BLOCKING items

### B1. BLOCKING — failed control runs are dropped silently, and the real-text controls will very probably fail
**The error policy.**
- `run_one` catches every exception and marks the run `status: error` (`cal816.py:265-266`).
- `derive816.py:42` and `certify816.py:35` keep only `status == 'ok'` runs and merely list the errors.
- Consequences:
  - NEG_K can be a maximum over an incomplete set, so τ is too low.
  - R1 can pass with in-scope carriers missing.
  - R2 can pass with specificity controls missing.
  - In every case nothing stops.

**A concrete failure.** `text_corpus` loads `ctl786.py` by file path (`cal816.py:150`), and `ctl786.py:17` does
`import ls786`.
- Nothing in the 816 import chain puts `phases/PHASE_786_LINE_START_AVOIDANCE/scripts` on `sys.path`. Only `lsq812`
  does (lsq812.py:36-38), and it is imported only when a `cipher815` run has already executed in the same worker.
- With `maxtasksperchild=10` and the text specs about 70 tasks after the cipher815 specs, the four text controls
  (Aberdeen, Brunschwig 1500, gibberish, Codex Seraphinianus; consult A3 h) will almost certainly raise
  `ModuleNotFoundError`.
- Whether they do depends on the worker schedule, so the outcome is also non-deterministic.

**Other error paths that would also drop silently:**
- letter ranges past the end of a text (`gen816.py:120`);
- `segment_stream`'s range assert;
- the `cipher815` lambda / verification asserts (`gen816.py:483-487`);
- the assert in a short plaintext.

**Fix:**
1. Insert the PHASE_786 scripts directory into `sys.path` before `_imp('ctl786', ...)`, or `_imp('ls786', ...)` first.
2. `derive816.py` and `certify816.py` refuse to write thresholds or a verdict if any run has `status != 'ok'`; they
   exit and name the runs.
   - If a run cannot be repaired, the pre-registration must say what replaces it, before re-running.
   - Do not allow a "derive anyway" path.
3. `run816.py` asserts that `thresholds816.json['errors']` and `cert816_verdict.json['errors']` are empty.

### B2. BLOCKING — the line- and paragraph-latent no-message controls are weaker than B's structure (consult A3 c is not met)
**What the pre-registration claims.** The disposition table says A3(c) is in the NEG set.

**What the code has.**
- `line_register` (`gen816.py:355-395`) gives each line one of 4 bins of its q-initial share.
  - That is one axis.
  - It is not calibrated to B's line homogeneity (C1214; PHASE_779 P1u: B 0.962 pp, MIN-D 0.199, z +12.6).
- No paragraph-palette control exists. Yet C2097 places B outside MIN-D on within-folio paragraph PREFIX composition
  (C1811/C1812, z +6.9), and EF-P's group is folio × line type, not the paragraph.

**Why it decides calls.**
- B's PRESENT-CLUSTERED branch reads "place-keyed relabelling of line-clustered units".
- Its no-key alternative is "place-dependent vocabulary plus line- or paragraph-level clustering". That is exactly what
  these controls must bound, and NEG_K is the only thing that bounds it.
  - R2 cannot catch it either, because the same weak family is re-run in the certification.
  - LTWINs are, correctly, outside R2, so nothing else bounds this route.
- A rarity register is the case to worry about (C747/C803-type rare-heavy lines inside body lines). Common lines are
  high-rank at every place and rare lines pool at 21+, so place-relative ranking can align across places better than
  global ranking.

**Fix (cheap; the code exists).** Add MIN-D plants from `mind779.generate_mh` to both roles, at B-matched strengths
read from PHASE_779's plant ladders (registered B values, not new B statistics):
- **P1** (line memory), matched to P1u 0.962;
- **P2** (paragraph palette), matched to C1811's JSD 0.2282;
- **P10** (per-line hapax propensity), matched to the hapax dispersion if a non-zero λ is B-matched, otherwise at the
  PHASE_779 MDE strength;
- plus one stronger setting of each, as done for P7/P11.

If a B-matched λ is not on record, take it from the PHASE_779 ladder files and declare the choice.

**Optionally**, give `line_register` a richer latent: k-means on line glyph-unit composition (about 8 clusters) on the
other folio half. Report each plant's P1u (or JSD) beside B's registered value.

---

## 4. SHOULD-FIX

### S1. Thresholds (`derive816.py`) — the δ fallback and a non-positive ORD
- **Line 94-95.** If no within-line twin reaches τ, δ = ORD/2. That value is invented: no control calibrates it.
- **Lines 91-99.** ORD (the minimum ordered index over PRESENT in-scope carriers) can be ≤ 0, for example for carriers
  of text with line-level topic clustering. Then δ ≤ 0, and any PRESENT with a slightly negative ordered index reads
  ORDERED.
- **Fix:**
  - No lag wording unless ORD > 0 and at least one design LTWIN (or line-latent NEG run, B2) has G ≥ τ_K/2.
  - Take LTW_K as the maximum ordered index over those runs.
  - Report the null SD of the ordered index (from `gv` at lags 1 and 3–5) beside every value.

### S2. Certification (`certify816.py`) — vacuous passes
- **R1** passes with zero in-scope carriers (`:61`, `not miss`). If O_S is above every certification plaintext's O,
  "every in-scope carrier is PRESENT" holds over an empty set, and §7's "at the certified power" then claims a power
  that was never tested.
  - **Fix.** R1 requires n_in_scope ≥ 3 per arm; otherwise R1 FAILS and the reading says the arm's sensitivity was not
    certified.
- **R3** (`:57-59`) passes when no in-scope carrier is PRESENT and no twin fires.
  - **Fix.** Require at least one PRESENT in-scope carrier that reads ORDERED.

### S3. Controls — KZ-keyed twins missing
- TWIN and LTWIN are generated only with keys KI, KB and KIL (`cal816.py:98-104`).
- So the KZ arm's δ, and its share of R2's within-folio twins, are calibrated on twins keyed for other arms.
- **Fix.** Add KZ-keyed TWIN and LTWIN, word units, in both roles. Add KBL twins with the KBL carriers (2b).

### S4. Controls — `line_register` writes B's own token when a pool is empty
- `gen816.py:392-393` falls back to `w`, B's token at that position.
- That is rare (only an empty (register, place) pool in the other half), but a control must never carry B's tokens in
  B's positions.
- **Fix.** Fall back to a draw from the other half's global pool, and count and log the fallbacks (they should be 0).

### S5. Controls — PHASE_815 pinning and calibration provenance
- **Pinning.**
  - `FIT815['A/P-NH']` has no lambda pin (`gen816.py:462-463`).
  - `nu` and `null_kind` are not checked for either fit.
  - `fit815.json` is modified and uncommitted in the working tree (git status; about 2,000 changed lines) while
    PHASE_815's null-family fits are being extended.
  - The current family-A values are A/P-NH (1.6094, 2.3594, 2.1094, 1.6562, nu 0).
  - **Fix.** Pin all four lambdas and nu for both fits. Better still, record the sha256 of `fit815.json`'s family-A
    sub-dicts and assert it at run time.
- **Provenance.** `cal816.py` records neither git HEAD, nor dirty status, nor module checksums (consult C8).
  - **Fix.** At the start of each role, write HEAD, `git status --porcelain` for the imported files, and sha256 of:
    gen816, key816, key775, ef774, gen775, gen774, hr768, hr768v2, mind779 and `fidelity779.json`, lsq815 and
    `fit815.json`, naibbe_harness, ctl786 and ls786, and the plaintext source files.

### S6. Controls — design/certification disjointness is not asserted
- §3 says "the ranges are checked by assertion". No assertion exists in `cal816.py`.
  - `letter_stream` and `segment_stream` only refuse to run past the end of a text.
- **The tight case is SISMEL letters.** The design takes them from word 65,000 and the certification from word 70,000
  (`cal816.py:52-53`).
  - The design range ends near word 69,300 at about 5 letters per word.
  - It reaches 70,000 if SISMEL averages fewer than 4.32 letters per word after `norm_letters`.
- **Fix:**
  - Record each run's consumed range (already in `info['range']`).
  - Before the certification writes anything, assert that every certification range of every plaintext is disjoint
    from every design range of that plaintext.
  - Move the SISMEL certification letter offset to 75,000.

### S7. Controls — no junction-steered verbose message control is counted in R2
Excluding PHASE_815's real-order cipher from R2 is justified (`certify816.py:9-10`): it is zone-steered, so it is
softly keyed by a place the arms resolve (slot 0, the last slot).
- But it is also junction-steered (λJ 1.55), which is a non-place key. R2 holds K1-keyed word ciphers and unsteered
  Naibbe, but no verbose cipher steered only by junction.
- **Fix.** Add to both roles a PHASE_815 cipher with real order and (λJ as fitted, λZ = λL = λD = 0), counted in R2.
- **§7 wording.** If the zone-steered cipher fires an arm, say that the arm does not distinguish zone-steered homophone
  choice from slot or band keying.

### S8. Pre-registration §7 — the scope of "not PRESENT" is wider than certified
"Ranking within the place in the line realigns no order in B at the certified power" omits four limits.
- **Edges.** EF-P holds every token's first unit and last two units. The test sees only order among tokens that share
  edges, zone, place context and folio × line type. A place-keyed table that varies only token edges is invisible.
  - That edge case is partly covered by C2095 for the first unit only.
- **Certified class.** Word units, one spelling per place, aligned tables, O ≥ O_S, and keys in TARGET.
- **Fragmentation cost.** A key finer than the true structure gives G < 0. The KZ carrier on the KB arm reads z −4.5.
  So a not-PRESENT with negative G does not exclude keying at a coarser grain.
- **Already-stated exclusions.** Letter carriers at B's type count and running-index keys.

**Proposed wording.** "Ranking within the place in the line (arms KZ, KB, KBL) does not realign order among tokens that
share their edges, zone and folio × line type above the certified threshold. Certified for … (power map)."

**The §7 clause on non-place-keyed message controls** ("if the confusion matrix shows non-place-keyed message controls
firing that arm …", lines 188-189) cannot apply as written:
- such controls are R2 controls, and an R2 failure withdraws the call;
- the confusion matrix holds only place-keyed carriers.
- **Fix.** Rewrite it for the two cases that can occur: the zone-steered 815 cipher (S7), and cross-key confusion among
  place keys (R4).

### S9. Pre-registration §8 / `key816.py` — the descriptives claim more than they can show
**Transfer** (`key816.py:295-319`).
- Even- and odd-start pairs differ only by parity, and by the edge pair (0,1).
- A smooth position-invariant habit transfers exactly like a carrier. Only parity-alternating or edge-confined
  dependence fails to transfer.
- It is also scored on K-symbols alone, so it cannot separate key realignment from order K0 already sees.
- **Fix:**
  - Report the transfer of K0 and the transfer gain (K − K0) against the same EF-P_K samples.
  - Reword §8 to say "separates parity- or edge-confined dependence from dependence shared across slots", not
    "place-specific habits do not transfer".

**Profile shape** (`key816.py:330-366`).
- The null treats each place's tokens as independent multinomial draws. Real plaintexts are bursty (topic, folio
  vocabulary, C531), so a stationary carrier of real text sits above the null too.
- So "a bijective carrier with a stationary unit distribution sits inside the null" is false for the carriers
  actually used, and "B above null" will not separate B from a carrier.
- **Fix.** Compute profile shape (and transfer) on the design and certification h = 1 carriers and on the NEG runs
  (controls only, so this is allowed). Report B's value against the carriers' distribution, not only against the
  multinomial null.
- **Scope.** If B lies above every carrier, the not-PRESENT scope should add that B's per-place profiles differ from
  those of the certified carrier class.

### S10. Lock (`run816.py`) — what the checksums cover
- **The transcript file is not checksummed** (`run816.py:51-58`; `voynich.py` is). The B skeleton depends on it.
  - **Fix.** Add the transcript file, and store the expected skeleton sha256 (lines, folios, types) in the checksum
    file at the lock. The run then asserts the value it records (`:135-136`).
- **Checksum file vs tag.** `provenance()` compares files with the checksum file, but not the checksum file with the
  tagged commit.
  - **Fix.** Assert that `git show phase816-lock:<checksum file>` equals the file on disk, and that
    `git diff --quiet phase816-lock -- <inputs>` holds.
- **Imports through the junction.** Modules imported through the hard-coded `C:/git/voynich` (a junction to this
  checkout) are checksummed only if `Path.resolve()` resolves the junction (`:55`).
  - **Fix.** Assert that key775, ef774, gen775, gen774, hr768, hr768v2, c957_joint_null_n5, naibbe_harness and tu767
    are all in the checksum set.

---

## 5. NOTES

### N1. SIZE is a code check, not a size check
- SIZE scores an EF-P_K draw of a habit3 stream under the same cells (`cal816.py:252-257`), so the scored corpus is
  exchangeable with its own null draws. p_G is uniform by construction.
- It verifies the code (lookup, cells, p formula), not the null against B-like processes. That is NEG's job.
- §3 should say so.
- Consult D5's other half, p_G of the within-folio twins, should be added to the size report.

### N2. NEG mixes skeletons
- M1, Timm, MIN-D and 815 (2,299-line skeleton) and the real texts (their own lines) have G null SDs that differ from
  B-skeleton runs. A small corpus can set NEG_K by noise.
- That lowers power and does not raise false PRESENTs.
- Report NEG_K restricted to B-skeleton runs beside the full NEG_K, and each run's G_sd and frac_effective (already
  logged).

### N3. Conservative but undeclared choices in NEG
- **Plants above B's strength.** P7 λ 0.5 and P11 λ 0.5 are well above B-matched strength.
- **Replay of B's bigrams.** habit3/habit3b are not cross-fitted, so they replay B's frequent within-line bigrams. If
  B carried keyed order among frequent tokens, these runs would partly reproduce it and raise NEG.
- Both push τ up: they cost power and are not a false-PRESENT risk. Declare both in §9.

### N4. Exposures to add to §9
- The B place scrambles (within section × line type, slot, and within folio, slot) are scored in design and
  certification. They carry B's composition and no order. Declare them, beside the per-place lists.
- **"Codicillus is certification-only"** (§3, line 86) holds for POS carriers only:
  - P-REC is the plaintext of the design Naibbe and PHASE_815 controls (`cal816.py:109-112`, `:132-134`);
  - within the certification, the LAT_rec word carrier and the P-REC line-aligned letter pour both start at the
    text's beginning.
  - Say so. It is harmless, because those design controls carry no plaintext order into thresholds.
- **This audit's exposure.** It saw one design-log line (above).

### N5. Fragmentation cost and negative G
The single control line seen (KZ carrier, KB G −0.0054, z −4.5) shows how large the wrong-key penalty can be. Arms
are one-sided, which is right. The not-PRESENT wording (S8) must not read G < 0 as evidence against keying.

### N6. The call output does not carry the R1 rate
`run816.py` `call()` gives no R1 rate for an arm that failed R1 but kept its call (§6). Add the certification rate to
`res['calls']`, so that the write-up cannot omit it.

### N7. Lag-1 pairs and longer lags treat blockers differently
Lag-1 pairs drop pairs that touch a blocker. Lag-d pairs (d ≥ 2) span blockers. This is consistent between data and
null, so it is harmless; state it once.

### N8. Q2 is not written yet
- Write and commit Q2's script (folds, smoothing, factors per consult E3) before it touches B.
- Label its output exploratory, since it runs after the confirmatory run.

### N9. Descriptive p-values
Arms KI/KIL, EF-K2-P, plain EF, transfer and profile shape print p-values. Add a §7 rule: descriptive p-values are not
read as calls and are not combined with the confirmatory arms.

---

## 6. Item-by-item answers to the brief

| Question | Answer |
|---|---|
| 1. SymTable, K0 rescoring, EF-K2-P | Correct (1a–1c). KZ's K0 half is known (1d). |
| 2. Banded switch, TARGET | Legitimate fallback use; declare the checks (2a). TARGET is sound; add KBL carriers (2b). |
| 3. Thresholds | δ = ORD/2 fallback and ORD ≤ 0 edge (S1). Fewer than 3 in-scope carriers → descriptive is correct, but errors can create it silently (B1). |
| 4. Certification | R1 and R3 vacuous passes (S2). The 815 real-order exclusion is justified for its zone component; add a junction-only 815 to R2 (S7). LTWINs are correctly outside R2; that makes B2 necessary. |
| 5. Controls, generators | ls786 import failure and silent drops (B1); line- and paragraph-latent controls (B2); B-token fallback in `line_register` (S4); 815 pinning (S5). No other generator bug: `position_keyed`, line-aligned pours, within-line twin, poschain (orders 1, 2), the `mind()` tuple mapping (matches `mind779.generate`'s positional signature, R2Lw sequential with replacement, others MH 10 sweeps; locked kappa from `fidelity779.json`), `cipher815` (sr 0 and H-F noise as in `fit815.py`; no spaces in the plaintext lines), `habit_hidden`, SIZE and `text_corpus` (apart from B1) are as described. |
| 6. Disjointness, seeds, skeletons | Seeds disjoint (design 816.000M + 1000·i, certification 816.500M). Ranges disjoint except a possible SISMEL letter overlap, and not asserted (S6). Skeleton mix declared; see N2. |
| 7. `run816.py` | Call logic correct. Lock checks need the transcript file, a tag-consistency check and an import-resolution check (S10). Transfer and profile shape need carrier references and rewording (S9). The smoke is fine (a within-folio shuffle carries no order). |
| 8. Pre-registration text | Not-PRESENT scope (S8); "ranges checked by assertion" (S6); "Codicillus certification-only" (N4); the §7 confusion-matrix clause (S8); the SIZE description (N1); transfer and profile-shape claims (S9). |
