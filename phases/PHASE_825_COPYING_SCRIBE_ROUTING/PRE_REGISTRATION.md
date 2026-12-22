# PHASE_825 — Ending routing in a copying-scribe generator (Markelov 2026) against the text it was fitted to

**Status: v1 (2026-12-21), for the freeze. v0.1 adopted every edit of the design audit (`results/audit/
lean_design_audit.md`: PROCEED WITH EDITS, 3 BLOCKING, 10 IMPORTANT, 7 MINOR; edit numbers E1–E20 are cited where each
lands). v1 adds the pilot results (section 7a), amendment A1 on the power gate (section 7b, the user's decision), the run
code (`scripts/run825.py`, smoke-tested on device texts) and its seeds, and every edit of the lean-expert confirmation
pass (`results/audit/lean_confirmation.md`: FREEZE WITH EDITS, 2 BLOCKING, 3 IMPORTANT, 7 MINOR; cited as B1–B2, I1–I3,
M1–M7). Nothing decisive computed: no routing or junction statistic on the herbal material in Markelov's formatting, on
the exemplar, or on any text his generator writes, beyond his own 19 metrics in the reproduction (section 3).**

## 1. Question
**Q1.** Does the copying scribe of Markelov (2026), run unchanged with its published parameters, reproduce the ending
routing R of the herbal Currier A text (Scribe 1) it was fitted to?

R is not among the procedure's 19 fitted metrics, so this is an out-of-fit prediction on the author's own material,
layout, split and code.

## 2. Why
- **The claim.** Markelov, "Copying is all you need: reproducing the Voynich manuscript by imitating a scribe" (preprint,
  Zenodo 10.5281/zenodo.25258711, 2026-12-15; code 10.5281/zenodo.25258612, MIT). A scribe copies words from an
  exemplar bifolio and from his own earlier lines, edits each copy, and prefers familiar glyph pairs. The procedure
  reproduces 19 of 19 metrics on the held-out half of herbal A (Scribe 1), global p = 0.25. It fails on six languages
  and four ciphers, and the fitted Timm–Schinner and Naibbe generators do worse. Conclusion: the manuscript is "most
  likely a meaningless text written by self-copying". Scope: herbal A, Scribe 1 only; Language B untested (the paper's
  limitation 1).
- **Relation to the registry.** C2077 excludes the fitted Timm–Schinner class on Currier B; C2117/C2118 concern the
  released copier and B's line starts. This is a different copying family (an exemplar, a habit memory, decoration),
  fitted on herbal A (E18). The Tier-0 sentence ("Currier B is not reproduced by copy-and-modify generation") is
  about B and rests on C2077. This phase does not test B and changes no Tier-0 wording.
- **The statistic.** PHASE_823's R: I(penultimate unit of word t; first unit of word t+1 | last unit of t), minus a
  re-pairing null within strata that fix t's last unit, t's first unit, the pair's line zone, the line type and the
  page. B has R ≈ 0.0167 (PHASE_823). Currier A as a whole has R = 0.0125, p = 0.001 (PHASE_823 R6, descriptive: 9,467
  pairs, H track, uncertain tokens as blockers, page-side blocks, singleton share 0.50). That figure is not the herbal
  value under this phase's formatting and masking (E16).
- **Uncertain spaces.** PHASE_761 measured ZL uncertain-space boundaries on B as word-internal-like (0.569 bits,
  against 0.215 at certain spaces). Pairs across them are fragments of one word, and the generator never writes such
  continuations, so they are masked from the primary (E2).
- **The mechanism (checked against the code by the audit, section 1).** Every choice for word t+1 sees word t only
  through its last glyph (`previous[-1]` in `glyph_pairs`, `familiarity`, `choose_familiar_word`,
  `modify_chosen_word`, `choose_edited_word` and the Metropolis acceptance). Exemplar draws are uniform; decoration is
  applied after the words are chosen. The generator is therefore first order across spaces, and our expectation is a
  generator R near 0. The channels that could still give it R:
  1. **memory update:** t's glyph pairs, (penultimate, last) among them, are added to the habit weights before t+1 is
     chosen; one increment against weights accumulated over τ ≈ 583 lines, negligible (listed for completeness);
  2. **pool non-stationarity within a bifolio:** the local pool grows through the bifolio (composition at page scale;
     absorbed by page-side blocks);
  3. **near copies:** t and t+1 can share a source word; a word-start edit (the largest edit weight, 1.76) can make
     t+1's first unit equal t's second unit, which for a three-unit word is t's penultimate unit. This is a direct
     second-order path the strata do not remove. It exists in both texts (the manuscript has more near repeats:
     1.22× against 1.08×, his table), hence the required R_nr (E5);
  4. **unit mismatch:** the generator is first order in his units, R is computed in g823 units. Where g823 splits his
     last unit (his ee, eee, ii; every `{..}` and `@nnn;` unit), L2 carries part of his conditioning glyph (E7);
  5. **line decoration:** changes the first word of a line and the line's last glyph; neither creates R (a one-unit
     first word's decoration glyph becomes L2 but is drawn independently of t+1).

  No other channel was found. **So the outcome is decided mainly by whether herbal A's R is certified at the primary
  size and by the size of these channels** (E9); the test also measures those channels on the author's own pipeline.

## 3. Blindness
- **Never computed before the freeze:** R, R_xv, or any routing or junction statistic (a) on herbal A Scribe 1 in
  Markelov's formatting, either half; (b) on the exemplar (f1v, f8r, f8v): P0 fixtures and smokes do not use it;
  (c) on any text written by his `Scribe`, on any layout, beyond his own 19 metrics in the reproduction (his
  first-order junction metrics among them; disclosed below) (E8). His Scribe is never used as a calibration stand-in.
- **Known before the design (disclosed, E8):**
  - Currier A's full-text R (0.0125) and R_xv (0.131, p 0.001), PHASE_823 R6.
  - The first-order junction family on A, herbal pages included: C2106–C2109 / PHASE_791–794 (J, D, T1/T2/H on ZL with
    uncertain spaces merged; C2109's herbal-A against herbal-B values).
  - His 19 published metrics, including his junction metric on both sides (0.123 manuscript; 0.131 in our
    reproduction, `results/repro_main_table.txt`). The reproduction generated 100 texts (seeds 9000–9099) and computed
    only his 19 metrics; the texts were not stored. Its printed seed-1 sample (8 lines) is exposed. Run texts 0–99 have
    the same test halves as these (seeds 9000–9099; I2).
  - Sizes (`scripts/sizes825.py`, `results/sizes825.json`): test half 12 bifolia, 46 pages, 590 lines, 3,850 words,
    3,260 within-line pairs; fitting half without the exemplar 11 bifolia, 3,222 pairs; both 23 bifolia, 6,482 pairs;
    exemplar f1+f8, 313 pairs.
  - The design audit's counts (boundary types and t-side strata occupancy only; nothing involving t+1): in his
    formatting, of the 6,482 pairs, 5,487 (0.846) cross a certain space, 537 (0.083) an uncertain space, 451 (0.070) a
    drawing break, and 7 bridge a dropped `?` word; 2.0% of words hold a `{..}` or `@nnn;` unit (exemplar 3.9%);
    singleton share of the S4 strata on certain-space pairs, both halves: 0.588 at page-side blocks, 0.453 at leaves,
    0.326 at bifolia; about 70 pairs per page side.
- **Calibration material:** B (exposed in PHASE_823), Currier A pages outside the 24 herbal bifolia (as re-paired page
  stocks only, section 7), PHASE_823's controls, and the B size curve of the PHASE_823 R6 completion
  (`phases/PHASE_823_ENDING_ROUTING_PLACEMENT/results/r6dev/`). On B, the share of 20 contiguous windows certified at
  p < 0.01 is 5/20 at 2,000 pairs (Wilson 95% 0.11–0.47), 17/20 at 3,500 (0.64–0.95) and 20/20 from 5,000 (0.84–1.0);
  median R rises with size (0.0079 at 1,000 pairs, 0.0114 at 3,500, 0.0151 at 10,000). B's singleton share (about
  0.20) is far below herbal A's at page-side blocks (about 0.59), so B-based power is optimistic (E15).

## 4. Material and generation
- Code and data exactly as released (`external/markelov_v1.0/`, zip md5 89217c4757b85db4e25b6df46f1ac3de;
  transcription `data/ZL3b-n.txt` sha256 bf5b6d4a…eccafc, as his README states; parameters
  `data/ZL3b-n.params.json`). His code is imported read-only and not changed.
- Selection, split and exemplar as in his `main()`: herbal bifolia of language A, Scribe 1 (24); fitting half
  `herbal[0::2]` without the exemplar (11 bifolia), test half `herbal[1::2]` (12); exemplar `herbal[0]` (f1+f8).
- **Generation follows his protocol for each half (E6).** One generated "text" = one fresh `Scribe(exemplar, params,
  random.Random(seed))` writing the fitting-half layout (seed 19000 + i) plus one fresh scribe writing the test-half
  layout (seed 9000 + i). R is computed on the pooled pair table of the two halves. M = 1,000 texts (E3).
- **Reproducibility (E13).** His main table reproduces here exactly in the manuscript column and to one decimal in the
  z column. The procedure column differs in the third decimal on several rows (repeated pairs 1.317 ± 0.122 against
  1.320 ± 0.129; island stability 0.769 against 0.768; junction 0.131 against 0.132), so the generated texts are not
  shown to be identical to his (likely Python 3.11.4 here against his 3.14.4, or platform `exp`/`log` differences).
  Frozen here: Python 3.11.4 on this Windows machine, PYTHONHASHSEED = 0 asserted; before the run two seeds are
  generated twice and must give identical text hashes; a sha256 is stored for every generated text.

## 5. Measurement
- **Engine:** PHASE_823's frozen `g823.py`, hash checked at start against `freeze823_hashes.json`, imported read-only.
- **Units (E7):** each `{..}` and `@nnn;` unit is mapped to its own single private-use character before a word's
  units are joined into a string; then `g823.units_glyph`, identically for manuscript and generated text.
- **Pairs (E2):** within-line adjacent pairs (`pair_table`) on the full lines, so zones keep their full-line positions.
  The **primary pair set** keeps only pairs whose manuscript boundary is a certain space: pairs across a ZL uncertain
  space, a drawing break, or a dropped unreadable word are removed **by slot** (bifolio, page, line, position) on the
  manuscript and on every generated text alike, via `g823.take` after `pair_table`. Pair counts are asserted equal on
  both sides (5,487 for both halves). All pairs (his formatting) is a required sensitivity.
- **Page block = the page side (E1)** (ZL page, e.g. f2r), as in PHASE_823, whose `folio` is a page side, and as in
  the A reference value. Pages are nested in bifolia, so the generator's bifolio drift (β) and its within-bifolio pool
  growth are absorbed too. Leaf (recto + verso) and bifolio blocks are reported as descriptive.
- **Line type (E20):** his `paragraph_start` flag (`<%>`, `@` or `*` in ZL). Page-first lines without it are body lines,
  on both sides alike.
- **Strata S4; statistics** by `stats_block(..., do_xv=True)` (E10): K = 1,000 for the manuscript (certification and
  jackknife), K = 200 for each generated text (E14). Placement compares R at these K; the K difference changes only
  the Monte Carlo error of the null mean (about σ/14 at K 200) and is stated.
- **Manuscript error σ_ms (descriptive yardstick only):** delete-one-bifolio jackknife over the 23 bifolia, with
  **common random numbers** (E11): the K null rows are drawn once on the full pair table, and each replicate uses the
  same rows restricted to its remaining pairs (strata nest in pages, pages in bifolia, so these are valid re-pairings).
- **Required sensitivities (E5), each on both sides under the primary rule:**
  - **R_nr:** pairs removed where t+1 = t or `Metrics.near(t, t+1)` in his units (near copies);
  - **R_x30** and **R_len3:** as defined in PHASE_823;
  - **R in his units:** no join and re-split; his units (weirdos included) are single units;
  - **all pairs:** his formatting, no masking (E2).
- **Descriptive (labelled by the same rule for the record; not decision-bearing, no exclusion wording; M5):** leaf and
  bifolio blocks (the pilot shows both leak page composition into R: section
  7); R with zone replaced by the joint position bin of t and t+1, each word's position binned as 0, 1, interior, n−2,
  n−1 (E12); the test half alone and the fitting half alone, each masked by its own slots; the share of masked pairs
  with t+1 = t or `Metrics.near(t, t+1)` on each side; the share of words ending in a unit that g823 splits (his ee,
  eee, ii; E7); his equation-10 z with his bands (match |z| < 2, questionable < 3, mismatch; M1), on both halves and on the test half (his layout); and, as
  arithmetic only, his reproduced T (13.1) plus the test half's z² for R.
- **Dropped (E17 allowed it):** his simulated global test with R as a twentieth metric. It needs his 19-metric
  jackknife pipeline on 1,000 more texts and adds no decision content: equation 10's z for R already says how far R
  moves his T, and the arithmetic sum above is labelled as not his test.
- **Seeds and code.** `scripts/run825.py`: SEED 825,100,000; each variant draws its null from its own generator
  seeded [SEED, variant code, text index] (the manuscript's index is 10,000,000), so variants do not share random
  numbers and a text's results do not depend on run order. In run mode, every stage subset refuses to start unless
  every file listed in `freeze825_hashes.json` matches (B1); S0 asserts Python 3.11.4 and records numpy's version (M3);
  worker-written texts 0 and 1 are checked against S0's hashes (M2); each cache line carries the freeze file's sha256
  (M4).

## 6. Decision rule (Q1; primary: both halves, certain-space pairs, page-side blocks; gate P1 as amended by A1, 7b)
mean_g and sd_g are the mean and SD of R over the M = 1,000 generated texts (K = 200 each); R_ms is the manuscript's R
(K = 1,000) with its p-value p_ms against its own null; z_gen = (R_ms − mean_g) / sd_g; p_MC is the two-sided Monte
Carlo p of R_ms among the generated values (E3).
- **NOT REPRODUCED (anticipated):** p_ms < 0.01, R_ms above every generated value, and z_gen ≥ 3.09.
- **OVERSHOOT:** R_ms below every generated value and z_gen ≤ −3.09. Not gated by certification.
- **REPRODUCED:** p_ms < 0.01 and R_ms inside the generator's central 95% (p_MC ≥ 0.05).
- **QUESTIONABLE:** otherwise, when p_ms < 0.01.
- **UNRESOLVED:** p_ms ≥ 0.01 and not OVERSHOOT.
- **NOT ROBUST (E2, E5; placement rule added at the confirmation pass, B2):** R_nr, R_x30 and the all-pairs variant
  are labelled by the same rule. A variant makes the primary label NOT ROBUST only when it places differently: under a
  primary NOT REPRODUCED, when the variant is REPRODUCED or OVERSHOOT or its R_ms lies inside the generator's central
  95% (p_MC ≥ 0.05); under a primary REPRODUCED or OVERSHOOT, when the variant gets another of these three labels;
  under a primary QUESTIONABLE or UNRESOLVED, when the variant gets any of these three labels. A variant whose label
  differs only because it loses certification or the 3.09 bar on its smaller or sparser pair set (x30 keeps about
  half the pairs) is reported as "below power", with its pair count, singleton share, R_ms and z_gen, and does not
  trigger NOT ROBUST. The reading then names the variant carrying a NOT ROBUST ("carried by near copies", "by
  frequent word pairs", "by the non-certain boundaries").
- **R_xv qualifier (E10):** the same rule applied to R_xv (its own null p and the generated R_xv values). The reading
  calls the routing "ending" routing only if R_xv gets the same label as R. If R_xv differs only by certification or
  the 3.09 bar (it does not place differently, as defined for NOT ROBUST), the reading says "'ending' not claimed: R_xv
  below power", not that the routing is not ending-based. R_xv's resolution is poor on B's script (PHASE_823 A9).
- R_len3 and R in his units are labelled by the same rule and reported; they do not trigger NOT ROBUST. Every label
  reports the realized threshold, max(max_g, mean_g + 3.09 sd_g) (I1). The generator's
  own certification share (generated texts with p < 0.01 at K = 200) is reported for every variant.
- Equation 10 with his bands is reported as "his yardstick, conservative: σ_ms and σ_gen both contain the sampling
  error" (it counts the sampling error twice: a certified manuscript against a generator with R = 0 can land in his
  "match" band).

## 7. Pilot gates (before the freeze; never his Scribe, never the herbal material's or the exemplar's adjacency)
- **P0 code.** The engine hash matches PHASE_823's freeze. Fixtures: tuple → string → units (including the weirdo
  mapping); slot masking with zones kept; equal pair counts on both sides; R on a fixture reproduces PHASE_823's value
  for the same input. Generation repeatability: two seeds generated twice give identical text hashes (no statistic is
  computed on them).
- **Routing-free page-stock device (E4).** A device text on the herbal layout (both halves, the same masked slots): each
  layout page is filled from its own distinct real page stock (Currier A pages outside the 24 bifolia; if these run
  out, B pages cut to about 70 tokens). Within a stock, word t+1 is drawn given t's last unit, its first unit and the
  zone (a re-pairing within the stock's own strata), so it has no routing beyond page composition. Near-copy behaviour
  is added at a declared small rate (copy the previous source word with a front-glyph edit), to exercise channel 3.
- **σ_gen stand-in (E4).** A first-order junction chain in his units: t+1 drawn given his last unit of t and the zone,
  with per-bifolio stock reweighting and local pools, vocabulary from outside the 24 bifolia. Its role is only to
  approximate the generator ensemble's spread on this layout (σ_gen ≈ the S4 null SD of a routing-free text); the real
  ensemble comes from the run.
- **P2 size and leak.** 200 device texts scored against stand-in ensembles of 200 under the section 6 rule, at
  page-side, leaf and bifolio blocks. Required at the primary (page-side) block: certification ≤ 1%, NOT REPRODUCED
  ≤ 1%, OVERSHOOT ≤ 1%. The leak R at leaf and bifolio blocks is reported.
- **P1 power.** PHASE_823's P4 substitution plant on the device at the primary layout: t+1 is replaced by a same-length
  word whose first unit is m(L2, L1), m drawn from the text's F1 distribution, at rate p. The plant keeps the length and
  F1 margins, so it does not move the strata's composition; singleton share and F1 margins are reported planted
  against unplanted. The p grid is scanned to the declared target equivalent R of 0.010 bits (PHASE_823's C3 target;
  E16: declared on the device, not "A-level"). Power for NOT REPRODUCED under the section 6 rule must be ≥ 0.80.
  Power at half the target and the minimum detectable effect are reported.
- **Primary layout and block** (as drafted; see 7a and 7b for the outcome). Primary = both halves at page-side blocks if P1
  and P2 pass there. If page-side power
  fails P1, leaf blocks may be primary only if they pass P2's leak control; otherwise stop at calibration. The test
  half alone is reported under the same rule either way, as descriptive (by the audit's scaling, about z 2–2.5 there,
  i.e. certification near a coin flip).
- **P3** (diagnostic of P1): the share of planted device texts certified at p < 0.01.

### 7a. Pilot results (`scripts/pilot825.py`, `results/pilot825.json`, `results/pilot825_log.txt`)
- **P0 passes:** engine hash; his words, selection and split reproduced with boundary types; the audit's boundary
  counts (5,487 certain, 537 uncertain, 451 drawing breaks, 7 dropped words); unit fixtures; R on a PHASE_823 window
  equals PHASE_823's cached value to 1e-12; generation repeatable (text hashes only); 5,487 masked pairs on both sides.
  Slot masking: equal masked counts on both sides; zones from full-line positions by construction; verified on a device
  text at the confirmation pass (pair order, full-line zones, fine bins and near flags aligned with the masked table;
  CRN restriction valid stratum by stratum) (M6).
  Stocks: 19 Currier A pages outside the 24 bifolia, 278 B chunks of at least 70 tokens.
- **Near-copy rate:** the device's near-repeat ratio matches his generator's (1.082) at q = 0.0013 and the manuscript's
  (1.219) at q = 0.0069.
- **σ_gen stand-in** (1,000 texts, K = 200): page-side mean R −0.00003, SD 0.0022, 0.8% with p < 0.01, singleton share
  0.53 (herbal A's: 0.59).
- **P2 passes at page-side blocks** (200 devices, K = 1,000, q_gen): certified 1.0% (Wilson 0.3–3.6%), NOT REPRODUCED
  0, OVERSHOOT 0; at q_ms and q = 0 alike (1.5%, at most 0.5%, 0). **Leaf and bifolio blocks leak:** certified 27% and
  74%, NOT REPRODUCED 6.5% and 54%, mean R 0.0045 and 0.0094 on a text with no routing. Leaf and bifolio results are
  therefore descriptive only and are not read as routing.
- **P1 failed at the declared target (see 7b).** Equivalent R (median) and power for NOT REPRODUCED:

  | p | 0.05 | 0.08 | 0.09 | 0.10 | 0.15 | 0.20 |
  |---|---|---|---|---|---|---|
  | equivalent R | 0.0040 | 0.0086 | 0.0096 | 0.0118 | 0.0226 | 0.0351 |
  | power | 0.21 | 0.67 | 0.78 (0.72–0.83) | 0.91 | 0.995 | 1.0 |

  The first pass had only the coarse grid, whose point nearest 0.010 gave 0.0118 (power 0.91). p = 0.08 and 0.09 were
  added to read the target itself: the nearest point (0.0096) gives 0.78; interpolation gives 0.80 at 0.010; the 80%
  minimum detectable effect is 0.0100.
- **A-only realism check (added after the first pass, E15).** The device's stocks are mostly B chunks, whose strata are
  less sparse than herbal A's (device singleton share 0.39; herbal A 0.59). With A stock pages only (reused across
  layout pages; singleton share 0.48), P2 still passes (certified 0.5%, no NOT REPRODUCED or OVERSHOOT), and power is
  lower: 0.46 at 0.0066, 0.71 at 0.0092, 0.90 at 0.0125, 0.985 at 0.0169; interpolated 0.75 at 0.010; 80% MDE 0.0108
  (against the A-only stand-in ensemble, singleton share 0.60). Herbal A is sparser still, so its real MDE is likely
  somewhat above 0.011.

### 7b. Amendment A1 (after the pilot; decided by the user, 2026-12-21)
- **What failed.** P1 failed. Under the pilot's coded rule (the grid point nearest the 0.010 target), power for NOT
  REPRODUCED is 0.78 at equivalent R 0.0096 (`pilot825.json`: `P1_pass` false). On the first pass the coarse grid had
  no point near the target and the same rule passed at 0.0118 (power 0.91). The fine points (0.08, 0.09), linear
  interpolation and the A-only devices were added after that pass. Interpolated, power at 0.010 is 0.80 (0.802) on the
  mixed devices and 0.75 on the A-only devices. Under section 7 as written, a P1 failure at page-side blocks with leaf
  blocks leaking stops the phase at calibration.
- **Why the phase continues.** P1 protects against an uninformative test, not against a false positive: P2's
  false-alarm control passes on both device types (certification 1.0% and 0.5%, no false NOT REPRODUCED or OVERSHOOT),
  so lower power can only make UNRESOLVED or QUESTIONABLE more likely; it cannot make NOT REPRODUCED easier. The user
  chose to amend and run over stopping at calibration or redesigning for power. This relaxes a pre-registered gate
  after its result was known; the result was on device texts only, and nothing decisive had been computed. The test's
  size does not depend on the gate or on the real generator's spread: NOT REPRODUCED requires p_ms < 0.01 against the
  manuscript's own null, so a routing-free manuscript reaches it at most about 1% of the time (P2: 1.0% and 0.5%).
- **The amendment.** P1 is replaced by a stated sensitivity. The 80% minimum detectable effect at page-side blocks is
  0.010 on the mixed devices (singleton share 0.39) and 0.011 on the A-only devices (0.48). Herbal A's strata are
  sparser (0.59), so these are lower bounds; carrying the rise from the mixed to the A-only devices on to 0.59 gives
  **about 0.012, the working MDE for the readings**. The MDE is for the form of PHASE_823's substitution plant, as a
  difference R_ms − mean_g, and assumes a generator spread like the stand-in's (SD 0.0022). The run reports the
  realized threshold, max(max_g, mean_g + 3.09 sd_g), beside it (I1). The decision rule (section 6), the primary layout
  and block, M, K and every threshold are unchanged. Before this amendment nothing was computed on the herbal
  material's adjacency or the exemplar, and nothing on his generator's output beyond his own 19 metrics in the
  reproduction (section 3).
- **Readings under A1.** REPRODUCED and UNRESOLVED are read against this MDE: neither excludes a routing difference
  below about 0.012. UNRESOLVED and QUESTIONABLE are both likely outcomes: A's whole-text R (0.0125 at 9,467 pairs,
  singleton share 0.50), scaled to 5,487 pairs and share 0.59 by B's size curve, puts a plausible herbal R near
  0.008–0.011, at or below the MDE (power roughly 0.4–0.7). UNRESOLVED is evidence neither for nor against his model on
  R: it says that the manuscript's R is not certified at this size, nothing about the generator's fit. The power
  figures come from devices with planted routing, not from herbal A.

## 8. Readings
**Preamble (E9).** The generator is first order across spaces by construction (section 2), so the outcome is decided
mainly by whether herbal A's R is certified at the primary size and by the size of the leak channels. The test adds a
measurement of those channels on the author's own pipeline. NOT REPRODUCED is the anticipated outcome.

| Label | Reading | Does not show |
|---|---|---|
| NOT REPRODUCED (anticipated) | Herbal A (Scribe 1) carries R beyond t's last unit that the published scribe does not produce on the same layout. "Ending" only if R_xv places the same way (E10); "routing" only if R_nr and R_x30 agree (E5) | that copying with a second-order (glyph-triple) habit across spaces would fail; anything about his other parameter sets; anything about meaning (human gibberish also shows R: PHASE_823 R6, descriptive); anything about B or the Tier-0 clause (which rests on C2077) |
| REPRODUCED | R does not separate this model from herbal A at the stated MDE (about 0.012, §7b); a leak channel is named only if the generator itself carries R (its certification share above 5%, against about 1% by chance), from the variants where mean_g falls (R_nr, R_x30, his units); otherwise the reading says the generator's spread, not a leak, covers the manuscript's R (I3) | that the generator's routing has the manuscript's form unless R_xv agrees; that A is meaningless; anything about B |
| OVERSHOOT | The generator has more R than herbal A, read whatever the manuscript's certification | — |
| QUESTIONABLE | Between the bands; no exclusion wording | — |
| UNRESOLVED | R_ms is not certified at this size; the generator ensemble is reported | that herbal A lacks routing (A as a whole is certified at 9,467 pairs); anything about the generator's fit on R |
| NOT ROBUST | The label depends on near copies, frequent word pairs or non-certain boundaries, named | — |

- A NOT REPRODUCED at bifolio blocks that is not seen at page-side blocks is read as page composition, not routing
  (E1).
- A shortfall is read as positional composition only if, with the finer position bins, R_ms places differently (as
  defined for NOT ROBUST in section 6). A shortfall that only loses certification there is "below power" (the finer
  bins raise the singleton share: 0.41 to 0.54 on device texts, `smoke825_k20.json`) (E12, B2).
- Any exclusion wording, and any registry row, needs the user's sign-off.

## 9. Not in this phase
- Fitting his procedure to Currier B (his fit takes about a day per search, six searches) and testing B's R and line
  structure: the natural follow-up.
- His other metrics, his controls, and his choice among parameter sets are not re-examined.

## 10. Compute (E19)
M = 1,000 texts, each two fresh scribes plus eleven statistics at K = 200 (R_xv on the primary only). The smoke run on
device texts (`results/smoke825_k20.json`; and at K = 200, 8 texts in 111 s on 2 workers) puts the run at about
28 s per text per worker: about 2 hours at 4 Idle workers, well under 1 GB. The manuscript at K = 1,000 with two
jackknifes takes under a minute. Announced to the coordinating session before it starts.
