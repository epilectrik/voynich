# PHASE_809 — Recurring vocabulary across pages beyond glyph habit: content under a multi-spelling code, or habit?

**Bookkeeping:** COMPLETE (v7.50, 2026-12-13). Registered as C2114 (Tier 2). STATUS_BRIEF §4 changed as proposed (the Untested entry now reads "more than four spellings per word"; a rivals-tested bullet added); RESEARCH_AGENDA notes that this statistic family is unblinded on B. The status lines below are as recorded at the run.

**Status:** RUN COMPLETE (2026-12-09); results recorded and checked (lean-expert results check:
`results/audit/lean_results_check.md`, call correct; its wording fixes applied). **Bookkeeping not done**: no registry
change, no version bump, not pushed. Locked at `phase809-lock` (53e9f630); raw results committed before the write-up
(493f0c2d).

**Question** (from the session's discussion of the rivals still standing, STATUS_BRIEF §4). Two rivals remained
untested:
- **H_C:** real topical text written as a code with several spellings per word. Repeat statistics are mostly blind to
  it (C2092).
- **H_I:** practised improvisation with no message.

Real text is about something, and its subject matter recurs across pages whatever the spelling. Habit acts on glyph
features, time and recently written forms. The test asks: are page pairs that are alike in one half of B's vocabulary
(split by MIDDLE family) also alike in the other half? It asks this beyond a glyph-feature register model fitted to
every page, scribal-hand blocks and page distance.

**Design** (`PRE_REGISTRATION.md` v2.1).
- **Audits.** The lean-expert design audit returned NOT LOCKABLE AS DRAFTED, with 14 required edits. The confirmation
  audit returned LOCKABLE WITH EDITS, with 11 more. All 25 edits were applied.
- **Statistic W:**
  - blocks B-2 and S-3 (424 page pairs);
  - a register model fitted per vocabulary half, covering 11 glyph-feature partitions;
  - Pearson residuals winsorised at ±4;
  - one dummy per transcript-order distance;
  - 20 family splits.
- **Null and threshold.** Mantel page relabelling. Because that null is too narrow on controls (z sd ≈ 1.5), the
  decision uses a critical z calibrated on 168 runs of 21 no-message productions: **Z_CRIT = 4.41**.
- **Power,** measured on 435 coded controls (17 real works, 29 stretches, 1–32 B-like spellings per word):
  - **K\* = 4** spellings per word for both codes.
  - The **B-matched k** of a work is the smallest k at which its CB-S median page repeat rate falls to 0.020, the top
    of B's band (0.012–0.020). It ranges 8–32, median 16.
  - Power at that k is 8 of 17 works. CB-SR runs at the same k repeat more than B.

## Checks
- **Pinned inputs.** Library sha256 9d807cb4… and skeleton (80 pages, 21,610 tokens), both enforced by the run.
- **Register fits.** All 240 register fits of the primary and the two split seeds (80 each) ended below 0.01 tokens.
- **Transfer.** B's Mantel null sd is 0.0268. That is inside the size set's range (0.0222–0.0292) and below the power
  reference (0.0275–0.0376), so there was no recomputation and K* stays 4.
- **Split seeds agree.**
- **Dry run.** The locked script ran on a no-message control before the lock. It exercised the transfer
  recomputation and the NOT DETECTED branch; the UNRESOLVED, SEED-UNCERTAIN and DETECTED branches were not run.

## Result (locked)
| | W | null mean (sd) | z | Call |
|---|---|---|---|---|
| **Primary** (split seed 809, R = 10,000) | +0.0179 | −0.0003 (0.0268) | **+0.68** | **NOT DETECTED (bounded: k ≤ 4; unpowered at the B-matched k, 8 of 17 works)** |
| Split seed 8091 | +0.0377 | −0.0004 (0.0259) | +1.47 | agrees |
| Split seed 8092 | +0.0124 | +0.0004 (0.0257) | +0.47 | agrees |

Per block (primary): B-2 +0.015, S-3 +0.020.

**Locked reading.** Topical text written as a word code with up to four random B-like spellings per word is excluded:
- whether the spelling is chosen uniformly or steered by B's page signature profile;
- in the tested genres and languages (herbal, recipe, regimen and treatise works in Latin, German, English, French
  and Spanish);
- on the assumption that the manuscript's content would be topical like these controls.

Codes whose spelling count matches B's page repeat rate (8–32 per word in these texts) are not excluded: the test
detects them in about half of the works. Also not covered:
- stem codes whose spellings share a MIDDLE;
- spelling steered by registers on unmodelled features;
- homophone codes;
- letter- or syllable-level ciphers;
- non-topical content;
- meaningless text.

## Secondaries (descriptive; R = 2,000; not read against Z_CRIT)
- **Expanded register model:** W +0.0110, z +0.43. The excess ratio (0.60) is reported as pre-registered. It lies
  outside the coded range (0.66–1.09), but at LEAN z +0.68 it is a ratio of two noise-level excesses and is not read;
  the reading applies only to a DETECTED. It is evaluable: 1 of 80 fits ended at ≥ 0.05 tokens, 32 at ≥ 0.01.
- **H-2 block alone:** W −0.049, z −1.36.
- **Distant pairs only** (|d| ≥ 5, 276 pairs): W +0.044, z +1.33.
- **Pair products** (standardised half-1 × half-2 pair residuals):
  - B-2: adjacent −0.024, distant −0.010.
  - S-3: adjacent −0.094, distant +0.072.
  - Same-leaf-or-conjugate pairs: no null was computed for these means, and they are not read. In S-3 the 33 such
    pairs average +0.214 against −0.009 for the others; in B-2 the 27 such pairs average −0.006 against +0.019, the
    opposite direction.

## Post hoc placement (written after the locked result was read; `scripts/posthoc809.py`, `results/posthoc/`)
This comparison was not pre-registered; it is descriptive. B is no longer blind for this statistic family.
- **Against the no-message productions,** B's z (+0.68) lies inside the size set: 43% (73) of its 168 runs score at least
  as high (21% and 51% at split seeds 8091 and 8092).
- **Against coded text, by where in B's repeat-rate band the code sits** (runs at or below B; split seeds 809 / 8091 /
  8092):

  | k at which CB-S median rep reaches | works reaching it by k 32 | CB-S | CB-SR |
  |---|---|---|---|
  | top of the band (0.020), the B-matched k | 17 of 17 | 1 / 1 / 1 of 29 (median z +4.36) | 0 / 2 / 0 of 29 (+4.08) |
  | middle (0.016) | 15 of 17 | 2 / 4 / 2 of 23 (+3.31) | 3 / 5 / 3 of 23 (+2.66) |
  | bottom (0.012) | 11 of 17 | 3 / 5 / 3 of 18 (+2.85) | 3 / 4 / 2 of 18 (+2.23) |

  The one coded run at or below B at the top-of-band k is CB-S k 32, brunschwig_1500_herbal, stretch 1 (z −2.05).
- **By k:** no coded run at k ≤ 8 is as low as B; at k 24–32, 10–14% are.

At the top-of-band k, B's z lies below 28 of 29 CB-S and 29 of 29 CB-SR coded runs. Moving into B's band, the coded z
falls, and 9–28% of coded runs are as low as B, depending on band position, code and split seed. k > 32 was not run.
Lying inside the no-message set is a non-exclusion, not a resemblance. A rule of the form "B below the 5th percentile
of coded runs at the B-matched k" would have excluded the two tested code constructions at that k in these 17 works.
It was not registered, and adopting it now would be a post hoc threshold.

## Reading
1. **The registered call is weak by design.** It excludes only codes of up to four spellings per word. Those already
   repeat page-private words far more than B: CB-S at k = 4 has a page repeat rate of 0.027–0.056, against B's upper
   bound of 0.020 (1.4–2.8×). The DETECTED branch was the informative one, and it did not fire.
2. **Beyond the registered call, the post hoc placement (unregistered, descriptive) is where B's value carries
   information.**
   - **The measurement.** Page pairs alike in one half of B's MIDDLE families are not detectably alike in the other
     half beyond the fitted glyph-feature register model, the hand block and transcript-order distance (W +0.018,
     z +0.68; split seeds +1.47, +0.47; distant pairs +1.33).
   - **Against the coded controls.** At the top-of-band k (8–32 spellings) they show this consistency above B's level
     in 28 of 29 and 29 of 29 runs. At the middle and bottom of B's band, 9–28% of them are as low as B.
   - **What it does not distinguish B from:** the computational no-message productions of the size set (class
     grammar, per-page word and family weights, coinage, drift in bound order, registers at B-matched strength). Not
     being distinguished from them is not evidence that B is such a production.
   - **What it does not exclude:**
     - content that is not topical in this sense (lists, tables, entries that do not reuse vocabulary across pages);
     - codes whose spellings share a stem (all of a unit's spellings fall in one half);
     - spelling choice steered by registers on unmodelled features;
     - letter- or syllable-level ciphers;
     - homophone codes;
     - codes with more than 32 spellings per word;
     - codes whose spellings carry the word in glyph features the register model absorbs;
     - genres and languages outside the 17 works.
3. **Bearing on the two rivals.**
   - **The code rival.** By the locked rule, topical text under a code is excluded only up to four random or
     B-profile-steered spellings per word. At the spelling counts matched to B's repeat-rate band the locked test
     excludes nothing. Post hoc, B lies below nearly all coded runs at the top of the band but within the lower range
     of coded runs at its middle and bottom. That counts somewhat against these two constructions; it is unregistered
     and cannot now be tested blind on this statistic family.
   - **The improvisation rival** is not confirmed. The computational no-message productions of the size set give z
     values like B's. But no human improvisation was tested (§10 of the pre-registration), and not being
     distinguished from a production is not evidence of generation.
   - **The boundary productions.** B's z is far below theirs (9.6–13.5 per run): recurring moods over word families
     (R 3, κ 1) and per-type drift (κ 0.25, ρ 0.9) with pages shuffled within quires or written in sheet order. So if
     B were a no-message production, it would be one without moods or disordered drift of those strengths. Weaker
     forms were not calibrated.

## Registry proposals (bookkeeping only on the user's word)
- **A new row at Tier 2** for the measurement and the locked call:
  - **Measurement:** cross-half page-pair association beyond a glyph-feature register model (fitted per MIDDLE-family
    half; hand blocks B-2, S-3; one dummy per transcript-order distance) in Currier B: NOT DETECTED (bounded: k ≤ 4;
    unpowered at the B-matched k, 8 of 17 works). W +0.018, z +0.68 against a size-calibrated 4.41 (split seeds
    +1.47, +0.47).
  - **Excluded:** topical text written as a word code with up to 4 random or B-page-profile-steered B-like spellings
    per word, in herbal, recipe, regimen and treatise works in Latin, German, English, French and Spanish, assuming
    topical content.
  - **Not excluded:** codes at the spelling counts matching B's page repeat rate (8–32; detected in about half the
    works); stem codes; spellings steered by registers on unmodelled features; homophone codes; letter- or
    syllable-level ciphers; non-topical content; meaningless text.
  - **Post hoc** (descriptive, unregistered; B unblinded for this statistic family): B's z lies inside the 168
    no-message size-set runs (73 of 168, 43%, at or above it; 44% before the bookkeeping check of 2026-12-13, a double rounding). It is below 28 of 29 CB-S and 29 of 29 CB-SR coded runs at each
    work's B-matched k, the smallest k at which the CB-S page repeat rate reaches the top of B's band. At the middle
    and bottom of B's band, 9–28% of coded runs are as low as B.
- **STATUS_BRIEF §4:**
  - Under "Untested", change "word-level codebooks with two or more spellings per word" to "word-level codebooks with
    more than four spellings per word".
  - Add under rivals tested: "Topical text under a word code with up to four random or page-profile-steered spellings
    per word: excluded on cross-half page-pair association (PHASE_809, C####; bounded, unpowered at the B-matched k, 8
    of 17 works). At the spelling counts matching B's page repeat rate the locked test excludes nothing. Post hoc
    (descriptive), B lies below nearly all coded runs at the top of B's band and within the lower 9–28% at its middle
    and bottom. Open: more spellings, stem codes, spellings steered by registers on unmodelled features, homophone
    codes, non-topical content."
- **RESEARCH_AGENDA:** note that this statistic family is now unblinded on B.

## Files
- `PRE_REGISTRATION.md` (v2.1).
- **Audits:** `results/audit/lean_audit_v1.md`, `lean_audit_v2.md`, `lean_results_check.md`.
- **Scripts:**
  - core: `core809b.py` (the statistic and nulls), `gen809.py` (controls);
  - calibration: `calib809.py`, `zrule809.py`, `analyse_calib809.py`;
  - pre-lock: `prelock_strength809.py`, `prelock_regmatch809.py`, `prelock_expansion809.py`;
  - locked run: `run809.py`;
  - post hoc: `posthoc809.py`;
  - pilots: `pilot809*.py`, `core809.py`.
- **Results:**
  - `results/pilot/`;
  - `results/prelock/`: B's register profile, logged before calibration; register matching; expansion calibration;
  - `results/calib/`: size panels v1 and v2, the power panel, the z rule;
  - `results/dry/`;
  - `results/locked/` (runtime 1,184 s);
  - `results/posthoc/`.
