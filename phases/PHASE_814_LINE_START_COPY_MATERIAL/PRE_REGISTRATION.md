# PHASE_814 — Do the start pairs that carry Currier B's line-start link share word material with the line above, as copies would?

**Status:** PRE-REGISTRATION v3, LOCKED at the tag `phase814-lock` (2026-12-11). Revised after the lean-expert design
audit (`results/audit/lean_design_audit.md`, D1–D14) and confirmation pass (`results/audit/lean_confirmation_pass.md`,
E1–E10); every blocking item is addressed (section 10). The rule check v2 was re-run on the final code and reproduces
exactly (rows, summaries, operating characteristics; all gates pass). Nothing in section 5 has been run on Currier B's
real start-word order or on PHASE_813's run members (0–999). Exposed so far (section 2): the retired third-word guard
on B, and B's real kin on 63 scored pairs that the no-copy reference cannot move, as a constant shared by B and every
no-copy member. **The anticipated reading is GLYPH-LEVEL** (section 2).

---

## 1. Question and origin

- **PHASE_811** found that the first glyph of an interior line in Currier B depends on the first glyph of the line
  above, beyond the same-start avoidance (C2101), with a direction (H skeleton: G2 z +5.76, ASYM z +3.07 with
  PHASE_813's seed).
- **PHASE_813** ran Timm & Schinner's released generator on B's skeleton. With the start of the line above offered as
  the source at every line start (stress setting ts_align100; realised share 0.72 of interior lines), the generator
  reproduces that link on G2 and ASYM. Its pre-written implication fired: the link, as G2 and ASYM measure it, is not
  evidence against copy-and-modify generation with aligned starts.
- **What G2 and ASYM cannot see.** They read only first glyphs. A link made by copying the word above and changing its
  first glyph leaves something else as well: the rest of the lower word resembles the upper word (`qokeedy` above,
  `chkeedy` or `okeedy` below). A link made at the glyph level leaves no such likeness.
- **Q1 (confirmatory).** On B's interior start pairs with different first glyphs (the pairs the link is measured on),
  are the first words more alike beneath their first glyph than in a no-copy version of B with B's own link, words
  and paragraphs, and as alike as in the same version with copies of the start above at the authors' copier's count?
- **Q2 (descriptive, post hoc).** Do B's linked cells match the cells the authors' copier links (PHASE_813's
  ts_align100)? This was offered to the user as the next test after PHASE_813. Its answer was seen there and in this
  phase's v1 smoke (section 2), and it depends on the authors' rewrite rules, so it is reported from PHASE_813's
  committed tables without a decision. The confirmatory question is Q1, which is generic to copying the start above.

"Copying" always means copy-and-modify (self-citation) generation, never copying the manuscript from an exemplar.

## 2. What is already known, and what is not blind

**The confirmatory call is not blind in direction.** C2102 (PHASE_787), on ZL and all body lines, found B's first
words of neighbouring lines **alike underneath the first glyph**: K (mean kin one line apart minus two apart, under
the same exchange null) +0.012 against a null of −0.008 ± 0.007, excess about +0.020, z +2.61, p 0.0088 (fragile; H
z +2.15, p 0.03; its third-word guard flat, z −0.15). This phase's primary statistic is K's form on a different
population (H skeleton, interior lines, pairs whose first glyphs differ). Its value on B has never been computed; its
direction is anticipated: a small positive likeness.

**The anticipated reading is GLYPH-LEVEL** (confirmation pass E1). Under v2's rule-check references (R = 1,000), B is
outside NOCOPY above only for an excess above about +0.034 (its 5th-largest member), and outside COPY_C below for any
excess under about +0.038 (its 5th-smallest member). NOT SEPARATED is therefore all but empty, and the main reading is
in effect a single threshold near +0.035, between the medians of the 40-copy world (+0.029) and the 80-copy world
(+0.058). An excess of about +0.020, C2102's size, lies inside NOCOPY's band and reads GLYPH-LEVEL. The informative
content of a GLYPH-LEVEL reading is that threshold: B's likeness lies below what roughly 40 to 80 copies of the start
above, with the authors' kin distribution, would leave.

**Exposed by the v1 smoke** (`results/audit/smoke_run814*`, committed in ee3c06f0; design audit D2, D10):
- **The v1 guard on B's real third words.** The v1 smoke scrambled only first words, so the third-word guard KOFF_W3
  was computed on B's real third-word order: record (5,000 draws) obs −0.0002, null −0.0044 ± 0.0134, excess +0.0041,
  z +0.31, p2 0.751 (placement reference z +0.24). It would not have fired. **That guard is retired** and replaced by
  a guard on last words, never computed on B (section 4.1).
- **B's X-orbit null for KOFF:** null mean +0.0067 ± 0.0157 (from one exchange draw of B, the same orbit).
- **Q2 for all five ensembles** (from PHASE_813's committed tables): B's correlation with each ensemble's mean
  off-diagonal cell excess, against members' leave-one-out correlations:

  | Ensemble | B r | Members' median r [q05, q95] | Members at or below B |
  |---|---|---|---|
  | ts_page | −0.079 | +0.021 [−0.297, +0.316] | 314 of 1,000 |
  | ts_position | −0.046 | +0.067 [−0.230, +0.358] | 261 |
  | ts_align25 | +0.044 | +0.252 [−0.044, +0.519] | 122 |
  | ts_align50 | +0.021 | +0.451 [+0.157, +0.681] | 9 |
  | ts_align100 | +0.015 | +0.742 [+0.570, +0.851] | 0 |

**Other prior results:**
- **PHASE_811 ALIKE** (descriptive, not blind): neighbouring first words with an identical tail beneath the first unit
  were at their null mean (ZL B: 15 against 15.7; with q/o tails 14 against 13.6). ALIKE sees only exact tails.
- **C2105 (PHASE_789):** the word overhead in the line above shows nothing against the word below (six tests,
  |z| ≤ 1.65).
- **C2077 K2:** whole-line copy-explainability, adjacent minus non-adjacent lines: B −0.019, the fitted copier −0.108
  [−0.115, −0.102], no-copy controls about 0. K2 averages over every word of a line, so copying confined to line
  starts would move it by about a tenth of that. PHASE_797 found K2 not affected by the line-order fault.
- **B's line-start cells** (PHASE_811, PHASE_813; committed). Their positive off-diagonal excess sums to 81.8 pairs,
  but under PHASE_813's own null the same sum is 59.6 ± 5.3 (q95 68.5; design audit D1). The link is real (B is above
  all 1,000 null draws), and only about 22 of those 82 pairs are beyond noise.

**Exposed in design** (composition, plants and scrambled draws; `results/audit/test814_log.txt`, the audit's
`lean814_*` logs, `results/cal814*`):
- 82 interiors, 579 interior lines; 809 scoreable body lines, 591 exchangeable; scored pairs at lag 1: 435 with
  different first glyphs, 45 with the same; at lag 2: 314 and 87. Last-word guard pairs: 389, 93, 343, 58.
- The authors' copier (PHASE_813 timing members 5000–5039, ts_align100, composition only): 117.15 changed-glyph
  aligned copies per member on scored interior lag-1 pairs; its copy-kin targets: 5,392 copies, kin mean 0.840,
  median 1.000.
- **The no-copy coset** (design audit D3; confirmation pass E2). Of B's scored pairs, 42 of 435 at lag 1 and 21 of 314
  at lag 2 have both lines immovable under the interior-only exchange (B_POS) but movable under X (through lines 2, 3
  and n); another 27 and 30 are immovable under both. **Every NOCOPY-type draw keeps B's real kin on those pairs**:
  REF_NOCOPY, W_NOCOPY, the base of every copy plant, and the design audit's checks C2 and `lean814_bpos`. The
  NOCOPY coset mean minus X's null mean is −0.0015 ± 0.0005 (REF_NOCOPY, R 1,000; the audit's R 100 figure −0.0044 ±
  0.0016 mixed the same two components). It combines edge donation with B's real adjacency on those pairs, so a small
  part of B's KOFF, at most about 0.1 of its null SD, has been exposed this way.
- The plants and worlds of the rule check (section 6).
- The v2 smoke (`results/audit/smoke_run814*`; seed base 8140; first and last words of B, plants and members
  scrambled): B's X-orbit nulls, KOFF +0.0069 ± 0.0160 and KOFF_WL +0.0106 ± 0.0132. No observed value of B's real
  order.

**Redefinition after the design audit (forking-path record).** v1's primary copy reference placed copies at B's raw
positive cell-excess rate (about 80 copies). The audit showed that about 60 of these correspond to sampling noise
(D1). v2 sets the copy count by a rule that does not use B's start words: the authors' copier's own count. The
redefinition was made after the v1 rule check and with C2102's direction known, and before any statistic of B's real
start-word order was computed. **Its effect:** under v1's references an excess of C2102's size lay at the copy
reference's boundary; under v2's it reads GLYPH-LEVEL (confirmation pass E1). The change was made for the calibration
reason above, not for its effect, and its effect is recorded here and will be stated to the user at the write-up.

**Never computed:** any statistic of section 5 on B's real start-word or last-word order as a whole, or on PHASE_813's
run members (their G2/ASYM, cells and source shares are known). The one qualification is the no-copy coset above: B's
real kin on 63 scored pairs enters every NOCOPY-type draw as a constant shared with B.

## 3. Data

- **Currier B:** the H-track P-placement skeleton of PHASE_812/813 (`lsq812.skeleton`, `lsq812.paragraphs`;
  paragraphs with a merged transcript line are dropped). The run asserts that the skeleton hash equals PHASE_813's.
  Scored paragraphs: 7 or more lines. Interior lines: lines 4 to n−1 (PHASE_811). Exchange pool: lines 2 to n.
- **Generator members:** PHASE_813's locked run, all five ensembles, 1,000 members each, from
  `external/phase813_gen/run813_*.jsonl`; each file's SHA-256 and every member's line hash are checked against
  `run813.json`.
- **Design inputs from the authors' copier:** PHASE_813's timing members 5000–5039 of ts_align100 (outside its run's
  0–999). The file is in the lock checksums.

## 4. Design (`scripts/lsq814.py`)

### 4.1 Likeness and statistics
- **Scoreable word:** a labelled first glyph unit (not `@`) and at least two glyph units (PHASE_787). Glyph units are
  PHASE_786's (`c[tkpf]h|ch|sh|@|.`).
- **Kin** (PHASE_787, `ls787.kin`): 1 − edit distance / longer length on glyph units, taking the largest of
  rest-against-rest, whole-against-rest and rest-against-whole ("rest" drops the first unit). `okeedy`/`qokeedy` and
  `dchedy`/`ychedy` have kin 1.
- **Pairs:** interior lines one apart (lag 1) and two apart (lag 2), both scoreable, split by whether their first
  glyphs differ.

  | Name | Definition | Role |
  |---|---|---|
  | KOFF | mean kin, lag-1 pairs with different first glyphs, minus mean kin, lag-2 pairs with different first glyphs | **primary** |
  | K1OFF | mean kin, lag-1 pairs with different first glyphs | concordance (section 5.3) |
  | KALL | lag 1 minus lag 2 over all scoreable interior pairs (C2102's form on this population) | secondary |
  | K1DIAG | mean kin, lag-1 pairs with the same first glyph | descriptive |
  | KOFF_WL | KOFF on last words (lines of two or more words), exchanged among lines whose last words share their first glyph; B only | guard (v2) |

  **Excess** = observed − null mean, a difference of means, so per pair by construction; z is reported beside it.
- **Why KOFF is primary.** The link lives in pairs whose first glyphs differ. The lag-2 subtraction shrinks likeness
  that falls off smoothly with distance (drift; B has body drift, C2112). Copying the start above makes lag-1
  likeness; it makes lag-2 likeness only through chains of copies. K1OFF has no drift subtraction: drift can only
  raise it, so for "B below the copies" it is the conservative check.
- **Why last words for the guard.** Third words were scored on B in the v1 smoke. Second words are tied to the first by
  junction coupling (C2106, C1212), so a firing there would not separate drift from copying. No interior line of the
  guard population has only two words (0 of 568), so the last word is never next to the first. C2112's drift in line
  endings gives the guard an expected direction (positive): a firing guard says that line endings drift, which
  qualifies a copy-type reading but says little about first words in particular (confirmation pass E6).

### 4.2 Null X (PHASE_787's exchange null)
Every line keeps its first glyph. The scoreable first words of lines 2..n of a paragraph are permuted among the lines
that share their first glyph. The start-glyph sequence, and so G2, ASYM and the avoidance, are held fixed. X is exact
for exchangeability of first words given their glyph among lines 2..n of the paragraph. It is not exact for "unrelated
to its neighbours" among interior lines: lines 2, 3 and n donate words into interior slots. On B's no-copy coset (the
NOCOPY draws) the KOFF excess under X averages −0.0015 ± 0.0005, which combines that edge donation with B's real kin
on the 63 scored pairs NOCOPY cannot move (section 2). B and its primary references share both components, so the
decision does not depend on them (section 5.2). The observed order is row 0 of a stacked set, scored with the same
code as the draws. NPERM = 1,000 draws for every
corpus; B's own test and record use NREF = 5,000.

### 4.3 References
Every plant keeps B's start-glyph sequence exactly (test T3), so its G2 and ASYM equal B's.

| Reference | What it is | Role |
|---|---|---|
| **NOCOPY** | B_POS base: B's own text; the scoreable first words of the interior lines are exchanged once among the interior lines of the paragraph that share their first glyph; lines 2, 3 and n keep their words. B's link, words, paragraph vocabulary and edge lines, with no adjacency structure among interior first words. | **primary** (no copies) |
| **COPY_C** | NOCOPY, then, top-down within each interior, each scored lag-1 pair with different first glyphs becomes a copy with probability COPY_RATE = 117.15 / 435 = 0.2693: the authors' copier's changed-glyph copies per member, divided by B's such pairs. The lower first word becomes the B word type (any position) with the lower glyph whose kin to the upper first word is closest to a draw from the authors' copy-kin targets. Copy chains are kept. | **primary** (copies at the copier's count) |
| GLYPH | every scoreable first word of lines 2..n replaced by a random B line-start token with the same glyph (v1's base) | secondary |
| COPY_CELLRATE | NOCOPY with copies at B's raw positive cell-excess rate per FK cell (v1's COPY_LT); about 60 of its 80 copies are what sampling noise alone produces | secondary |
| COPY_C_START | COPY_C with copies chosen among B's line-start types | secondary (lexicon sensitivity, design audit D8) |
| ts_page … ts_align100 | PHASE_813's generator members, scored on their own words | secondary (external; their vocabulary is not B's) |

- **Why COPY_C's count.** It is fixed by the copier whose fired implication this phase follows, without reference to
  B's start words: the same skeleton, the same number of interior lines turned into changed-glyph copies. This is the
  conservative of two mappings (confirmation pass E7): on its own glyph sequence the copier made those 117 copies on
  about 223 pairs with different first glyphs (a share of 0.52); carried over as a share, it would place about 228
  copies in B and separate the references further. The design cannot identify the smallest number of copies that would
  make B's link: a copier with ideally targeted rewrites might need only about 22, and there KOFF has no power
  (section 6).
- **Why all word types for the copies.** They sit closer to the authors' kin targets than B's line-start types do
  (realised kin about 0.77 against 0.72 in the v1 audit). The run measures and reports the realised kin of every copy
  reference (`make_plant`'s `stats`; confirmation pass E5). COPY_C_START reports the other lexicon; section 5.3 states
  what happens if it changes the reading.
- 1,000 members per reference; seeds: plant `[814, 10 + k, m]`, measurement `[814, 20 + k, m]` (plants) and
  `[814, 30 + e, m]` (generator members); B `[814, 99, 0]` (placement) and `[814, 99, 1]` (record). The smoke uses base
  8140 and scrambles every scored position (first and last words).
- Generator members also report, descriptively, the mean kin of their interior aligned copies to their sources.

## 5. Placement, labels and the main reading (`scripts/run814.py`)

### 5.1 B's own test
B's KOFF under X with 5,000 draws, two-sided, α = 0.01: **ALIKE** (excess > 0), **UNLIKE** (excess < 0) or **NOT
DETECTED**. The last-word guard KOFF_WL (two-sided) **fires** if it is significant at 0.05 in the same direction.

### 5.2 Placement and labels
B's KOFF excess (placement reference, 1,000 draws) is placed against each reference's members' KOFF excess with
PHASE_812's `place` (ranks, p2, side, 5–95% band). A member is **bad** if it fails or has no scored pairs; more than 5%
bad makes the label UNRESOLVED.

**The NOCOPY placement is an exact randomization test** (confirmation pass E2). NOCOPY's members are B with its
interior first words permuted within glyph among the interior lines of each paragraph. B and every member share every
other word, including the 63 scored pairs the permutation cannot move, and the same X orbit (the same words per glyph
class in lines 2..n), so their null means differ only by Monte Carlo error. B's rank among them therefore tests
"interior first words are exchangeable given their glyph among the interior lines", exactly up to that Monte Carlo
error, with no model of edge donation.

| Label | Condition |
|---|---|
| NOT REPRODUCED (B above / B below) | p2 ≤ 0.01 (at most 4 of 1,000 members at or beyond B) |
| REPRODUCED | B inside the members' 5–95% band |
| TAIL (B high / B low) | otherwise |

### 5.3 Main reading (from B's KOFF labels against COPY_C and NOCOPY; checked in this order)

| Main reading | Condition |
|---|---|
| UNRESOLVED | either label UNRESOLVED |
| UNLIKE | NOCOPY: NOT REPRODUCED (B below) |
| ABOVE COPY | COPY_C: NOT REPRODUCED (B above) |
| BETWEEN | COPY_C: NOT REPRODUCED (B below) and NOCOPY: NOT REPRODUCED (B above) |
| GLYPH-LEVEL (B in the no-copy upper tail) | COPY_C: NOT REPRODUCED (B below); NOCOPY: TAIL (B high) |
| GLYPH-LEVEL | COPY_C: NOT REPRODUCED (B below); NOCOPY: REPRODUCED or TAIL (B low) |
| COPY-LEVEL (B in the copy lower tail) | NOCOPY: NOT REPRODUCED (B above); COPY_C: TAIL (B low) |
| COPY-LEVEL | NOCOPY: NOT REPRODUCED (B above); COPY_C: REPRODUCED or TAIL (B high) |
| NOT SEPARATED | neither outside |

Stated with every reading, computed by `run814.py` and stored in `main_reading`:
- **Guard.** When it fires, it qualifies COPY-LEVEL (both forms), BETWEEN and ABOVE COPY: "not separated from
  adjacent-line likeness in general".
- **Drift clause.** COPY-LEVEL (both forms), BETWEEN and ABOVE COPY always carry: "first-word drift along the paragraph
  is not excluded" (the references have none).
- **Lexicon sensitivity.** The main reading recomputed with COPY_C_START in place of COPY_C. If it differs, the main
  reading stands and is marked "lexicon-sensitive", with both readings stated.
- **K1OFF concordance.** The main reading recomputed on K1OFF; stated as concordant or not. It does not change the
  reading.
- Secondary placements (GLYPH, COPY_CELLRATE, the five generator ensembles; K1OFF, KALL, K1DIAG) are reported and do
  not change the main reading.

## 6. Rule check (`scripts/cal814.py`; `results/cal814.json`, `cal814_log.txt`)

The v2 expected outcomes were written in `cal814.py` before its first run. References REF_NOCOPY and REF_COPY_C
(R = 1,000, seeds other than the run's); worlds (R = 200) read as pseudo-B against them with the run's rule, giving the
main-reading rates (operating characteristics). Positive control: KOFF on the authors' own output (timing members
5000–5039 of ts_align100, with ts_page as the matching control).

**Gates (pre-registered; all must pass, or the phase stops and nothing is run on B):**
- **G1:** REF_COPY_C's 5% quantile of KOFF excess lies above REF_NOCOPY's 95% quantile.
- **G2:** in the no-copy world, copy-type readings (COPY-LEVEL in both forms, BETWEEN, ABOVE COPY) at most 5%; in the
  COPY_C world, glyph-type readings (GLYPH-LEVEL in both forms, UNLIKE) at most 5%.
- **G3:** the authors' own copies are detected: ts_align100 timing members' median KOFF z at least +2.

**Outcome v2** (`results/cal814_log.txt`; 202 s; design inputs as in section 2):

| World | Copies (median) | KOFF excess median [q05, q95] | KOFF z median | Main readings as pseudo-B (run's rule) |
|---|---|---|---|---|
| REF_NOCOPY (R 1,000) | 0 | −0.0014 [−0.0251, +0.0221] | −0.08 | reference |
| REF_COPY_C (R 1,000) | 118 | +0.0814 [+0.0564, +0.1059] | +4.98 | reference |
| W_NOCOPY | 0 | −0.0033 [−0.0292, +0.0180] | −0.21 | GLYPH-LEVEL 0.955, its upper-tail form 0.020, UNLIKE 0.010, COPY-LEVEL (lower tail) 0.010, BETWEEN 0.005 |
| W_B_EXCH | 0 | −0.0025 [−0.0308, +0.0264] | −0.15 | GLYPH-LEVEL 0.925, upper-tail form 0.055, UNLIKE 0.015, COPY-LEVEL (lower tail) 0.005 |
| W_COPY_C | 117 | +0.0797 [+0.0564, +0.1065] | +4.90 | COPY-LEVEL 0.950, its lower-tail form 0.045, BETWEEN 0.005 |
| W_COPY_22 | 22 | +0.0158 [−0.0097, +0.0369] | +1.00 | GLYPH-LEVEL 0.655, upper-tail form 0.260, COPY-LEVEL (lower tail) 0.050, BETWEEN 0.035 |
| W_COPY_40 | 40 | +0.0294 [+0.0021, +0.0544] | +1.81 | GLYPH-LEVEL 0.325, upper-tail form 0.295, COPY-LEVEL (lower tail) 0.275, BETWEEN 0.075, COPY-LEVEL 0.030 |
| W_COPY_80 | 79 | +0.0580 [+0.0348, +0.0826] | +3.57 | COPY-LEVEL 0.535, lower-tail form 0.385, upper-tail GLYPH-LEVEL 0.040, BETWEEN 0.035, GLYPH-LEVEL 0.005 |
| W_COPY_C_START | 117 | +0.0727 [+0.0476, +0.0955] | +4.51 | COPY-LEVEL 0.865, lower-tail form 0.125, upper-tail GLYPH-LEVEL 0.010 |
| W_COPY_C_T60 | 119 | +0.0561 [+0.0318, +0.0757] | +3.75 | COPY-LEVEL 0.495, lower-tail form 0.385, upper-tail GLYPH-LEVEL 0.090, BETWEEN 0.030 |
| W_COPY_C_NEAR | 117 | +0.0955 [+0.0718, +0.1229] | +5.56 | COPY-LEVEL 0.925, ABOVE COPY 0.075 |
| W_GLYPH | 0 | −0.0008 [−0.0254, +0.0210] | −0.05 | GLYPH-LEVEL 0.965, upper-tail form 0.035 |
| W_COPY_CELLRATE | 79 | +0.0531 [+0.0268, +0.0779] | +3.18 | COPY-LEVEL 0.415, lower-tail form 0.400, upper-tail GLYPH-LEVEL 0.120, BETWEEN 0.040, GLYPH-LEVEL 0.025 |
| PC_ts_align100 (40 timing members; aligned copy kin 0.841) | — | +0.1091 [+0.0706, +0.1278] | +5.87 | COPY-LEVEL 0.800, ABOVE COPY 0.200 |
| PC_ts_page (40 timing members) | — | −0.0032 [−0.0260, +0.0250] | −0.24 | GLYPH-LEVEL 0.925, upper-tail form 0.075 |

- **Gates: all pass.** G1: REF_COPY_C q05 +0.0564 against REF_NOCOPY q95 +0.0221. G2: copy-type readings in the
  no-copy world 0.015; glyph-type readings in the COPY_C world 0.000. G3: the authors' own copies, median KOFF z
  +5.87.
- **Expectations:** met for every world but one. **Missed:** W_GLYPH was expected 0.005–0.01 above REF_NOCOPY (the
  audit's edge-structure estimate); it is about 0.001 above (−0.0008 against −0.0014). Recorded, not refitted. The
  expectation came from an R 100 estimate (−0.0044) about 1.8 standard errors from the R 1,000 value (−0.0015), which
  also mixed edge donation with B's real kin on the immovable pairs (confirmation pass E2, E3); the design is not
  implicated.
- **G3's scope** (confirmation pass E8): the positive control uses the same timing members that supply COPY_RATE and the
  kin targets. It shows that KOFF detects the authors' copies in their own vocabulary; it does not check the
  calibration.
- **What a GLYPH-LEVEL reading cannot exclude** (stated with it in section 7): copies on 22 pairs read GLYPH-LEVEL
  (either form) in 0.915 of worlds, on 40 pairs in 0.620, on 80 pairs in 0.045; copies at the copier's count with kin
  0.60 in 0.090.
- The run's references (R = 1,000, the run's seeds) are the decision references; the rule check is their pre-lock
  version on other seeds.

**v1** (`results/audit/cal814_v1*`): GLYPH-based plants; power gate passed (COPY_LT q05 +0.0365 against GLYPH q95
+0.0214); superseded by v2 after the design audit.

## 7. Reading (pre-written)

Every reading states B's KOFF excess and z; the members' medians and bands for COPY_C and NOCOPY; B's own test; the
guard; the drift clause where it applies; the lexicon sensitivity; the K1OFF concordance. It names the population as
"B's interior start pairs with different first glyphs (the pairs the link is measured on)", and the copies as "copies
of the start above at the authors' copier's count (117 of 435 pairs), with the authors' kin distribution as far as
B's vocabulary allows (realised mean kin [the run's value])".

- **GLYPH-LEVEL** (the anticipated reading; section 2). "B's interior start pairs with different first glyphs are no
  more alike beneath their first glyph than in a no-copy version of B with B's own link, words and paragraphs, and less
  alike than with copies of the start above at the authors' copier's count (B below all but at most 4 of 1,000 COPY_C
  members). In the rule check, the decision falls near an excess of +0.035: copies on 80 pairs read GLYPH-LEVEL in
  0.045 of worlds, on 40 pairs in 0.620, on 22 pairs in 0.915. So B's likeness lies below what roughly 40 to 80 copies
  with the authors' kin distribution would leave, and fewer copies are not excluded."
  - It is stated as the reading that was anticipated before the run (C2102's direction and size).
  - **Implication.** B's line-start link is not accompanied by the likeness that copies of the line above's first
    word leave at the copier's count and kin. This bears on aligned copying as the source of PHASE_811's link.
  - **Also not covered:** heavier rewriting (copies at the copier's count with kin 0.60 read GLYPH-LEVEL in 0.090 of
    worlds); copies from other words of the line above; copies that coin words B does not use.
  - **With PHASE_813:** "On first glyphs (G2/ASYM) B's link does not separate B from aligned copying (PHASE_813). On the
    words beneath the first glyph, B's interior start pairs lack the likeness that copies of the start above leave at
    the authors' copier's count and kin (PHASE_814)." PHASE_813's fired implication stands as written for G2 and ASYM.
- **GLYPH-LEVEL (B in the no-copy upper tail).** The same, with "no more alike" replaced by "slightly more alike than
  most no-copy versions (in their upper tail), and less alike than …".
- **COPY-LEVEL.** "B's interior start pairs with different first glyphs are more alike beneath their first glyph than
  in a no-copy version of B, at the level of copies of the start above at the authors' copier's count." The drift
  clause, and the guard qualification if it fires.
  - **Implication.** B's link is compatible with copies of the start above at the copier's count. This is not
    evidence that B was produced by copying. PHASE_813's implication is reinforced.
- **COPY-LEVEL (B in the copy lower tail).** The same, with "at the level of" replaced by "approaching (in their lower
  tail)".
- **BETWEEN.** "More alike than in a no-copy version of B, and less alike than with copies at the copier's count."
  Consistent with fewer copies, heavier rewriting, or adjacent-line likeness of another origin; the drift clause; no
  share of copies is estimated.
- **NOT SEPARATED.** "B is not separated from either reference": the test does not decide.
- **UNLIKE.** "Less alike beneath their first glyph than in a no-copy version of B." Not anticipated; no reading of
  cause.
- **ABOVE COPY.** "More alike than with copies at the copier's count." With the drift clause, the guard and K1OFF.
- **UNRESOLVED.** Counts only.
- **Every reading:** "This is a measurement of likeness beneath the first glyph. It is not evidence about what
  produced B, and supports no reading of the link as a message, plan or operational structure."
- **Q2** is reported as descriptive and post hoc, in a separate section, and never qualifies Q1. Its caveats: B's cell
  vector is noise-dominated (81.4 against 59.6 ± 5.3); members have 176–276 off-diagonal pairs against B's 448 (the
  direction favours B correlating better under a shared process).

**Registry (proposed at the write-up; decided under the user's delegation except where noted).**
- One Tier-2 row (measurement), whatever the reading, with the scope of section 8.
- GLYPH-LEVEL adds cross-references on PHASE_811's and PHASE_813's rows (the paired sentence) and on C2102 and C2077.
- No Tier-0 change is made by this phase. Whether any reading should bear on the Tier-0 negative clause is the user's
  decision. The design audit's recommendation (D14), repeated by the confirmation pass (E10), is that no reading of
  this phase alone should join that clause's basis: the references are plants in B's vocabulary, not a generator; the
  copy count is a design parameter; the call is not blind in direction; and the anticipated GLYPH-LEVEL bounds only
  copy counts above about 40 to 80.

## 8. Not excluded, and limits (whatever the result)

- **Fewer copies.** Copies on fewer pairs than the copier makes are harder to see; about 22 copies (the link's
  beyond-noise excess) are not separable from no copies (section 6).
- **Heavier rewriting.** Copies that keep little of the source beneath the first glyph are not seen (COPY_C_T60).
- **Vocabulary.** Copies are B word types; a copier that coins new words would differ. B's vocabulary cannot reach
  the authors' kin targets exactly (realised about 0.77 against 0.84).
- **Other sources.** Copies from other words of the line above, or from further up, are not modelled.
- **The test reads kin.** Kin ignores one leading unit on either word; other likeness counts only through edit
  distance.
- **The null holds the glyph sequence fixed.** It says nothing new about the glyph link itself.
- **Population.** H skeleton interior lines; not ZL, not Currier A, not pairs touching lines 1–3.
- **Drift.** KOFF subtracts lag 2 and the guard reads last words; neither removes every gradient, and the references
  have none.
- **Generator references.** Their vocabulary is not B's; they are secondary.
- **No mechanism, message or operational reading.**

## 9. Files

| File | Role |
|---|---|
| `scripts/lsq814.py` | population, kin statistics, null X, plants, copier count, generator member access |
| `scripts/run814.py` | the locked run (`PHASE814_SMOKE=1`: scrambled smoke) and the checksum step |
| `scripts/cal814.py` | the rule check (section 6) |
| `scripts/audit/test814.py` | T1–T7 |
| `scripts/audit/lean814_*.py` | the design audit's checks |
| `results/` | `cal814*`, `input_checksums814.json`, the run's outputs; `results/audit/`: tests, smoke, audits, v1 rule check |

Lock step: `python scripts/run814.py --write-checksums` writes `results/input_checksums814.json` (every imported phase
module, `scripts/voynich.py`, PHASE_813's `run813.json`, `run813_members.json` and the timing file used for the design
inputs, this file); commit; tag `phase814-lock`.

## 10. Audit record

**Design audit (lean-expert, `results/audit/lean_design_audit.md`).**

| Item | Severity | Fix in v2 |
|---|---|---|
| D1 | blocking | primary copy reference COPY_C at the authors' copier's count (117.15 of 435 pairs, rate 0.2693); v1's construction kept as COPY_CELLRATE (secondary, honestly described); counts 22/40/80 in the rule check; "at the link's own rate" deleted; forking-path record (section 2) |
| D2 | blocking | the exposed third-word guard disclosed and retired; new guard on last words; the smoke scrambles every scored position and uses seed base 8140 |
| D3 | should-fix | references built on the B_POS base (NOCOPY), which carries X's edge leakage like B; section 4.2 reworded |
| D4 | should-fix | NOCOPY primary, GLYPH secondary; the drift clause on COPY-LEVEL, BETWEEN and ABOVE COPY |
| D5 | should-fix | tail sub-readings with their own sentences |
| D6 | should-fix | operating characteristics in the rule check, gated (G2); positive control on the authors' own copies (G3); copy counts 22/40/80 |
| D7 | should-fix | population and copy wording; the paired sentence and the GLYPH-LEVEL implication name the count, the kin and what is not covered |
| D8 | should-fix | lexicon pre-registered (all types primary; line-start types as COPY_C_START, with a stated rule) |
| D9 | note | K1OFF as a concordance statement, decided before the lock; it does not change the reading |
| D10 | should-fix | section 2: guard value, B's X-orbit null, Q2 for all five ensembles, the plain not-blind statement |
| D11 | note | Q2 caveats in section 7; the log line labelled descriptive, post hoc, seen before the lock |
| D12 | note | the timing file in the checksums; skeleton hash asserted; the audit scripts kept and checksummed |
| D13 | note | code checks pass; tests T6 (pair enumeration, both positions) and T7 (B_POS base) added |
| D14 | note | Tier-0 handling: put to the user, with the audit's recommendation (section 7) |

**Confirmation pass (lean-expert, `results/audit/lean_confirmation_pass.md`).** v2 addresses D1–D14. One blocking
item remained, a text fix:

| Item | Severity | Fix in v3 |
|---|---|---|
| E1 | blocking (text) | section 2: v2's boundaries (+0.034 / +0.038), the anticipated GLYPH-LEVEL, the effect of the D1 redefinition in the forking-path record; section 7: GLYPH-LEVEL stated as anticipated, with the threshold and the copy-count rates in the same sentence |
| E2 | should-fix | sections 2 and 4.2: the no-copy coset (42 + 21 scored pairs carry B's real kin in every NOCOPY draw; −0.0015 ± 0.0005 at R 1,000); "never computed" qualified; section 5.2: the exact-test property |
| E3 | note | the missed W_GLYPH expectation attributed to the audit's R 100 estimate (section 6) |
| E4 | should-fix | the dead v1 `_choose_copy` deleted; `lean814_pool.py`, `lean814_checks.py`, `lean814_bpos.py` pinned in their headers to `lsq814.py` at ee3c06f0 |
| E5 | should-fix | `make_plant` records each copy's kin to its source; `run814.py` logs the realised mean per copy reference; section 7 quotes the run's value |
| E6 | note | section 4.1: no two-word interior lines; the guard's expected direction from C2112 |
| E7 | note | section 4.3: the copier's raw count is the conservative mapping (a share mapping would give about 228 copies) |
| E8 | note | section 6: G3's scope |
| E9 | note | confirmed: every D item addressed |
| E10 | note | section 7: Tier-0 recommendation repeated with the anticipated reading's bound |
