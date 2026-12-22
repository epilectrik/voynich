# PHASE_825 — lean-expert design audit of PRE_REGISTRATION v0

**Verdict: PROCEED WITH EDITS** (3 BLOCKING, 10 IMPORTANT, 7 MINOR). The question is well posed and the instrument
(PHASE_823's R) is the right one, but as drafted the page block, the pair set and the decision rule each bias or
garble the reading. All three are fixable inside the same design.

Reviewer: lean-expert (constraints, statistics and discipline priors only; no interpretive layer). 2026-12-21.

## 0. What was read and computed
- Read: `PRE_REGISTRATION.md` v0; the paper text (`external/paper/Markelov_2026_text_extracted.txt`); the released
  `voynich_scribe.py` (Transcription, HabitMemory, Scribe, Metrics, main); `g823.py`; PHASE_823
  `PRE_REGISTRATION.md` (v1 frozen); `r6dev823.json`; `sizes825.json`; `repro_main_table.txt`.
- Library check: in `scripts/voynich.py` a token's `folio` is a page side (`f100r`, `f101r1`, ...): Currier A has 114
  such pages and Currier B 82. PHASE_823's "pages are folios" therefore means page sides.
- Computed (temporary script, deleted; it re-implements his `format`/`select_bifolia` parsing, does not import his
  code, and reproduces `sizes825.json` exactly). **Two kinds of counts only, on the herbal material in his
  formatting:**
  1. the boundary type of each within-line pair (certain space, uncertain space, drawing break, or a bridged
     unreadable word);
  2. occupancy of the strata on the t side only (t's last and first g823 unit, zone, line type, block).

  No quantity involving word t+1 was computed. Nothing was computed on the exemplar's adjacency or on any generated
  text. Results:

| | test half | both halves (23) |
|---|---|---|
| within-line pairs | 3,260 | 6,482 |
| across a certain space `.` | 2,733 (0.838) | 5,487 (0.846) |
| across an uncertain space `,` | 290 (0.089) | 537 (0.083) |
| across a drawing break `<->` (his parser makes it a word break) | 231 (0.071) | 451 (0.070) |
| bridging a dropped `?` word (his parser drops it, so its neighbours become adjacent) | 6 | 7 |
| words holding a `{..}` or `@nnn;` unit | 76 (2.0%) | 151 (2.0%); exemplar 14 of 361 (3.9%) |
| words whose last unit (his units) is e/ee/eee/ii | 0.18% | 0.30% (ee/eee/ii alone 0.03%) |
| singleton share of S4 strata, all pairs: page side / leaf / bifolio | 0.551 / 0.418 / 0.303 | 0.569 / 0.431 / 0.311 |
| the same, certain-space pairs only | 0.564 / 0.438 / 0.319 | 0.588 / 0.453 / 0.326 |
| pairs per block: page side / leaf / bifolio | 71 / 142 / 272 | 70 / 144 / 282 |

For reference: in PHASE_823's R6 run, Currier A as a whole (H track, page-side blocks of about 83 pairs) had a
singleton share of 0.50 and R 0.0125 (null SD 0.0019, 9,467 pairs). B's singleton share is about 0.20.

## 1. The mechanistic expectation (the code)
The draft's statement is right in substance. Every choice for word t+1 sees t only through `previous[-1]`:
`glyph_pairs`, `familiarity`, `choose_familiar_word`, `modify_chosen_word`, `choose_edited_word` and the Metropolis
acceptance all use it. Exemplar draws are uniform. Decoration is applied to a finished line after the words were
chosen and remembered.

Corrections and additions to the channel list:
- **Memory update (add; negligible).** Before t+1 is chosen, `remember(t, previous)` has added all of t's glyph pairs
  to the habit weights, (penultimate, last) among them. Candidates that share t's internal bigrams become slightly more
  familiar, which is formally second order. One increment against weights accumulated over the exemplar and the
  bifolio (τ 583 lines) moves a candidate's weight by well under 1%. List it for completeness; it is not a concern.
- **Pool non-stationarity within a bifolio (add).** The local pool (p_local = 1) is 30 "words at hand" plus every
  earlier line of the bifolio, so early pages draw from a smaller pool than late ones. This is composition at page
  scale, and page-side blocks absorb it (edit 1). The current line's words are *not* in the pool (`bifolio_words +=
  line` runs after the line), so t itself is never the source of t+1.
- **Near copies (channel 2, sharpen).** t and t+1 can share a source word or a word family. A `word_start` edit (the
  largest edit weight, 1.76) can then make t+1's first unit equal t's second unit. For three-unit words that unit is
  L2(t), a direct second-order path that the strata do not remove, because they fix t's first unit, not t's second.
  This leak exists in both texts, and the manuscript has more near repeats than the generator (1.22× against 1.08×,
  his table). That is why edit 5 adds R_nr.
- **Unit mismatch (add).** The generator is first order in *his* units; R is computed in g823 units. Where g823 is
  coarser than his last unit, L2 carries part of the generator's conditioning variable and gives it spurious R. This
  happens for his `ee`, `eee` and `ii` (split by g823) and for every `{..}` / `@nnn;` unit: g823 would split
  `{cto}` into `{ c t o }`, so every such word gets L1 `}` and an L2 that identifies the weirdo. The e/ii part is
  negligible (0.03% of words); the weirdo part is not negligible enough to leave (edit 7).
- **Decoration (channel 3).** Correct as stated. For a one-unit first word the decoration glyph becomes L2, but it is
  drawn independently of t+1, so it gives no R. The final m needs a last word of more than one glyph, so it never
  changes a first unit.

**No other channel gives the generator ending routing.** The expectation (generator R ≈ 0 plus small leaks) is
well founded. One consequence belongs in the readings (edit 9): the outcome is decided mostly by whether herbal A's R
is certified at the primary size, and by the size of the leaks above.

## 2. Answers to the questions
**Q1 Blindness.** The stated exposure is honest but incomplete (edit 8). Nothing in the plan computes R on the
decisive material before the freeze, provided two conditions hold:
- the exemplar is added to the blind list: the P0 fixtures and any smoke must not use it;
- no output of his `Scribe` is ever scored for R or any junction statistic before the freeze. Any run of his
  generator on any layout reveals its leakage, which is the decisive generator-side quantity. That rules out his
  Scribe as a σ_gen stand-in (Q4).

**Q2 Statistic and null.** Bifolio-as-block is wrong for the manuscript side (BLOCKING, edit 1):
- PHASE_823 validated S4 with page-side blocks. Without the page stratum, R read page composition as routing on the
  routing-free device control: R2aL's R was 0.0010–0.0017 at S1–S3 and −0.00003 at S4. The A reference value (0.0125)
  was also measured at page-side blocks.
- A herbal bifolio pools four different plant pages. In the manuscript, t and t+1 come from the same page, while the
  bifolio-level null re-pairs across pages. Page vocabulary therefore enters R on the manuscript side, but hardly on
  the generator side, whose pages are not topical. That biases the comparison toward NOT REPRODUCED, and the reading
  would then misname it as routing.
- The 270-token pseudo-pages were PHASE_823's device for natural texts *without* pages. They are not a size target.
- Page-side blocks raise the singleton share (0.59 on certain-space pairs, both halves). That is at the top of the
  range in which the instrument has worked (A whole: 0.50 and certified), so power must be checked (edit 4).
- S4 with t's full first unit is right: coarsening it leaks start→start dependence (PHASE_823 D2), and herbal A's
  first units carry the decorations.
- Units: g823 units, with weirdos mapped (edit 7); his units as a required sensitivity.
- K: 1,000 for the manuscript's certification; 200 is enough for each generated text (edit 12).

**Q3 Decision rule.** Equation 10 counts the sampling error twice:
- σ_gen is already the spread of R over texts written on the identical layout, i.e. the generator's predictive
  sampling distribution at this size. Adding the jackknife σ_ms deflates z by about 1/√2 when the two are similar.
- With R_ms certified (R_ms > 2.33 null SD) against a routing-free generator (σ_gen ≈ null SD), z ranges from about
  −1.65 upward. A certified manuscript facing a generator with R = 0 can therefore be labelled **REPRODUCED**, which
  contradicts that label's reading ("our expectation was wrong"). BLOCKING (edit 3).
- His own global test does not use equation 10 uncalibrated: it simulates texts "treated like the manuscript" (eq.
  12). The single-metric analogue is a Monte Carlo placement of R_ms in the generator ensemble, and that should be
  primary. Equation 10 with his bands stays as "his yardstick", descriptive.
- A jackknife over 12 or 23 bifolia is adequate for that descriptive use (Efron–Stein: conservative), provided the
  null rows are shared across replicates (edit 11). Otherwise the per-replicate Monte Carlo error of the null mean is
  inflated by a factor of about B−1 in variance.
- Two directions, each with its own label; OVERSHOOT is not gated by certification (edit 3).

**Q4 Power gates.** As drafted, P1–P3 are under-specified and P2 cannot fail:
- **P2.** Its "B windows re-paired within S4" stand-in is exchangeable within strata by construction, so its R is 0
  whatever the block. It cannot detect the composition leak that matters.
- **P1.** "Thinning B's routing with a planted mixture" is undefined. B's singleton share (≈ 0.20) is far below
  herbal A's (0.59 at page-side blocks), so B-based power is overstated.
- **Fix (edit 4).** Use PHASE_823's validated substitution plant on a routing-free *page-stock device* laid on the
  herbal layout. The plant replaces t+1 by a same-length word whose first unit is m(L2, L1), with m drawn from the
  text's F1 distribution. It keeps the length and F1 margins, so it does not move the strata's composition;
  singleton share and F1 margins are reported planted against unplanted. The page-stock device is described in
  edit 4.
- **σ_gen stand-in.** A first-order junction chain in his units: t+1 is drawn given his last unit of t and the zone,
  with per-bifolio stock reweighting and local pools, and vocabulary from outside the 24 bifolia. σ_gen ≈ the S4 null
  SD of a routing-free text on the same layout, so the stand-in only has to get that right. The real σ_gen comes from
  the ensemble at the run.
- Never run his Scribe before the freeze.

**Q5 Primary layout.** Both halves, by expectation; let the gate decide. Rough scaling from the A reference (z ≈ 6.6
at 9,467 pairs and singleton share 0.50) gives about z 4 for both halves on certain-space pairs at page-side blocks
(5,487 pairs, 0.59). For the test half (2,733 pairs) it gives about z 2–2.5, i.e. certification near a coin flip.
R is not among the fitted metrics, so both halves are out of fit for R.
- Each half is generated as in his protocol: a fresh scribe from the exemplar, with that half's own layout (edit 6).
- Writing the 23 bifolia in one pass is outside the regime his parameters were fitted in.
- The test half is reported alone under the same rule.

**Q6 Readings.** Several entries need narrowing or completing (edit 9):
- "Ending" needs R_xv (PHASE_823 convention, edit 2).
- "Routing" needs R_nr and R_x30 (edit 5).
- REPRODUCED needs a named channel.
- A NOT ROBUST label is missing.
- UNRESOLVED should not block OVERSHOOT.
- NOT REPRODUCED is the anticipated outcome and must be labelled as such.

**Q7 Other.**
- **Uncertain spaces.** 8.3% of the pairs in his formatting are across ZL uncertain spaces (BLOCKING, edit 2).
  PHASE_761 measured those boundaries as word-internal-like (0.569 bits, against 0.215 at certain spaces, on B).
  Fragments of one word then sit on either side of a "junction", and their within-word second-order structure enters
  R_ms. The generator never writes such a continuation.
- **Drawing breaks and dropped words.** Drawing breaks (7.0%) and dropped `?` words are other non-adjacencies the
  generator does not have.
- **Line decoration.** Fine (section 1).
- **Python version.** The procedure column of the reproduced table differs from the paper in the third decimal on
  several rows (island stability 0.769 against 0.768; repeated pairs 1.317 ± 0.122 against 1.320 ± 0.129; junction
  0.131 against 0.132; similar word above 1.109 against 1.107). The texts are therefore not shown to be his texts
  (edit 13).
- **Size dependence of R.** Handled by identical layouts and identical masked pair slots (edit 2).

## 3. Edits

### BLOCKING
**1. Page block = page side, not bifolio.**
- *Change §5:* "Page block = the page side (ZL page, e.g. f2r), as in PHASE_823 (whose `folio` is a page side) and
  in the A reference value. Pages are nested in bifolia, so the generator's bifolio drift (β) and its within-bifolio
  pool growth are absorbed too. Leaf (recto + verso) and bifolio blocks are reported, not labelled."
- *Change §3:* replace "about the size of PHASE_823's pseudo-pages (270 tokens)" with the measured page-side sizes
  (about 70 pairs; singleton share 0.56–0.59).
- *Add to readings:* "A NOT REPRODUCED at bifolio blocks that is not seen at page-side blocks is read as page
  composition, not routing."
- *Fallback:* if page-side power fails P1, leaf blocks may be primary only if they pass the leak control of edit 4.
  Otherwise stop at calibration.

**2. Primary pair set = certain-space pairs, with the same slots on both sides.**
- *Change §5:*
  - "Pairs whose manuscript boundary is a ZL uncertain space, a drawing break or a dropped unreadable word are removed.
    The removal is by slot (bifolio, page, line, position), on the manuscript and on every generated text alike, via
    `g823.take` after `pair_table`, so the zones keep their full-line positions. Pair counts are asserted equal on
    both sides."
  - "All pairs (his formatting) is a required sensitivity."
- *Add a reading:* "If the primary and the all-pairs sensitivity get different labels, the difference is attributed
  to the non-certain boundaries (uncertain-space fragments, drawing breaks) and the result is labelled NOT ROBUST."
- *Add to §2:* the PHASE_761 fact (uncertain spaces are word-internal-like) as the reason.

**3. Decision rule: Monte Carlo placement primary; equation 10 descriptive.**
- *Replace §6:* M = 1,000 generated texts (K = 200 each); R_ms at K = 1,000; mean_g and sd_g over M;
  z_gen = (R_ms − mean_g)/sd_g.
  - **NOT REPRODUCED (anticipated):** p_ms < 0.01, R_ms above every generated value, and z_gen ≥ 3.09.
  - **OVERSHOOT:** R_ms below every generated value and z_gen ≤ −3.09. Not gated by certification.
  - **REPRODUCED:** p_ms < 0.01 and R_ms inside the generator's central 95% (two-sided p_MC ≥ 0.05).
  - **QUESTIONABLE:** otherwise, when p_ms < 0.01.
  - **UNRESOLVED:** p_ms ≥ 0.01 and not OVERSHOOT.
- *Report:* p_MC; z by his equation 10 with his bands (labelled "his yardstick, conservative: σ_ms and σ_gen both
  contain the sampling error"); his T with R as a twentieth metric (descriptive).

### IMPORTANT
**4. Gates P1–P3 specified; P2 must be able to fail.**
- *P2 (size and leak):*
  - **Build** a routing-free *page-stock device* on the herbal layout. Each layout page is filled from its own
    distinct real page stock (A pages outside the 24 bifolia; otherwise B pages cut to about 70 tokens). Within each
    stock t+1 is drawn given t's last unit, its first unit and the zone. Add near-copy behaviour at the generator's
    rate (copy the previous source with a front-glyph edit at a declared small rate).
  - **Score** it against the σ_gen stand-in under the frozen rule, at page, leaf and bifolio blocks.
  - **Require at the chosen block:** certification ≤ 1%, NOT REPRODUCED ≤ 1% and OVERSHOOT ≤ 1% (M = 200 devices,
    stand-in ensembles of 200). Report the leak R at leaf and bifolio blocks.
- *P1 (power):* PHASE_823's P4 substitution plant on the same device at the primary layout. The p grid is scanned to
  a declared target equivalent R (0.010 bits, the PHASE_823 C3 target, which A's value at page-side blocks also
  exceeds). Power for NOT REPRODUCED under edit 3's rule must be ≥ 0.80. Report power at half the target and the MDE.
- *σ_gen stand-in:* as described in section 2, Q4, never his Scribe.
- *P3:* a diagnostic of P1 (the certification share).
- *Fix the garbled P2 sentence* ("false REPRODUCED-type calls are not the concern here").

**5. Required sensitivities for the word "routing", and a NOT ROBUST label.** Report, on both sides with the
primary rule:
- **R_nr:** pairs removed when t+1 = t or `Metrics.near(t, t+1)` in his units;
- **R_x30** and **R_len3:** as defined in PHASE_823;
- **R in his units:** no join and re-split; weirdos are single units.

Wording rules:
- "routing" in a NOT REPRODUCED reading requires the same label on R_nr and R_x30;
- otherwise the label is **NOT ROBUST**, and the reading names the variant carrying the shortfall ("carried by near
  copies" or "by frequent word pairs").

Also report the share of near-repeat pairs on each side. It is his published metric, so this adds no exposure.

**6. Both-halves generation follows his protocol.** *Change §4:* "Each generated 'text' is one fresh scribe on the
fitting-half layout (11 bifolia, without the exemplar) and one fresh scribe on the test-half layout, each started from
the exemplar as in his `main()`. Seeds: test 9000 + i, fit 19000 + i (declared). R is computed on the pooled pair
table. The manuscript's jackknife deletes one of the 23 bifolia."

**7. Units: map multi-character special units before g823 splitting; add the unit-mismatch channel.**
- *Change §5:* "Each `{..}` and `@nnn;` unit is mapped to its own single private-use character before joining, so
  that g823 sees one unit." This matters for 2.0% of words and 3.9% of exemplar words, which the generator copies.
- *P0:* add fixtures for this mapping, for slot masking and zone retention, and for equal pair counts.
- *§2:* list the unit-mismatch channel (his ee/eee/ii endings and the weirdos). After the freeze, report the share of
  generated words ending in such units.

**8. Blindness inventory completed.** *Add to §3:*
- **First-order junction family on A, including herbal pages, exposed:** C2106–C2109 / PHASE_791–794 (J, D, T1/T2/H
  on ZL with uncertain spaces merged; C2109's herbal-A against herbal-B values).
- **A-whole R_xv** (0.131, p 0.001, R6).
- **His junction metric on both sides** (0.123 against 0.131 in the reproduction).
- **The reproduction's 100 generated texts** at seeds 9000–9099 (only his 19 metrics were computed; say whether the
  texts were stored) and the printed seed-1 sample.
- **This audit's counts** (boundary types and t-side strata only).
- **The exemplar (f1v, f8r, f8v)** joins the never-before-freeze list.
- **His Scribe:** no output may be scored for R or junction statistics before the freeze, on any layout.

**9. Readings table rewritten.**
- *Preamble:* "The generator is first order by construction (section 2), so the outcome is decided mainly by
  whether herbal A's R is certified at the primary size and by the size of the leak channels. The test adds a
  measurement of those channels on the author's own pipeline. NOT REPRODUCED is the anticipated outcome and carries
  '(anticipated)'."
- **NOT REPRODUCED.** Reading: herbal A (Scribe 1) carries R beyond t's last unit that the published scribe does not
  produce on the same layout. "Ending" only if R_xv places the same way (edit 10); "routing" only per edit 5.
  Does not show:
  - that copying with a second-order (glyph-triple) habit across spaces would fail;
  - anything about the other parameter sets;
  - anything about meaning (human gibberish also shows R; PHASE_823 R6, descriptive);
  - anything about B or the Tier-0 clause (which rests on C2077).
- **REPRODUCED.** Reading: R does not separate this model from herbal A at the measured MDE; a leak channel
  produces it, named by R_nr, R_x30, his units and the generator certification share. Does not show: that the
  generator's routing has the manuscript's form unless R_xv agrees; that A is meaningless; anything about B.
- **OVERSHOOT.** Reading: the generator has more R than herbal A, read whatever the manuscript's certification.
- **UNRESOLVED.** Reading: R_ms is not certified at this size; the generator ensemble is reported. Does not show
  that herbal A lacks routing (A whole is certified at 9.5k pairs).
- **NOT ROBUST.** New label (edits 2 and 5).

**10. R_xv computed and tied to the word "ending".**
- *Change §5:* `stats_block(..., do_xv=True)` on the manuscript and on every generated text.
- *§8:* "The word 'ending' appears only if R_xv's Monte Carlo placement agrees in direction with R's (PHASE_823 §4.2
  convention). R_xv is otherwise descriptive (its resolution on B's script is poor; PHASE_823 A9)."

**11. Jackknife with common random numbers.**
- *Change §5:* "σ_ms uses the K null rows drawn once on the full pair table. Each delete-one-bifolio replicate uses
  the same rows restricted to the remaining pairs. Strata are nested in blocks, so these are valid re-pairings of the
  replicate."
- This removes the (B−1)-fold amplification of Monte Carlo error in the jackknife variance.

**12. Fine line position (descriptive).** His "line edges" metric uses first/middle/last only, and position
dependence inside the line is a known B property (C956), so a residual positional composition could enter R through
the three-level zone. Report R with zone replaced by position bins (0, 1, interior, n−2, n−1). If a shortfall vanishes
there, it is read as positional composition.

**13. Interpreter and platform.**
- *Change §4:* "His main table reproduces in the manuscript column exactly and in the z column to one decimal. The
  procedure column differs in the third decimal on several rows (e.g. repeated pairs 1.317 ± 0.122 against
  1.320 ± 0.129), so the generated texts are not shown to be identical to his."
- Likely causes: Python 3.11 against 3.14, or libm differences between platforms in `exp`/`log` comparisons.
- Freeze the interpreter and platform, assert PYTHONHASHSEED=0, and generate two seeds twice with identical text
  hashes. Store a sha256 per generated text.

### MINOR
**14.** K: 200 is enough for each generated text (null-mean error about σ/14). Use K = 1,000 for the manuscript's
certification and its jackknife, and keep R values at matched K for placement or state the difference.
**15.** The B size curve rests on 20 windows per size. Give Wilson intervals (e.g. 0.85 is 17/20, about 0.64–0.95)
and state that B's singleton share (about 0.20) differs from herbal A's (0.56–0.59).
**16.** P1 target: say that A's 0.0125 was measured at 9,467 pairs, singleton share 0.50, H track with uncertain
tokens as blockers. The herbal figure in his formatting, masked, at page-side blocks is not that number. The plant
target is therefore declared in equivalent R on the device (edit 4), not as "A-level".
**17.** The descriptive "T with R as a twentieth metric" needs the jackknife R of 1,000 simulated texts. Use common
random numbers and K = 100, or drop it. It is never decision-bearing.
**18.** §1/§2: "stronger copying family" is evaluative. Say "a different copying family (an exemplar, a habit
memory, decoration), fitted on herbal A".
**19.** §10 compute: update for M = 1,000 at K = 200, the sensitivities and the common-random-number jackknife. This
is still a few CPU-hours at Idle priority.
**20.** In the line-type definition, note that his `paragraph_start` is `<%>`, `@` or `*`. Page-first lines that are
not paragraph starts are body lines on both sides. Both sides share the flags, so the line type matches.
