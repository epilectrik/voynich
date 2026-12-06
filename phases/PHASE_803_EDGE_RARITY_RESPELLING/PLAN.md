# PHASE_803 — Is Currier B's rare vocabulary at line edges and on first lines a respelling of common words?

**Status:** exploratory. Written before any value of the recounted statistics below was computed. The input values
(S1, S2 without recount) are PHASE_802's.

## Question
PHASE_802 B4 left two human-track facts specific to Currier B, above all three line controls:
- **S1:** rare vocabulary on the first line of folios and paragraphs, 1.68 / 1.69× the other lines (C747, C840,
  C844, C851).
- **S2:** rare vocabulary at both ends of body lines, first 1.68×, last 1.74× the line middle (C803).

The registry already records position-specific spelling at the same places:
- line-initial articulators, 17.3% vs 2.7% medial (C1417);
- line-final -m / -am (C1427, C1435);
- p- and f-gallows in paragraph headers (C1788);
- positional token exclusivity (C956).

If edge words are common words carrying an edge mark, they become rare types. Then S1 and S2 are the Tier-0 basis
clause "word forms depend on position in the line", not a separate rare vocabulary. If edge rare words are not
marked common words, the rows stand as rare-vocabulary position.

## Population and cuts
Population and cuts are as in PHASE_802 B4 (`b4_ht_rows.py`, imported unchanged):
- **Currier B:** P text, H track, '*' dropped. Rare = outside the 480 grammar types; common = the 480.
  - Secondary: B's own rarest-h cut, with common = B's top types covering 1 − h.
- **Line controls:** Aberdeen Bestiary pages, Brunschwig 1500 paragraphs, Gaskell–Bowern gibberish blocks.
  - Rare = the rarest h of tokens (h = B's HT share); common = the remaining top-K types.
  - Hyphenated line-final pieces are blanked.

## Edit neighbours
A rare token is an **edit variant of a common word** if one edit turns it into a common type. Units are EVA glyph
units for B (PHASE_802's `GL` segmentation: ch, sh, benched gallows, i-runs with their final, single glyphs) and
letters for the controls. An edit is a deletion, a substitution (by any unit seen in the text) or an insertion. The
edit sets are:
- **START:** an edit at the first unit, or an insertion before it.
- **END:** an edit at the last unit, or an insertion after it.
- **OUTER1** = START ∪ END.
- **ANY1:** edit distance 1 anywhere.

## Statistics
Every recount is applied to every token in every position of every text. A rare token that is an edit variant
under the set is counted as common; nothing else changes.
- **S1′ (folio, paragraph)** and **S2′ (first, last):** PHASE_802's ratios after the recount.
  - Primary edit set: **OUTER1 for S2** (edge marks sit at the word's outer edge: C1417, C1427).
  - **ANY1 for S1** (header marks are word-internal gallows: C1788).
  - The other set is reported for each.
- **Excess removed:** (R − R′)/(R − 1), for B and each control.
- **B uncertainty:** a block bootstrap (resample paragraphs for S1-paragraph and S2, folios for S1-folio; 2,000
  draws) of R′.
- **Descriptive only:**
  - Directional shares by position: the share of rare tokens with a START neighbour, an END neighbour, or an
    interior-only (ANY1 − OUTER1) neighbour, at line-first, line-last and line middle, and on first lines vs the
    rest.
  - The commonest edits behind START at line-first and END at line-last in B.
  - B only: the share of first-line rare tokens that become common when one p→k or f→t substitution is made.

## Reading (per statistic, on the primary edit set)
- **REDUCES to respelling of common words:** B's R′ ≤ the largest R′ among the three line controls under the same
  recount. The row is the positional-spelling clause (C956, C1417, C1427, C1788), not a separate vocabulary.
- **SURVIVES as rare-vocabulary position:** the 2.5% bootstrap bound of B's R′ lies above every line control's R′.
- **ABOVE, NOT SEPARATED:** otherwise.
- With three line controls every call is descriptive, as in PHASE_802.
- The secondary edit set and B's own cut are reported. A reading that changes between edit sets is stated as such.
  The primary set governs.
- No echo-class claim is made. This is a reduction test on existing measurements.

## Correction and additions after the first run
Written after the first run, before the added values were computed.
- **Code error in the first run's reading.** The control list was taken as every text whose name does not start
  with "B". That also excluded Brunschwig 1500, so the first run's calls compared B with two controls. The rule is
  unchanged. The rerun uses an explicit list of the three controls. The first run's log is kept as
  `results/log_edge803_run1_two_controls.txt`.
- **Added, post hoc, descriptive.** The first run showed that B's line-middle rare tokens are one-edit variants more
  often than its edge and first-line rare tokens. The additions check whether word length or a second edit accounts
  for that.
  - **Nearest common distance:** for every rare type, the edit distance in units to the nearest common type. The
    shares at distance 1, 2 and ≥ 3 are reported by position class. **ANY2** is the recount at distance ≤ 2 (S1′,
    S2′).
  - **Length:** the mean unit length of rare tokens by position class.
    - The ANY1 share at each edge or first-line class is compared with its expectation from the line-middle
      (other-lines) per-length shares, weighted to the class's own length distribution.
  - These additions give no new call. They state whether the first run's difference between positions is a length
    effect.

## Symmetric check after the rigor review (`scripts/sym803.py`)
Written after the review, before any of its values were computed.

**Why.** The review found that Part C removed three registry glyph features from B only, while the controls kept
all their rare tokens. Parts B and C were also chosen after Part A. This check applies one fixed rule to every text.

**Feature selection.** Each text's features come from its own tokens, all tokens rather than rare ones only, in the
populations S1 and S2 use. Units are B's glyph units and the controls' letters.
- **INITIAL:** the units most enriched as a token's first unit at line-first vs line-middle. Eligible: ≥ 20
  line-first tokens.
- **FINAL:** the units most enriched as a token's last unit at line-last vs line-middle. Eligible: ≥ 20 line-last
  tokens.
- **FIRST-LINE:** the units most enriched anywhere in the token on block-first lines vs other lines. Blocks are
  paragraph blocks for B and the controls' own blocks. Eligible: ≥ 20 first-line tokens containing the unit.
- k = 2 of each kind is primary; k = 1 and k = 3 are reported.

**Removal.** A rare token is counted as not rare, in every position, if any of these holds:
- its first unit is a selected INITIAL unit;
- its last unit is a selected FINAL unit;
- it contains a selected FIRST-LINE unit.

S1 (paragraph blocks for B, blocks for controls) and S2 first and last are then recomputed for every text. Each
text's excess removed is reported.

**Reading (descriptive, three line controls).** For each statistic:
- **WITHIN:** B's ratio after removal is ≤ the largest control ratio after the same rule.
- **ABOVE ALL:** the 2.5% bound of B's block bootstrap is above every control.
- **ABOVE, NOT SEPARATED:** otherwise.
- **Stopping rule:** no feature beyond this rule is removed in this phase.

**Variant-share null (for the 69% figure).** In each text, the units of the rare tokens are pooled and shuffled
across tokens, keeping each token's length. The figure reported is the share of shuffled strings at edit distance
exactly 1 from a common type, among strings that are not themselves common types. There are 20 shuffles.
- Reported: observed share, null mean, and their ratio.
- Also reported: B's observed share with EVA letters as units.
