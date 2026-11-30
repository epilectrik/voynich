# PHASE_786 — Consecutive lines avoid the same first glyph

**Status:** COMPLETE (bookkeeping done in v7.47, 2026-11-30). Registered as C2101 (Tier 2). A lean-expert check of
the registry wording against the locked results was run before registration; where the row and this record
differ in wording, the row carries the corrected scope.

**Question.** In paragraph text, do consecutive lines begin with the same glyph less often than chance, and if so,
is that a property of line kinds, of a longer pattern, or of the line's edge alone?

**Origin.** Exploratory: seen on f58r and f76r while reading the Beinecke scans against the ZL transcription, then
counted. The ZL count was therefore known before the pre-registration; everything else was fixed first.

**Lock.** Tag `phase786-lock` (c77206aa). Pre-registration v3 after a lean-expert design audit (10 edits), a
confirmation pass (7 edits) and a full calibration after each.

## Results (locked rules)

### R — the measurement: REPRODUCED ON H (same pages, second reading; not independent)
Adjacent line pairs of a paragraph with the same first glyph unit, against 5,000 shuffles of line order inside each
paragraph (the paragraph's first line dropped).

| | Pairs | Same start | Shuffle mean | Ratio | z |
|---|---|---|---|---|---|
| ZL, Currier A | 1,064 | 58 | 147.1 | 0.39 | −9.3 |
| ZL, Currier B | 1,382 | 139 | 213.9 | 0.65 | −6.9 |
| H, Currier A | 1,027 | 52 | 138.7 | 0.38 | −9.4 |
| H, Currier B | 1,275 | 125 | 195.6 | 0.64 | −6.9 |

- **Only the first glyph.** Ratios at the first unit of words 2 and 3, the first unit of the last word and the last
  unit of the line are 0.96 to 1.10. The second unit of the first word shows a weak deficit in A only (0.88).
- **Everywhere.** Illustration types: A herbal 0.36, A pharma 0.43, A stars 0.39, B balneo 0.55, B herbal 0.65,
  B stars 0.79, B text 0.51. Hands 1, 2, 3: 0.40, 0.58, 0.70. Of 49 pages with 15 or more pairs, 41 are below their
  own shuffle mean.
- **By glyph (ZL).** A: `o` 0.08, `q` 0.10, `t` 0.18, `ch` 0.00, `d` 0.53, `y` 0.63, `sh` 0.72, `s` 1.28.
  B: `q` 0.30, `ch` 0.00, `o` 0.50, `d` 0.67, `y` 0.73, `t` 0.74, `s` 0.98.
- **Descriptive, not tested:** the line-above → line-below table suggests the avoidance also runs between related
  starts (A: `ch`→`sh` 0.40, `sh`→`ch` 0.21, `q`→`t` 0.20, `t`→`q` 0.39) and that some successions are favoured
  (A: `q`→`ch` 2.2, `t`→`ch` 2.3, `o`→`q` 1.9; B: `q`→`sh` 2.7).

### D3 — line-end route: NOT PREDICTABLE
The last glyph of the line above predicts none of the deficit (share −0.02 in A, +0.02 in B; H the same). Whole
first words repeat on adjacent lines 2 times in A and 13 in B.

### D1 — does the rest of the line know its first glyph? NOT DETECTED (bounded), both languages
| | z, unit pairs | z, word types | Omnibus p |
|---|---|---|---|
| ZL, A | −0.47 | +0.28 | 0.55 |
| ZL, B | +1.21 | +0.26 | 0.21 |
| H, A | −0.11 | +0.23 | 0.58 |
| H, B | +0.66 | −0.80 | 0.39 |

Negative control: B on the H skeleton z +0.73; ten minimal-device members −1.82 to +1.40. Bound from the
calibration: start-specific vocabulary on a fifth of the body words (words 3 to n−1 of interior lines), or a
start-specific word family on a tenth, would have been caught at least 36 times in 40.

### D2 — more than one line back? NOT DETECTED (bounded), both languages
ZL A: distance 2 z −0.67, distance 3 z −0.64, p 0.76. ZL B: +1.48, +1.63, p 0.20. Bound: a repeat of the start two
lines up on a fifth of the lines would have been caught. The excess at distance 2 seen in the exploration is what a
one-line-back rule gives by itself.

### C — controls (descriptive)
| Control | Ratio | Note |
|---|---|---|
| Aberdeen Bestiary (Latin manuscript) | 1.16 | at the edge of its shuffle range, on the excess side |
| Brunschwig 1500 (German print) | 0.95 | z −2.0 on 17,933 pairs |
| Human gibberish (Gaskell & Bowern) | 1.08 | |
| Codex Seraphinianus | 1.01 | |
| B with line breaks moved 1, 2, 3 words | 1.06, 0.98, 1.14 | the effect belongs to the true line starts |
| Timm self-citation, 10 members | 0.99–1.15 | B (0.64) below all members |
| Naibbe stream, 10 members | 0.81–1.14 | B below all members |
| Minimal device, 10 members | 0.94–1.10 | B below all members |
| Table-and-grille, not-excluded random rows | 0.86–1.07 | B below all members |
| Table-and-grille, not-excluded chain rows | 0.90–1.05 | B below all members |
| Table-and-grille, published, line reset | 1.08–1.24 | B below all members |
| Table-and-grille, extended, line reset | 1.04–1.23 | B below all members |

"B below all members" happens once in eleven by chance for any one generator; it holds for all seven.

## Reading (the pre-registered cell)
In both Currier languages a line's first glyph differs from the first glyph of the line above far more often than
chance. The rest of the line carries no detectable trace of it, and no pattern longer than one line back is detected:
it is a property of the line's edge. No ordinary text, invented text or generator tested shows it.

It qualifies, at the line start only, the registry rows that hold consecutive lines to be independently composed
(C1233, C1429, C1312, C1830). It is a measurement. It does not say why the starts differ, and it is not a claim about
meaning or method.

## Not excluded
- Line kinds whose content differs by less than the D1 bound, or in a way the two feature sets do not see (word
  order, line length, the second or last word, which D1 leaves out).
- Longer patterns weaker than the D2 bound.
- A real historical text or a generator, not tested here, that shows the same avoidance.

## Deviations and notes
- **D1 in Currier B was labelled "not blind"** because a smoke run printed a large value (z +7.3) before the lock.
  That smoke run had shuffled line order inside paragraphs, which moves paragraph-first lines into the interior; the
  locked value on the same skeleton is +0.73. The exposed number was of a different quantity. The label stays as
  registered.
- The first design of D1 failed its own null in calibration and was replaced before the lock (audit record in the
  pre-registration).
- `data/scans/hires/folio_to_page.json` is wrong for many folios; the labels in `beinecke_manifest.json` are right.

## Files
- `PRE_REGISTRATION.md` — design, calibration tables, both audit records.
- `scripts/ls786.py`, `ctl786.py`, `cal786.py`, `run786.py`; `scripts/audit/` (inventory, smoke test, audit scripts,
  and the four exploratory scripts `explore_vert*.py`).
- `results/phase786_log.txt`, `phase786_results.json`, `phase786_stdout.txt`, `cal786.json`, `cal786_log.txt`,
  `input_checksums.json`.
