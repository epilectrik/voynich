# PHASE_799 — Composition drift through Currier B paragraph bodies

**Bookkeeping:** COMPLETE (v7.49, 2026-12-07). Registered as C2112 (Tier 2). C963 Tier 2 → 3 on PHASE_798's ground (support not established in numeric line order; this phase's statistic is a different one); note on C2111. The status lines below are as recorded at the run.

**Status:** RUN COMPLETE (2026-12-03); results recorded. **Bookkeeping not done**: no constraint row, no version
bump, not pushed. Locked at `phase799-lock` (30f813c2).

**Question.** With lines in correct order, does line composition drift through Currier B paragraph bodies? If so,
does the drift restart at each paragraph or run across paragraphs through the folio? Does it survive without the
first and last body lines and without the line-edge tokens?

**Design** (`PRE_REGISTRATION.md` v2; lean-expert design audit, 14 required edits applied).
- **Features:** terminal-suffix share (term), qo-prefix share, ch/sh-prefix share (chsh) and line length.
- **Length control:** the share features are controlled for len and 1/len.
- **P (within-paragraph position):** null EXCH permutes line order within each paragraph; null REV reverses each
  paragraph at random, which keeps serial structure.
- **F (the paragraph's position in the folio):** null EXCH permutes paragraphs within the folio; null REV reverses
  the folio's paragraph order at random.
- **R (where the drift lives):** the within-paragraph slope compared with the across-paragraph slope, with a folio
  bootstrap. Its labels were certified on planted drifts before the lock.
- **Bar:** α = 0.05/8 under both nulls; R = 20,000 permutations; 2,000 bootstrap draws.
- **Parsers:** today's decides; the registered parser is reported.
- **Calibration** (before the lock):
  - false detection rate 1–3%;
  - the reset label is right in 86–97% of reset plants and fires falsely in at most 9%;
  - the continuous label has low power (4–32%);
  - the length-only control passes for every share feature.

## Results (today's parser; registered parser beside it where it differs)

| Feature | P (within paragraph) | PI (interior) | P_trim (line edges cut) | F (paragraph in folio) | F_nolast | F_nofirst | R label | Verdict |
|---|---|---|---|---|---|---|---|---|
| **term** | **−0.185**, p 0.0001 / 0.0001 | −0.091, p 0.009 / 0.051 | **−0.181** | −0.090, p 0.11 (registered **−0.172**, p 0.002 / 0.003) | −0.189 (marginal) | −0.025 | β_w −0.0081 [−0.0126, −0.0045], β_b −0.0008 [−0.0022, 0.0006]: **RESET OR PARTIAL** (registered: UNRESOLVED, β_b −0.0010 [−0.0020, −0.0002]) | **DRIFT DETECTED; between-paragraph slope below within (reset or partial); survives line-edge trim; interior unresolved; F PARSER-DEPENDENT** |
| **qo** | **−0.180**, p 0.0001 / 0.0001 | −0.107, p 0.0019 / 0.0068 | **−0.148** | −0.177, p 0.0016 / 0.0071 (marginal) | **−0.314**, p 0.0001 / 0.0009 | −0.121 | β_w −0.0044 [−0.0082, −0.0012], β_b −0.0014 [−0.0025, −0.0005], diff [−0.0065, 0.000]: UNRESOLVED | **DRIFT DETECTED; attribution unresolved (falls within paragraphs and across them); survives line-edge trim; interior unresolved** |
| chsh | +0.071, p 0.018 / 0.049 | +0.041 | +0.050 | −0.047 | −0.113 | −0.097 | — | **UNRESOLVED** (P marginal) |
| **len** | −0.449 (from the short last line) | −0.101, p 0.004 / 0.096 | — | −0.153 (marginal) | **−0.222**, p 0.002 / 0.003 | −0.121 | R_nolast: β_w −0.033 [−0.103, 0.034], β_b −0.020 [−0.033, −0.009]: UNRESOLVED | **DRIFT DETECTED (across paragraphs: later paragraphs have shorter lines); attribution unresolved** |

p values are EXCH / REV. qo, chsh and len are identical under both parsers, which differ only in suffixes.

## Reading
- **The terminal-suffix share falls through paragraph bodies, robustly.**
  - It holds under both nulls, including the reversal null that keeps line-to-line carryover, and under both parsers
    (−0.185 today, −0.187 registered).
  - It holds beyond length: the length-only control passes.
  - It survives cutting each line's first and last token.
  - Most of it restarts with each paragraph. The slope within paragraphs is about ten times the slope across them,
    and the latter is not distinguishable from zero under today's parser.
  - Its interior part is weaker (−0.091, marginal): a large share of the fall sits in the first and/or last body
    line.
- **The qo share falls too** (−0.180, beyond length, surviving the line-edge cut). It falls within paragraphs and
  across them. The across-paragraph part comes mostly from paragraph means without their last line (−0.314). Where it
  lives is unresolved. Its interior part is marginal (−0.107; the reversal null p of 0.0068 just misses 0.00625).
- **The ch/sh share is not resolved.** Its rise (+0.071) is marginal with the exact ch/sh prefixes. This does not
  revisit C965, which counts every prefix containing ch or sh.
- **Lines get shorter from paragraph to paragraph through the folio** (F_nolast −0.222). Inside paragraphs the drop
  is mostly the final, short line; the interior part is marginal.
- **The folio-level differences sit in the first paragraph.** With each folio's first paragraph removed, every F
  effect falls to WITHIN (term −0.025, qo −0.121, len −0.121). This is a descriptive sensitivity. It suggests the
  folio's opening paragraph differs from the rest, rather than a steady slope across the folio. This fits the earlier
  picture of marked openings at every scale: the folio, the paragraph and the line.
- **What it amounts to.** The paragraph body is not compositionally flat. Terminal-heavy and qo lines are more common
  early in the body, with the drift largely restarting at each paragraph, and part of it is concentrated at the
  body's edges.
- **What the pre-registration forbids saying:**
  - that the paragraph is a "composed unit";
  - that qo falling and ch/sh rising are independent results;
  - anything about meaning. A drift of this kind is equally what topic-driven writing, a scribal habit or a
    structured generator could produce.

## What it changes (for bookkeeping, on the user's word)
- **A new row**, a measurement, Tier 2:
  - the within-paragraph fall of terminal share and qo share, with the numbers, nulls, interior and line-edge
    qualifiers;
  - the across-paragraph length decline;
  - the first-paragraph sensitivity as a descriptive note.
- **C2111:** this phase upgrades its terminal-share result to today's parser with a proper reversal null. C2111's
  today's-parser figure was marginal; here today's parser gives −0.185.
- **C963 (body homogeneity):** the qo result is a different statistic (a prefix share, not role fractions). Per the
  pre-registration it does not change C963 by itself, but together with PHASE_798 it makes the homogeneity claim
  untenable as worded. Recommend a scope note.
- **C965:** no change. The exact-prefix ch/sh rise is unresolved here; C965's own statistic replicated in C2111.

## Limits
- The P set is mostly long paragraphs (Bio 71, Stars 50, Herbal 49). The F set is mostly Section S (228 of 385
  paragraphs). Section-level slopes (descriptive) are in the results file.
- Under today's parser, `term` is mostly y-final suffixes (C1957).
- The continuous label has low power, so UNRESOLVED attributions are not evidence against a continuous drift.
- Interior results are marginal throughout, so "through the whole body" is not established for any feature.

## Files
- `PRE_REGISTRATION.md`, `scripts/drift799.py`.
- `results/check799_{current,registered}.json`, `results/compare799.json`, `results/dryrun/`, `results/calib/calib799.json`.
- `results/locked/phase799_{current,registered}.json`; `results/locked_*_stdout.txt`.
