# PHASE_803 — Currier B's rare vocabulary at line edges and on first lines: respellings, or positional glyphs?

**Bookkeeping:** COMPLETE (v7.49, 2026-12-07). Notes on C747, C803, C840, C844 and C851 (the carriers of the edge and first-line rare-word excess). No constraint row. The status lines below are as recorded at the run.

**Status:** EXPLORATORY, rigor-reviewed (lean-expert), with the review's findings applied. No registry change; no
bookkeeping.
- **Part A** was written in PLAN.md before its values were computed.
- **Parts B and C** are post hoc and descriptive.
- **Part D** is the symmetric check the review asked for. Its rule was written before its values were computed, after
  Parts A–C had been seen.

**Question.** PHASE_802 B4 left two human-track (HT) facts that are specific to Currier B. Both lie above all three
line controls: Aberdeen Bestiary, Brunschwig 1500 and Gaskell–Bowern gibberish.
- **S1:** the rare share on the first line of folios and paragraphs is 1.68 / 1.69× that of the other lines. Rows:
  C747, C840, C844, C851.
- **S2:** at the ends of body lines the rare share is 1.68× (first word) and 1.74× (last word) the line middle. Row:
  C803.

Are these rare edge words respellings of common words? Or are they carried by the glyphs the registry already knows
to be positional?

Populations, the rarity cut (rare = outside the 480 grammar types; h = 0.304), S1, S2 and the controls are PHASE_802's,
imported unchanged. With no recount, both scripts reproduce PHASE_802 exactly (asserted).

## A. Pre-registered: are edge rare words one-edit respellings of common words? (`scripts/edge803.py`)
**Method.**
- A rare token is recounted as common if one edit turns it into a common type. The recount applies to every position
  of every text.
- Units: EVA glyph units for B, letters for the controls.
- Edits:
  - START: an edit at the first unit.
  - END: an edit at the last unit.
  - OUTER1: START or END.
  - ANY1: edit distance 1 anywhere.
- Primary edit set: ANY1 for S1, OUTER1 for S2.

**Correction.** The first run's reading dropped Brunschwig 1500 from the controls, because its name starts with "B".
With Brunschwig restored, the primary call for S2 first changed from SURVIVES to ABOVE, NOT SEPARATED. The first run's
log is kept (`results/log_edge803_run1_two_controls.txt`).

| Statistic | B, no recount | B, primary recount [bootstrap 95%] | Same recount: Aberdeen / Brunschwig / gibberish | Call |
|---|---|---|---|---|
| S1 folio (ANY1) | 1.68 | 2.63 [2.26, 3.05] | 0.99 / 1.12 / 0.76 | SURVIVES |
| S1 paragraph (ANY1) | 1.69 | 2.50 [2.27, 2.74] | 0.99 / 1.12 / 0.76 | SURVIVES |
| S2 first word (OUTER1) | 1.68 | 1.48 [1.31, 1.65] | 1.10 / 1.33 / 0.92 | ABOVE, NOT SEPARATED |
| S2 last word (OUTER1) | 1.74 | 1.75 [1.57, 1.95] | 1.23 / 1.18 / 0.90 | SURVIVES |

**Robustness.**
- **Excess removed** by the primary recount, for texts whose ratio is above 1.05:
  - S2 first: B 30%, Brunschwig 30%, Aberdeen −4%.
  - S2 last: B −1%, Brunschwig 46%, Aberdeen 3%.
  - S1: B grows (−119% and −139%); Brunschwig −54%.
- **B's own rarity cut** gives the same calls: S1 2.66 / 2.54; S2 first 1.46 [1.29, 1.65]; S2 last 1.72 [1.53, 1.91].
- **The other edit set** changes only S2 first, which survives under ANY1 (2.08).
- **ANY2 recount (distance ≤ 2).** It leaves 2.5% of B's tokens rare, against 12–14% in the controls. B's ratios then
  rise to S1 3.29 / 3.15, S2 2.46 / 3.46. The controls' stay between 0.66 and 1.21.

**Shares by position (descriptive; the distance and length rows are post hoc).**

| Share of rare tokens | B line middle | B line first | B line last | B first lines | B other lines | Aberdeen | Brunschwig | gibberish |
|---|---|---|---|---|---|---|---|---|
| one edit from a common type (ANY1) | 0.757 | 0.699 | 0.640 | 0.598 | 0.729 | 0.22–0.23 | 0.27–0.36 | 0.29–0.34 |
| nearest common type ≥ 3 edits | 0.052 | 0.077 | 0.104 | 0.120 | 0.064 | 0.44–0.45 | 0.35–0.43 | 0.33–0.41 |
| ANY1 expected from the reference class's per-length shares (middle for line first and last; other lines for first lines) | — | 0.734 | 0.803 | 0.696 | — | | | |

- **In B, rare tokens in the line middle are one edit from a common word more often than rare tokens at line ends or
  on first lines.** Recounting variants therefore leaves the edge and first-line excess in place, or raises it.
- **Length (post hoc).**
  - It does not account for the line-last or first-line gap: expected 0.80 and 0.70, against 0.64 and 0.60
    observed.
  - At the line-first word it accounts for about 40% of the gap. The rest (0.035) is about 2 SE, which is marginal.
- **Directional recounts.**
  - START edits alone lower B's S2 first from 1.68 to 1.35, which removes 49% of its excess (Brunschwig 28%).
  - END edits alone lower S2 last to 1.51, which removes 32% (Brunschwig 26%).
- **Top edits** (each token's first-found edit: deletions, then substitutions, then insertions, so the shares favour
  deletions and are not exclusive).
  - At line-first, deleting a leading y, s, d or t gives a common word for 12.5%, 7.9%, 7.1% and 4.8% of rare
    tokens. Fewer than half of these tokens have a parser articulator (108 of 228; C1417).
  - At line-last, the top edit is m → iin (6.6%; C1427).
- **p/f swaps.** One p→k or f→t swap makes 7.0% of first-line rare tokens common, against 0.9% elsewhere.
- **ANY1 vs unit Levenshtein.** They agree on 4,134 of 4,173 rare types. Every disagreement is a type ANY1 counts
  whose unit distance is above 1: the string edit only hits a common word after the glyph units are re-cut (rais →
  raiin; qokaiii → qokaiin).

**Reading of A.** The edge and first-line rare words are mostly not one-glyph respellings of particular common words.
The line start is the partial exception. Many rare line-initial words lose a leading y, s, d or t to give a common
word, but the OUTER1 recount removes the same share of line-start excess from Brunschwig.

## B. Post hoc: where the first-line excess sits (`scripts/desc803.py`)
- **The excess runs through the whole first line, not only its opening word or its line edges.**
  - On line-interior tokens (each line's first and last word dropped), S1 is 1.71, and 2.52 after the ANY1
    recount.
  - By slot on the first line: first word 2.14×, slots 2 and 3 1.76× and 1.73×, inner 1.70×, last 1.35×.
  - In the controls the interior S1 is 0.98 / 0.81 / 0.76. Brunschwig's first-line excess sits in its opening words:
    1.67× at slot 1 and 1.21× at slot 2.
- **It is carried by tokens containing p or f (C1788).**
  - On first-line interiors, tokens with p or f are 15.6× as common as on other lines.
  - Over whole lines, 82% of them (1,025 of 1,251) stand on paragraph first lines, which hold 22% of tokens.
  - 273 of these 1,251 tokens are among the 480 grammar types.
  - Interior first-line excess:
    - rare words without p/f: 1.16×;
    - far rare words (no one-edit common neighbour) without p/f: 1.58×;
    - far rare words with p/f: 20.9×.
- **The commonest far first-line types** are qotolcheo, polarar, opcholor, pairar and kalkal (2 each). Most others
  (ofseod, chofochcphdy, qofockhdy, opchekaiin, ...) also contain p or f.

## C. Post hoc, asymmetric: three registry marks removed from B only (`scripts/desc803.py`)
The marks:
- parser articulator (C1417; a property of the parse, not of position);
- word-final m (C1427, C1435);
- p or f anywhere (C1788).

27.6% of B's rare tokens carry at least one. **The controls keep all their rare tokens**, so this comparison is not
symmetric. Part D is the symmetric version.

| B rare tokens counted | S2 first | S2 last | S1 paragraph |
|---|---|---|---|
| all (PHASE_802) | 1.68 [1.57, 1.80] | 1.74 [1.62, 1.87] | 1.69 [1.60, 1.78] |
| without an articulator | 1.32 [1.21, 1.43] | 1.72 | 1.66 |
| without final m | 1.71 | 1.27 [1.16, 1.37] | 1.73 |
| without p/f | 1.69 | 1.74 | 1.07 [1.00, 1.13] |
| without articulator or final m (p/f kept) | 1.34 | 1.23 | 1.71 |
| without any of the three | 1.33 [1.22, 1.45] | 1.22 [1.11, 1.33] | 1.09 [1.02, 1.17] |
| line controls, all rare tokens | 0.92–1.47 | 0.88–1.34 | 0.81–1.08 |

Each mark lowers the excess at its own place and leaves the other places about where they were.

## D. Symmetric check: each text's own positional glyphs removed by one rule (`scripts/sym803.py`)
**Method** (PLAN.md, written before these values).
- Each text selects its own k most enriched units, on all its tokens:
  - INITIAL: as first unit at line-first vs line-middle;
  - FINAL: as last unit at line-last vs line-middle;
  - FIRST-LINE: anywhere on block-first lines vs other lines.
- Each needs ≥ 20 occurrences. k = 2 is primary.
- Rare tokens bearing a selected unit count as not rare, in every position of every text.
- The stopping rule: no feature beyond this rule is removed.

**What each text selects.**
- **B:**
  - INITIAL: p ×11.4, s ×9.2, then y ×5.9.
  - FINAL: m ×26.7, d ×1.5, then s.
  - FIRST-LINE: p ×18.2, f ×14.0, then cph ×8.9.
- **Controls:** their strongest units are enriched ×1.1–2.9. The one exception is Brunschwig's line-initial c, at
  ×4.6.

**B's edge glyphs are far more positional than anything in these real texts.**

| k | Statistic | B after removal [2.5% bound] | Aberdeen / Brunschwig / gibberish | Excess removed: B / Aberdeen / Brunschwig | Call |
|---|---|---|---|---|---|
| **2** | S1 | 1.16 [1.09] | 0.92 / 1.05 / 0.68 | 76% / — / 31% | ABOVE ALL |
| **2** | S2 first | 1.50 [1.39] | 0.99 / 1.44 / 0.90 | 26% / 115% / 6% | ABOVE, NOT SEPARATED |
| **2** | S2 last | 1.27 [1.16] | 1.19 / 1.35 / 0.86 | 64% / 21% / −1% | WITHIN |
| 1 | S1 / S2 first / S2 last | 1.27 / 1.68 / 1.31 | max 1.06 / 1.44 / 1.34 | | ABOVE ALL / ABOVE ALL / WITHIN |
| 3 | S1 / S2 first / S2 last | 1.20 / 1.08 / 1.25 | max 1.01 / 1.46 / 1.34 | | ABOVE ALL / WITHIN / WITHIN |

By kind at k = 2, each selected kind acts only at its own place:
- INITIAL alone: S2 first 1.43;
- FINAL alone: S2 last 1.28;
- FIRST-LINE alone: S1 1.11.

**Variant-share null (for the A table's first row).**
- In each text the rare tokens' units were shuffled across tokens, keeping each token's length.
- Share of rare tokens one edit from a common type, observed / shuffle null:

  | Text | Observed | Null | Ratio |
  |---|---|---|---|
  | B, glyph units | 0.687 | 0.098 | 7.0× |
  | B, EVA letters | 0.630 | 0.037 | 17× |
  | Aberdeen | 0.223 | 0.027 | 8.3× |
  | Brunschwig | 0.298 | 0.088 | 3.4× |
  | gibberish | 0.298 | 0.199 | 1.5× |

- B's high absolute share comes mostly from a denser string space. Against its own null, B's excess (7.0× in glyph
  units) is within the real texts' range.

## Reading
1. **Line end (C803, last word).**
   - The excess is carried mostly by rare tokens ending in m (C1427, C1435).
   - Under the symmetric rule, B falls within the line-control range at every k (k = 2: 1.27, 64% of the excess
     removed; FINAL alone 1.28).
2. **Line start (C803, first word).**
   - The excess is carried mostly by rare tokens beginning with s, y or p, partly the parser's articulators (C1417).
   - At k = 2 (p, s) B stays above the controls but is not separated from Brunschwig (1.50 vs 1.44).
   - With y added (k = 3) it falls within range (1.08).
   - The pre-registered respelling recount removes no more of B's line-start excess than of Brunschwig's.
3. **First lines (C747, C840, C844, C851).**
   - About three quarters of the excess is carried by rare tokens containing p or f (C1788).
   - A residual remains above every line control at every k: S1 1.16–1.27 against at most 1.06. It is spread over
     the whole first line, not only its opening word, and it is **UNRESOLVED**.
4. **The edge and first-line rare words are not, in the main, one-glyph respellings of common words (A).** B's rare
   words in general are one-edit variants of common words at a rate that, against a shuffle null, is within the real
   texts' range.
5. **What this does not show.**
   - It does not show that the rows are a consequence of a frequency cut. p/f, final-m and articulated tokens are
     also found among the 480 (22%, 41% and 31% of their tokens).
   - What is shown is where the rare-token excess sits: in the tokens that bear B's strongly positional glyphs.
6. **Limitations.**
   - There are three line controls without confidence intervals of their own, and Brunschwig alone sets most upper
     bounds.
   - k was fixed in advance, but the rule was written after Parts A–C had been seen.
   - C748, C750 and C842 (step functions, the last-line asymmetry) are not measured here.
   - The articulator inventory in `scripts/voynich.py` traces to Currier A (C291), and Part D does not use it.

## Bearing on PHASE_802's proposed registry changes (not applied)
- **PHASE_802 item 5** proposed that C747/C748/C750/C840/C842/C844/C851 and C803 "stand, restated as
  rare-vocabulary position". This phase suggests instead:
  - **C803.** The line-edge rare-token excess is carried at the line end by rare tokens ending in m (C1427, C1435),
    and at the line start mostly by rare tokens beginning with s, y or p (C1417 in part). Under a symmetric
    feature-removal rule, both edges fall within the range of the three line controls. The line start needs three
    initial units removed.
  - **C747, C840, C844, C851.** About three quarters of the first-line rare-token excess is carried by rare tokens
    containing p or f (C1788). A residual (S1 1.16 after symmetric removal, above all three line controls) is
    UNRESOLVED.
  - **C748, C750, C842:** not measured here.
- **Tier-0 draft.** Its clause "word forms depend on position in the line" covers the line-start and line-end glyphs.
  The p/f rule depends on the line's position in the paragraph: 82% of p/f tokens stand on paragraph first lines,
  which hold 22% of tokens. If the clause should cover that, a possible wording is "word forms depend on position in
  the line and in the paragraph". That needs the user's sign-off, like the rest of the draft.

## Files
- `PLAN.md`: the reading rule, the first-run correction and additions, and the symmetric check. Each section was
  written before its values were computed.
- `scripts/edge803.py` (Part A), `scripts/desc803.py` (Parts B and C), `scripts/sym803.py` (Part D).
- Results:
  - `results/edge803.json`, `log_edge803.txt`;
  - `log_edge803_run1_two_controls.txt` (the first run, with the control-list error);
  - `desc803.json`, `log_desc803.txt`;
  - `sym803.json`, `log_sym803.txt`.
- Runtime: about 20 s for each of Parts A–C; 95 s for Part D.
