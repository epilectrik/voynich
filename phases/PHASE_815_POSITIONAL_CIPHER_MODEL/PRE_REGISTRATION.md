# PHASE_815 — Can a decipherable verbose cipher with scribal conventions reproduce Currier B?

**Status:** PRE-REGISTRATION v1 (2026-12-11). Not locked. Not yet audited. No held-out statistic (section 4.5) has
been computed on any model output. The fitting (section 4.4) computed only the statistics each convention is built to
produce.

---

## 1. Question and origin

- **Origin.** After PHASE_814 the user asked what fits if Currier B carries coherent information. The best-fitting
  family named was an encoding in which the same underlying unit can be written several ways, with the choice tied to
  position. Its concrete forms (modified verbose or homophonic ciphers) are listed as untested rivals in
  STATUS_BRIEF §4, and C2080's scope says "a modified Naibbe (e.g. line-initial conventions, boundary rules) is a new
  test". The user agreed to build one and run it through the battery ("go ahead", 2026-12-11).
- **The base.** The Naibbe cipher (Greshko 2025, Cryptologia; GV1 tables, PHASE_757's verified harness) is a
  decipherable verbose homophonic substitution cipher of real plaintext. As published it is excluded (C2080): B lies
  outside it on edge-glyph coupling (D2), adjacent repetition (D3), line-zone dependence (D6), order information beyond
  edge coupling (D5), and in 15 of 64 variants on cross-folio trigram recurrence (D4).
- **The modification.** In a verbose homophonic cipher the encoder chooses freely among the homophones of each chunk;
  every choice decodes to the same letters. The published cipher makes that choice with a deck of cards. Here it is
  made with the card weights times three scribal conventions:
  - **J (junction):** prefer homophones whose first glyph suits the last glyph of the word before;
  - **Z (line zone):** prefer homophones whose first and last glyphs suit the word's place in the line;
  - **L (line state):** for a line's first word, prefer homophones whose first glyph suits the first glyph of the line
    above.
  Family B adds **nulls**: at each word slot, with probability ν, a meaningless token from a reserved set that the
  reader drops.
- **Q.** Does any decipherable variant reproduce B on the statistics its conventions were not built to produce?

## 2. What is already known, and what is not blind

- **B's values are known** for every statistic used here: PHASE_757's D2–D6 and descriptives, PHASE_811–813's
  line-start statistics, PHASE_814's KOFF.
- **The published cipher's values are known** (PHASE_757, C2080): D3 −1.07 to −0.59 (repeats suppressed; B +0.015);
  D5 0.050–0.127 (B 0.040). Family A changes only which homophone is chosen, so its D3 is **anticipated** to remain
  suppressed: a cipher of real text repeats adjacent tokens only when the same chunk recurs, and the conventions do
  not create such recurrences. Family B's nulls are meant to address D3, which is therefore fitted there.
- **Exposed in design** (model side, built-in statistics only):
  - one member per setting (P-REC, seed 11): unsteered D2 0.011, D6 −0.001, line-start G2 z +0.53, same-start ratio
    0.907; with all strengths 1: D2 0.147, D6 0.074, G2 z +2.15, ratio 0.758; with all strengths 2: D2 0.375, D6
    0.151, G2 z +7.51, ratio 0.808; strengths 1 with ν 0.10: D2 0.150, D6 0.094, G2 z +4.07, ratio 0.796. Letter
    recovery 0.991–0.993 in all;
  - the fitting's pilot medians of D2, D6, G2 z (and D3 in family B, ν ≥ 0.025) on 10 members per grid point
    (`results/fit815_log.txt`).
- **Never computed on model output:** D4, D5, lag 2 (G2L2), confinement (X_ROW_S), start-word likeness (KOFF),
  vocabulary (types, single-occurrence share), and D3 in family A.

## 3. Data

- **Currier B:** the H-track P-placement skeleton of PHASE_812–814 (`lsq812.skeleton`): 21,610 certain word slots in
  B's lines, blockers at uncertain words, paragraphs as `lsq812.paragraphs`. The run asserts the skeleton hash against
  PHASE_813's record.
- **Plaintexts:** PHASE_757's four (`naibbe_harness.plaintext`): P-REC (Latin recipe, Codicillus), P-PHA (Latin
  pharmacy, Antidotarium), P-ITA (Italian, Dante's Inferno), P-NH (Latin prose, Pliny's Natural History), cleaned by
  the published `clean_line`.
- **Cipher:** the published GV1 code and tables (external/naibbe-cipher, commit f2675ec; checksummed).

## 4. Design (`scripts/lsq815.py`)

### 4.1 The cipher's options
- Respacing as published: each plaintext line is cut into one-letter chunks (probability 17/36 at each step) and
  two-letter chunks; the stream continues from a random start line and cycles.
- A one-letter chunk has up to six homophones (the six tables' entries), a two-letter chunk up to 36 (prefix entry ×
  suffix entry), minus strings that equal a one-letter token (the published UNAMBIGUOUS rule). Base weight: the card
  weights (20, 8, 8, 8, 4, 4 of 52), multiplied for prefix × suffix, summed where two tables give the same string.
- Letters the published cleaner removes (no table entries) do not occur.
- **Simplification:** the published cipher draws tables from a shuffled deck without replacement; here each choice is
  independent with the card weights (test T3: frequencies within 0.006 of the weights when unsteered).
- Decodability by construction: 99.46% of all options decode to their chunk with the published decryptor (test T1);
  the rest are bigram strings with two parses, which the published cipher shares.

### 4.2 Conventions
Each convention is a ratio from Currier B's real text on the skeleton, smoothed (add 0.5), raised to its strength λ:
- **J:** P_B(first glyph | last glyph of the previous token in the same line segment) / P_B(first glyph); applied when
  the slot follows another certain slot in the same line with no blocker between (PHASE_757's adjacency).
- **Z:** P_B(first glyph | zone) / P_B(first glyph) × P_B(last glyph | zone) / P_B(last glyph); zones as PHASE_757's
  D6: the line's first position, its last position, others (blockers count as positions).
- **L:** for a line's first word, when the line above in the same paragraph has a certain first word:
  P_B(first glyph | first glyph of the line above) / P_B(first glyph of such a line).
- Glyph units: PHASE_757's panel units for J and Z (the units of D2 and D6), PHASE_786's for L (the units of the
  line-start statistics).
- An option's weight is base × J^λJ × Z^λZ × L^λL; the encoder draws one option in proportion.

### 4.3 Nulls (family B)
At each certain slot, with probability ν, the encoder writes a null instead of the next chunk. Nulls are the
published prefix entries that are never a whole token and that the published decryptor parses as no letters (66 of
69 candidates; T2). Their weight is the card weight of their table; the conventions apply to them as to any token.

### 4.4 Fitting (pre-lock; `scripts/fit815.py`; `results/fit815.json`, `fit815_log.txt`)
- **Per plaintext and family.** Coordinate descent from λ = (1, 1, 1) (ν = 0.10 in family B), two passes. Each
  coordinate takes the grid value whose pilot median is closest to B's value on its own statistic, the others fixed:
  λJ on D2, λZ on D6, λL on PHASE_811's G2 z (FK coding, N, 200 draws), ν on D3 (family B only).
- **Grids:** λ ∈ {0.5, 1, 1.5, 2, 2.5, 3}; ν ∈ {0.025, 0.05, 0.10, 0.15, 0.20, 0.30} (zero excluded, so family A's D3
  is never computed).
- **Pilot:** 10 members per grid point, seeds `[815, 900 + family, plaintext, coordinate, pass, grid index, member]`,
  disjoint from the run's.
- A fitted value at a grid edge is recorded as such; it means the statistic may not be reachable inside the grid.
- **Fitted values** (`results/fit815.json`; 710 s; B's targets D2 0.228, D6 0.172, G2 z +6.47 with this
  instrument, D3 +0.015):

  | Family / plaintext | λJ | λZ | λL | ν | Grid edge |
  |---|---|---|---|---|---|
  | A / P-REC | 1.5 | 2.0 | 1.5 | 0 | none |
  | A / P-PHA | 1.5 | 2.0 | 2.0 | 0 | none |
  | A / P-ITA | 1.5 | 2.0 | 2.0 | 0 | none |
  | A / P-NH | 1.5 | 2.0 | 2.0 | 0 | none |
  | B / P-REC | 1.0 | 1.5 | 1.5 | 0.30 | ν |
  | B / P-PHA | 1.0 | 1.5 | 1.5 | 0.30 | ν |
  | B / P-ITA | 1.0 | 1.0 | 1.5 | 0.30 | ν |
  | B / P-NH | 1.0 | 1.5 | 1.5 | 0.30 | ν |

  - In family A, the strengths reach B's D2, D6 and G2 inside the grid (second-pass medians bracket B's values).
  - **In family B, ν stops at the grid edge: D3 is not reached.** At ν = 0.30 (three slots in ten written as nulls)
    the pilot medians of D3 are −0.42, −0.45, −0.40 and −0.44, against B's +0.015; at ν 0.025–0.20 they lie between
    −0.81 and −0.48. With this null set, nulls do not bring adjacent repetition to chance. This is an expressibility
    limit of the family as designed, observed in the fitting, before the lock.
  - The pilot D3 values at small ν also show approximately what family A's held-out D3 will be (about −0.5 to −0.8),
    consistent with the published cipher's −1.07 to −0.59 (section 2). Family A's D3 is therefore not blind.

### 4.5 Statistics

| Statistic | Source | Role |
|---|---|---|
| D2 edge-glyph coupling | PHASE_757 | built in (λJ) |
| D6 line-zone dependence | PHASE_757 | built in (λZ) |
| G2_FK, ASYM_FK (line-start link), SAME_RATIO (avoidance) | PHASE_811/813 (`lsq813.measure`, N, 500 draws) | built in (λL) |
| D3 adjacent repetition | PHASE_757 | **held out** in BASE and family A; built in (ν) in family B |
| D4 cross-folio trigram recurrence | PHASE_757 | **held out** |
| D5 order information beyond edge coupling | PHASE_757 | **held out** |
| G2L2_FK (lag 2) | PHASE_811/813 | **held out** |
| X_ROW_S_FK (confinement: other words of the line above → start below) | PHASE_812/813 | **held out** |
| KOFF (start-word likeness beneath the first glyph) | PHASE_814 (X, 1,000 draws) | **held out** |
| types, single-occurrence type share | PHASE_757 descriptives | **held out** |
| Zipf slope, mean token length, maximum identical run, K1OFF, ASYM_TRIM_FK | PHASE_757, 811–814 | descriptive |

## 5. Variants, run and readings (`scripts/run815.py`)

### 5.1 Variants (1,000 members each)

| Variant | Plaintext | Strengths, nulls | Noise |
|---|---|---|---|
| BASE/P-REC | P-REC | λ = (0, 0, 0), ν = 0 (the published cipher's choice, independent draws) | none |
| A/P-REC, A/P-PHA, A/P-ITA, A/P-NH | each | fitted λ, ν = 0 | none |
| A/P-REC/noise | P-REC | fitted λ, ν = 0 | PHASE_757's H–F-matched transcription noise |
| B/P-REC, B/P-PHA, B/P-ITA, B/P-NH | each | fitted λ and ν | none |
| B/P-REC/noise | P-REC | fitted λ and ν | PHASE_757's H–F-matched noise |

Seeds `[815, variant, member]` (encoding), `[815, variant, member, 1]` (noise), `[815, variant, member, 3]`
(statistics); B `[815, 99]`. Layout: stream (tokens poured into B's certain slots in order).

### 5.2 Gates
- **Decipherability:** on the first 20 members of every variant, a reader who drops the nulls and decrypts the first
  4,000 slots with the published decryptor recovers at least 0.99 of the plaintext letters (PHASE_757's G1 threshold).
  A variant that fails is NOT DECIPHERABLE and is not read.
- **Bad members:** more than 5% failed members makes a variant UNRESOLVED.
- **Pipeline check (descriptive):** BASE should sit near PHASE_757's published-cipher values on D2, D3, D5, D6.

### 5.3 Placement and the reading
B's value on each statistic is placed against the variant's members with PHASE_812's `place`: outside at p2 ≤ 0.01 (at
most 4 of 1,000 members at or beyond B), in band at 5–95%, otherwise tail.

| Variant reading | Condition |
|---|---|
| NOT DECIPHERABLE / UNRESOLVED | as in 5.2 |
| NOT REPRODUCED on [statistics] | B outside the variant on at least one held-out statistic |
| NOT SEPARATED on every held-out statistic | B outside on none |

Built-in statistics are reported with their placements ("reached" or not); they never change the reading.
Multiplicity: with eight held-out statistics (seven in family B), a model that truly generates B would show at least
one outside in about 8% of runs.

## 6. Rule check
(To be designed after the design audit: at least a scrambled smoke; possibly B-derived positive controls for the
held-out statistics.)

## 7. Reading (pre-written)

- **A variant NOT SEPARATED on every held-out statistic.** "A decipherable verbose homophonic cipher of [plaintext],
  with its homophone choice steered by junction, line-zone and line-state conventions fitted to Currier B (and nulls
  at rate ν), is not separated from B on adjacent repetition, cross-folio recurrence, order information, lag 2,
  confinement, start-word likeness and vocabulary."
  - This would be the first content-carrying model the project has not separated from B on these statistics. It is
    not evidence that B is a cipher, nor of any content: other statistics are untested, the conventions are fitted to
    B, and the tables were tuned on B by their author.
- **Every variant NOT REPRODUCED.** Per held-out statistic, the number of variants in which B is outside and the side.
  A statistic on which B is outside every decipherable variant is stated as: "B's [statistic] lies outside every
  tested decipherable cipher of real plaintext with these conventions [side]." For D3 and D5 this bears on what a
  content-carrying encoding of this family can produce: repeats suppressed below chance, or order information above
  B's.
- **Built-in statistics not reached** at the fitted strengths (a grid edge, or B outside the variant): "the conventions
  could not produce B's [statistic] within this cipher's homophone choice", an expressibility limit of the family.
- **Every reading:** "This is a measurement about one cipher family with fitted conventions. It is not evidence about
  what produced B, and supports no reading of B's content."

**Registry (proposed at the write-up):** one Tier-2 row (measurement about a generator family); a scope note on C2080
("a modified Naibbe … is a new test": now tested in this form). No Tier-0 change.

## 8. Not excluded, and limits (whatever the result)
- One table family (Greshko's, tuned on Currier B by its author), one respacing rule, stream layout only, four
  plaintexts.
- Conventions as defined here (first/last glyph ratios); other conventions, other units (syllables, words) and other
  null designs are untested.
- Independent card draws instead of a deck.
- Strengths fitted per plaintext on pilot medians; the run uses those values.
- Not tested: word-level codebooks, syllable codebooks with spelling variation, other verbose ciphers.

## 9. Files
| File | Role |
|---|---|
| `scripts/lsq815.py` | cipher options, B's convention tables, encoder, decipherability, G2-only fit statistic |
| `scripts/fit815.py` | the fitting (section 4.4) |
| `scripts/run815.py` | the locked run (`PHASE815_SMOKE=1`: scrambled smoke) and the checksum step |
| `scripts/audit/test815.py` | T1–T6 |

## 10. Audit record
(To be filled.)
