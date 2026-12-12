# PHASE_816 — lean-expert design consult (read-only; not the formal lock audit)

**Scope.** This consult covers pre-registration v0, DESIGN_NOTES.md, `scripts/key816.py` and `scripts/gen816.py`. It
also read PHASE_775's INDEX.md, PRE_REGISTRATION.md, `key775.py` and `gen775.py`, and PHASE_774's `ef774.py`. Two
library calls were checked: `gen774.py` (`plain_stream`, `twin_stream`, `synthetic_strings`, `plaintext_words`) and the
PHASE_756 `load_primary` loader.

**What was not done.**
- Nothing was run (machine under HOLD). Every sign or size argument below is analytic and must be confirmed on controls.
- Constraint facts come from the embedded registry; `context/` files were not opened.

**Overall.** The plan reuses PHASE_775's certified machinery sensibly, but it is not ready for calibration.
- **BLOCKING (3):**
  - The null, as written, does not do what §2 says for KI/KIL.
  - The no-message set lacks the processes that can give G > 0 without a message under place keys.
  - The decision and reading rules (§4) are missing.
- **The rest** are SHOULD-FIX or NOTE.

---

## A. The null (question 1)

### A1. BLOCKING — EF does not hold the place→vocabulary marginal for KI/KIL; fix the null and the wording
- **What EF holds.** ef774's cell is (folio × line type, zone, first glyph unit, last two units).
- **KZ is clean.** Zone is in the cell, so every (group, zone) token multiset is preserved. Each token's KZ rank is then
  identical in data and null, and dS_KZ is a pure order statistic.
- **KI and KIL are not.** Only slot 0 (zone 0) and, for KIL, the last slot (zone 2) are held. Medial tokens move freely
  between slot 1 and slot 9 inside a cell.
  - So the null destroys the per-slot token marginal of the medial zone.
  - A place-keyed table creates exactly that marginal, and so do B's no-message position habits inside an edge class:
    the e-run medial gradient (C1566/C1671; PHASE_779 P11 z +16.5 outside the MIN-D sampler) and C1428/C1460.
  - The decoder re-estimates per-slot ranks on these blurred marginals, so dS_KI mixes order with a marginal
    ("pooling") term.
- **dS_K0 picks up the same term.** Adjacent tokens share a slot neighbourhood, so per-slot composition alone gives MI
  between adjacent global ranks, and EF removes it within the zone.
- **Expected effect (analytic).** The pooling term should be larger for K0 (token identity varies with slot) than for
  KI (within-slot ranks normalise identity), so G is biased negative, i.e. conservative.
  - Its size is unmeasured.
  - Its sign is not guaranteed: per-slot profile shapes differ, e.g. the position-2 header effect (C1787).
  - Part of C2093's dS_K0 (+0.0045) may be this term. That is untested.
- **The wording is wrong.** §2 and the key816 docstring say EF "keeps every position's place … and destroys which token
  fills a keyed place". That is true of position labels, but EF also destroys the place→vocabulary marginal.

**Fix (recommended): EF-P, a null aligned with each key.**
- **Cells.** Add the key context to the cell: (group, zone, key context, first unit, last two units).
  - KI: min(slot, IMAX).
  - KIL: the same, with the last slot as its own context.
  - KZ: plain EF.
- **What it buys.** Under EF-P every token-position keeps its K0 symbol and its key-decoded symbol.
  - dS becomes pure order.
  - The MI marginals are identical in data and null, so plug-in bias cancels.
  - Symbols can be decoded once and then only permuted, which is faster.
- **Per-key samples.** Compute G_K = dS_K − dS_K0 with both terms under the same EF-P_K samples, with K0 rescored under
  each key's null. Today's `run()` shares one EF sample set across all keys.
- **Keep plain EF** as a descriptive arm comparable with C2093.
- **Implementation.** `ef774.Corpus` builds cells from `vsig`, which is per vocabulary word, so slot cannot enter through
  `sig`. Subclass Corpus with a per-position extra key array.
- **Feasibility.** Movability will drop: C2095's quintile-keyed EFq had 0.388 movable against 0.587 for EF-F.
  - Before calibration, report `frac_movable` and **effective** movable (positions in cells holding ≥ 2 distinct tokens)
    per key on B's skeleton and on the design carriers. This is structural; declare it as exposure.
  - Pre-write a fallback chosen on controls only: if effective movable < ~0.30 or design power collapses, use slot bands
    (e.g. 0 | 1 | 2 | 3–4 | 5–6 | 7–9 | 10+).
  - The key contexts and the null cells must then be the same bands.
- **If plain EF is kept instead.** Bound the marginal term before setting thresholds, using within-place scrambles of B
  at levels coarser than the cell plus position-profile plants (A3 g, b), and put them into NEG. G would still mix two
  things, so EF-P is preferred.

### A2. SHOULD-FIX — EF does not hold word-ending routing (C2082)
- **What EF holds.** It keeps every position's own edges, so the previous token's last two units, and hence 775's K2
  context, are held at every position.
- **What it destroys.** Which class follows a given ending beyond the first glyph. That is why C2094 needed EF-K2.
- **The new risk under place keys.** Ranking within the edge places (zone 0; the last slot under KIL and KZ) puts place
  specialists into the top 20. Under K0 these tokens pool at 21+. Examples: -m final (C1486, C1434), LATE ar/al/or
  (C539), articulated starts (C1417).
  - Routing among those specialists is visible to KZ/KIL and invisible to K0.
  - That is a no-message route to G > 0.
- **Weight.** 775's rule ("anything carried by token identity is seen better by global ranks", so G is pushed down)
  covers the bulk. Place specialists are the exception.
- **Fix, either of:**
  - **EF-K2-P:** add the preceding token's last two units to the cell (C2094 precedent; memo: an exact null must fix
    every boundary rule the generators use).
  - **Or keep EF-P** and require that routing-bearing no-message controls with place-specialist vocabulary (A3 b) stay
    below τ.
- **Sensitivity cost.** Under a carrier, the preceding ending is a function of the previous unit, so EF-K2-P holds part
  of the message. Calibrate both nulls on design controls.
- **Choice rule (write it now):** take the null whose no-message runs never exceed NEG, and among those the one with the
  highest POS.

### A3. BLOCKING — the no-message set must contain what can make G > 0 without a message under place keys
Add the following, with fresh seeds per role.

- **(a) PHASE_774/775's set.** habit3, habit3b, section- and folio-fitted habit3, habit2, M1, unseeded Timm, Naibbe GV1.
  These give continuity with C2093.
- **(b) Position-aware chains.** P(t_i | last two units of t_{i−1}, place context), with backoff, keeping place
  specialists, plus a second-order variant.
  - **Leakage.** A token-level chain conditioned on (previous token, slot) and fitted on B replays B's sparse
    slot-specific bigrams. Its S_KI then previews B's own (memo: calibration models from test data leak).
  - **Fix.** Fit at ending level, as 775's continuation lists are, and cross-fit: fit on odd folios and generate into
    the even folios' skeleton, and the reverse. Declare the exposure.
  - **Relevance.** C1361 (flagged) has 11 position-locked bigrams at the correct correction, 5 of them beyond the source
    class's profile. Place-specific adjacency habits exist in B.
- **(c) Line-latent / line-clustered plants on B's per-place profiles.**
  - Give each line a latent (composition mixture, rarity level), calibrated to B's line homogeneity (C1214; PHASE_779
    P1u 0.962 pp, outside MIN-D at z +12.6), with no order.
  - 775's audit had a keyed relabelling of a line-clustered stream PRESENT in 2 of 15 runs.
- **(d) Interior habits EF does not hold.**
  - Adjacent e-run class persistence (P7, z +7.5 outside MIN-D) combined with the medial e-run gradient (P11).
  - qo/ch-sh alternation is held by `sig` (first unit), so it is lower priority.
- **(e) PHASE_779 MIN-D variants.** R2L, R2L+H (line-type zone tables), R2Lmemo (per-word zone tables) and R2Lw:
  zone-level position dependence plus routing, no message.
- **(f) PHASE_815's steered verbose cipher with shuffled chunks** (position-dependent vocabulary and coupling, no order).
  - Pin it by commit and checksum: its fit is being re-run, and `fit815.json` is modified in the working tree.
  - Its unshuffled version belongs in A4.
- **(g) Within-place scrambles of B at levels coarser than the null cell.**
  - Within (section × line type, slot), ignoring `sig`: breaks coupling.
  - Within (folio, slot), ignoring line type.
  - Scrambles at the null-cell level are null draws, so they serve only as a size check (p_G should be uniform; D5).
- **(h) Natural texts and gibberish with their own line breaks.** Aberdeen Bestiary, Brunschwig 1500, Gaskell–Bowern
  gibberish, Codex Seraphinianus: real position effects (line-initial capitals, hyphenation), with order but no place
  key. G should be ≤ NEG.
- **(i) Twins.** Within-folio twins (C7), and within-line twins as a separate class (B2).

**Rule.** NEG_K = the maximum G_K over the design runs of (a)–(h). Control the false-PRESENT rate family-wise across
keys: no design or certification no-message run may be PRESENT on any arm.

### A4. SHOULD-FIX — cross-key specificity
- **Message-present controls that are not place-keyed:** plain word codes; 775's K1/K2-keyed ciphers; Naibbe;
  PHASE_815's cipher with chunks in real order.
- **Confusion matrix:** carriers keyed by each place key, decoded by every key.
- **Why it matters.** In 775, K2 ciphers were PRESENT on the K1 arm in 3 of 6 runs. If a K1-keyed cipher fires the KI
  arm, the arm does not identify place keying, and §4's wording must say so.

---

## B. Decision rules and readings

### B1. BLOCKING (before the audit) — write §4
- **Per-arm table:**
  - PRESENT: G_K ≥ τ_K and p_G ≤ 0.01 / n_arms.
  - Otherwise: descriptive, with no exclusion claim.
- **Make the arms one-sided from the start.** That was 775's fallback after its R1 certification failure; declare it
  now, with no re-tuning on certification segments.
- **Permutation count.** With 3 arms the locked run needs R ≥ 2,000 (p_G ≤ 0.0033; minimum attainable p 0.0005).
  `run()` defaults to R = 200; that is fine for design only.

### B2. SHOULD-FIX — separate "ordered" from "clustered by line"
- **Pre-register a lag profile:** G at lag 1, lag 2 and lag ≥ 3 within the line, on the same samples.
- **Wording rule:**
  - PRESENT-ORDERED if G_lag1 − mean G_lag≥3 ≥ δ;
  - PRESENT-CLUSTERED otherwise.
- **Calibrate δ** on within-line twins (keyed, clustered by line, no order) and on carriers.
- **Why it is load-bearing.** B's lines are homogeneous (C1214), and keyed relabelling of a line-clustered stream fired
  in 775.

### B3. NOTE (recommended locked descriptives) — two checks that separate a place-keyed relabelling from place-specific habits
1. **Transfer.**
   - Estimate the decoded-rank bigram dependence on one set of slot pairs (e.g. even starting slots) and score it on the
     other set, against the null.
   - A carrier's dependence transfers, because the same hidden bigram structure sits at every place.
   - Place-specific habits do not transfer.
2. **Profile shape.**
   - A bijective carrier with a stationary unit distribution gives the same sorted rank-frequency profile at every place.
     Test this with a multinomial null drawn from the pooled profile.
   - C803 (rare share 1.7× at line edges against the middle) suggests the edge profiles already differ. A stationary
     bijective KZ carrier would then fit B only if homophony varied by place (see F1).

Both are statistics of B, so they belong in the locked run only.

---

## C. Code review (question 2)

### C1. NOTE — PosDecoder: no result-changing bug found
- **Inheritance.** It inherits the pair arrays and `gcount` correctly.
- **Contexts.** They are fixed per position, which is right, because positions do not move.
- **K0.** The K0 path is identical to 775's K0. On B, with the same skeleton, cells, R and seed, dS_K0 therefore
  reproduces C2093 (+0.00451) exactly. That half of G is not blind (F1).
- **Tie-break.** `gcount` is invariant under EF, since folio multisets are preserved.
- **KIL.** `zone == 2 → IMAX + 1` matches `gen816.place_of`, including one-token lines and lines that end with a
  blocker.
- **IMAX pooling.** Slot ≥ 10 is pooled the same way in the decoder and the generator.
- **Blockers.** They count as slots consistently across key816, gen816 and ef774's zones.

### C2. SHOULD-FIX — the skeleton may merge lines
- **The fault.** The skeleton comes from PHASE_756 `load_primary`, which keys lines by (folio, line). A line number
  reused in another P block is merged into one "line" (the pre-v7.50 `line_key` fault; CLAUDE.md lists 14 B folios that
  reuse numbers).
- **Effect.** In 775 this cost one spurious junction per merge. Here it mis-assigns the slot indices and zones of the
  second block, and slot index is the key.
- **Fix.** Before calibration, count the keys whose tokens span more than one `line_key` (structural).
  - If the count is above zero, build an 816 skeleton grouped by `line_key` and ordered by `line_seq`, and rebuild the
    line types.
  - `gen775.b_line_types` asserts the old skeleton's lengths, so the new skeleton needs its own loader.
  - State the count either way.

### C3. SHOULD-FIX — `letter_stream` wraps the plaintext silently
- **The problem.** `words[i % len(words)]` cycles the text. `gen774.plain_stream` refuses to cycle because cycling
  manufactures repeats and order.
- **Fix.** Assert that offset + words used ≤ len(words), and record the word range consumed (about 4–5k words per letter
  carrier).
- **Disjointness.** Define disjoint design and certification segments on word ranges. Do not reuse a range across roles
  or across unit types.

### C4. SHOULD-FIX — letter units are not normalised
- **Case.** Lower-case every letter (`ch.lower()`).
- **Orthography.** Decide on accents (Dante's à/è) and on Latin u/v and i/j.
- **Report** the alphabet size per plaintext. Otherwise unit counts and O vary with orthography, not with the language.

### C5. SHOULD-FIX — `position_keyed` does not check the stream length
- Assert `len(stream)` == the number of certain slots, as gen774 does.
- Today extra units are silently ignored, and a short stream raises StopIteration mid-line.

### C6. NOTE — the `b_place_lists` cache is keyed by key only
- Any call with another skeleton (section subsets, scrambles, the halves used for cross-fitting) returns the first
  skeleton's lists.
- Key the cache by (key, a hash of `sk['lines']`).

### C7. SHOULD-FIX — `shuffled_twin` shuffles globally
- 774/775's twins shuffle within each folio (`gen774.twin_stream`), which keeps folio topic concentration as a real
  carrier would.
- Make the within-folio twin the main twin, keep the global one as an extra, and add the within-line twin (B2).

### C8. NOTE — hard-coded import root
- `key775`, `gen775`, `gen774` and `hr768` hard-code `ROOT = C:/git/voynich`. That path currently shows this checkout's
  files (the PHASE_816 files appear under it), so the imports resolve to this tree.
- **For the lock:**
  - checksum every imported module: key775, gen775, gen774, ef774, hr768/hr768v2, the PHASE_756 loader, the Naibbe
    harness, PHASE_815's generator;
  - have `verify_lock` confirm they resolve inside the locked tree.

### C9. NOTE — one shared sample set
`run()` scores every key on one EF sample set. Under A1 this becomes one sample set per key, with K0 recomputed under
each.

### C10. NOTE — lines that begin with a blocker
- The first certain token of such a line gets slot 1 (zone medial), not a line-start context. 775 used '^' after a
  blocker.
- Harmless, because B and the controls are treated alike; state it.

### C11. NOTE — KI is not a refinement of KZ
- Each KI index context mixes final-zone and medial tokens at that index; KIL fixes only the last slot.
- **Descriptive:** report dS_KI − dS_KZ.
- **Right-anchored key.** Consider a key KR that counts the index from the line end, as a descriptive or as an arm. B's
  strongest positional effects sit at the line end (C1566's Q3→Q4 step, C1486, C1427, C1235). As an arm it adds to the
  multiplicity.

---

## D. Calibration (question 3)

### D1. SHOULD-FIX — positive classes and ranges
- **Words: h = 1, 2, 4.** At h = 1 the type count is B-plausible: a plaintext segment has about 5k types; B has
  4.3–5.1k (C2085).
- **Letters: h must reach a B-plausible type count.**
  - At h = 1 there are about 26 types per place, against B's 5,141 types per 20k tokens (C2085). Certifying there
    certifies an implausible region.
  - Run h ∈ {1, 2, 4, 8, 16, 32}, plus the h that matches B's per-place type count.
  - Rank decoding should fail as h grows: a unit's homophones fill h consecutive ranks, so the top 20 ranks hold the
    homophones of the first 20/h units in sampling-noise order. Homophony keeps the true MI, but ranking does not merge
    homophones (homophony-invariance memo).
  - If that is what happens, the power map must say that Trithemius letter carriers with B's type count lie outside the
    test.
- **Tables:**
  - **B-aligned** (current).
  - **Random bijections** of B's per-place tokens. Decoding is invariant to the table; EF is not, because cells depend
    on `sig`.
  - **Junction-steered homophones:** among a unit's h homophones, pick the one whose first unit best follows the
    previous ending under B's junction table. This is the realistic class, since any generator of B must reproduce
    C1212/C1563.
- **Plaintexts:**
  - **Target genre first:** Codicillus recipes, Mesue, SISMEL, Rupescissa; then the NTs. NT controls overstate power
    for recipe text, and 775's misses included Mesue.
  - **Line-aligned pours** (one verse or one recipe item per B line: Dante verses, recipe items) are 775's failure mode
    transposed. When P(u | place) ≠ P(u), rank alignment breaks; key816's docstring assumes the unit distribution is
    the same at every place.
- **Low-O hidden streams:** place-keyed spellings of a B-like habit stream. 775 missed 4 of 4 keyed habit streams;
  these set the lower scope.
- **Keyed streams with no order:** the within-line twins (calibrate B2).

### D2. SHOULD-FIX — thresholds
- **Per arm:**
  - NEG_K = the maximum over the A3 design runs;
  - POS_K = the minimum over in-scope design carriers (true key, h = 1, O ≥ O_S);
  - τ_K = their midpoint, set only if NEG_K < POS_K. Otherwise the arm stays descriptive.
- **Fixed on design runs only, before certification:** O_S, the choice between EF-P and EF-K2-P, and any slot-band
  fallback.
- **Report** effective movability for every control.

### D3. SHOULD-FIX — certification on disjoint segments
Fix the criteria in advance and use fresh seeds.
- **R1 (sensitivity).** State the share of in-scope h = 1 carriers that must be PRESENT on their true key, and declare
  the fallback now: if R1 fails, the arms stay one-sided and nothing is re-tuned.
- **R2 (specificity).** No no-message run, within-folio twin, plain code or unkeyed message control is PRESENT on any
  arm.
- **R3 (lag rule).** Within-line twins read CLUSTERED and carriers read ORDERED.
- **R4.** The cross-key confusion matrix is reported.

### D4. Power map
Report detection against O, h, genre, key, table type, null (EF-P or EF-K2-P) and effective movability.

### D5. Size checks
p_G must be uniform on null draws (scrambles at cell level) and on twins.

---

## E. Q2 capacity (question 4) — NOTE: low value as framed

### E1. The bound will never bind
- B's residual entropy per token under any reasonable model is several bits, so a 4-bit-per-letter payload always fits.
- It is a floor, not a discriminator. Drop the comparison with payload size.

### E2. The number is mostly the novel-type term
- **Direction.** Cross-validated cross-entropy is at least the true conditional entropy, so as an upper bound its
  direction is right.
- **The problem.** About 74% of HT tokens are hapax (C566), so the novel-type term dominates.
- **Folio folds make it worse.** With folio-wise folds, the held-out folio's vocabulary is unseen, so the folio
  conditioning cannot work and the number becomes a spelling-model entropy.

### E3. If it is kept
- **Name and timing.** Call it "residual conditional entropy". Keep it descriptive and compute it after the Q1 run: it
  conditions on slot index and would inform the choice of keys.
- **Folds.** Hold out lines or paragraphs within each folio, so that folio vocabulary is estimated from the folio's
  other lines.
- **Training material.** Take vocabulary, counts, backoff weights and smoothing parameters from the training folds only
  (nested, or fixed beforehand on controls).
- **Report three parts:**
  - bits for the in-vocabulary choice;
  - the novel-type rate;
  - the spelling bits of novel types under a glyph-unit model trained on the training lines.
- **Per factor.** Report the reduction from each conditioning factor: zone, slot, previous two-unit ending, line type,
  folio.
- **Comparators.** Run the identical pipeline on NL texts poured into B's skeleton, Naibbe, Timm, gibberish and MIN-D,
  and give B's place among them.

---

## F. Anticipation and blindness (question 5)

### F1. SHOULD-FIX — declare what is already known; state the anticipated reading in §1 (as PHASE_814 did)

**Known or anticipated:**
- **The K0 half of G.** Under EF, with this skeleton, these cells and this statistic, C2093 gives S 0.06117, null
  0.05666, dS +0.00451 (z 2.9). Under EF, G_K = dS_K − 0.0045, so half of G is known. EF-P changes K0's reference and
  partly re-blinds it.
- **C2093.** Neighbour dependence within ending contexts is at null; the top-20 dependence beyond the edges is below
  every B-fitted first-order generator.
- **C2094.** Class-pair dependence reduces to the boundary rules plus folio × line-type composition (residual about
  0.009 bits at most).
- **Anticipated reading.** C2093 and C2094 together leave little order for any re-ranking to realign, so "not PRESENT"
  is the expected outcome.
- **C1724 (Tier 2).** TERM→HEAD routing is a positional marginal product. A strong place-keyed table would make the
  junction association vary with place, so this is a mild prior against a strong KI carrier at the edges. EF holds the
  edges, so Q1 looks at token interiors.
- **C2097 (not anticipated).** It shows B's order information beyond edge coupling (D5 0.038) exceeds the
  MIN-D sampler's (0.0145), and B lies outside the sampler on P1u, P7, P8 and P11. Unidentified sequence or line
  structure exists, so Q1 is not wholly anticipated. These are also the main no-message sources of confound (A3 c, d).
- **C1361 (flagged).** Its position-locked bigrams are a concrete false-positive source (A3 b).
- **C803.** The rare share at line edges is 1.7× the middle, so place profiles differ at the edges (B3).
- **C2095 (descriptive).** Quintile-keyed EF (0.388 movable) took F1's RPT7 z from 3.31 to 1.11: place-keyed cells
  change residuals and cost movability.
- **C2092.** MIDDLE 5-window repeats exceed EF (85 against 56.2, p 0.012), cause unidentified: an interior residual
  that EF does not hold.

### F2. NOTE — exposure
- **Exposures to declare:**
  - B's per-place token lists (the carrier tables);
  - structural movability counts on B;
  - B-fitted chains (cross-fitted, A3 b).
- **Not before the lock:** no rank decoding, S or G with any place key on B. Q2 comes after the run.

### F3. NOTE — framing
- Trithemius's Ave Maria keys each letter by its running ordinal in a fixed sequence of tables, with period = the number
  of tables, not by place in a line.
- KI matches it only if the table cycle restarts with every line.
- Running-index keys with an unknown period are out of scope; say so.

---

## G. Other

### G1. NOTE — KZ power is probably low
- A KZ carrier uses the medial table for about 78% of tokens (about 9.4 tokens per line), so K0 already decodes most of
  it; G_KZ comes from edge pairs only.
- If the power map confirms this, demote KZ to a descriptive to save multiplicity.

### G2. NOTE — rank noise within slot
- Each KI context holds about 2,000–2,300 tokens, so ranks 10–20 of Zipfian units are noisy.
- On carriers, report the rank-recovery rate (the share of top-20 units at their true rank in each context) to explain
  power.
- Any per-key change of R_MAX must be chosen on design controls.
