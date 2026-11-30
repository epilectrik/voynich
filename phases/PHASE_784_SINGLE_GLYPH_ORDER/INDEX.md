# PHASE_784 — Single-glyph sequences: a shared order?

**Status:** EXPLORATORY CHECK RUN (2026-11-28). Not blind (all four sequences had been read before the statistics
were fixed), no design audit, no calibration, no constraint. Recorded in v7.47 (2026-11-30): no constraint row; the registry
flag below is now carried as a note on C763 and C764 (tiers unchanged, claims not re-tested).

**Question.** If the single-glyph columns enumerate lines the way a, b, c would, they follow the script's own glyph
order, and the f57v ring (one sequence written four times) is the natural candidate for that order. Do the columns
follow the ring's order?

## Data (ZL)
- Reference cycle, f57v second ring (locus f57v.3): 17 glyphs written four times, 68 in all:
  `o l d r v x k m f/p @169; t r @170; @171; y c/I @172;` (three positions vary between repeats: d/j once, f f p p,
  I c c c). `r` and `v` each occur twice in the period.
- f66r column (loci 16–49, 34 items), f49v margin column (26), f76r margin column (9), f57v fourth ring (locus
  f57v.5, 35 items, same page as the reference).

## Result
1. **The enumeration reading fails on inspection.** An enumeration does not repeat its labels. f76r has `s` at
   places 1, 4 and 9 of 9; f66r has `y` five times and `o` five times in 34; f49v repeats a five-slot frame
   (F49V_ANNOTATOR_ANALYSIS, where the column is read as a later annotation layer).
2. **No column follows the ring's order** (100,000 random orders of each column):

| Sequence | In cycle | Forward-adjacent pairs (null mean) | p | Forward within 3 (null mean) | p |
|---|---|---|---|---|---|
| f66r column | 28 / 34 | 2 (0.94) | 0.24 | 7 (4.20) | 0.10 |
| f49v column | 15 / 26 | 0 (0.04) | 1.0 | 2 (1.46) | 0.45 |
| f76r column | 5 / 9 | 1 (0.33) | 0.29 | 1 (0.78) | 0.61 |
| f57v ring 4 | 24 / 35 | 0 (1.31) | 1.0 | 5 (3.68) | 0.30 |

   The two f66r pairs are `f @169;` and `c @172;`, the places the ZL transcriber marked "cf f57v seq.". Both involve
   rare glyphs whose identification on f66r was made with f57v in view. Not a finding.

No power statement: the sequences are 9–35 items and nothing was planted.

## Registry flag (not fixed here)
C763, C764 and `SPECULATIVE/f57v_reference_alphabet_family.md` describe the ring from the H-track with the 19
uncertain tokens removed (50 of 69). In ZL the ring is a 17-glyph sequence written four times. Claims that depend on
the removal: the "~27-character period" (C763), "p and f 27 positions apart" (C764; in the full ring they are two
periods, 34 places, apart), "m, n terminators" (C763), the "1:1 token correspondence with R1" resting on 50 = 50
(C764), and the "12-glyph scale" (speculative note; 17 minus the five rare glyphs). The four-fold repeat and the f/p
split by halves stand.

## Files
`scripts/sg784.py`; `results/sg784.json`.
