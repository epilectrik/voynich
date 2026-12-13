# PHASE_818 — lean-expert design audit v1 (rigour only)

**Scope.** PRE_REGISTRATION.md v1 (draft), `scripts/lane818.py`, `cal818.py`, `run818.py`, `count818.py`, read against
PHASE_811's write-up, the ls786/ls788 loaders, and C549, C2056, C2097, C2101, C2104, C2112 (C2115 for PHASE_811).
**What I did not do.**
- I computed no SW, and no cross-tabulation of line N's lane state against line N+1's start, on B's real line order.
- I did not run `control_palette` or `control_drift` on B's real order: D3 shows they would expose part of the
  primary.
- I did not edit the design files.

**Checks I ran.** Single process, Idle priority, each under 5 minutes; scripts and outputs are in `results/audit/checks/`.
- `chk1_structure.py`: stratum structure, informative pairs, null spread and ties from null draws of X, and the
  controls' retention probabilities (an index simulation).
- `chk2_within_line.py`: within-line quantities only (the yardstick; switching between consecutive lane words by gap;
  start against own X; own length; word-1 prefix).
- `chk3_alternatives.py`: the yardstick denominator; informative pairs and plant power under alternative designs; the
  control leakage demonstrated on corpora whose whole lines were shuffled.
- `chk4_power_curve.py`: power of the coded design against β; the gap-0 variant; dressed lane starts.

**Exposure created by this audit.** Within-line structure of ZL B: switch odds by gap, start unit against the line's
own X, X against the line's own length. Also the null spread of SW and the palette deflation on line-shuffled
corpora. Nothing about X(N) against Y(N+1) in real order. Record this in §8.

## Key numbers (ZL B, as coded)

| Quantity | Value | Source |
|---|---|---|
| Body pairs / X defined / eligible (X and Y) | 1,382 / 1,347 / **352** (§2 says about 375; §8 says 1,515 / 375, which are counts before the paragraph filter, with `count818`'s stricter `fam`) | chk1 |
| X-defined pairs alone in their stratum | 489 of 1,347 | chk1 |
| Eligible pairs whose stratum lets X change (CPT over X-defined pairs) | **188 of 352** | chk1 |
| The same if the CPT used eligible pairs only | 115 | chk1 |
| Null SW sd (from null draws) | 5.54 (1.57 points of 352); ties make the mean p under H0 about 0.526 | chk1 |
| G1-style p of null draws (150 draws, R 400) | mean 0.521; rate p ≤ 0.01 = 0.000 | chk1 |
| Within-line switching between consecutive lane words, by number of non-lane words between them (odds ratio against the within-line shuffle) | gap 0: **1.58** (+11.3 points); gap 1: 0.88; gap 2: 0.87; gap 3+: 0.77 | chk2 |
| Words after line N's last lane word (X-lines) | 0: **24.6%**; 1: 29.2%; 2: 18.3%; 3+: 28.0% | chk2 |
| Yardstick as coded / corrected | **+15.01 / +11.29 points** (denominator bug, D2) | chk3 |
| Coded design: detection at β (plant log OR of a switch) | β 0.30: 0.23; **0.46: 0.50–0.58**; 0.60: 0.78; 0.80: 1.00 (realised excess at 80% detection ≈ +5.3 points) | chk3, chk4 |
| Same with the CPT over eligible pairs only | β 0.46: **0.03** | chk3 |
| Gap-0 variant (X = line N's last word, if a lane word): eligible / detection at β 0.46 | 87 / 0.07 (folio strata), 0.20 (section strata) | chk4 |
| Control retention: P(position N keeps its own tail) / P(gets line N+1's tail) | palette 0.160 / 0.161; drift **0.301 / 0.501** | chk1 |
| Line-shuffled corpora (no real order), primary | z −0.32 (sd 0.96), excess −0.57 points, rate 0/60 | chk3 |
| Dressed ch/sh starts among line N+1 starts (e.g. d+sh 49, y+ch 44, d+ch 40) | about 272, against 354 coded lane-word starts | chk4 |

## Findings

### D1 — BLOCKING: the lane state X does not match the within-line phenomenon it is meant to carry
**Where.** PRE_REGISTRATION.md:30–32 and 38–39; `lane818.py:63–68` (`last_lane`).

**The problem.**
- Within lines, lane switching is strictly adjacent (chk2b). Adjacent lane words switch more than the
  within-line shuffle gives (OR 1.58).
- Consecutive lane words with one or more non-lane words between them switch *less* than chance (OR 0.77–0.92). They
  agree, as line homogeneity (C1214) would give.
- X takes the last lane word after word 1 whatever follows it. In 75% of X-lines, one or more words stand between X
  and the line end.
- Weight the within-line log ORs by X's gap distribution: β ≈ 0.246·0.46 − 0.292·0.17 − 0.183·0.08 − 0.280·0.26 ≈
  **−0.02**.
- So the lanes, carried across the break at their within-line strength and with the break treated as no extra gap,
  predict essentially **no net switch excess for X as defined**. If the break counts as one more gap, they predict
  agreement.
- An adjacency carry-over confined to gap 0 (β 0.46 on 25% of pairs) dilutes to an effective β of about 0.11, which
  the coded test detects about 5–10% of the time.

**Consequence.** SW is close to blind to the hypothesis in §1 at within-line strength. Neither verdict maps onto
"the lanes carry, or do not carry, across the break".

**Fix.** Pick one of these and state the choice in §1 and §4.
- (a) **Primary on gap 0:** X = family of line N's last word, when it is a lane word (and not word 1). At folio
  strata power at β 0.46 is 0.07; at section strata 0.20. Pre-declare it "not powered" and decide whether to run.
- (b) **Keep X as coded,** but re-state the question as "does the family of the last lane word predict the next start
  family?" (a line-state question, not a lane-adjacency question). Drop every "within-line strength" reading (see D2).
- (c) **A gap-split statistic,** with a pre-registered gap-0 switch prediction and a gap ≥ 1 agreement or null
  prediction (two cells, Holm).

In every option, add the locked descriptive "excess by gap (0, 1, 2+), each against the CPT".

### D2 — BLOCKING: the yardstick is mis-computed and on a different scale from the plants, so "powered" over-claims
**Where.** `lane818.py:215–226`; PRE_REGISTRATION.md:61–66 and 79–87; `cal818.py:72–83`.

**Denominator bug.**
- `within_line_switch` divides the mean null switch *count* by the *observed* number of adjacent lane–lane pairs
  (2,957).
- The shuffle leaves only 2,730 ± 26 such pairs, because lane words cluster.
- Null share: 0.448 as coded, against 0.486 per draw. Excess: +15.0 points as coded, against **+11.3**. The z is
  inflated too.
- Fix: keep (sᵣ, nᵣ) for each draw. Null share = mean(sᵣ/nᵣ); z on shares.

**Scale mismatch** (each part on its own makes "detection ≥ 80% at the yardstick excess" read too high):
- (i) **Different gap.** The yardstick is strict adjacency, while X is mostly gap ≥ 1 (D1).
- (ii) **Dilution.** Only 188 of 352 eligible pairs can move under the CPT. The excess points are diluted by pairs
  that cannot show any excess. The within-line yardstick has no such dilution.
- (iii) **Different baseline.** The yardstick's baseline is a within-line shuffle that keeps each line's mix. The
  CPT's baseline is the stratum's X pool.
- With the coded mapping, 80% detection falls at about +5.3 realised points. Against +15.0 (or +11.3), the run
  would almost surely read "NOT DETECTED, powered — the lanes at their within-line strength do not carry across".
  The true power against a within-line-strength adjacency carry is about 5–10%.

**Fix.**
- **Define power on β,** the plant's conditional log odds ratio of a switch.
  - Under the CPT margins, `plant_switch`'s target ∝ exp(β·SW) is exactly the conditional logistic model with a
    common switch log OR β. So β is directly comparable to a within-line odds ratio.
  - Set the yardstick to the gap-matched within-line log OR, β_y = Σ_g w_g·log OR_g. Here w_g is the gap
    distribution of the primary's X-lines (computed in calibration; within-line only).
- **Power rule.** Run ≥ 200 plants at exactly β_y; "powered" iff detection ≥ 0.80. State the rule in §5/§6, with no
  interpolation.
- If β_y ≤ 0 (as for the coded X), the "powered" negative reading must not be used, and §6 must say so in advance.
- **Palette deflation.** Optionally add the palette deflation measured in D3's corrected controls (line-shuffled
  corpora: −0.57 points, z −0.32; small) when reading power.

### D3 — BLOCKING: the G2 size controls leak B's real association and expose the primary
**Where.** `lane818.py:261–291`; `cal818.py:61–71`; PRE_REGISTRATION.md:58–60 and 117–119; smoke at
`run818.py:98–100`.

**Leakage.**
- `control_palette` permutes tails with the identity allowed. Position N keeps its own tail with p 0.160 (1/n; 89 of
  286 paragraphs have 3 body lines).
- `control_drift` keeps its own tail with p 0.301 and puts line N+1's tail at N with p **0.501**.
- So each control's mean excess is, roughly, 0.16 or 0.30 × B's real SW excess, plus palette and within-line terms.
  Over 200 draws `cal818` logs `z_mean` and `excess_mean` precisely enough to back out B's excess (the palette term
  is estimable from line-shuffled corpora).
- That is a partial unblinding of the primary before the lock.
- It also means G2 can "fail" because of B's real effect rather than a confound, triggering a design revision on the
  outcome.
- The smoke (control_palette on B) prints SW and every descriptive, the q → ch/sh cell split by X included, on an
  arrangement that keeps about 16% of the real pairing.

**Within-line contamination.** Half of the drift control's X values come from line N+1's own tail, compared with line
N+1's own word 1. It is mostly a within-line test, not a drift control. On line-shuffled corpora the effect was small
(z −0.32 → −0.17 drift, −0.20 palette), so this part is a NOTE. The leakage is not.

**Docstring.** The `control_drift` docstring is wrong: sequential swaps let a tail travel several lines to the right.

**Fix.**
- **Palette control:** a derangement within the paragraph that excludes, for position N, its own tail and the tails
  of lines N±1.
- **Drift control:** a fixed displacement of 2–3 lines inside the paragraph, with wrap-free handling at the ends.
- **Add a start-matched control** (see D7).
- **Smoke:** use one of these, or a whole-line shuffle.
- **Logging:** the calibration log may then print control means.

### D4 — BLOCKING: the DETECTED reading asserts a mechanism the test cannot isolate
**Where.** PRE_REGISTRATION.md:71–78.

**The problem.** "The lanes' switching carries across the line break" is one of at least four routes to a detection:
- (a) adjacency carry from the line end;
- (b) a latent line-level state that alternates between consecutive lines and shows in both a line's tail and its
  start. S(N), a single glyph unit, is a noisy proxy for it, so residual confounding remains. This route pushes SW
  *above* the null, with no word-to-word carry;
- (c) the eligibility channel (D5);
- (d) a start link below the first glyph unit together with within-line word-1/tail association (D7).

**Fix.**
- **Default DETECTED text:** "the family of line N's last lane word after word 1 is associated with line N+1's start
  family beyond line N's first glyph unit, folio and the next line's position class (+x points, z, p)".
- **"Carries across the break"** is allowed only if the pre-registered descriptives agree. Pre-register these
  conditions:
  - gap-0 excess ≥ gap ≥ 1 excess under the CPT;
  - SW(X_last) excess > SW(X_first) excess under the CPT;
  - both directions at or above their null means;
  - the word-1-prefix strata (D7) keep z ≥ 2.
- Otherwise: "consistent with a line-level state beyond the first glyph".

### D5 — SHOULD-FIX: much of the test's sensitivity is "does X predict whether line N+1 starts with a lane word at all"
**Where.** `lane818.py:129–138` (pool = X-defined pairs); PRE_REGISTRATION.md:40–44.

**The problem.**
- For an eligible pair, on average 33% of its stratum's X pool comes from pairs whose next line does not start with a
  lane word.
- Plant power at β 0.46 is 0.58 with that pool and **0.03** with the eligible-only pool. The test's power therefore
  comes mostly from contrasting lines followed by lane starts against lines followed by other starts.
- **An example.** Lines whose tail ends in c might be followed by a lane start (mostly q: about 70% of coded lane
  starts) more often than other lines. That gives a c → q switch excess and a q → c deficit, with no switching rule
  at all.
- This is not a size failure: H0 is "X ⊥ next-start class | stratum". It is a misreport risk.

**Fix.**
- State H0 that way.
- Add two locked descriptives: the CPT test of X against [Y defined], and SW under an eligible-only CPT.
- Read "switch" only if both directional counts are at or above their null means (§7.1 already computes them; make
  the condition part of §6).

### D6 — SHOULD-FIX: the claim that palettes and drift can only push SW below the null is an assumption, not a property
**Where.** PRE_REGISTRATION.md:45–47; `lane818.py:22–25`.

**Why it is only an assumption.** It holds only if a shared latent moves a line's tail family and the next line's start
family the same way. Counter-routes:
- opposite-signed position or paragraph effects on tails and starts (C2104 shows line-position-specific start
  distributions);
- the eligibility channel (D5);
- the line-state route (D4b);
- the length route (D8).

**What the data say.** In B, paragraph palettes are measured to be net conservative: line-shuffled corpora give
z −0.32, with 0 of 60 below p 0.01. PHASE_811's drift slopes have the same sign as C2112, which suggests drift is
conservative too.

**Fix.** Replace "they cannot produce a detection" with "expected conservative; G2 (corrected, D3/D7) tests it".

### D7 — SHOULD-FIX: the conditioning on line N's start is at the first glyph unit only
**Where.** `lane818.py:56–60` and 109–116.

**The problem.**
- Within the line, X depends on word 1 below its first unit: q starts: qok 0.475, qot 0.548, qol 0.409 X = q;
  small n.
- If PHASE_811's link has structure below the first unit, a path word 1(N) → X(N) and word 1(N) → Y(N+1) survives
  the CPT, with sign unknown.
- No G2 control keeps this path. The palette control breaks the tail's tie to its own word 1.

**Fix.**
- A locked descriptive with strata on word 1's first three units (pooled below 15).
- A G2 **start-matched tail-swap control**: replace each line's tail by the tail of another line of the same folio
  with the same word-1 prefix (and, where feasible, the same length bin). Use a derangement excluding own and N±1.
  This keeps the start sequence (the link), word-1/tail association, palettes and lengths, and destroys tail → next
  start. It is the control "with real cross-line structure but no lane carry-over" the question asks for.
- PHASE_813's copier members are a useful adversarial *descriptive*: copying tends to produce agreement, so expect
  conservative. They should not be a gate.

### D8 — SHOULD-FIX: line length is a route of unknown sign; the length variant is coded wrongly
**Where.** `run818.py:135`; PRE_REGISTRATION.md:102.

**The route.**
- X = q by the line's own length is not monotone: 0.353 (≤ 7 words), 0.472 (8–9), 0.456 (10–11), 0.358 (≥ 12).
- The q share of lane starts drops in lines of 12 words or more (0.61, against about 0.70).
- Consecutive line lengths are correlated (C1830, C2112).
- Together these give a two-step path inside strata whose sign is not fixed.

**Bug.** `np.digitize(L, [7, 9, 11])` makes bins of ≤ 6, 7–8, 9–10 and ≥ 11 words. §7.7 says ≤ 7, 8–9, 10–11,
≥ 12. Use `[8, 10, 12]`.

**Fix.** Either make "length-strata z ≥ 2" a condition for the DETECTED text (D4), or length-match the
start-matched control (D7).

### D9 — SHOULD-FIX: the §7.6 within-line control has no null and its stated expectation is wrong
**Where.** `run818.py:128–134`; PRE_REGISTRATION.md:99–101.

**The problem.**
- X_first sits next to word 1 and relates to S(N) differently from X_last (chk2d: after a d start, X_first = q 0.284
  against X = q 0.421; after an s start, 0.258 against 0.452).
- S(N) predicts Y(N+1) through the link. So "switches against last minus switches against first" is non-zero under
  H0, with no carry-over.

**Fix.** Evaluate SW(X_last) and SW(X_first) each against the same CPT, on lines with ≥ 2 lane words after word 1.
Compare the excesses (or z). Delete "a palette predicts about the same".

### D10 — SHOULD-FIX: readings have gaps
**Where.** PRE_REGISTRATION.md:79–89.

- **(a) A strong deficit** (SW below the null, e.g. p_low ≤ 0.01) has no pre-written text. It should read as an
  agreement excess, attributed to conservative structures (palettes, drift), with nothing said about lanes.
- **(b) The NOT DETECTED bullet** "the start link is then not the lanes continuing across the break" needs an
  addition: a line-level alternation of lane family between consecutive *starts*, which is the start link itself, is
  not tested here.
- **(c) "Powered / not powered"** must be defined on β with plants run at β_y (D2). As written it has no
  interpolation rule and the wrong scale.

### D11 — SHOULD-FIX: lane-word starts exclude dressed lane words
**Where.** PRE_REGISTRATION.md:27–28; `lane818.py:45–53`.

**The problem.**
- The glyph-literal definition matches C2097's within-line P8 statistic.
- At the line start it drops about 272 starts of a leading glyph + ch/sh (d+sh, y+ch, d+ch, y+sh, t+ch, …), against
  354 coded lane starts, and it skews Y toward q.
- This is not a bias, but it changes scope and power.

**Fix.** State the scope ("undressed lane-word starts") in §2 and §6. Add a locked descriptive with dressed ch/sh
starts counted as c.

### D12 — NOTE: singleton strata
**Where.** PRE_REGISTRATION.md:40.

**The facts.**
- 489 of 1,347 X-defined pairs are alone in their stratum; 188 of 352 eligible pairs are informative.
- Singletons cause no bias, only lost power.

**Coarser strata.**
- Section × S × pos with an eligible-only pool raises the informative pairs to 281 (power 0.37 at β 0.46). Its
  validity would then rest on folio-level palettes being conservative, which no control currently tests.
- Coarsening does not cure D1. With gap-0 X, section strata give 0.20 at β 0.46.

**Recommendation.** Keep folio × S × pos as the exact primary. If you coarsen, add a folio-level version of the D7
control to G2 and log it as a revision.

### D13 — NOTE: G1 is a code check, not a validity check
**Where.** PRE_REGISTRATION.md:56–57.

- A null draw tested against the same CPT is exact by construction.
- Measured: mean p 0.521, 0/150 below p 0.01. Ties put the mean p near 0.526, so the 0.45–0.55 window holds here. A
  coarser or sparser design could breach it on discreteness alone.
- Use a mid-p for the mean check, or widen the window to 0.45–0.58.
- Do not cite G1 as evidence of exchangeability; that is G2's job.

### D14 — NOTE: counts and pooling
- `count818.py:12–18` uses a stricter `fam` than `lane818` and no paragraph filter, so the §2/§8 figures (1,515 /
  375) are not the analysed set (1,382 / 352). Import `lane818`'s functions and state both.
- `MIN_START` (`lane818.py:109–111`) counts starts over pair rows (lines 2..n−1), not "body-line starts" (§3 wording).
- OTHER pools heterogeneous rare starts into one stratum: a small route of unknown sign. Report the number of pairs
  in OTHER.

### D15 — NOTE: exposure (§8)
**Where.** PRE_REGISTRATION.md:105–119.

**PHASE_811's "last word → start(N+1)" (z −0.16)** was:
- on interior pairs (568 of 1,382 here);
- an omnibus over every first glyph of the last word, two-sided;
- not conditioned on start(N).

It overlaps the coded primary only through gap-0 lines (about a quarter of X-lines) inside interior pairs (about two
fifths of the pairs): roughly a tenth of the pairs, seen only inside an omnibus. The coded primary is therefore
minimally exposed and can stay confirmatory with that sentence in §8.

**If the primary moves to gap 0 (D1a),** label it "partly not blind", as PHASE_811 did for T1; it can still be
confirmatory.

**"end(N) → start(N+1) | start(N)" (z −1.00)** concerns the last glyph, not the family. It overlaps only weakly.

**§4.** The expectation is honest, but its stated basis is weak. The stronger basis is D1's within-line arithmetic
(β ≈ −0.02 for the coded X). This audit's within-line computations should be listed in §8.

### D16 — NOTE: code that is correct
- **`perm_X`** (`lane818.py:129–138`) permutes correctly within strata blocks: `order` and `srt` index the same
  sets, block by block.
- **`sw`, `sw_dir` and `evaluate`** are correct. The one-sided p counts ties as at least as extreme (conservative).
- **`plant_switch`** (`lane818.py:230–258`) is a valid Metropolis sampler. The proposal is symmetric within a
  stratum, acceptance is min(1, e^{βΔ}), and the stratum margins are kept. Check mixing by comparing plant SW at 30
  and 60 sweeps for the largest β.
- **The `run818.py` lock checks** are sound:
  - they run before the log is opened;
  - the inputs include `cal818.json`, the data files and the imported phase modules;
  - the checksum file is compared with the one at the tag.
- **`np.unique(..., return_inverse=True)`** at `run818.py:137` is fine on 1-D input.

## Verdict: REVISE

Before calibration:
- **D1:** choose (a), (b) or (c) and state it in §1/§4.
- **D2:** fix the yardstick denominator; define power on β with plants at β_y; the powered reading is unavailable
  when β_y ≤ 0.
- **D3:** controls by derangement, with no identity and no N±1 tails; change the smoke likewise.
- **D4:** rewrite the DETECTED text, with mechanism wording conditional on pre-registered descriptives.

**Then.**
- D5–D11 (H0 wording, the eligibility descriptives, the start-matched and length-matched control in G2, word-1-prefix
  strata, length bins, §7.6 under the CPT, the deficit reading, dressed starts).
- D12–D16 at discretion.

**A point for the user, on the merits.** With the data as they are, a lane carry at within-line adjacency strength is
detectable at about 5–20% (gap-0 designs) or about 5–10% (coded X).
- The phase can therefore yield a DETECTED (read as in D4) or an honestly "not powered" negative.
- It cannot yield the negative "the lanes do not carry across the break".
- Whether to run it on those terms is the user's call.
