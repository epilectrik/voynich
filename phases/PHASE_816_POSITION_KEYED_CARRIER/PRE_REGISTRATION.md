# PHASE_816 — Is Currier B a position-keyed carrier? (rank decoding with position keys)

**Status:** PRE-REGISTRATION v1 (2026-12-12). It answers the lean-expert design consult on v0
(`results/audit/lean_design_consult.md`). It is not yet audited or locked.
- **Thresholds:** the rules are fixed in `scripts/derive816.py` (commit 2e23f76c, written before any design result was
  read). Their values go into §5 as v1.1, before the certification.
- **Blindness:** no position-keyed statistic (S, dS or G under any place key) has been computed on Currier B. Structural
  counts on B's skeleton are declared in §9.

## 1. Question, origin and anticipation
- **Origin.** The user's "carrier wave" idea (2026-12-11):
  - a rule system that flows by its own rules, with a payload "modulated" on its free choices;
  - the historical model is steganographic: Trithemius's *Polygraphia* (c. 1508, printed 1518). Its "Ave Maria"
    cipher writes each message letter as a word chosen from a table, so the output reads as a Latin prayer.
  - The user authorized this phase to follow PHASE_815 directly.
- **Already tested, in narrower forms:**
  - a letter per word at a fixed glyph position (PHASE_777, C2095: none);
  - a word code with one spelling per word (PHASE_774, C2091: excluded for repetitive plaintexts);
  - a cipher keyed by the previous word's ending (PHASE_775, C2093: not PRESENT, power partial).
- **Targeted here: tables keyed by the word's place in the line.**
  - The same message at another place gives other words, so PHASE_774's recurrence test cannot see it. PHASE_775's keys
    are the wrong key.
  - Such a scheme would itself create position-dependent vocabulary, B's strongest property (C956, C357; PHASE_764).
- **Q1 (confirmatory).** Does ranking B's tokens within their place in the line realign a hidden order? Test: key gain
  G above the certified threshold under the key-aligned exact edge-frame null EF-P.
- **Q2 (descriptive, after the run).** Residual conditional entropy per token once the measured rules are accounted for
  (§8).
- **Anticipated reading: not PRESENT.**
  - C2093: neighbour dependence within ending contexts is at null, and the top-20 dependence beyond the edges is below
    every B-fitted first-order generator.
  - C2094: class-pair dependence reduces to the boundary rules plus folio × line-type composition.
  - Together these leave little order for any re-ranking to realign.
  - C1724 (TERM→HEAD routing is a positional marginal product) is a mild prior against a strong slot-keyed carrier at
    the edges.
- **Not anticipated.**
  - C2097: B's order information beyond edge coupling (D5 0.038) exceeds the MIN-D sampler's (0.0145), and B lies
    outside the sampler on P1u, P7, P8 and P11. Unidentified sequence or line structure exists.
  - C2092: MIDDLE 5-window repeats exceed EF, cause unidentified.
  - These are also the main no-message confound sources, and they are in the controls (§3).
- **Trithemius framing (consult F3).** Polygraphia keys each letter by its running ordinal in a fixed sequence of
  tables, not by place in a line. A slot key matches it only if the table cycle restarts with every line. Running-index
  keys of unknown period are out of scope.

## 2. Statistic and null (`scripts/key816.py`)
- **Rank decoding (PHASE_775, unchanged).**
  - Every certain token is replaced by its frequency rank within its context: ranks 1–20 kept, 21 and above pooled;
    ties broken by global count, then token id.
  - S = plug-in mutual information of the decoded symbols of within-line pairs.
- **Keys** (slot index counts blockers):
  - K0: none, global ranks (the reference);
  - KZ: zone (first slot / last slot / other);
  - **KB: slot bands** 0 | 1 | 2 | 3–4 | 5–6 | 7–9 | 10+;
  - **KBL: KB with the last slot of a line as its own context;**
  - KI, KIL: exact slots 0..10 (10+ pooled), with or without the last-slot context.
- **Null EF-P_K (consult A1).** PHASE_774's exact edge-frame permutation within folio × line type. Cells are (group,
  zone, key context, first glyph unit, last two glyph units).
  - Under EF-P_K every position keeps its key context and both its K0 and its key-decoded symbol multisets, so dS is a
    pure order statistic.
  - A sample's symbols are a lookup of its tokens in the observed (token, context) rank table. This is checked against
    a full decode on the first two samples of every run.
- **Key gain.** G_K = dS_K − dS_K0, with dS_K0 rescored on the same EF-P_K samples. It is reported at lags 1–5 within the
  line; lag 1 is the decision statistic.
  - p_G = (1 + #{null gain ≥ observed gain}) / (1 + R), one-sided.
  - Ordered index = G_lag1 − mean(G_lag3, G_lag4, G_lag5).
- **Primary arms: KZ, KB, KBL.**
  - Banded slots replace exact slots by the consult's pre-written fallback: "if effective movable < ~0.30 … use slot
    bands; key contexts and null cells must then be the same bands".
  - B's effective movability under exact slots is 0.222 (KI) and 0.237 (KIL), a structural count (§9); under bands it
    is 0.302 and 0.314.
  - On a design carrier keyed by exact slots, the KB arm detected it more strongly (z +9.4) than the KI arm (z +6.3),
    in a 50-sample check.
  - KI and KIL are reported as locked descriptives.
- **EF-K2-P (consult A2).** The cell also holds the previous position's last two units.
  - **Not used as the primary.** On a design carrier it left 4% of positions effectively movable, and the carrier's G
    on the KI arm fell from +0.0079 to +0.0020.
  - **Taken instead:** the consult's alternative. EF-P stays primary, and routing-bearing no-message controls with
    place-specialist vocabulary must stay below τ: position-aware chains of orders 1 and 2, and MIN-D with two-unit
    routing (§3).
  - EF-K2-P is a locked descriptive on B.
- **Run sizes.** R = 500 per design run; 2,000 per certification run; 5,000 for B.

## 3. Controls (`scripts/gen816.py`, `scripts/cal816.py`; Currier B is never scored)
Design and certification use disjoint plaintext ranges and fresh seeds. The ranges are checked by assertion and listed
in `cal816.py`.
- Dante is design-only. Within the design role it supplies several unit types (declared).
- The Codicillus recipes are certification-only.

**POS: position-keyed carriers.**
- **Hidden units:**
  - plaintext words (one token per word); or
  - letters (Trithemius), lower-cased, accents removed, a–z.
- **Writing:** units are written into B's certain slots with tables keyed by KZ, KI, KIL or KB.
- **Table A_c** maps a unit of global rank j to the j-th most frequent B token at place c, continuing into B's global
  list and then synthetic strings.
- **Table types:**
  - aligned;
  - random bijection of each place's list;
  - junction-steered homophones: among a unit's h homophones, the one whose first glyph unit best follows the previous
    token's last unit under B's junction ratio (C1212/C1563).
- **Homophones:**
  - words h = 1, 2, 4;
  - letters h = 1, 2, 4, 8, 16, 32, 42 (32 and 42 = B's median per-place type count ÷ 26; §9).
- **Plaintexts:**
  - design: Latin NT, Mesue, SISMEL, Dante, Rupescissa;
  - certification: further segments of the Latin NT, Mesue and SISMEL, plus the Codicillus recipes and the German,
    English, Turkish, Spanish and Italian NTs.
- **Line-aligned pours.** Every B line begins at a source line: Dante verses in design, recipe lines in certification.
  This is PHASE_775's failure mode transposed: P(unit | place) ≠ P(unit).
- **Keyed habit streams.** The certain tokens of a B-fitted habit3 stream are used as hidden units. These have low O
  and set the lower scope.
- **O** = the plaintext order index of the hidden stream (PHASE_775's definition).

**TWIN.**
- within-folio twins: hidden units shuffled within folio (no order);
- LTWIN: within-line twins (keyed, clustered by line, no order), which calibrate the lag rule.

**CROSS: message present, not place-keyed.**
- PHASE_775's K1/K2-keyed ciphers, plain word codes, Naibbe GV1.
- PHASE_815's steered verbose cipher in real order (family-A fit A/P-REC). It is zone-steered, so it is reported but not
  counted in R2.

**NEG: no message.**
- PHASE_768/774's habit3, habit3b, section-fitted habit3, habit2, habit; M1; unseeded Timm.
- Position-aware ending-level chains of orders 1 and 2, cross-fitted by folio half, keyed KI / KB / KBL (consult A3 b).
- Line-register plants (A3 c).
- PHASE_779's MIN-D: R2L, R2L+H, R2Lmemo, R2Lw (A3 e).
  - with the P7 e-run persistence plant at λ 0.15 (B-matched: P7 B 0.4555, λ 0.1 → 0.4498, λ 0.25 → 0.4730) and λ 0.5;
  - with the P11 medial e-run tilt at λ 0.2 (B-matched: P11 B 0.00296, λ 0.1 → 0.0010, λ 0.25 → 0.0045) and λ 0.5
    (A3 d).
- PHASE_815's steered cipher with the plaintext's letters permuted (A/P-REC, A/P-NH; A3 f). PHASE_815's family-A fits
  are final: they resume deterministically and are checked against `fit815.json` at run time.
- Place scrambles of B coarser than the null cell: within (section × line type, slot) and within (folio, slot) (A3 g).
- Real texts and gibberish with their own line breaks (design only, A3 h): the Aberdeen Bestiary, Brunschwig 1500,
  Gaskell–Bowern gibberish, Codex Seraphinianus.

**SIZE.** A B-free EF-P_K draw (of a habit3 stream) scored on arm K, 10 per arm. p_G should be roughly uniform.

Expected outcomes are written in `cal816.py`'s docstring (commit edfac301), before the first design run.

## 4. Thresholds (`scripts/derive816.py`, commit 2e23f76c; rules fixed before the design results)
- **NEG_K** = max G_K over the design NEG runs.
- **In-scope carriers of arm K:** POS, word units, h = 1, aligned tables, true key in TARGET[K]:
  - KZ ← KZ;
  - KB ← KI, KB;
  - KBL ← KIL.
- **O_S_K** = the smallest o on the grid 0.000, 0.005, …, 0.200 such that every in-scope carrier with O ≥ o has
  G_K > NEG_K, with at least 3 remaining. If there is none, the arm has no threshold and stays descriptive (consult G1:
  this is how a weak KZ arm is demoted).
- **POS_K** = min G_K over the in-scope carriers with O ≥ O_S_K.
- **τ_K** = (NEG_K + POS_K) / 2.
- **α** = 0.01 / (number of arms with a threshold), one-sided.
- **Lag rule (consult B2):**
  - ORD_K = min ordered index over the in-scope carriers that are PRESENT on arm K;
  - LTW_K = max ordered index over the within-line twins that reach τ_K;
  - δ_K = (LTW_K + ORD_K) / 2 if LTW_K < ORD_K, or ORD_K / 2 if no twin reaches τ_K;
  - otherwise the arm has no lag wording.
- **Also reported:** the size check, the design power map and any non-carrier PRESENT in design.

## 5. Threshold values (v1.1, to be filled from the design run before the certification)
NEG_K, O_S_K, POS_K, τ_K, α, δ_K, the size check and the design power map.

## 6. Certification (`cal816.py cert`, `scripts/certify816.py`; criteria fixed here, before the certification runs)
A run is **PRESENT** on arm K if G_K ≥ τ_K and p_G ≤ α. It is **ORDERED** if, in addition, its ordered index ≥ δ_K.

| Criterion | Requirement (per arm) | If it fails (nothing is re-tuned on these segments) |
|---|---|---|
| R1 | every in-scope certification carrier is PRESENT on the arm | the arm stays, one-sided; its reading states the measured certification rate |
| R2 | no NEG, within-folio twin, K1/K2 cipher, plain code or Naibbe run is PRESENT | the arm becomes descriptive (no call); α is not recomputed |
| R3 | no within-line twin reads PRESENT-ORDERED, and every PRESENT in-scope carrier reads ORDERED | PRESENT on the arm carries no ORDERED / CLUSTERED wording |
| R4 | confusion matrix (carriers by true key × arm) and power map reported | — |

## 7. Calls and readings (`scripts/run816.py`)
**Per arm**, for the arms with a threshold that R2 did not withdraw:

| Call | Condition |
|---|---|
| **PRESENT-ORDERED** | G ≥ τ, p_G ≤ α, ordered index ≥ δ (R3 passed) |
| **PRESENT-CLUSTERED** | G ≥ τ, p_G ≤ α, ordered index < δ (R3 passed) |
| **PRESENT** | G ≥ τ, p_G ≤ α (no lag wording available) |
| **not PRESENT** | otherwise; descriptive only, no exclusion claim |

**Wording rules:**
- **not PRESENT on every arm.** "Ranking within the place in the line realigns no order in B at the certified power."
  - The scope is the power map: which carriers are detected, at what O, h, table type and key.
  - It is never "B is not a carrier". Letter carriers with B's type count and running-index keys are outside the test.
- **PRESENT on any arm.**
  - Report which arm, the lag call and the confusion matrix.
  - If the certification's confusion matrix shows non-place-keyed message controls firing that arm, the wording says
    that the arm does not identify place keying.
  - Any statement that B carries content is echo-class and needs the user's sign-off. The registry entry would be a
    measurement ("order realigned by place ranking"), not a reading.
- **Lag wording.** CLUSTERED means order at the line level (line-clustered ranks), not a sequence.

## 8. Locked descriptives on B (computed in the same run; no call)
- **Exact-slot arms** KI and KIL under EF-P.
- **Every key under EF-K2-P.**
- **PHASE_775's plain EF arm** (keys K0, KZ, KI, KIL; R = 500), for comparability with C2093. It is on the line_key
  skeleton, so K0's dS is close to, but not identical with, C2093's +0.00451.
- **Transfer (B3.1).** The decoded-rank PMI table is learnt on pairs starting at even slots and scored on odd, and the
  reverse; excess over EF-P_K.
- **Profile shape (B3.2).** Σ_c n_c · JSD(place c's sorted rank-frequency shares, pooled sorted profile) against a
  multinomial null from the pooled profile.
  - Expectation: above null, given C803's rare share at line edges (1.7× the middle).
- **Q2, residual conditional entropy (after the run; separate script, consult E3).**
  - Bits per token of a smoothed back-off model of B's tokens given zone, slot band, previous two-unit ending, line type
    and folio.
  - Folds: lines held out within folio. All counts, vocabulary and smoothing are taken from training folds only.
  - Reported in three parts: in-vocabulary bits, novel-type rate, and spelling bits of novel types under a glyph-unit
    model.
  - Also reported: the reduction per conditioning factor.
  - The identical pipeline is run on NL texts poured into B's skeleton, Naibbe, Timm, gibberish and MIN-D.
  - It is a description, not a bound to compare with a payload size: as the consult notes (E1), any plausible payload
    fits.

## 9. Exposure and blindness
- **Declared exposures:**
  - B's per-place token lists (the carrier tables).
  - Per-place type counts: KZ places 1,095 / 3,386 / 1,068 types; KI median 845. These set h = 32 and 42.
  - Structural movability under EF-P on B's skeleton (movable / effective):
    - KZ 0.644 / 0.522;
    - KI 0.311 / 0.222;
    - KIL 0.331 / 0.237;
    - KB 0.406 / 0.302;
    - KBL 0.421 / 0.314.
  - B-fitted no-message generators: habit chains, M1, MIN-D tables, position-aware chains cross-fitted by folio half,
    line registers, the PHASE_815 cipher fitted to five of B's statistics.
  - B's junction ratio, used for the junction-steered tables.
- **Not computed on B before the lock:** rank decoding, S, dS or G under any key; transfer; profile shape; Q2.
- **Skeletons.**
  - B: lines keyed by `line_key` (consult C2): 2,321 lines, 21,610 certain slots, 22 blockers.
  - M1, Timm, MIN-D and the PHASE_815 cipher are generated and scored on their own (folio, line) skeletons, which have
    2,299 lines. Their slot indices differ on the merged lines (declared, controls only).
- **Blocker-initial lines (consult C10).** The first certain token after a blocker at a line start keeps its slot
  index, for B and controls alike.

## 10. Procedure
1. The design calibration.
2. `derive816.py`, with the values entered into §5 (v1.1).
3. The certification and `certify816.py`.
4. Lean-expert design audit of v1.1 plus the code; rule check; confirmation pass.
5. Smoke (`PHASE816_SMOKE=1`: B's tokens shuffled within folio).
6. The lock: `run816.py --write-checksums`, commit, tag `phase816-lock`.
7. One run.
8. Raw commit; lean-expert results check; write-up.

## Consult items: disposition
| Item | Disposition |
|---|---|
| A1 | EF-P_K with key-aligned cells; K0 rescored per key; plain EF kept as a descriptive; movability reported; bands adopted by the pre-written fallback |
| A2 | EF-P primary with routing-bearing NEG controls; EF-K2-P a descriptive (design movability 0.04) |
| A3 | (a)–(i) in the NEG / TWIN sets |
| A4 | CROSS set; confusion matrix (R4) |
| B1, B2 | §6 and §7; arms one-sided from the start; R = 2,000 / 5,000 |
| B3 | §8 |
| C2 | line_key skeleton |
| C3–C7 | no wrap (asserted); letters normalised; stream length asserted; cache keyed by skeleton; within-folio twin primary, within-line twin added |
| C8 | checksums of every imported phase module |
| C9 | per-key samples |
| C10 | stated (§9) |
| C11 | KI vs KZ descriptive via the lag and arm outputs; a right-anchored key was not added (multiplicity) |
| D1 | h ranges, table types, target-genre plaintexts, line-aligned pours, keyed habit streams, within-line twins |
| D2–D5 | §4–§6; size check in design |
| E | Q2 kept as a post-run descriptive per E3 |
| F | §1, §9 |
| G1 | O_S rule demotes a weak arm; G2 rank recovery reported for h = 1 carriers |
