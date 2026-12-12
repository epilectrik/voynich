# PHASE_816 — Is Currier B a position-keyed carrier? (rank decoding with position keys)

**Status:** PRE-REGISTRATION v1.4 (2026-12-12), after the pre-lock checks of §10 step 5 (smoke and Q2 controls; see
the end). It answers:
- the design consult on v0 (`results/audit/lean_design_consult.md`);
- the lean-expert design audit of v1 (`results/audit/lean_design_audit_v1.md`; code fixes in commit 160d2f02);
- the confirmation pass after the certification (`results/audit/lean_confirmation_pass.md`; dispositions at the end).

v1.1 entered the threshold values, v1.2 the certification result and v1.3 the post-certification wording. v1.4 records
the pre-lock checks and Q2's mixture marginal. It is not yet locked.
- **Audit outcome:** the core machinery is correct (the lookup decoding, the per-key K0 rescoring, EF-K2-P's exactness;
  the band switch is a legitimate use of the pre-written fallback). Two BLOCKING items were fixed before the design run
  was restarted from scratch: failed runs are now fatal, and line- and paragraph-latent controls were added. The ten
  SHOULD-FIX items are listed at the end with their dispositions.
- **Earlier design runs discarded:** a first start (61 s) was stopped at oracle-c2's request, and a second at the audit
  (4 runs done). Neither was read by the analyst; the audit saw one design-log line by accident (a KZ-keyed NT_la
  carrier: KZ G +0.0127, KB G −0.0054), which it declares.
- **Thresholds:** the rules are fixed in `scripts/derive816.py` (commit 2e23f76c, written before any design result was
  read). Their values went into §5 as v1.1, before the certification.
- **Certification (v1.2, §6.1).** No arm passes R1–R3. The calls are KZ and KBL, one-sided, at measured rates of 5/8 and
  14/16. KB is descriptive (R2 failed). No arm carries lag wording.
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
  - **The KZ arm is half known (audit 1d).** EF-P_KZ is PHASE_775's plain EF cell, so dS_K0 on the KZ arm is C2093's
    quantity (+0.0045 under EF on the (folio, line) skeleton), up to the line_key skeleton change.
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
- **Within-band pooling (audit 1e).** EF-P_KB holds the band marginal, not the slot marginal inside a band (3–4,
  5–6, 7–9, 10+). The pooling term inside a band is bounded by the NEG controls that carry slot-level composition (the
  KI-keyed position chains and line registers, and the KI-place scrambles), not by the null.
- **Ordered index SD.** The null SD of the ordered index (from the samples' gains at lags 1 and 3–5) is reported with
  every value.
- **Blockers and lags (audit N7).** Lag-1 pairs drop pairs that touch a blocker; lag-d pairs (d ≥ 2) span blockers.
  This is the same in data and null.
- **Primary arms: KZ, KB, KBL.**
  - Banded slots replace exact slots by the consult's pre-written fallback: "if effective movable < ~0.30 … use slot
    bands; key contexts and null cells must then be the same bands".
  - B's effective movability under exact slots is 0.222 (KI) and 0.237 (KIL), a structural count (§9); under bands it
    is 0.302 and 0.314.
  - On a design carrier keyed by exact slots, the KB arm detected it more strongly (z +9.4) than the KI arm (z +6.3),
    in a 50-sample check. The carrier: Latin NT, design segment 0, true key KI, seed 1; a KB-keyed carrier of the same
    segment was also checked (KB arm z +6.1). Both lie in the design ranges (audit 2a).
  - KI and KIL are reported as locked descriptives.
- **EF-K2-P (consult A2).** The cell also holds the previous position's last two units.
  - **Not used as the primary.** On a design carrier (Latin NT, segment 0, true key KI, seed 1; 20 samples) it left 4%
    of positions effectively movable, and the carrier's G on the KI arm fell from +0.0079 to +0.0020.
  - **Taken instead:** the consult's alternative. EF-P stays primary, and routing-bearing no-message controls with
    place-specialist vocabulary must stay below τ: position-aware chains of orders 1 and 2, and MIN-D with two-unit
    routing (§3).
  - EF-K2-P is a locked descriptive on B.
- **Run sizes.** R = 500 per design run; 2,000 per certification run; 5,000 for B.

## 3. Controls (`scripts/gen816.py`, `scripts/cal816.py`; Currier B is never scored)
Design and certification use disjoint plaintext ranges and fresh seeds. The ranges are checked by assertion and listed
in `cal816.py`.
- Dante is design-only. Within the design role it supplies several unit types (declared).
- The Codicillus recipes are certification-only as POS carriers. Their text (P-REC) is also the plaintext of the
  design Naibbe and PHASE_815 controls, which carry no plaintext order into the thresholds (audit N4).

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
- **KBL-keyed word carriers** (audit 2b), so that the KBL arm is certified on band + last tables as well as exact-slot +
  last tables (TARGET: KBL ← KIL, KBL).
- **O** = the plaintext order index of the hidden stream (PHASE_775's definition).

**TWIN** (keys KZ, KI, KB, KIL, KBL; audit S3).
- within-folio twins: hidden units shuffled within folio (no order);
- LTWIN: within-line twins (keyed, clustered by line, no order), which calibrate the lag rule.

**CROSS: message present, not place-keyed.**
- PHASE_775's K1/K2-keyed ciphers, plain word codes, Naibbe GV1.
- PHASE_815's steered verbose cipher in real order (family-A fit A/P-REC). It is zone-steered, so it is reported but not
  counted in R2.
- The same cipher in real order with junction steering only (λZ = λL = λD = 0): a verbose message control steered by a
  non-place key, **counted in R2** (audit S7).

**NEG: no message.**
- PHASE_768/774's habit3, habit3b, section-fitted habit3, habit2, habit; M1; unseeded Timm.
- Position-aware ending-level chains of orders 1 and 2, cross-fitted by folio half, keyed KI / KB / KBL (consult A3 b).
- Line-register plants (A3 c).
- PHASE_779's MIN-D: R2L, R2L+H, R2Lmemo, R2Lw (A3 e).
  - with the P7 e-run persistence plant at λ 0.15 (B-matched: P7 B 0.4555, λ 0.1 → 0.4498, λ 0.25 → 0.4730) and λ 0.5;
  - with the P11 medial e-run tilt at λ 0.2 (B-matched: P11 B 0.00296, λ 0.1 → 0.0010, λ 0.25 → 0.0045) and λ 0.5
    (A3 d);
  - **line- and paragraph-latent plants (audit B2):**
    - P1 line memory at λ 2.0 and 4.0. B's P1u (0.962) lies beyond PHASE_779's whole ladder, whose top (λ 2.0) reaches
      0.695, so both settings are at or beyond the strongest on record and below B;
    - P2 paragraph palette at λ 70 (B-matched: B 0.2282; λ 100 → 0.2223, λ 50 → 0.2409; P2's λ is inverse) and λ 20;
    - P10 per-line hapax propensity at λ 0.35 (B-matched: B 0.9689; λ 0.35 → 0.9717) and λ 0.5.
  - These are the no-key route to a PRESENT-CLUSTERED call: place-dependent vocabulary plus line- or paragraph-level
    clustering. NEG_K is what bounds it.
- PHASE_815's steered cipher with the plaintext's letters permuted (A/P-REC, A/P-NH; A3 f). PHASE_815's family-A fits
  are final: they resume deterministically and are checked against `fit815.json` at run time.
- Place scrambles of B coarser than the null cell: within (section × line type, slot) and within (folio, slot) (A3 g).
- Real texts and gibberish with their own line breaks (design only, A3 h): the Aberdeen Bestiary, Brunschwig 1500,
  Gaskell–Bowern gibberish, Codex Seraphinianus.

**SIZE.** A B-free EF-P_K draw (of a habit3 stream) scored on arm K, 10 per arm. p_G should be roughly uniform. This
is a code check (the draw is exchangeable with its own null by construction), not a check of the null against B-like
processes; that is NEG's job (audit N1). The within-folio twins' p_G is reported beside it.

**Reference descriptives.** Transfer and profile shape are computed on every NEG run and on the h = 1 aligned word
carriers and within-line twins (R = 200), so that B's locked descriptives can be placed among controls (audit S9).

**Provenance and ranges.** Each role records git HEAD, the dirty state of its inputs and sha256 of every imported module
and data file, and refuses to start unless every certification plaintext range is disjoint from every design range of
the same text (audit S5, S6). The SISMEL certification letters start at word 75,000.

Expected outcomes are written in `cal816.py`'s docstring (commit edfac301; the added controls' expectations in commit
160d2f02), before the design run.

## 4. Thresholds (`scripts/derive816.py`, commit 2e23f76c; rules fixed before the design results)
- **NEG_K** = max G_K over the design NEG runs.
- **In-scope carriers of arm K:** POS, word units, h = 1, aligned tables, true key in TARGET[K]:
  - KZ ← KZ;
  - KB ← KI, KB;
  - KBL ← KIL, KBL.
- **O_S_K** = the smallest o on the grid 0.000, 0.005, …, 0.200 such that every in-scope carrier with O ≥ o has
  G_K > NEG_K, with at least 3 remaining. If there is none, the arm has no threshold and stays descriptive (consult G1:
  this is how a weak KZ arm is demoted).
- **POS_K** = min G_K over the in-scope carriers with O ≥ O_S_K.
- **τ_K** = (NEG_K + POS_K) / 2.
- **α** = 0.01 / (number of arms with a threshold), one-sided.
- **Lag rule (consult B2; revised by audit S1):**
  - ORD_K = min ordered index over the in-scope carriers that are PRESENT on arm K;
  - calibrating runs: the within-line twins and the line- and paragraph-latent NEG runs (line registers; MIN-D with
    P1, P2, P10) with G_K ≥ τ_K / 2; LTW_K = their maximum ordered index;
  - lag wording only if ORD_K > 0, at least one calibrating run exists and LTW_K < ORD_K; then δ_K = (LTW_K + ORD_K) / 2;
  - otherwise the arm has no ORDERED / CLUSTERED wording.
- **Errors are fatal (audit B1).** No threshold is written if any design run failed.
- **NEG_K on B's skeleton only** is reported beside NEG_K (audit N2).
- **PHASE_815 pins.** The cipher controls' strengths are pinned in `gen816.FIT815` and checked against `fit815.json`'s
  verified family-A fits (commit 0fd56234).
- **Also reported:** the size check, the design power map and any non-carrier PRESENT in design.

## 5. Threshold values (v1.1; `results/thresholds816.json`, from the design run `results/cal816_design.json`; 310 runs, 0 errors)

| Arm | NEG_K (run) | NEG_K, B skeleton only | O_S | In-scope | POS_K | τ_K | Lag rule |
|---|---|---|---|---|---|---|---|
| KZ | +0.00210 (MIN-D R2L+H) | +0.00180 | 0.025 | 3 | +0.01267 | **+0.00739** | no lag wording (no calibrating run reaches τ/2) |
| KB | +0.00210 (MIN-D R2Lw) | +0.00172 | 0.025 | 6 | +0.00341 | **+0.00276** | ORD +0.00525, LTW +0.00203 → **δ +0.00364** |
| KBL | +0.00223 (MIN-D R2Lw) | +0.00204 | 0.025 | 6 | +0.00319 | **+0.00271** | no lag wording (a KI line register's ordered index +0.00264 ≥ ORD +0.00243) |

- **α = 0.0033** (three arms with a threshold), one-sided.
- **O_S excluded** the low-order texts on every arm: Mesue (O 0.010–0.011) and Rupescissa (O 0.020).
- **Descriptive arms (NEG only).** KI +0.00235 (B skeleton +0.00165); KIL +0.00255 (+0.00150).
- **Size check.**
  - SIZE p_G below 0.10: KZ 0/10, KB 0/10, KBL 3/10. The KBL value has about a 7% chance under uniformity with 10
    draws; noted.
  - Within-folio twins: no PRESENT. The lowest twin p_G on KZ is 0.002, with G below τ.
- **Design specificity.** No NEG, twin, CROSS or SIZE run is PRESENT on any arm. Line-register fallbacks: 0 in all 6
  runs.
- **Design power map** (PRESENT = G ≥ τ and p ≤ α, with R = 500, so p ≥ 0.002):
  - **Word carriers, h = 1, aligned.**
    - KB-keyed: 3/5 on KB.
    - KBL-keyed: 3/5 on KBL.
    - KZ-keyed: 3/5 on KZ.
    - KIL-keyed: 3/5 on KBL.
    - KI-keyed: 1/5 on KB. In-scope KI carriers reach z +2.7 to +5.1 on the band arm, so p fails α for two of them.
    - Every miss of a KB, KBL or KZ carrier is a low-O text (Mesue, Rupescissa).
  - **Word carriers, other forms.**
    - h = 2: weaker.
    - h = 4: 0–1/5.
    - Random tables: 2/3 on KB and KBL.
    - Junction-steered h = 2: 1/3 on KB.
  - **Letter carriers.**
    - Band-keyed: h = 1–2 4/4 on KB; h = 4 3/4; h = 8 and 16 1/4; h = 32 and 42 (B's type count) 0/4.
    - Exact-slot (KI): similar or weaker.
    - KZ- and KIL-keyed letter carriers: 0/2 on their arms at every h, except KZ h = 8 (1/2 on KZ).
  - **Line-aligned pours.** Words: KB- and KIL-keyed 1/1 on KB and KBL; KI-keyed 0/1. Letters: 0 at every key.
  - **Keyed habit streams (low O): 0/4.**
- **Derived** mechanically by `derive816.py` (rules committed in 2e23f76c and revised in 160d2f02 before any design
  result was read).

## 6. Certification (`cal816.py cert`, `scripts/certify816.py`; criteria fixed here, before the certification runs)
A run is **PRESENT** on arm K if G_K ≥ τ_K and p_G ≤ α. It is **ORDERED** if, in addition, its ordered index ≥ δ_K.

| Criterion | Requirement (per arm) | If it fails (nothing is re-tuned on these segments) |
|---|---|---|
| R1 | at least 3 in-scope certification carriers, every one PRESENT on the arm | the arm stays, one-sided; its reading states the measured certification rate (or that sensitivity was not certified) |
| R2 | no NEG, within-folio twin, K1/K2 cipher, plain code, Naibbe or junction-only PHASE_815 run is PRESENT | the arm becomes descriptive (no call); α is not recomputed |
| R3 | δ_K defined; no within-line twin reads PRESENT-ORDERED; every PRESENT in-scope carrier reads ORDERED, and at least one does | PRESENT on the arm carries no ORDERED / CLUSTERED wording |
| R4 | confusion matrix (carriers by true key × arm) and power map reported | — |

No verdict is written if any certification run failed (audit B1).

### 6.1 Certification result (v1.2; `results/cert816_verdict.json` from `results/cal816_cert.json`; 306 runs, 0 errors; commit be7cc1eb)

| Arm | R1 (in-scope carriers PRESENT) | R2 (false PRESENT / runs) | R3 | Consequence for the run (as fixed above) |
|---|---|---|---|---|
| KZ | FAIL 5/8 | pass 0/114 | fail (δ undefined) | call, one-sided; certification rate 5/8; no lag wording |
| KB | FAIL 12/16 | **FAIL 1/114** (MIN-D R2L, seed 0: G +0.00389 ≥ τ 0.00276, p 0.0025) | pass | **descriptive, no call**; α stays 0.0033 |
| KBL | FAIL 14/16 | pass 0/114 | fail (δ undefined) | call, one-sided; certification rate 14/16; no lag wording |

- **R1 misses.**
  - TUR_nt misses on every arm. It is in scope at O 0.036, but its G is near zero or below. Its rank recovery is the
    lowest of the nine texts (0.24–0.47); why is not tested. (It has fewer word units, 5,895, than LAT_rec, 7,186,
    which KBL detected, so unit count alone does not explain it.)
  - On KZ, also LAT_sismel (G +0.00687, p 0.0005; τ 0.00739) and LAT_rec (+0.00451).
  - On KB, also the KI-keyed NT_la (+0.00248) and LAT_rec (+0.00274). Each is just under τ, and each also fails α
    (p 0.022 and 0.004).
- **R2.**
  - KB's false PRESENT is MIN-D: PHASE_779's no-message device, with B-fitted page stock, zone tables and two-unit
    routing.
  - On KBL the same run reaches G +0.00249 (τ 0.00271, p 0.019). It is the nearest R2 run on KBL.
  - On KZ the nearest R2 run is a within-folio letter twin, at G +0.00275 (τ 0.00739). Its p (0.001) is below α, so
    KZ's specificity rests on τ.
- **R3.**
  - δ is defined only on KB (section 5), and KB is now descriptive, so no arm carries lag wording.
  - The verdict log lists every PRESENT KZ and KBL carrier under R3. Without δ none can read ORDERED, and the listing
    has no further consequence.
- **R4, confusion.** The rows are word carriers, h 1, aligned tables, all nine segments including those out of scope;
  each cell is the share PRESENT:

  | Carrier key | KZ arm | KB arm | KBL arm |
  |---|---|---|---|
  | KZ | 5/9 | 0/9 | 0/9 |
  | KB | 0/9 | 7/9 | 6/9 |
  | KBL | 2/9 | 6/9 | 7/9 |
  | KI | 0/9 | 5/9 | 3/9 |
  | KIL | 1/9 | 7/9 | 7/9 |

  - The band arms do not tell band, slot and slot-with-last keying apart.
  - KZ separates zone keying from the other keys.
- **PHASE_815's zone-steered cipher in real order** reads G −0.005 to −0.008 on every arm (p 1.00). It fired no arm.
- **Certification power, other forms.**
  - Band- or slot-keyed letter carriers: h 1–4 PRESENT on the band arms in 3–4 of 4; h 8 at most 2 of 4; h 16 at
    most 1 of 4; h 32 and 42 0 of 4.
  - Keyed habit streams (O 0.047–0.053): 1 of 4 on KB, 0 of 4 on KZ and KBL.
- **For the run:** section 7's wording, revised after the certification (v1.3, confirmation pass B1, B2).

## 7. Calls and readings (`scripts/run816.py`)
**Per arm**, for the arms with a threshold that R2 did not withdraw:

| Call | Condition |
|---|---|
| **PRESENT-ORDERED** | G ≥ τ, p_G ≤ α, ordered index ≥ δ (R3 passed) |
| **PRESENT-CLUSTERED** | G ≥ τ, p_G ≤ α, ordered index < δ (R3 passed) |
| **PRESENT** | G ≥ τ, p_G ≤ α (no lag wording available) |
| **not PRESENT** | otherwise; descriptive only, no exclusion claim |

**Wording rules (revised by audit S8, N5, N6, N9; and after the certification, v1.3, confirmation pass B1, B2, S6):**
- **not PRESENT on KZ and KBL.** "Ranking within the place in the line (zone, KZ; slot band with the last slot as its
  own context, KBL) does not realign order among tokens that share their edges, zone, place context and folio × line
  type above the design threshold τ. Its sensitivity was measured, not certified. KZ detected 5 of 8 in-scope word
  carriers: it detected those at O 0.099–0.298 and missed those at O 0.092, 0.045 and 0.036. KBL detected 14 of 16:
  it missed both Turkish carriers (O 0.036)." Its limits are stated with it:
  - **Edges.** EF-P holds every token's first unit and last two units, so a place-keyed table that varies only token
    edges is invisible (the first unit is partly covered by C2095).
  - **Measured class.** Word units, one spelling per place, aligned tables, keys in TARGET; the power map gives the
    rest.
    - Carriers like the missed ones are not covered, although their O is above O_S.
    - Keyed habit streams (O 0.047–0.053): 0 of 4 on KZ and KBL.
  - **KB** is reported without a call. Its G, p and ordered index are not compared with τ_KB, α or δ_KB.
  - **Fragmentation cost.** A key finer than the true structure gives G < 0, so a not-PRESENT with negative G does not
    speak against keying at a coarser grain. Arms are one-sided and G < 0 is never read as evidence against keying.
  - **Already outside the test.** Letter carriers at B's type count and running-index keys.
  - It is never "B is not a carrier".
- **PRESENT on KZ or KBL.**
  - Report the arm, the measured rate (KZ 5/8, KBL 14/16) and the arm's R4 column. Say that no lag wording exists
    (δ is undefined on both arms).
  - KZ also fired on 2 of 9 KBL-keyed and 1 of 9 KIL-keyed carriers.
  - KBL cannot tell band, slot and slot-with-last keying apart.
  - Report that the no-message MIN-D R2L draw read PRESENT on KB (G +0.00389) and reached +0.00249 on KBL (τ 0.00271),
    level with a folio-slot scramble (+0.00248). A KBL G below +0.00389 is within the range no-message controls
    reached on the band arms.
  - PHASE_815's zone-steered cipher fired neither arm.
  - Any statement that B carries content is echo-class and needs the user's sign-off. The registry entry would be a
    measurement ("order realigned by place ranking"), not a reading.
- **Lag wording** (not available in this run). CLUSTERED means order at the line level (line-clustered ranks), not a
  sequence.
- **Descriptive p-values** (arm KB after the certification, arms KI and KIL, EF-K2-P, plain EF, transfer, profile shape)
  are never read as calls and are never combined with the confirmatory arms (audit N9).

## 8. Locked descriptives on B (computed in the same run; no call)
- **Exact-slot arms** KI and KIL under EF-P.
- **Every key under EF-K2-P.**
- **PHASE_775's plain EF arm** (keys K0, KZ, KI, KIL; R = 500), for comparability with C2093. It is on the line_key
  skeleton, so K0's dS is close to, but not identical with, C2093's +0.00451.
- **Transfer (B3.1; revised by audit S9).** The decoded-rank PMI table is learnt on pairs starting at even slots and
  scored on odd, and the reverse; excess over EF-P_K, for the key's symbols and for K0's on the same samples, and the
  transfer gain (key − K0). It separates parity- or edge-confined dependence from dependence shared across slots; a
  smooth position-invariant habit transfers like a carrier, so transfer alone does not separate a carrier from a habit.
- **Profile shape (B3.2).** Σ_c n_c · JSD(place c's sorted rank-frequency shares, pooled sorted profile) against a
  multinomial null from the pooled profile.
  - The multinomial null ignores burstiness: carriers of real text also sit above it. B is therefore placed among the
    design carriers' and NEG runs' values (the share of each at or below B), not only against the null.
  - Expectation: above null, given C803's rare share at line edges (1.7× the middle). If B lies above every carrier,
    the not-PRESENT scope adds that B's per-place profiles differ from those of the certified carrier class.
- **Q2, residual conditional entropy (after the run; separate script, consult E3).**
  - Bits per token of a smoothed back-off model of B's tokens given zone, slot band, previous two-unit ending, line type
    and folio.
  - Folds: lines held out within folio. All counts, vocabulary and smoothing are taken from training folds only.
  - Reported in three parts: in-vocabulary bits, novel-type rate, and spelling bits of novel types under a glyph-unit
    model.
  - Also reported: the reduction per conditioning factor. Each factor's marginal reduction is measured against a
    unigram-and-factor mixture, and its unique reduction as the full mixture without that factor.
    - The controls check before the lock (§10 step 5; comparators only, B not loaded) showed why the mixture is
      needed. The single-factor expert alone carries the cost of splitting the counts. It is 0.06–0.31 bits worse
      than the unigram on band in every comparator, and on zone and type in every comparator except MIN-D, the
      cipher included.
    - The single-expert value is kept as a record.
  - The identical pipeline is run on NL texts poured into B's skeleton, Naibbe, Timm, gibberish and MIN-D.
  - It is a description, not a bound to compare with a payload size: as the consult notes (E1), any plausible payload
    fits.
  - Its script is written and committed before it touches B, and its output is labelled exploratory, since it runs
    after the confirmatory run (audit N8).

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
  - The B place scrambles (within section × line type, slot, and within folio, slot): B's composition, no order
    (audit N4).
  - Seen before the threshold rules were written: the R = 20 smoke values cited in `cal816.py`'s docstring (MIN-D+P7
    and the shuffled PHASE_815 cipher at about +0.002 to +0.003), and the two carrier checks in §2 (audit 2a).
- **Conservative choices in NEG (audit N3):** plants above B's strength (P7 and P11 at λ 0.5, P1 at λ 4.0, P2 at λ 20,
  P10 at λ 0.5); habit3 and habit3b are not cross-fitted, so they replay B's frequent within-line bigrams. Both push τ
  up: they cost power and do not add false-PRESENT risk.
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
4. Lean-expert design audit of v1.1 plus the code; rule check; confirmation pass (done after the certification; see
   the dispositions at the end).
5. Smoke (`PHASE816_SMOKE=1`: B's tokens shuffled within folio), and `q2_816.py --controls` (no B), so that a crash in
   either is found before the files are locked (confirmation pass S5).
6. The lock: `run816.py --write-checksums` (files, the transcript and B's skeleton sha256), commit, tag
   `phase816-lock`. The run refuses unless the checksum file equals the tagged one, the tracked inputs match the tag,
   the imported modules (key775, ef774, gen775, gen774, hr768, hr768v2, c957_joint_null_n5, naibbe_harness, tu767) are
   in the checksum set, B's skeleton matches, and neither the thresholds nor the verdict record errors (audit S10, B1).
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

## Design audit of v1: disposition (`results/audit/lean_design_audit_v1.md`)
| Item | Disposition |
|---|---|
| B1 failed runs dropped; ls786 import | fixed: errors fatal in derive / certify / run816; PHASE_786 path added |
| B2 line / paragraph latents | fixed: MIN-D P1, P2, P10 at B-matched (or strongest recorded) and stronger strengths |
| S1 δ fallback, ORD ≤ 0 | fixed (§4) |
| S2 vacuous R1 / R3 | fixed (§6) |
| S3 KZ twins | fixed: KZ and KBL twins |
| S4 register fallback to B's token | fixed: other half's global pool, counted |
| S5 815 pins, provenance | fixed: pins checked in derive816; provenance file per role |
| S6 range disjointness | fixed: asserted before each role; SISMEL certification letters from word 75,000 |
| S7 junction-only 815 in R2 | added |
| S8 not-PRESENT scope, §7 clause | rewritten (§7) |
| S9 descriptives | K0 transfer and gain; control references; wording (§8) |
| S10 lock checks | transcript, skeleton sha, checksum file vs tag, tracked inputs vs tag, module coverage |
| 2b KBL carriers | added |
| N1–N9 | §2, §3, §8, §9; N6: calls carry the R1 rate |

## Confirmation pass after the certification: disposition (`results/audit/lean_confirmation_pass.md`)
The derivation, the certification and the run's calls and refusals were verified against the records. Nothing was
computed on B. No script changed between 160d2f02 and the confirmation pass except the added q2_816.py.

| Item | Disposition |
|---|---|
| B1 §7 not-PRESENT wording | rewritten for KZ and KBL: design threshold, measured (not certified) sensitivity with its misses, measured class, KB without a call |
| B2 §7 PRESENT wording | rewritten: rates, R4 column, no lag wording, KZ's cross-key firing, MIN-D's band-arm values, PHASE_815's cipher |
| S1 §4 TARGET | "KBL ← KIL, KBL" |
| S2 Turkish explanation | replaced by the untested statement with the unit counts |
| S3 run816 lag field | `lag_wording_certified` requires the arm's call; the arm's R4 column attached to each call |
| S4 Q2 lock coverage | MIN-D (mind779, fidelity779.json, panel_stats, grille778), ctl786, ls786 and the gibberish files added to run816's checksum set; `q2_816.py --all` refuses unless its sha256 equals the locked run's checksum and the run was locked |
| S5 Q2 controls before the lock | added to §10 step 5 |
| S6 §7 lag and descriptive lines | "(not available in this run)"; KB listed among the descriptive p-values |
| Notes | §6 table joined; status line; §6.1 α and τ remarks, h 1–4; run816 refuses a second non-smoke run before it opens its log, and its asserts are explicit checks. Not changed: Q2's novel-rate estimate on three training folds (biases flag bits upward equally for every corpus, stated in its docstring); cal816's provenance hashes modules, not plaintext files (the run's checksum set covers the transcript and Q2's gibberish files) |

## Pre-lock checks (§10 step 5; v1.4)
Nothing in these checks touched Currier B's order: the smoke shuffles B within folio, and the Q2 controls do not load B.

- **Smoke** (`PHASE816_SMOKE=1`; `results/audit/run816_smoke*`; 445 s). Every key and null ran and every output field
  was written.
  - EF-P G p-values on the within-folio shuffle are 0.14–0.68; EF-K2-P's are 0.09–0.48.
  - Calls: KZ not PRESENT; KBL not PRESENT; KB DESCRIPTIVE (R2 failed). Each call carries its R1 rate and R4 column, and
    `lag_wording_certified` is False throughout.
- **Q2 controls, first pass** (`results/audit/q2_816_controls_v1*`; 217 s). Every comparator ran. It showed that the
  single-factor expert carries the cost of splitting the counts:
  - against the unigram it is −0.06 to −0.31 bits on band in every comparator;
  - on zone and type it is negative in every comparator except MIN-D, whose rules are positional, the cipher
    included;
  - on folio it is −0.53 in the cipher, where the factor carries nothing.
- **Change (before the lock, made on comparators only).** The marginal reduction is now the unigram against a
  unigram-and-factor mixture, with weights by EM on the inner split as for the full model. The single-expert value is
  kept as `single_expert_reduction`. Nothing else changed (`scripts/q2_816.py`).
- **Q2 controls, second pass** (`results/q2_816_controls*`; 219 s). On zone, band and type the marginals lie within
  ±0.012 in every comparator except MIN-D (zone +0.14 / +0.15, band +0.04 / +0.05, type +0.04), whose rules are
  positional. Elsewhere they are positive where a comparator has the structure:
  - NL texts: previous ending +0.08 to +0.57, folio +0.02 to +0.27;
  - Timm: folio +4.3 (page-local vocabulary), previous ending +0.12 / +0.13;
  - gibberish: folio +3.3, previous ending +0.45;
  - the cipher: +0.009 on the ending and 0.000 on folio.
  The unique reductions are unchanged from the first pass. After the second pass only the docstring changed, to correct
  its record of the first pass.
