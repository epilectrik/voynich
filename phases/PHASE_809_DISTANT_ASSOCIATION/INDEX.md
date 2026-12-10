# PHASE_809 — Recurring vocabulary across pages beyond glyph habit: content under a multi-spelling code, or habit?

**Status:** RUN COMPLETE (2026-12-10); results recorded. **Bookkeeping not done**: no registry change, no version
bump, not pushed. Locked at `phase809-lock` (53e9f630); raw results committed before this write-up (493f0c2d).

**Question** (from the session's discussion of the rivals still standing, STATUS_BRIEF §4). Two rivals remained
untested:
- **H_C:** real topical text written as a code with several spellings per word. Repeat statistics are blind to it
  (C2092).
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
  - The **B-matched k** is the spelling count at which a coded text's page repeat rate enters B's band: 8–32, median
    16.
  - Power at that k is 8 of 17 works.

## Checks
- **Pinned inputs.** Library sha256 9d807cb4… and skeleton (80 pages, 21,610 tokens), both checked by the run. All 240
  primary register fits converged (margin error < 0.01 tokens).
- **Transfer.** B's Mantel null sd is 0.0268. That is inside the size set's range (0.0222–0.0292) and below the power
  reference (0.0275–0.0376), which can only raise power, so transfer passes.
- **Split seeds agree.**
- **Dry run.** The locked script ran on a no-message control before the lock, through every code path including the
  transfer recomputation.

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

Codes whose spelling count matches B's page repeat rate are not excluded by the locked rule: at Z_CRIT the test
detects them in about half of the works. Also not covered:
- stem codes whose spellings share a MIDDLE;
- spelling steered by registers on unmodelled features;
- homophone codes;
- letter- or syllable-level ciphers;
- non-topical content;
- meaningless text.

## Secondaries (descriptive; R = 2,000; not read against Z_CRIT)
- **Expanded register model:** W +0.0110, z +0.43. The excess ratio (0.60) is computed only to show the code path; the
  reading applies only to a DETECTED. 32 of 80 fits did not reach 0.01 tokens and 1 reached ≥ 0.05, so it is
  evaluable.
- **H-2 block alone:** W −0.049, z −1.36.
- **Distant pairs only** (|d| ≥ 5, 276 pairs): W +0.044, z +1.33.
- **Pair products** (standardised half-1 × half-2 pair residuals):
  - B-2: adjacent −0.024, distant −0.010; same-leaf-or-conjugate pairs −0.006 (27 pairs), others +0.019.
  - S-3: adjacent −0.094, distant +0.072; same-leaf-or-conjugate pairs +0.214 (33 pairs), others −0.009.
  - The S-3 contrast would fit writing sheet by sheet (the sheet-order boundary production), but it is small, was not
    tested and is not tested here.

## Post hoc placement (written after the locked result was read; `scripts/posthoc809.py`, `results/posthoc/`)
This comparison was not pre-registered; it is descriptive. B is no longer blind for this statistic family.
- **Against the no-message productions,** B's z (+0.68) sits in the middle: 44% of the 168 size-set runs score at
  least as high (median +0.48).
- **Against coded text at each work's B-matched k:**
  - CB-S, plain spellings: 1 of 29 runs is as low as B (median z +4.36);
  - CB-SR, spellings steered by B's page profile: 0 of 29 (median +4.08).
- **By k:** no coded run at k ≤ 8 is as low as B; at k = 32, 10–14% are.

So on this statistic B behaves like the no-message productions and unlike almost every coded topical text, including
codes with as many spellings as B's page repeat rate implies. This is a placement, not a test. A rule of the form "B
below the 5th percentile of coded runs at the B-matched k" would have excluded the code family here, but it was not
registered, and adopting it now would be a post hoc threshold.

## Reading
1. **The registered call is weak by design.** It excludes only codes of up to four spellings per word, which already
   repeat page-private words far more than B (PHASE_801/804). The DETECTED branch was the informative one, and it did
   not fire.
2. **The post hoc placement is the substantive observation.** B shows no recurring vocabulary across its pages beyond
   glyph habit, of the kind coded topical text shows even at 8–32 spellings per word. Pages alike in one half of the
   vocabulary are not alike in the other.
   - **What this fits:** productions whose page-to-page variation runs through glyph-level settings (registers,
     dials, family weights), not through what the pages are about.
   - **What it does not exclude:** content that is not topical in this sense (lists, tables, entries that do not
     reuse vocabulary across pages); codes whose spellings share a stem (all of a unit's spellings fall in one half);
     spelling choice steered by registers on unmodelled features; letter-level ciphers.
   - **What it does not show:** that B is meaningless.
3. **Bearing on the rivals.** The topical-text-under-a-code rival with random or register-steered spellings loses
   support it might have had. The improvisation rival is not confirmed: it simply produces this pattern, as do several
   other no-message productions. The boundary productions (recurring moods, disordered drift) would have produced a
   positive. They did not appear, so if B were a no-message production, it would be one without recurring
   word-group moods or disordered drift of the tested strengths. Weaker forms were not calibrated.

## Registry proposals (bookkeeping only on the user's word)
- A new row recording the measurement and the locked call, at Tier 2: "Cross-half page-pair association beyond a
  glyph-register model is NOT DETECTED in Currier B (z +0.68 against a calibrated 4.41). Bounded exclusion: topical
  word codes with up to 4 random B-like spellings per word. Post hoc: B lies below 28 of 29 and 29 of 29 coded runs at
  the B-matched k."
- STATUS_BRIEF §4: move "word-level codebooks with two or more spellings per word" from untested to "tested
  (PHASE_809): bounded exclusion k ≤ 4; post hoc placement unlike coded topical text at B-matched k; stem codes,
  register-steered spellings and non-topical content open."
- RESEARCH_AGENDA: note that this statistic family is now unblinded on B.

## Files
- `PRE_REGISTRATION.md` (v2.1).
- **Audits:** `results/audit/lean_audit_v1.md`, `lean_audit_v2.md`.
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
  - `results/locked/`, `results/posthoc/`.
- **Runtimes:** size panel v2 about 45 min and power panel about 100 min (6 workers at Idle priority); locked run
  1,184 s.
