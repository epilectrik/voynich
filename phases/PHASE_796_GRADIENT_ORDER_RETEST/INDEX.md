# PHASE_796 — C1259 and C1260 re-tested with the lines in numeric order

**Status:** COMPLETE (bookkeeping done in v7.48, 2026-12-02). Registered as C2111 (Tier 2). Dispositions applied:
C1259 and C1260 superseded by C2111; the v7.26 demotion reasons of C932, C933 and C965 withdrawn (tiers unchanged:
C965 Tier 3 as pre-registered; C932 and C933 Tier 3 until a human signs off a return to Tier 2); notes on C676,
C1227, C1228, C1341, C934, C1206; the line-order flag recorded. A lean-expert check of the wording against the
locked results was run first.

**Question.** C1259 and C1260 were computed by scripts that sort line ids as text, so line 10 comes before line 2
(found in PHASE_795). C1259's verdicts were used to demote C932, C933 and C965 to Tier 3, and to label legs of C1227,
C1228 and C676. C1260 registered "propagation" of energy variables along Mode B lines. With the lines in numeric order
and exact permutation nulls, do these results hold?

**Lock.** Tag `phase796-lock` (5c5c2956). Pre-registration v3, after:
- two lean-expert audit rounds (14 and then 7 required edits, all applied);
- a replication check;
- a dry run on surrogate data.

Two earlier dry runs were stopped and their outputs deleted unread: one had a surrogate that leaked line lengths,
the other ran the slow code. The locked run was not resumed: R = 2,000 per null per arm, 1,280 s.

## Found before the run
**C1259's scrambled paragraphs.**
- 117 of 456 paragraphs are out of order.
- Of the 63 "8+ body line" paragraphs used for C1259 T1–T4, 45 have bodies built from pieces of two or more real
  paragraphs. In numeric order there are 49 such paragraphs.
- For C1260's set, 96 of 174.

**C1259 T3's permutation is not a test.**
- It shuffles 21 numbers and re-averages them. The "p" counts rounding outcomes: 0.639 when registered, 0.999 now.
- C933's demotion cites this p.

**C1259 T4 measured a different variable from C965.**
- C1259 T4 counted MIDDLE letters; C965 classifies kernels by PREFIX.
- C1259's own follow-up (`c965_prefix_retest.py`) used C965's variable but also sorts line ids as text. Its "WEAKENED
  +0.058", cited in C965's file, comes from scrambled data.

**The originals of C932 and C933 measured folio position.**
- Their scripts (`scratchpad/spec_exec_vocabulary_test.py`, `scratchpad/prep_verb_position_test.py`; on disk,
  untracked) define a "paragraph" as a run of ≥ 8 consecutive line numbers, which in practice is a whole folio,
  headers included.
- C1259 re-tested them as positions inside paragraph bodies, a different measure.

**Replication is exact.**
- Under the registered parser (git 90ddca37) and text order, both original scripts reproduce their committed output,
  apart from T3's rounding-noise p.
- My re-implementation matches 44 registered values.
- C965's own statistic reproduces exactly: 573 paragraphs, 187 of ≥ 5 lines, 1,261 lines, h and e to 6 decimals.
- The transcript's own order differs from numeric order in 1 of 82 folios, so C965 itself was unaffected.

## Results
Arms:
- **registered**: registered parser, numeric order. This arm decides.
- **current**: today's parser, numeric order.
- **text**: registered parser in the registered (scrambled) order. This is the registered evidence, now under valid
  nulls.

p values are empirical, from 2,000 draws. Labels: EXCEEDS p ≤ bar, WITHIN p > 0.05, MARGINAL otherwise.

### C1259 T1: is the Mode A share flat through the paragraph body?
| Statistic (null P) | registered | current | text |
|---|---|---|---|
| Mode A vs body position (ρ) | **−0.109, p 0.005 EXCEEDS** | −0.024, p 0.51 | −0.027, p 0.42 |
| Terminal share vs body position (ρ) | **−0.122, p 0.003 EXCEEDS** | −0.081, p 0.013 MARGINAL | −0.005, p 0.85 |
| The same, interior lines only (null PI) | −0.110 / −0.132, both EXCEEDS | +0.008 / −0.077 | WITHIN |

- **Registered parser: GRADIENT PRESENT (negative)** in both co-primaries and in interior lines. With the lines in
  order, terminal-heavy lines thin out through the body. The quintile Mode A share falls monotonically (quintile ρ
  −1.0).
- "Flat" was a product of the scramble: the text arm is flat.
- **Current parser: FLATNESS NOT ESTABLISHED.** Terminal share declines (−0.081), but only marginally. The Mode A
  label shows nothing.
- This is parser-dependent. The decline in terminal share is in the same direction in both parsers.

### C932 (rare vocabulary early) and C933 (prep verbs early)
| Statistic | registered | current | text |
|---|---|---|---|
| C932, body: RARE-token position minus all-MIDDLE (P) | +0.014, p 0.67 WITHIN (detectable 0.107, reference 0.028) | WITHIN | WITHIN |
| C932, folio level, original measure (P within folio) | **−0.041, p 0.001**; quintile r **−0.97** (p 0.005) | −0.048, p 0.001 | −0.034, p 0.004 |
| C933, body, MIDDLE-exact tokens (n = 74) | 0.447, p 0.075 WITHIN (detectable 0.123) | 0.433, p 0.056 | 0.533 |
| C933, body, PREFIX tokens (n = 265) | 0.493, p 0.36 WITHIN (detectable 0.068, powered) | 0.493, p 0.37 | 0.481 |
| C933, folio level, MIDDLE-exact (original measure) | **0.419, p 0.0005** | 0.398, p 0.0005 | 0.472, p 0.050 |
| C933, folio level, PREFIX | **0.476, p 0.006** | 0.476, p 0.006 | 0.488, p 0.12 |

- **C932: NO BODY RARITY GRADIENT DETECTED, below power** (expected before the run).
- **C932's original measure replicates at folio level** against a within-folio permutation null. Rare MIDDLEs sit
  early in the folio, with the quintile correlation C932 reported (−0.97).
- **C933: NO EARLY CONCENTRATION DETECTED in paragraph bodies.** The PREFIX token set is powered for C933's size and
  sits at 0.49.
- **C933's original measure replicates at folio level.** The MIDDLE-exact tokens average 0.419, against C933's
  reported 0.42.
- **So both rows' original findings are folio-position effects, mislabelled as paragraph-body gradients.**
  - The reasons their demotions give are not valid: a scrambled body re-test, a non-test p, and "Mode A artifact"
    logic.
  - The paragraph-body claims still do not hold.
  - Not tested: whether the folio-level effects are carried by paragraph headers, or by the folio's first lines.

### C965: does the h share rise and the e share fall through the body?
| Statistic (C965's own population, variable and formula) | registered | current | text |
|---|---|---|---|
| h share, partial ρ (P) | **+0.1005, p 0.001 EXCEEDS** | +0.1005, p 0.001 | +0.102, p 0.002 |
| e share, partial ρ (P) | **−0.0863, p 0.003 EXCEEDS** | −0.0863, p 0.002 | −0.075, p 0.010 |
| Interior lines only (PI), h / e | +0.054, p 0.078 / −0.064, p 0.037 | similar | WITHIN |
| C1259 T4's MIDDLE-letter h (descriptive) | −0.055, p 0.15 | | |

- **C965 REPLICATES (h and e)** against the within-paragraph line-order null, in both parsers.
- The h rise is partly carried by the first and last body lines: the interior is WITHIN and powered at the full
  excess, so it reads CARRIED BY BODY BOUNDARY LINES. The e fall's interior is unresolved.
- The non-replication behind the v7.26 demotion came from a different variable (C1259 T4) and from scrambled order
  (the follow-up).
- The kernel reading stays withdrawn (C2082). What replicates is a PREFIX-family share gradient: ch/sh-prefixed tokens
  up, other prefixes down.

### C1259's other legs
| Leg | Statistic | registered | current | Disposition (registered) |
|---|---|---|---|---|
| C1227 (FL resets "a B-track process") | B→B minus cross-mode regression rate, null P | +0.091, p 0.033 MARGINAL (N0 p 0.016) | +0.054, p 0.16 | **UNRESOLVED**; current: not detected |
| C1228 ("MIXTURE, partly mode alternation") | cross − within PREFIX JSD, null N1 | +0.0209 vs N1 mean +0.0211, p 0.51 | +0.0126 vs 0.0104 | **TOKEN-LEVEL PAIRING ACCOUNTS FOR IT** (N1 reproduces 101%); N0 and P WITHIN |
| C676 (trajectory "genuine within Mode B") | bare share vs folio position, Mode B lines, null P | **+0.099, p 0.001** | +0.056, p 0.031 MARGINAL | **MODE B TRAJECTORY UPHELD**; parser-dependent |

- **C676's own aggregate replicates under a valid within-folio null** (registered parser): bare +0.092, qo −0.086,
  both p 0.001. C676 reported +0.095 and −0.085.
- **The C1228 difference is exactly what token-level PREFIX–suffix pairing gives any split of lines by ending.**
  Withdraw the "mode alternation" reading.

### C1260: do energy variables carry over from one Mode B line to the next?
| Statistic | registered | current | text |
|---|---|---|---|
| Carryover omnibus, null PS (B-line order within paragraph) | p 0.108 **WITHIN** | p 0.088 WITHIN | p 0.011 MARGINAL |
| ke_ratio lag-1 r, null PS (registered 0.250, p 0.002) | 0.230 vs 0.177, p 0.061 (detectable 0.123 > reference 0.102) | p 0.24 | 0.250, p 0.003 |
| e / qo / k lag-1 r, null PS | p 0.062 / 0.026 / 0.16 | 0.32 / 0.021 / 0.080 | |
| Within-paragraph association beyond folio (omnibus, null F) | p 0.015 MARGINAL (e p 0.005, ke p 0.007, qo 0.011, k 0.066) | p 0.017 | p 0.003 EXCEEDS |
| FL stage carries over (ρ), null PS | 0.049 vs 0.071, p 0.58 (detectable 0.132) | p 0.86 | p 0.30 |
| Ordinal trend of the energy variables (family bar 0.0025) | qo −0.101, p 0.005; ke −0.086, p 0.022; e, k WITHIN | qo p 0.010 | |
| Line shortening along the B lines (ρ) | **−0.335, p 0.001**; without the last body line −0.107, p 0.002 | −0.357, p 0.001 | −0.243 |

Dispositions (registered):
- **Carryover: NO CARRYOVER DETECTED BEYOND PARAGRAPH EXCHANGEABILITY, below power for the registered ke size.** The
  registered evidence itself was only marginal under this null (text arm p 0.011).
- **ke_ratio claim: NOT SUPPORTED (below power).**
- **"Paragraph-level homogeneity" (the 2026-06 scope note): UNRESOLVED.** The within-paragraph association beyond the
  folio level is marginal (p 0.015).
- **FL does not propagate: NOT DETECTED, below power for 0.10.** The registered NULL is consistent but not
  established.
- **"No ordinal progression in energy variables": UNRESOLVED** (qo p 0.005, against a family bar of 0.0025).
- **Line shortening: PRESENT, not only the last line.** Stronger than registered (−0.335 against −0.243).

Descriptive:
- Terminal share has lag-1 carryover beyond paragraph exchangeability (p 0.004), and it also declines along the B
  lines (p 0.004).
- Physically adjacent B→B pairs carry e_frac (p 0.009). Pairs separated by an A line carry qo (p 0.003).
- Lag-1 minus lag-2 is WITHIN for e, ke and k, and MARGINAL for qo.

## Reading (pre-registered dispositions; for bookkeeping)
**C1259.**
- Its T1 "Mode A share flat" is withdrawn. Under the registered parser the share falls through the body (ρ −0.11; the
  terminal share −0.12), in interior lines too. Under the current parser the terminal-share fall is marginal.
- Its T2, T3 and T4 verdicts are withdrawn as computed on scrambled paragraphs. T3's p was not a test; T4 used a
  different variable from C965.
- T5 (C1227 "genuine within B-track") becomes unresolved.
- T6 (C1228 "mixture") is replaced: token-level pairing accounts for the difference.
- T7 (C676 Mode B leg) is upheld under the registered parser and marginal under the current one.
- The line-order flaw is recorded.

**C1341** cites "C1259 flat mode proportion". That citation needs a note.

**C932.**
- The demotion's stated basis (body-only r −0.054) was computed on scrambled paragraphs.
- On corrected order the body-level gradient is not detected (underpowered).
- C932's original measure, which is folio position, replicates against a within-folio null: quintile r −0.97, token
  shift p 0.001.
- Bookkeeping should restate C932 as a folio-position measurement, or leave it demoted with the corrected reason. The
  header question is still open.

**C933.**
- The demotion's stated basis ("Mode A artifact", p 0.639) is invalid.
- On corrected order there is no early concentration within paragraph bodies; the PREFIX set is powered.
- C933's original measure replicates at folio level (MIDDLE-exact mean 0.419, p 0.0005).
- Same choice as C932.

**C965.**
- The demotion's basis is withdrawn: the measurement replicates (h +0.10, e −0.086, p ≤ 0.003, both parsers).
- Part of the h rise sits in the boundary lines.
- The kernel reading stays withdrawn (C2082). A restored row would state a PREFIX-family share gradient through the
  paragraph body.
- The tier is decided at bookkeeping.

**C1260.**
- The ke_ratio lag-1 claim is not supported, and the overall carryover is not detected; both are underpowered.
- The scope note's "paragraph-level homogeneity" is unresolved, not established.
- "FL does not propagate" and "no ordinal progression" are unresolved or underpowered, not upheld.
- Line shortening stands, at −0.335.
- The line-order flaw is recorded.

**c965_prefix_retest.py** has the same flaw; its numbers are superseded here.

## Limits
- **Mode A/B is a split of terminal share, not a line type (PHASE_795).** Every "B-track" statistic is about the
  subsequence of low-terminal-share lines.
- **The detectable sizes are normal approximations, not plants.** Several null claims are recorded as "below power"
  rather than upheld.
- **The folio-level C932 and C933 measures use F8:** folios with ≥ 8 lines, labels excluded. That approximates the
  originals' consecutive-line blocks.
- **Whether the folio-level effects are carried by headers, or by a folio's first lines, is not tested.**
- **About 12 legs are decided, each at its own bar.** Under a global null about 0.1 false EXCEEDS is expected; there
  is no overall verdict.
- **The parser matters for C1259 T1, the C676 leg and the C1227 leg.** The registered parser decides, because these
  rows were registered under it.

## Not done
- Bookkeeping: the dispositions above, a constraint row for PHASE_796, notes on C1341, C1227, C1228 and C676, and
  the line-order flag on C1258–C1260.
- The header question for the folio-level C932 and C933 effects.
- A sweep of other scripts for the text sort of line ids. A rough grep matches about 127 scripts in 86 phases. It is
  not yet checked which of them actually sort line ids as text.

## Files
- `PRE_REGISTRATION.md` (v3: design, audits, dry run, revision record).
- `scripts/order796.py` (library), `scripts/run796.py` (runner).
- `results/check796.json`: replication and structure.
- `results/dryrun/phase796_dry_summary.json`.
- `results/locked/phase796_results.json`: every test row and the dispositions.
- `results/locked/draws_*.npz`: null draws.
- `results/locked_stdout.txt`.
