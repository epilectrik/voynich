# PHASE_814 — Do the start pairs that carry Currier B's line-start link share word material with the line above, as copies would?

**Status:** PRE-REGISTRATION v1 (2026-12-11). Not locked. Not yet audited. Nothing in section 5 has been run on
Currier B's real start-word order or on PHASE_813's generator members. The rule check (section 6) ran on plants built
from B, which contain none of B's first words at scored positions, and on one exchange draw of B.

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
  `chkeedy` or `okeedy` below). A link made at the glyph level (whatever the cause, a rule about which glyph follows
  which) leaves no such likeness.
- **Q1 (confirmatory).** Are B's linked start pairs (interior lines one apart whose first glyphs differ) more alike
  beneath their first glyph than a glyph-level link of B's own cells would make them, and as alike as the same link
  made of copies of the start above?
- **Q2 (descriptive, post hoc).** Do B's linked cells match the cells the authors' copier links (PHASE_813's
  ts_align100)? This was offered to the user as the next test after PHASE_813. Its answer was seen there (the results
  check computed a correlation of +0.015 between B's off-diagonal cell excess and the copier's ensemble mean), and it
  depends on the authors' rewrite rules, so it is reported here from PHASE_813's committed tables, without a decision.
  The confirmatory question was moved to Q1, which is generic to copying the start above and new on this population.

"Copying" always means copy-and-modify (self-citation) generation, never copying the manuscript from an exemplar.

## 2. What is already known, and what is not blind

- **C2102 (PHASE_787), not blind in direction.** On ZL, all body lines, PHASE_787's K (mean kin of first words one
  line apart minus two lines apart, under the same exchange null) found B **alike underneath the first glyph**:
  difference +0.012 against a null of −0.008 ± 0.007, z +2.61, p 0.0088 (fragile; H z +2.15, p 0.03). Its third-word
  guard was flat (z −0.15). A likeness planted on a tenth of the lines was caught at least 36 times in 40.
  - This phase's primary statistic is K's form on a different population: H skeleton, interior lines only, and pairs
    whose first glyphs differ. Its value has never been computed. Its direction is anticipated by C2102: a small
    positive likeness.
  - What C2102 did not have, and this phase adds: references at B's own link strength (a copy-made link and a
    glyph-level link with B's cells, in B's vocabulary), and the authors' copier.
- **PHASE_811 ALIKE (descriptive, not blind):** pairs of neighbouring first words with an identical tail beneath the
  first unit were at their null mean (ZL B: 15 against 15.7; with q/o tails 14 against 13.6). ALIKE sees only exact
  tails; most rewrites of the authors' kind change the tail's first unit (`chedy` → `ochedy`).
- **C2105 (PHASE_789):** the word overhead in the line above shows nothing against the word below (six tests,
  |z| ≤ 1.65).
- **C2077 K2 (SELF_CITATION_HEAD_TO_HEAD):** whole-line copy-explainability, adjacent minus non-adjacent lines: B
  −0.019, the fitted copier −0.108 [−0.115, −0.102], no-copy controls about 0. K2 averages over every word of a line;
  copying confined to line starts would move it by about a tenth of that. PHASE_797 found K2 not affected by the
  line-order fault.
- **B's line-start cells (known, PHASE_811 and PHASE_813).** The plants use PHASE_813's committed B reference table
  (FK labels, 500-draw null mean). Its positive off-diagonal excess sums to 81.8 pairs of 448:

  | Cell | Observed | Null mean | Link-excess rate |
  |---|---|---|---|
  | d → q | 34 | 25.3 | 0.25 |
  | q → sh | 15 | 7.1 | 0.53 |
  | y → d | 18 | 11.3 | 0.37 |
  | q → ch | 12 | 6.0 | 0.50 |
  | q → o | 13 | 10.2 | 0.22 |
  | t → p | 4 | 1.2 | 0.70 |
  | p → y | 4 | 1.2 | 0.69 |
  | q → OTHER | 6 | 3.4 | 0.44 |

- **Exposed in design** (composition only; `results/audit/test814_log.txt`): 82 interiors, 579 interior lines; 809
  scoreable body lines in the scored paragraphs, 591 of them exchangeable; scored pairs: lag 1 different glyphs 435,
  same glyph 45; lag 2 different 314, same 87. The authors' copy-kin targets (generator side, PHASE_813 timing members
  5000–5039 of ts_align100): 5,392 aligned copies with a changed first glyph, kin mean 0.840, median 1.000, 10% 0.600,
  90% 1.000.
- **Exposed by the rule check** (section 6): B_EXCH is one exchange draw of B. Its null mean and spread under X are
  approximately B's (the same exchange orbit). Its observed value is a null draw and says nothing about B's.
- **Never computed:** any statistic of section 5 on B's real start-word order, or on PHASE_813's generator members
  (whose G2/ASYM, cells and source shares are known).

## 3. Data

- **Currier B:** the H-track P-placement skeleton of PHASE_812/813 (`lsq812.skeleton`, `lsq812.paragraphs`;
  paragraphs with a merged transcript line are dropped). Scored paragraphs: 7 or more lines (`lsq812.build`'s rule).
  Interior lines: lines 4 to n−1 of a scored paragraph (PHASE_811). The exchange pool: lines 2 to n.
- **Generator members:** PHASE_813's locked run, all five ensembles (ts_page, ts_position, ts_align25, ts_align50,
  ts_align100), 1,000 members each, read from `external/phase813_gen/run813_*.jsonl`. Each file's SHA-256 and every
  member's line hash are checked against `run813.json` before use.
- **Authors' copy-kin targets:** PHASE_813's timing members 5000–5039 of ts_align100 (outside its run's 0–999), file
  hashed into the run record.

## 4. Design (`scripts/lsq814.py`)

### 4.1 Likeness and statistics
- **Scoreable word:** a labelled first glyph unit (not `@`) and at least two glyph units (PHASE_787). Glyph units are
  PHASE_786's (`c[tkpf]h|ch|sh|@|.`).
- **Kin of two words** (PHASE_787, `ls787.kin`): 1 − edit distance / longer length on glyph units, taking the largest
  of rest-against-rest, whole-against-rest and rest-against-whole ("rest" drops the first unit). `okeedy`/`qokeedy`
  and `dchedy`/`ychedy` have kin 1.
- **Pairs:** interior lines one apart (lag 1) and two apart (lag 2), both scoreable, split by whether their first
  glyphs are the same or different.
- **Statistics:**

  | Name | Definition | Role |
  |---|---|---|
  | KOFF | mean kin, lag-1 pairs with different first glyphs, minus mean kin, lag-2 pairs with different first glyphs | **primary** |
  | K1OFF | mean kin, lag-1 pairs with different first glyphs | secondary (no drift subtraction) |
  | KALL | lag 1 minus lag 2 over all scoreable interior pairs (C2102's form on this population) | secondary |
  | K1DIAG | mean kin, lag-1 pairs with the same first glyph | descriptive |
  | KOFF_W3 | KOFF on third words, exchanged among lines whose third words share their first glyph (B only) | guard (C2102's) |

  **Excess** = observed − null mean. Each statistic is a difference of means, so the excess is per pair by
  construction; z is reported beside it.
- **Why KOFF is primary.** The link lives in the pairs whose first glyphs differ (G2 and ASYM blank the diagonal). The
  lag-2 subtraction shrinks likeness that falls off smoothly with distance (drift; B has body drift, C2112). Copying
  the start above makes lag-1 likeness; it makes lag-2 likeness only through chains of copies.

### 4.2 Null X (PHASE_787's exchange null)
Every line keeps its first glyph. The scoreable first words of lines 2..n of a paragraph are permuted among the lines
that share their first glyph. The start-glyph sequence, and so G2, ASYM and the avoidance, are held fixed. X is exact
for "given its first glyph, a line's first word is unrelated to its neighbours' first words". The observed order is
row 0 of a stacked set, scored with the same code as the draws. NPERM = 1,000 draws for every corpus; B's own test and
record use NREF = 5,000.

### 4.3 References
All are measured with the same statistics and null.

| Reference | What it is | Role |
|---|---|---|
| GLYPH | B, with the scoreable first word of every line 2..n of every scored paragraph replaced by a random B line-start token with the same first glyph. B's glyph sequence, hence B's link, is kept exactly; no word material is copied. | **primary** (glyph-level link) |
| COPY_LT | GLYPH, then, top-down within each interior, each lag-1 pair whose first glyphs fall in different FK cells is made a copy with that cell's link-excess rate (B's observed minus null-mean count over the observed count; section 2): the lower first word becomes the B word type with the lower glyph whose kin to the upper first word is closest to a target drawn from the authors' copy-kin distribution. | **primary** (B's link made of copies modified as the authors' rules modify them, in B's vocabulary, at the link's own rate) |
| COPY_L | as COPY_LT, but the copy is the type with the largest kin (minimal rewriting) | secondary (upper reference) |
| ts_page … ts_align100 | PHASE_813's generator members | secondary (external; ts_align100 is the setting that reproduced the link on G2/ASYM) |

- 1,000 members per plant; plant seeds `[814, 10 + k, m]`, measurement seeds `[814, 20 + k, m]` (plants) and
  `[814, 30 + e, m]` (generator members); B `[814, 99, 0]` (placement) and `[814, 99, 1]` (record).
- **Lexicons.** GLYPH draws from B's scoreable line-start tokens (lines 2..n, every B paragraph on the skeleton).
  Copies choose among B's scoreable word types from every position, with the lower line's first glyph, excluding the
  upper word itself; ties are broken at random.
- **Plants keep B's glyph sequence exactly** (test T3), so their G2 and ASYM equal B's. They differ from B only in the
  first words of lines 2..n of the scored paragraphs.
- **Generator members are scored on their own glyph sequences.** Descriptively, each member also reports the mean kin
  of its interior aligned copies (src A, first glyph changed) to their sources.

## 5. Placement, labels and the main reading (`scripts/run814.py`)

### 5.1 B's own test
B's KOFF under X with 5,000 draws, two-sided, α = 0.01: **ALIKE** (excess > 0), **UNLIKE** (excess < 0) or **NOT
DETECTED**. The guard (KOFF_W3, two-sided) **fires** if it is significant at 0.05 in the same direction as B's KOFF
excess.

### 5.2 Placement and labels
B's KOFF excess (placement reference: 1,000 draws) is placed against each reference's members' KOFF excess with
PHASE_812's `place` (ranks, p2, side, 5–95% band). A member is **bad** if it fails or has no scored pairs. If more than
5% of a reference's members are bad, its label is UNRESOLVED.

| Label | Condition |
|---|---|
| NOT REPRODUCED (B above / B below) | p2 ≤ 0.01 (at most 4 of 1,000 members at or beyond B) |
| REPRODUCED | B inside the members' 5–95% band |
| TAIL (B high / B low) | otherwise |

### 5.3 Main reading (from B's labels against COPY_LT and GLYPH)

| Main reading | Condition (checked in this order) |
|---|---|
| UNRESOLVED | either label UNRESOLVED |
| UNLIKE | GLYPH: NOT REPRODUCED (B below) |
| ABOVE COPY | COPY_LT: NOT REPRODUCED (B above) |
| BETWEEN | COPY_LT: NOT REPRODUCED (B below) and GLYPH: NOT REPRODUCED (B above) |
| GLYPH-LEVEL | COPY_LT: NOT REPRODUCED (B below); GLYPH not outside |
| COPY-LEVEL | GLYPH: NOT REPRODUCED (B above); COPY_LT not outside |
| NOT SEPARATED | neither outside |

The guard **qualifies** COPY-LEVEL, BETWEEN and ABOVE COPY when it fires. Secondary placements (COPY_L, all five
generator ensembles, and K1OFF, KALL, K1DIAG for every reference) are reported and do not change the main reading.

## 6. Rule check (`scripts/cal814.py`; `results/cal814.json`, `cal814_log.txt`)

R = 200 per plant, seeds `[814, 50 + k, m]` and `[814, 60 + k, m]`, disjoint from the run's. The expected outcomes
were written in `cal814.py` before its first run. **Power gate (pre-registered): COPY_LT's 5% quantile of KOFF excess
must lie above GLYPH's 95% quantile; otherwise the phase stops and nothing is run on B.**

**Outcome v1** (pre-audit; 94 s):

| Plant | Copies (median) | KOFF excess median [q05, q95] | KOFF z median | Share p2 ≤ 0.01 | Expectation |
|---|---|---|---|---|---|
| B_EXCH (one X draw of B) | 0 | −0.0021 [−0.0288, +0.0262] | −0.13 | 0.010 | null-like: met |
| GLYPH | 0 | +0.0010 [−0.0282, +0.0214] | +0.07 | 0.020 | null-like: met |
| COPY_L | 79 | +0.0688 [+0.0439, +0.0913] | +4.37 | 0.970 | positive, z > +3: met |
| COPY_LT | 80 | +0.0563 [+0.0365, +0.0819] | +3.69 | 0.920 | z > +2.5, below COPY_L: met |
| COPY_LT_HALF | 40 | +0.0285 [+0.0048, +0.0543] | +1.95 | 0.310 | between: met |
| COPY_T80 | 80 | +0.0551 [+0.0270, +0.0744] | +3.62 | 0.880 | ordered: met |
| COPY_T60 | 79 | +0.0380 [+0.0195, +0.0625] | +2.64 | 0.550 | ordered: met |

- **Power gate: PASSES** (COPY_LT q05 +0.0365 against GLYPH q95 +0.0214).
- K1OFF has larger z (COPY_LT median +5.72); KALL is slightly diluted; K1DIAG is flat in every plant (copies are
  placed only on pairs whose glyphs differ).
- The run's COPY_LT and GLYPH ensembles (R = 1,000, other seeds) are the decision references; the rule check is their
  pre-lock version.

## 7. Reading (pre-written)

Every reading states B's KOFF excess and z, the members' medians and bands for COPY_LT and GLYPH, B's own test, and
the guard.

- **GLYPH-LEVEL.** "B's linked start pairs (interior lines one apart whose first glyphs differ) are no more alike
  beneath their first glyph than a glyph-level link with B's own cells makes them, and less alike than the same link
  made of copies of the start above, modified as the authors' rules modify them, at the link's own rate (B below all
  but at most 4 of 1,000 COPY_LT members)."
  - Add the secondary placements against COPY_L and ts_align100.
  - **Implication.** The line-start link is not carried by copies of the first word of the line above at the
    authors' modification level, or closer. This bears on aligned copying as the source of PHASE_811's link. It does
    not exclude copy-and-modify generation in general: copies rewritten so heavily that their likeness to the source
    is at the glyph-level baseline are invisible to this test (COPY_T60's detection rate states where power fades).
  - PHASE_813's fired implication stands as written for G2 and ASYM. The two are stated together: "On first glyphs
    (G2/ASYM) B's link does not separate B from aligned copying (PHASE_813); on the words beneath the first glyph, B's
    linked pairs lack the likeness aligned copies leave (PHASE_814)."
- **COPY-LEVEL.** "B's linked start pairs are more alike beneath their first glyph than a glyph-level link with B's
  cells makes them, at the level of the same link made of the authors' kind of copies."
  - If the guard fires, add: "not separated from adjacent-line likeness in general".
  - **Implication.** B's line-start link is compatible with copies of the start above at the link's own rate. This is
    not evidence that B was produced by copying. PHASE_813's implication is reinforced.
- **BETWEEN.** "B's linked start pairs are more alike beneath their first glyph than a glyph-level link makes them,
  and less alike than a link made entirely of the authors' kind of copies at the link's rate."
  - Consistent with copies on part of the link, with heavier rewriting, or with adjacent-line likeness of another
    origin (the guard and K1OFF are reported). No share of copies is estimated.
- **NOT SEPARATED.** "B is not separated from either reference": the test does not decide between a glyph-level and a
  copy-made link for B.
- **UNLIKE.** "B's linked start pairs are less alike beneath their first glyph than a glyph-level link makes them."
  Not anticipated; reported with the guard; no reading of cause.
- **ABOVE COPY.** "B's linked start pairs are more alike than a link made of the authors' kind of copies at the
  link's rate." Reported with the guard, K1OFF and COPY_L's placement.
- **UNRESOLVED.** Counts only; no reading.
- **Every reading:** "This is a measurement about likeness beneath the first glyph. It is not evidence about what
  produced B, and supports no reading of the link as a message, plan or operational structure."
- **Q2** is reported as descriptive and post hoc, in a separate section, and never qualifies Q1.

**Registry (proposed at the write-up; decided under the user's delegation except where noted).**
- One Tier-2 row (measurement), whatever the reading, with the scope in section 8.
- GLYPH-LEVEL adds a cross-reference on PHASE_811's and PHASE_813's rows (the paired sentence above) and on C2102 and
  C2077.
- No Tier-0 change is made by this phase. Whether a GLYPH-LEVEL result should join the basis of the Tier-0 negative
  clause ("not reproduced by copy-and-modify generation") is the user's decision; it is put to the user, not
  pre-decided.

## 8. Not excluded, and limits (whatever the result)

- **Heavy rewriting.** A copier whose copies keep little of the source beneath the first glyph is not seen. COPY_T60
  (kin 0.60 to the source) was detected in 55% of rule-check members; lower kin is weaker still.
- **Rate.** COPY_LT places copies at the link-excess rate of each cell. Copying more pairs than the excess would add
  likeness; copying only some of the excess would show less (COPY_LT_HALF).
- **Vocabulary.** Copies are drawn from B's own word types, so a copy is always a word B uses; a copier that makes new
  words would differ.
- **The test reads kin.** Kin ignores one leading unit on either word. Likeness of other kinds (shared suffix only,
  rhyme) counts only through edit distance.
- **The null holds the glyph sequence fixed.** It answers whether the first words are related given their glyphs; it
  says nothing new about the glyph link itself.
- **Population.** H skeleton interior lines; not ZL, not Currier A, not line 1–3 pairs.
- **Drift.** KOFF subtracts lag 2; the third-word guard reads general adjacent-line likeness; neither removes every
  gradient.
- **Generator references.** Their vocabulary is not B's, so their excess is not directly comparable in size; they are
  secondary.
- **No mechanism, message or operational reading.**

## 9. Files

| File | Role |
|---|---|
| `scripts/lsq814.py` | population, kin statistics, null X, plants, generator member access |
| `scripts/run814.py` | the locked run (`PHASE814_SMOKE=1`: scrambled smoke) and the checksum step |
| `scripts/cal814.py` | the rule check (section 6) |
| `scripts/audit/test814.py` | T1–T5 |
| `results/` | `cal814*`, `input_checksums814.json`, the run's outputs; `results/audit/`: test log, smoke, audits |

Lock step: `python scripts/run814.py --write-checksums` writes `results/input_checksums814.json` (every imported phase
module, `scripts/voynich.py`, PHASE_813's `run813.json` and `run813_members.json`, this file); commit; tag
`phase814-lock`.

## 10. Audit record

(To be filled: lean-expert design audit, confirmation pass.)
