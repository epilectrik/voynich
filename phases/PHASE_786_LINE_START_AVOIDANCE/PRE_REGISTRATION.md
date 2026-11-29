# PHASE_786 — Consecutive lines avoid the same first glyph: reproduction, controls, and three follow-up tests

**Status: v3, LOCKED at the git tag `phase786-lock`.** After the lean-expert design audit (LOCKABLE AFTER EDITS; ten
required edits), a confirmation pass (LOCKABLE AFTER EDITS; seven required edits) and a full re-calibration after
each. All edits applied; both lists are at the end.

## Origin and blinding record
This phase starts from an exploratory observation, so its first measurement is not blind.

- **Seen before this file was first written** (ZL transcription, scratch scripts, 2026-11-28, after reading f58r and
  f76r on the Beinecke scans):
  - same first glyph unit on adjacent lines of a paragraph, against line-order shuffles inside each paragraph:
    A 59 of 1,064 pairs (shuffle 148, ratio 0.40), B 139 of 1,382 (shuffle 214, ratio 0.65);
  - the same count at line distances 2 and 3 against the same shuffle (above the shuffle mean at distance 2);
  - the same count for the second unit of the first word, the first unit of the second word and the last unit of
    the line (no deficit, except a weak one for the second unit in A);
  - the split by glyph, by illustration type and by hand; a page-level shuffle; same-start neighbours along the line
    (ratio 1.0); an "extra first glyph covers a repeat" check (no).
- **Seen by accident on 2026-11-28, after the D1 statistic of this version was coded and before its calibration
  finished:** a smoke run shuffled line order inside paragraphs, which does not break the link between a line's start
  and its own body. It therefore printed the real D1 for Currier B on the H skeleton (omnibus z +7.3, p 0.001, 1,000
  permutations) and for one minimal-device member (+4.5). The D1 statistic, its null and its negative control were not
  changed afterwards; the smoke path now exchanges first words among lines instead. D1 in Currier B is therefore
  **not blind**, and its verdict label says so. The member seen is member 0 (seed 786500); the run regenerates it
  identically, so nine of the ten members are unseen and the comparison with those nine is still blind. D1 in
  Currier A and D1 on ZL have not been seen.
- **Not seen:** any start count on the H track; any control text; any generator's start ratio (the smoke run
  scrambled line order for these); D2; D3.
- The calibration never lays a real start label over its own line's body (see Calibration), and computes no real
  lag-2 or lag-3 count.

## Data
- **ZL** (`data/transcriptions/reference/ZL_official.txt`): paragraph text (locus types P*). A paragraph starts at
  `@` or `<%>` and ends at `<$>`. Alternative readings take the first; rare-glyph codes and ligature groups are one
  unit, `@`. Words split at `.` and `,`. 744 paragraphs, 4,130 lines (A 234 paragraphs, B 482). The audit checked the
  file's conventions: blocks of other locus types open their own paragraphs, no interleaved columns were found, and
  the only lines sharing a physical row with the line before are ten paragraph-final tails.
- **H track** (`interlinear_full_words.txt`): transcriber H, placements P*; uncertain and empty words are kept as
  empty placeholders (no label, never a body word); a paragraph starts where `par_initial` is 1. H is a second
  reading of the same pages, not an independent sample.
- **Glyph units:** `ch`, `sh`, `cth`, `ckh`, `cph`, `cfh` are one unit; every other character is one unit.
- **Start sequence:** for each paragraph, the first unit of the first word of each line, with the paragraph's first
  line dropped (it begins with a tall gallows far more often than other lines). A start of `@` gives no label.
  Paragraphs with fewer than three remaining lines are dropped.

## R — the measurement and its reproduction
- **Statistic:** number of adjacent line pairs with the same start, divided by the mean of that number over 5,000
  shuffles of line order inside each paragraph ("ratio").
- **REPRODUCED ON H (same pages, second reading; not independent)** if the H track gives ratio < 0.8 with
  p_low ≤ 0.001 in both A and B; otherwise NOT REPRODUCED ON H.
- **What a reproduced deficit qualifies.** The registry holds that consecutive lines are composed independently
  (C1233, C1429 "lines are i.i.d. samples conditioned on folio identity", C1312, and C1830, where 16 of 18 channels
  show no dependence between consecutive body lines). None of those rows tested the first glyph of the line. A
  reproduced deficit qualifies them at the line start only.
- **Descriptive:** the same ratio at five other places in the line; by glyph; the line-above → line-below table for
  the eight commonest starts; by illustration type and hand; the share of pages below their own shuffle mean.

## D3 — is the deficit predictable from the line above's last glyph? (descriptive)
The first glyph of a word depends on the last glyph of the word before it, and this holds across line breaks
(C1212). If a line's last glyph also correlates with its own first glyph, some deficit would follow with no
dependence between starts as such. The estimate below is made from the line breaks themselves, so it also absorbs
any start-to-start avoidance that happens to run through a line's own start-to-end correlation: a high share shows
predictability from the line above's last glyph and does not identify the direction.
- For each adjacent pair, the chance that the lower line starts like the upper one is estimated (i) from the overall
  distribution of starts and (ii) from the distribution of starts after a line ending in the upper line's last unit,
  both leaving the pair's own paragraph out.
- **Reported:** observed same-start pairs, the two expected counts, the deficit (overall − observed) and the share
  of it that the line end predicts, (overall − given line end) / deficit. The baseline here is the corpus-wide
  distribution of starts, not R's shuffle mean. Also how many same-start pairs repeat the whole first word.
- **Reading:** share of 0.5 or more, "mostly predictable"; 0.2 to 0.5, "partly"; below 0.2, "not predictable".

## D1 — does the rest of the line know its first glyph?
If lines come in kinds, and the first glyph marks the kind, the rest of the line should differ by kind too.
- **Lines used:** interior lines only (not the paragraph's first or last line; boundary lines have distinctive
  content, C1729).
- **Body:** words 3 to n−1. Word 2 is left out because known within-line rules tie it to word 1 (C549, C1212, C2082);
  the last word is a line-end form. A line has a label if its body has three words or more and its start is not `@`.
  Paragraphs with fewer than two labelled lines are dropped.
- **Two feature sets:** adjacent unit pairs inside words, with word-start and word-end marks; word types seen five
  times or more. Each line's vector is scaled to length 1 and centred on its paragraph's mean.
- **Statistic, per feature set:** the sum over start classes of the similarity (dot product) summed over pairs of
  same-class lines in *different* paragraphs, divided by class size. Classes with fewer than 20 lines are left out.
  Pairs inside a paragraph are excluded, so the avoidance itself and vocabulary drift within a paragraph do not enter.
- **Null:** labels permuted among the labelled lines of each paragraph, 5,000 times. **Omnibus:** the larger of the
  two standardised statistics, ranked within the same permutations; one-sided.
- **Negative control (Currier B):** the same omnibus z on ten minimal-device members (PHASE_779 R2L). That sampler
  has a line-start word stock and word-to-word junction rules but no line kinds. Within-line rules alone can make D1
  positive, and this measures by how much.
- **Verdict, per language, ZL, α = 0.01:**
  - p ≥ 0.01: **NOT DETECTED**, bounded by the calibration.
  - p < 0.01 in B and B's omnibus z (H skeleton) above all ten members: **BODY KNOWS THE START (not blind)**.
  - p < 0.01 in B but not above all ten: **NOT SEPARATED FROM WITHIN-LINE RULES (not blind)**.
  - p < 0.01 in A: **START-BODY ASSOCIATION (not separated from within-line rules; no control for A)**. The one
    minimal-device member seen has no line kinds and still scores +4.5, so a positive without a control cannot be read
    as line kinds.
  - The H track is reported beside ZL, descriptively.

## D2 — more than one line back?
A rule "differ from the line above" raises same-start counts two lines apart by itself. A period in the starts would
raise them further.
- **Statistic:** same-start counts at line distances 2 and 3.
- **Null:** for each paragraph, uniformly random sequences with the same first element and the same counts of adjacent
  pairs as the real sequence (Altschul & Erickson's doublet-preserving shuffle), 2,000 times. The audit verified the
  sampler against brute-force enumeration. Only about a quarter of the paragraphs admit more than one arrangement, so
  the power comes from the longer paragraphs.
- **Test:** the larger absolute z of the two distances, ranked among the simulations; two-sided; ZL, A and B
  separately, α = 0.01 each.
- **Verdict:** p ≥ 0.01: **MORE THAN ONE LINE BACK: NOT DETECTED**, bounded by the calibration. p < 0.01: **MORE THAN
  ONE LINE BACK**, read by sign: distance 2 up and distance 3 down, period 2; both up, drift or slow dependence; a
  deficit at either, longer-range avoidance.

## C — controls (descriptive; after the verdicts)
The same statistic as R, 1,000 shuffles each.

| Control | What it is | Block used as "paragraph" |
|---|---|---|
| Aberdeen Bestiary | Latin manuscript c. 1200, manuscript line ends marked | folio page |
| Brunschwig 1500 | German print; pages with reflowed OCR lines dropped | lines between blank lines |
| Gaskell & Bowern gibberish | 38 handwritten samples of invented text | lines between separators |
| Codex Seraphinianus | invented script (Ponzi's OCR, about 18% character error) | PHASE_782's paragraph analogue |
| B, line breaks moved 1, 2, 3 words | Currier B's own words on the H skeleton | B's paragraphs |
| Timm self-citation | fitted generator (C2077 reference member), 10 members | B's paragraphs |
| Naibbe (stream, GV1, P-REC) | cipher output poured into B's lines, 10 members | B's paragraphs |
| Minimal device (R2L) | PHASE_779 sampler, 10 members | B's paragraphs |
| Table-and-grille, four named variants | the two not excluded in PHASE_778 (random rows and chain rows, no line reset), and two with line reset (published and extended), 10 members each | B's paragraphs |

- For text controls the start is the first letter of the line's first word, lower case. A line that begins inside a
  word carried over from the line above has no label (Aberdeen: marked breaks; Brunschwig: after a hyphen).
- The first line of each block is dropped, as in the manuscript.
- **Generators:** B's ratio on the same skeleton is ranked among the 10 members' ratios. Reported as "B below all
  members", "B inside the members' range" or "B above all members", with the rank. "B below all members" happens once
  in eleven even when B comes from the generator's own distribution, so it is a description, not a test.
- **Seraphinianus:** OCR errors that do not depend on line position can weaken an avoidance but not create one;
  errors that do depend on line position could do either, and their direction is unknown (PHASE_782).

## How the results will be read
Every reading is per language and applies only if R is reproduced on H.

| D1 | D2 | Reading |
|---|---|---|
| body knows the start (B) | either | the first glyph of a line is associated with what the rest of the line contains, beyond the minimal device's junction and zone rules; line homogeneity (C1214, which that device lacks, C2097) is not separated. D1 pairs lines across paragraphs and says nothing about neighbouring lines |
| start-body association (A) | either | the same association, with no control: not separated from within-line rules |
| not detected (bounded) | not detected (bounded) | a line's first glyph differs from the one above more often than chance, and the rest of the line carries no detectable trace of it: a property of the line's edge |
| not detected (bounded) | more than one line back | a pattern in the starts longer than one line that the bodies do not carry |
| not separated from within-line rules | either | D1 cannot tell line kinds from the known word-to-word rules |

These are statements about structure. None says what the text means or how it was produced, and none names an
external referent. The four confirmatory tests (D1 and D2, A and B) at 0.01 each give a family-wise error of at most
0.04.

## Calibration (seed 7862; `scripts/cal786.py`, `results/cal786.json`, `results/cal786_log.txt`)
No real start label is laid over its own line's body. Two kinds of null labels over the real bodies: **chain**
(simulated from a first-order chain fitted to the ZL starts, first label from the overall distribution) and
**transplant** (each paragraph receives the real label sequence of another paragraph with the same number of
labelled lines, available for 96–97% of paragraphs; otherwise a run from a longer one. This keeps the real avoidance
and any dependence of the start on position in the paragraph).

**D1 null cells** (bar: at most 8 of 300 with p < 0.01, and mean z no higher than +0.15 for either feature set; a
negative mean is conservative and is reported):

| Language | Null | p < 0.01 of 300 | p < 0.05 | Mean z, unit pairs | Mean z, word types |
|---|---|---|---|---|---|
| A | chain | 1 | 12 | −0.18 | −0.02 |
| A | transplant | 1 | 17 | +0.08 | −0.04 |
| B | chain | 1 | 15 | −0.04 | +0.07 |
| B | transplant | 4 | 12 | −0.03 | −0.28 |

All pass. The negative means (A chain −0.18, B transplant −0.28) are a small cost in power, not in validity. (The
first design of D1, a within-paragraph similarity difference, failed its null in A with 13 of 300 and
had almost no power; it was replaced. See the audit record.)

**D1 plants** (laid over transplanted labels; detections of 40 at p < 0.01):

| Plant | Language | φ = 0.05 | 0.1 | 0.2 | 0.4 | Bound (≥ 36 of 40) |
|---|---|---|---|---|---|---|
| word list: a body word is replaced, with probability φ, by one of 40 common words specific to the start glyph | A | 2 | 6 | 40 | 40 | φ = 0.2 |
| | B | 0 | 29 | 40 | 40 | φ = 0.2 |
| word family: replaced by a word beginning with a glyph specific to the start glyph | A | 14 | 40 | 40 | 40 | φ = 0.1 |
| | B | 29 | 40 | 40 | 40 | φ = 0.1 |

**D2** (null bar: at most 4 of 100 with p < 0.01; plant: with probability w a line repeats the start two lines up):

| Language | Null, p < 0.01 of 100 | w = 0.05 | 0.1 | 0.2 | Bound (≥ 36 of 40) |
|---|---|---|---|---|---|
| A | 2 | 2 | 14 | 38 | w = 0.2 |
| B | 3 | 3 | 27 | 40 | w = 0.2 |

**What a NOT DETECTED carries.** D1: start-specific vocabulary on a fifth of the body words, or a start-specific
word family on a tenth, would have been caught at least 36 times in 40. D2: a repeat of the start two lines up on a
fifth of the lines would have been caught. Weaker effects are not excluded.

## Procedure
1. Scripts, smoke run on synthetic and scrambled data (`run786.py --smoke`), inventory of controls. Done.
2. Lean-expert design audit; edits; full re-calibration. Done.
3. Confirmation pass by the lean-expert on this version.
4. Input checksums; lock at the git tag `phase786-lock`; one run (`run786.py`, seed 7861).
5. Phase record. Bookkeeping only if asked.

## Audit record
Lean-expert design audit of v1, 2026-11-28: LOCKABLE AFTER EDITS. Scratch scripts in `scripts/audit/audit_*.py`.
1. **D1 biased under its own null** (A: 13 of 300, mean z +0.43; cause: avoidance puts same-start pairs at paragraph
   edges, where bodies are distinctive). The audit proposed double-centring. Applied differently: D1 now uses interior
   lines only, paragraph-centred vectors and cross-paragraph pairs only, which also raised power. Re-calibrated with a
   mean-z bar.
2. **Calibration chains were seeded with real first starts.** Now drawn from the overall distribution; a transplant
   null was added.
3. **Body included word 2.** Body is now words 3 to n−1; negative control on ten minimal-device members added.
4. **D1 had no power.** Redesigned (item 1); a second plant (word family) added; the unpowered label is no longer
   needed because both plants reach the bar.
5. **D2 labels overclaimed.** Renamed; sign readings fixed in advance.
6. **Reading table overclaimed.** Reworded, per language, conditional on R.
7. **Line-end route unaddressed.** D3 added, with the same-first-word split.
8. **R on H.** Label renamed; constraints it qualifies named; H loader keeps placeholders for uncertain first words.
9. **Run script.** Controls moved after the verdicts and each wrapped; per-stage seeds; no overwrite of a run log;
   lock check extended to the imported modules; input checksums; the smoke run now exercises the controls.
10. **Controls.** Brunschwig lines after a hyphen unlabelled; three-case reading with B's rank; the two variants not
    excluded in PHASE_778 named explicitly; Seraphinianus wording corrected.
- Optional items adopted: `@` starts give no label. Not adopted: a length-matched D1 sensitivity.

Confirmation pass on v2, 2026-11-28: LOCKABLE AFTER EDITS (`scripts/audit/audit_v2.py`). It verified the D1 algebra
against a brute-force sum, that the statistic depends on labels only through each paragraph's class sums, and that
centring adds no bias.
1. **A positive D1 in A cannot read "body knows the start"** without a control. Label changed.
2. **Reading row 1** claimed more than D1 tests. Reworded; the sentence about neighbouring lines removed.
3. **Exposure.** "(not blind)" is now inside the D1 verdict strings for B; the seen member is identified.
4. **Transplant donors.** With donors of any greater length, B's null mean z reached about +0.18 over two runs. Donors
   now have the same number of labelled lines; the whole calibration was re-run.
5. **D3** cannot identify the direction of a line-end effect. Reworded; the deficit is printed beside the share; the
   0.2–0.5 band is named.
6. **Input checksums** extended to the Naibbe files, its plaintext and the class map; a missing input now stops
   `--checksums`.
7. **Crash guards.** The H-track descriptives of D1, D2 and D3 are wrapped; the smoke run now uses the real H layout.
- Not adopted: a D1 with line length regressed out. No null cell covers a link between a line's start and its length
  together with length-dependent body composition; a positive D1 carries that caveat.
