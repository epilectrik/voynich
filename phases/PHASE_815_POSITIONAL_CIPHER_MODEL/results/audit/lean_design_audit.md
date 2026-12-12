# PHASE_815 design audit (lean-expert, pre-lock)

**Reviewed:** PRE_REGISTRATION.md v1 (commit cc1ea8de), `scripts/lsq815.py`, `fit815.py`, `run815.py`,
`audit/test815.py`, `results/fit815_log.txt`, `results/audit/test815_log.txt`; for reference PHASE_757's
`naibbe_harness.py`, `panel_stats.py` and INDEX, the published `external/naibbe-cipher/naibbe.py` (commit f2675ec),
`lsq812.py`, `lsq813.py`, `lsq814.py`, PHASE_778's INDEX, and the B values recorded in PHASE_812–814's INDEX files.
**Scope:** rigor, statistics, fitting, blindness, power, wording, tier. No interpretation beyond the design.
**Not reviewed:** the registry; the interpretive layer.

## Verdict

**NOT READY TO LOCK.** Five blocking findings (D1–D5).
- The smoke as written would unblind two held-out statistics.
- At the fitted settings, the fitted targets are not reached (B lies outside the members on D2, D6 or D3).
- The reading rule ignores this.
- The decipherability gate would fail on the published tables' own two-parse strings, not on the steering.
- Family B's grid-edge result belongs to its 66-string null set, not to nulls: a single null reaches B's D3.

The cipher core is sound. The option weights match the published encryptor. Every option decodes to its chunk. Zones
and adjacency equal the panel's. No plaintext cycles.

## What I ran (all blind-safe; nothing committed)

On model output I computed only built-in statistics (D2, D6, `lsq815.g2_only`; D3 only at ν > 0), first-parse letter
recovery, and the share of two-parse tokens. I did not run `run815.py`, not even with `PHASE815_SMOKE=1` (see D1).

| Script (scripts/audit/) | Log (results/audit/) | What |
|---|---|---|
| `lean815_checks.py` | `lean815_checks_log.txt`, `.json` | A1 plaintext length; A2 convention tables; A3 nulls; A4 published encryptor against lsq815's weights; B1 B's targets with the fit's and the run's instrument; B2 built-in statistics at the fitted settings (BASE, A/P-REC, A/P-ITA, B/P-REC; 20 fresh members each, seeds [815, 7700, v, m]); C provenance |
| `lean815_anyparse.py` | `lean815_anyparse_log.txt` | does each option decode to its chunk under the first parse or under any parse (tables only) |
| `lean815_nullconc.py` | `lean815_nullconc_log.txt` | D3, D2 and D6 at family B / P-REC strengths for three null sets: ALL (the 66), TOP3, TOP1 (highest card weight, ties broken alphabetically; chosen without reference to B); ν 0.10, 0.20, 0.30; 10 members each, seeds [815, 7800, ...] |

These are new exposures. Record them in section 2 (D6).

## Key numbers

**Built-in statistics at the fitted settings** (20 fresh members; B by the run's instrument):

| Variant | D2 (B 0.228) | D6 (B 0.172) | G2_FK z (B 6.31) | SAME_RATIO (B 0.555) | D3 (B +0.015) |
|---|---|---|---|---|---|
| BASE/P-REC | 0.0076 | −0.0004 | −0.31 | 0.992 | not computed (held out) |
| A/P-REC (1.5, 2, 1.5) | 0.255 ± 0.007; **all 20 above B** (z_B −4.2) | 0.166 ± 0.005 | 4.55 ± 1.6 | 0.819; **all 20 above B** | not computed |
| A/P-ITA (1.5, 2, 2) | 0.228 ± 0.007 | 0.196 ± 0.007; **all 20 above B** (z_B −3.5) | 7.38 ± 1.2 | 0.825; **all 20 above B** | not computed |
| B/P-REC (1, 1.5, 1.5; ν 0.30) | 0.185 ± 0.005; **all 20 below B** (z_B +9.3) | 0.216 ± 0.007; **all 20 above B** (z_B −6.6) | 6.46 ± 1.9 | 0.921; **all 20 above B** | −0.450 ± 0.12; **all 20 below B** (z_B +3.8) |

- **First-parse recovery** (first 4,000 slots, 5 members): BASE 0.9912–0.9943; A/P-REC 0.9915, **0.9884**, 0.9924,
  0.9901, **0.9888**; A/P-ITA 0.9911–0.9934; B/P-REC 0.9901–0.9947.
  - The share of two-parse tokens is 0.0061–0.0066 in every variant (BASE 0.0062), so steering hardly changes it.
  - All 19,050 options decode to their chunk under some parse; 18,947 do so under the first parse.
- **Null sets** (family B / P-REC strengths, D3 median [range], 10 members):
  - ALL: −0.53, −0.65, −0.52 at ν 0.10, 0.20, 0.30;
  - TOP3: −0.43, −0.37, −0.33;
  - **TOP1 ('ch'): −0.14 at ν 0.10, −0.012 [−0.065, +0.015] at ν 0.20, −0.012 at ν 0.30.**
  - TOP1 also lowers D2 (0.117) and D6 (0.085) at these strengths, so a refit would be needed.
- **Tables:**
  - Several J rows that cipher tokens can reach have 2–40 B pairs. Their ratios run up to 29 (^1.5: 159).
  - L rows have 1–15 pairs and ratios up to 13 (^2: 175). Zf and Zl reach 6.75 and 8.22.
  - Of the 66 nulls, 34 end in units whose J row is thin: sh (5 B pairs), k (40), t (17).
  - The null set's effective number is 46.3 (Σq² 0.0216).
  - Unigram chunks offer 1–5 distinct first units (median 3); bigram chunks offer a median of 5.
- **Published encryptor against lsq815** (256,907 chunks of P-REC):
  - 0 tokens fall outside lsq815's options.
  - 39 of 40 frequent chunks lie inside the 99% multinomial band (one marginal at 0.055 against 0.053).
  - Two consecutive cards give the same table with probability 0.2308 under independent draws and 0.2157 under the
    deck.
- **B's instrument:**
  - G2_FK z is 6.47 with `g2_only` (200 draws) and 6.31 with `lsq813.measure` (500 draws, rng [815, 99]).
  - D2 is 0.2279–0.2284 and D6 0.1718–0.1730 across shuffle seeds.
- **Plaintexts:** 52,641 (P-NH) to 134,560 letters against about 33,000 needed. No member cycles.
- **Provenance:** no phase module is imported after `input_files()` runs. Five data files are read but not checksummed
  (D12).

## Findings

### D1 — BLOCKING. The smoke unblinds the vocabulary statistics.
- `scramble()` shuffles words within lines, then lines within paragraphs, then pours the same words back into the
  slots.
- So it keeps the multiset of words. Types, single-occurrence share, Zipf slope and mean length are the same on
  scrambled and unscrambled output.
- `measure_all` computes them, and the smoke logs member medians and quantiles for every variant. Running it would
  expose two held-out statistics in all 11 variants. I did not run it.
- The rule in the brief ("scrambled outputs are fine") does not hold for statistics that ignore word order.
- **Fix.**
  - In smoke mode, do not compute, store or log `types`, `hapax_type_fraction`, `zipf_slope` or `mean_token_length` for
    model members (set them to NaN before `place`).
  - Check every other smoke output for order invariance. D3's expected count and D4's shuffle baseline are order-blind
    in part; they sit in `aux` and are not logged now. Keep them out.
  - Add a one-line rule to section 2: no order-invariant statistic may be computed on model output before the lock.

### D2 — BLOCKING. The fitted settings do not reach the fitted targets.
- Section 4.4 says that in family A "the strengths reach B's D2, D6 and G2 inside the grid". The grid brackets B's
  values; the chosen points do not reach them.
  - On fresh members, B lies below all 20 A/P-REC members on D2 (z −4.2) and below all 20 A/P-ITA members on D6
    (z −3.5).
  - On B/P-REC it lies outside on D2 (z +9.3), D6 (z −6.6) and D3 (z +3.8).
- The causes:
  - The grid step is 0.5. One step moves D2 by 0.11–0.16 and D6 by 0.04–0.10, against member SDs of 0.005–0.007.
  - The 10-member pilot medians are noisy. At the same A/P-REC setting (λJ 1.5, λZ 2, λL 2), G2's median was 6.78 in
    pass 0 and 9.62 in pass 1.
  - The final joint point was never checked. In family B, λJ fell from 1.5 to 1.0 after ν moved to 0.30, and in
    B/P-ITA λZ moved in pass 2.
- Held-out statistics read at a point that misses its own targets do not test "the conventions fitted to B".
- **Fix.**
  - Refine each strength locally after the grid: bisection or a fine grid (step ≤ 0.05) on the monotone median curve,
    with at least 40 members per point near the target.
  - Repeat the coordinate passes until no strength changes.
  - Verify the final joint point on at least 50 fresh pilot members. Pre-register a tolerance, such as B inside the
    members' 10–90% band on every fitted target, or |median − B| ≤ 0.5 member SD.
  - Fit G2 with the run's instrument, or show the two instruments agree. Here they differ by 0.16 z (D16).
  - Record the verification table in section 4.4 and correct the sentence quoted above.

### D3 — BLOCKING. The reading rule lets a variant that misses its own targets read NOT SEPARATED.
- Built-in statistics "never change the reading" (section 5.3). So a variant outside its fitted targets can still read
  "NOT SEPARATED on every held-out statistic".
- In family B this is concrete. D3 is its fitted target, B lies outside it (−0.45 against +0.015), and the reading
  could still be NOT SEPARATED on the seven others.
- The pre-written sentence in section 7 lists "adjacent repetition" among the statistics not separated. For family B
  that is false.
- **SAME_RATIO is not reached by any variant.**
  - Members give 0.82–0.92 against B's 0.555, all above B. The design exposures already showed 0.76–0.81.
  - The likely cause is that a chunk offers few start units (median 3 for unigrams), so the line above's start glyph
    often cannot be avoided.
  - SAME_RATIO is now an anticipated outside in every variant.
- **Fix.**
  - Split "built in" into two groups:
    - *fitted targets* (D2, D6, G2_FK; D3 in family B);
    - *built in, not fitted* (ASYM_FK, SAME_RATIO).
  - Use this reading hierarchy:
    1. UNRESOLVED / NOT DECIPHERABLE.
    2. **FIT NOT REACHED on [target]**: B outside (p2 ≤ 0.01) on a fitted target. Held-out placements are reported as
       descriptive, and the variant gets no NOT SEPARATED reading.
    3. NOT REPRODUCED on [held-out].
    4. NOT SEPARATED on [the discriminating held-out statistics; see D9].
  - Every reading also states each built-in statistic B lies outside of ("B outside on SAME_RATIO, built in, not
    reached").
  - Write the section 7 sentence per family. Family B's sentence must not list adjacent repetition.
  - Optionally, a separate diagonal strength on L could be fitted to SAME_RATIO (blind-safe). If it cannot reach 0.555,
    record that as an expressibility limit before the lock.

### D4 — BLOCKING. The decipherability gate measures the tables' two-parse strings, not decipherability.
- The gate is "minimum over 20 members of first-parse recovery ≥ 0.99". The published GV1 cipher itself scores
  0.9916–0.9929 on it (PHASE_757 G1), and BASE scores 0.9912–0.9943 here.
- A/P-REC has 2 of 5 members below 0.99 (0.9884, 0.9888) with the same two-parse share as BASE (0.0066 against
  0.0062). So the gate would very probably call A/P-REC NOT DECIPHERABLE for a reason unrelated to steering.
- Every option decodes to its chunk under some parse (19,050 of 19,050), and the decryptor returns both parses of a
  two-parse string.
- **Fix.**
  - Gate on any-parse recovery: a token counts as recovered if its chunk is among the decryptor's parses. Keep the
    threshold at 0.99. Noise-free output should give 1.000 except for cases where the stream alignment fails.
  - Report first-parse recovery and the two-parse share as descriptive, beside BASE.
  - Alternatively, set the gate relative to BASE (minimum ≥ BASE's 5th percentile − 0.003). Any-parse is cleaner.

### D5 — BLOCKING for family B. The grid-edge result belongs to this null set, not to nulls.
- Mechanism (design-level). Nulls placed at random slots produce adjacent repeats of each other at their within-line
  shuffle rate. They therefore move D3 toward 0 only through their share of within-line recurrences.
  - With 66 strings (effective number 46), that share stays small. Family B sits at −0.45 at ν 0.30.
  - With one null, the null cannot be steered (one option), and it dominates the recurrences. TOP1 reaches −0.012 at
    ν 0.20 (range −0.065 to +0.015), level with B.
- So the edge result is not "nulls cannot bring repetition to chance". It is "these 66 card-weighted nulls, placed at
  random and steered by the conventions, do not at ν ≤ 0.30".
- Extending the 66-null grid is unlikely to help at plausible rates: ALL stays at −0.52 to −0.65 for ν 0.10–0.30.
- A null design placed at random positions cannot push D3 above its shuffle rate. B's +0.015 is at that rate, so
  "reaching chance" is the relevant target.
- **Fix (choose one and pre-register it).**
  - (a) Add concentrated-null families with k = 1 and k = 3, chosen a priori (highest card weight, fixed tie rule,
    never from B's vocabulary). Refit all four knobs blind-safe (D2, D6, G2, D3) with the refined fit of D2, grid ν
    ≤ 0.30. Run only the families whose fitted targets are reached.
  - (b) Keep the 66-null family only as an expressibility record. Label it **FIT AT GRID EDGE: D3 not reached (B
    outside on its fitted statistic)**, give it no held-out reading, and scope it as above.
- In either case, rewrite section 4.4's "with this null set, nulls do not bring adjacent repetition to chance" with
  that scope.
- A single null at 20% of all words will distort the frequency profile. That is a real held-out test, and a reason to
  report the top-token share as descriptive.

### D6 — SHOULD-FIX. The blindness record omits most anticipated outcomes.
Section 2 lists only family A's D3 as anticipated. On this audit's reading of the known values, almost every held-out
statistic has an expected outcome, and the record should say so per statistic:

| Statistic | B | Known reference | Anticipated |
|---|---|---|---|
| D3 (BASE, family A) | +0.015 | PHASE_757 −1.07 to −0.59; family-B pilots at ν 0.025: −0.61 to −0.85 | outside, B above |
| single-occurrence share | 0.669 | GV1/GV2 0.41–0.54 (757 G2a, G2b); 0.585 in the 757 example with 3% space removal and noise; grille fits 0.45–0.65 (778) | outside, B above |
| types | 4,640 | 757 example 5,666 (GV2, SR3, noise); C2085 GV1 4,255 per 20,000 tokens | direction uncertain; steering lowers types |
| D5 | 0.040 | 757: B below every variant mean; GV1/P-REC/stream z −3.4; steering lowers homophone dilution of chunk order (757's D5 ceiling) | outside, B below (family A); open (family B, where nulls dilute order) |
| KOFF | excess −0.0004 (at null) | no copying mechanism in the model | in band (floor; D9) |
| G2L2_FK | z +0.10 (at null) | weak first-order L; 813 aligned copying still in band | in band (floor) |
| X_ROW_S_FK | z +0.74 (near null) | no mechanism links other words of the line above to the start | in band (floor) |
| D4 | 2.414–2.474 | 757 GV1/P-REC/stream z +1.75; steering concentrates homophones (raises recurrence) | **open** |
| SAME_RATIO (built in) | 0.555 | exposures 0.76–0.81; this audit 0.82–0.92 | outside, B below |

- Add this audit's exposures, listed under "What I ran". They are built-in statistics and recovery only.
- State the expected per-variant reading in advance: NOT REPRODUCED in every variant, on D3 (family A) and the
  single-occurrence share. D4 is the main open statistic, with D5 open in family B.
- This guards against asymmetric updating when the result arrives.

### D7 — SHOULD-FIX. Family A's D3 is held out but not blind. Say so in the reading.
- D3 is a fair held-out statistic in one sense: nothing is fitted to it, so it tests whether the conventions move
  repetition at all.
- It is not blind. The ν = 0.025 pilots are its value in practice, and PHASE_757 gave it.
- **Fix.**
  - Label it "held out, not blind; anticipated outside (B above)".
  - Split family A's reading into D3 (anticipated) and the seven others.
  - State that "NOT REPRODUCED on D3" adds only one thing to C2080: that these conventions do not change it.

### D8 — SHOULD-FIX. Decision structure, multiplicity, certification and the rule check.
- **Rule strength.**
  - NOT REPRODUCED fires on a single p2 ≤ 0.01 among 8 statistics. Under exchangeability that happens in about 8% of
    variants, somewhat less given correlation. This is a placement label, weaker than PHASE_757/778's exclusion rule.
  - Never use "excluded" for it.
  - For comparability with C2080 and C2096, also report the locked 757/778 rule per variant: outside = beyond the
    members' [min, max] and |z| > 3.09; a variant excludes with ≥ 2 outside, including D3 or D4. Count D3 only where it
    is held out. In family B it is fitted, so it is not counted, as PHASE_778 did with D2 for the steelman.
- **Certification.**
  - D3 and D4 were certified by controls that do not build them in (757, 778). D5 was certified only by a control that
    builds it in (M1). An outside call on D5 should say so.
  - Types and single-occurrence share were never certified. They were descriptive in 757 and 778, and their member
    spread is small, so tiny gaps reach p2 ≤ 0.01 (D10).
  - The line-start statistics were calibrated in PHASE_811–814, but here they are floors (D9).
- **Rule check (section 6). Proposed contents and gates:**
  - R1 scrambled smoke with the vocabulary statistics masked (D1): pipeline and finiteness only, no thresholds.
  - R2 the pre-lock fit verification of D2: a gate. If it fails, refit; do not lock.
  - R3 BASE pipeline tolerances (D13): a gate. If it fails, the run is UNRESOLVED (pipeline).
  - R4 size, in the locked run: per variant, 50 members as pseudo-B, each placed against the other 999 under the same
    rule. Report the share read NOT REPRODUCED (expected about 0.08). If it exceeds 0.15, report readings per
    statistic only.
  - R5 power: per statistic and variant, report the members' 0.4% and 99.6% quantiles, the interval B must leave to be
    called outside. NOT SEPARATED is then a bounded statement.
  - R6 no new positive control is needed for D3 or D4. The floors need none, because they are not counted (D9).

### D9 — SHOULD-FIX. Three held-out statistics are floors for this model class.
- B sits at or near null on KOFF (−0.0004), G2L2_FK (z +0.10) and X_ROW_S_FK (z +0.74).
- The model has no copying, no confinement mechanism, and only a first-order start link. Its expected values are near
  null too.
- These statistics can separate only a model that overshoots. Agreement on them carries no weight.
- **Fix.** Report them as guards ("detect overshoot only"). Exclude them from the list of statistics a NOT SEPARATED
  sentence names, or name them separately as floors.

### D10 — SHOULD-FIX. Vocabulary statistics are sensitive to transcription noise and space removal; the steelman omits both from most variants.
- B is a transcription. PHASE_757 measured H–F disagreement on 13.6% of tokens (ρ 0.068).
- Noise and the published 3% space removal both raise types and the single-occurrence share. In PHASE_757's G2a the
  share rose from 0.485 (SR0) to 0.541 (SR3).
- The published `naibbe.py` writes a 3%-respaced output beside the plain one. PHASE_815 uses only the plain output, and
  noise only on P-REC.
- These are the statistics most likely to decide the reading (D6).
- **Fix.**
  - Read types and the single-occurrence share only on noise variants (or add noise to every variant for these two
    statistics). Require B outside the noise variant before a vocabulary NOT REPRODUCED.
  - Add an SR3 + noise variant for P-REC in each family, with space removal done at the slot level: with probability
    0.03, a slot takes two chunk tokens joined, and the steering acts on the joined token's outer glyphs. Measure
    decipherability before space removal and noise.

### D11 — SHOULD-FIX. Uniform smoothing turns thin table rows into large, artificial ratios.
- Add-0.5 in every cell makes a sparse row's conditional nearly uniform. Divided by a rare column's marginal, that
  gives large ratios:
  - J: up to 29 (x after g, 2 B pairs; ^1.5 = 159);
  - L: up to 13 (^2 = 175);
  - Zf, Zl: 6.75 and 8.22 (^2 up to 67).
- Rows that cipher tokens reach are thin: after a, ch, e, f, g, il, im, k, n, p, sh, t, x, between 2 and 40 B pairs.
- In family B, 34 of 66 nulls end in sh, k or t, so about half of the words after a null are steered by smoothed
  rows.
- **Fix.**
  - Shrink thin rows toward ratio 1: pseudo-counts proportional to the column marginal (α·P(b)), or a minimum row
    support below which the row ratio is set to 1.
  - Refit afterwards. Record the change in section 4.2.

### D12 — SHOULD-FIX. Provenance gaps.
- **(a)** `provenance()` returns `changed = None` when `input_checksums815.json` is missing. `main()` then passes,
  because None is falsy, so a locked run would proceed with no checksum check. Require the file to exist in a locked
  run.
- **(b)** These files are read but not checksummed:
  - `phases/PHASE_757_NAIBBE_RIVAL_PANEL/results/noise_model.json` (it drives the noise variants);
  - the four plaintext sources (`sources/codicillus/codicillus_complete_latin.txt`,
    `sources/antidotarium_nicolai/antidotarium_nicolai_latin_plain.txt`, `sources/italian_german/dante_inferno.txt`,
    `external/naibbe-cipher/input/examples/nathist_book16.txt`).

  Add them.
- No lazily imported phase module is missed (checked after the full B measurement). `relative_to(ROOT)` works through
  the C:\git\voynich junction.

### D13 — SHOULD-FIX. BASE is not the published cipher. Its check needs tolerances, and it should not be read.
- BASE draws tables independently, without the published deck.
- This audit confirms the weights: the published encryptor's homophone use matches lsq815's options in 39 of 40
  frequent chunks. BASE's built-ins also match PHASE_757 GV1/P-REC/stream (D2 0.0076 against 0.005–0.009; D6 −0.0004
  against 0.000).
- **Fix.**
  - Rename it "published tables, independent card draws".
  - Pre-register tolerances for the pipeline check against PHASE_757 GV1/P-REC/STREAM/SR0/V0: D2, D6, and the means of
    D3, D4 and D5, taken from 757's raw arrays. If they fail, the run is UNRESOLVED (pipeline).
  - Give BASE no reading. At present the code gives it one with HELD_OUT_A.

### D14 — SHOULD-FIX. Code bookkeeping in `run815.py`.
- In family B, the log's role column calls D3 "descriptive": BUILT_IN lacks it, and it is not in that family's held-out
  set.
- No "reached" field is computed for built-in statistics, although section 5.3 promises one.
- **Fix.**
  - Define FITTED_TARGETS per family, adding D3 for family B.
  - Add a `reached` flag (B not outside) for fitted targets and for built-in statistics that are not fitted.
  - Implement the reading hierarchy of D3.
  - Exclude BASE from readings.
  - Use per-family reading text.

### D15 — NOTE. The deck simplification favours the model slightly on D3.
- With independent draws, two consecutive cards give the same table 7% more often than with the deck (0.2308 against
  0.2157).
- When a chunk recurs next to itself, that makes an identical repeat slightly more likely. The effect is small, and it
  works against an "outside" call on D3. State it in section 8.

### D16 — NOTE. G2 target instrument.
The fit targets 6.47 (`g2_only`, 200 draws, seed 0); the run measures 6.31 (500 draws). The difference is small
against a member SD of 1.2–1.9, but fit on the run's instrument, or report both (D2).

### D17 — NOTE. G2 z is not scale-free.
G2_FK z depends on the pair count and on each corpus's own FK coding. Matching z need not match link strength per
pair. PHASE_812/813 used excess and per-pair excess as scale guards. Report G2_FK excess per pair beside z for the
fitted target.

### D18 — NOTE. Layout.
- Stream only is acceptable. Z is fitted to D6, which absorbs the layout's main effect in PHASE_757 (D6 0.000 for
  stream against up to 0.130 word-wrapped).
- Line starts at plaintext word starts would change little, because respacing ignores word boundaries.
- Keep this in section 8.

### D19 — NOTE. The model carries B's tables, not just three fitted numbers.
- The conventions import B's junction table (about 25 × 19 cells), zone tables and line-start table (about 20 × 20)
  as ratios.
- Say "convention tables taken from Currier B's text, with three (four) fitted strengths". "Conventions fitted to B"
  understates how much of B the model contains.

### D20 — NOTE. Wording of the readings, registry and tier.
- "The first content-carrying model the project has not separated from B": if this reading ever applies, it must name
  the statistics, the floors (D9), D19's B-derived tables, and the tables' tuning on B.
- Any sentence that relates a NOT SEPARATED result to B carrying content is echo-class. It needs human sign-off.
- "For D3 and D5 this bears on what a content-carrying encoding of this family can produce": keep it scoped to this
  family and these conventions. For D5 use PHASE_757's "lead" framing.
- Registry:
  - one Tier-2 measurement row is right;
  - the C2080 scope note should name the exact form tested (GV1 tables, independent draws, stream, J/Z/L steering,
    the null design actually run);
  - update STATUS_BRIEF §4's "modified verbose ciphers" entry to the same scope;
  - no Tier-0 change.

## Answers to the brief's questions (short)

1. **Fitting.**
   - There is no target leakage: no held-out statistic is fitted.
   - The held-out statistics do depend on the operating point, and the operating point is wrong (D2).
   - J's coupling is absorbed by D5's edge-conditioned base model, so D5 is nearly insensitive to λJ by construction.
     D5 moves with homophone concentration and ν.
   - L reaches G2L2 only through first-order chaining. X_ROW_S and KOFF have no mechanism (D9).
   - Z, J and L all lower types; that is the test, not a leak.
   - J's table carries B's own adjacent repeats (e.g. n → d from daiin daiin), but the cipher cannot repeat a word
     unless a chunk recurs, so the leak into D3 is negligible.
2. **Family B.**
   - The 66-null design is not a fair steelman; one null reaches D3 (D5).
   - Do not extend the 66-null grid.
   - Label the edge as FIT AT GRID EDGE / D3 not reached, scoped to the design.
3. **Family A's D3.** Held out and fair in the sense that nothing is fitted to it, but not blind (D7).
4. **Decision structure.** See D3, D8 and D9. Add the 757/778 exclusion rule for comparability, a size check and
   MDE.
5. **Variants.**
   - Enough in number.
   - Add SR3 + noise per family (D10) and the concentrated-null families (D5).
   - Word-wrapped layout is not needed (D18).
6. **Implementation.**
   - The cipher core checks out: weights, UNAMBIGUOUS rule, nulls (66, none decodes), zones and adjacency, line state,
     units, seeds disjoint (fit [815, 900/901, ...], run [815, 0..10, ...], smoke [8150, ...]), no plaintext cycling.
   - Bugs or gaps: D1, D4, D11, D12, D14.
7. **Blindness and readings.** See D6, D7, D9, D19 and D20.
