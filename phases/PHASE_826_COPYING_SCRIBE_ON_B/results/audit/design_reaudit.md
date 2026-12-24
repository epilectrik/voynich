# PHASE_826 — re-audit of v0.1

**Verdict: EDITS NEEDED.** The design is sound enough to keep, but stage 0 cannot be coded from this text without further
choices. With edits 1–9 below it can. Edits 10–14 are needed before stage 1. No third full audit is needed: a check of the
changed text and the stage 0 code is enough.

**Reviewer:** the same general-purpose agent as `design_audit.md`, under lean rules; not the lean-expert. I am partly checking
my own proposals, and **four of them were wrong or poorly specified** (marked *my error*). 2026-12-21.

**Blindness kept.** No metric, R or line-start statistic was computed on B. Texts were written by his scribe with a herbal A
exemplar on arm S's layout. No other file was changed.

## 1. Are the audit's edits in the text?

| Edits | Status |
|---|---|
| B1, B2, B3, B4, B5, B6 | in, as I worded them. B1, B2 and B5 need correction (edits 10–12) |
| I1, I2, I4–I8 | in. I4 needs a device specification (edit 5) |
| I3 | in, but my planted sizes were wrong (edit 4) |
| M1, M2, M3, M5, M6, M7 | in |
| M4 | **partly:** the table is called "his yardstick", but the caveat and the choice of error are missing (edit 14) |

## 2. What I tested

**p_bound** (4,000 trials per row; the reference texts and the "true" texts were separate halves of my 130 + 130 texts):

| Fitting error λ | True scribe with p_bound < 0.01 | True scribe with p_test ≥ 0.05 |
|---|---|---|
| 0 | 0.000 | 0.94 |
| 0.50 | 0.000 | 0.78 |
| 0.75 | 0.000 | 0.56 |
| 1.00 | 0.014 | 0.29 |
| 1.25 | 0.074 | 0.11 |

The rule does its job up to λ = 1 and fails slowly beyond it. The right-hand column shows a problem with G2: a 70% pass mark
for NOT DISTINGUISHED would stop Q1 whenever λ is above about 0.6, even though DOES NOT FIT would still be safe.

**R on arm S.** Without the exemplar, 8,254 certain-space pairs remain (not 8,558). On 43 texts at the published parameters
(K = 100):

| Statistic | Mean | SD | Mean + 3.09 SD | v0.1's plant |
|---|---|---|---|---|
| R | −0.0003 | 0.0022 | **0.0066** | 0.007: about even odds, so the gate would probably fail and stop Q2 |
| R_x30 (median 3,832 pairs) | −0.0008 | 0.0038 | **0.0108** | 0.008: below the threshold |
| R_xv | 0.008 | 0.061 | **0.195** | 0.25: about 0.8 |

**Extreme settings.** I ran 32 sets with every parameter at one end of its range.
- The largest R was 0.0058, and no set had p below 0.03. B's published 8,000-pair windows have a median of 0.0150 (95% range
  0.0112–0.0181).
- Some sets collapse to 40–250 word types. One left no pairs for R_x30 and crashed the engine.

**Penalty.** On arm S the tolerance must rise from 1.5 to nearly 5 before the 90th percentile at the true parameters falls below
1. The largest value is still 46. At that setting the penalty hardly acts, except as an occasional outlier.

## 3. Edits needed before stage 0 is coded

**1. BLOCKING. Two freezes (section 9).** v0.1 puts one freeze before the envelope comparison, but the Q1 settings are only
tested by G2, in stage 1. Replace the paragraph under the table with:
> **Order in stage 0:** (a) take the three constants from B's fitting half; (b) G1; (c) reference ensemble; (d) G3 and G4;
> (e) **freeze A** (sections 4, 6-Q2 and 8, and the stage 0 code), committed on the user's word; (f) envelope; (g) B's R;
> (h) label. **Freeze B** covers everything for Q1. It follows G2 and is committed on the user's word before B's fitting half
> is measured on his metrics. Between the freezes, Q1's rules may change only in response to G2 and only on scribe-written
> or control texts. B's R is not used in Q1.

**2. BLOCKING. Correct the blindness statement (section 3).** The scribe needs its constants in stage 0, and Q2 uses both
halves. The number of near-copy pairs in R_nr is also a close relative of his near-repeat metric. Replace the last bullet with:
> - **Measured on B at the start of stage 0:** three constants from the fitting half (counts of y, d, s, t at the start of
>   non-paragraph lines; p against f at paragraph starts; the 0.1% word length). They are inputs, not metrics.
> - **Measured on B at the end of stage 0:** R, R_x30, R_nr and R_xv on both halves. The number and share of near-copy pairs
>   are saved to a sealed file and not printed until stage 3.
> - **His metrics:** the fitting half when the arm S searches start; the test half only after the six sets and the choice are
>   saved. B's line-start statistic on arm S is measured in stage 3.

**3. BLOCKING. Q2's stage 0 rule (section 6).** You are right that z ≥ 3.09 does not carry over. The spread of 200 single
texts mixes differences between settings with sampling noise. The largest of 200 single draws is also partly luck. Replace the
stage 0 bullet with:
> **Stage 0** has three parts. All use K = 1,000 for B and K = 200 for generated texts.
> 1. **Reference:** PHASE_825's rule against 1,000 texts at the published parameters.
> 2. **Envelope:** 200 parameter sets, one text each. B must lie above every scored text. No z is computed.
> 3. **Candidates:** the five sets with the highest value of each statistic (R, R_nr, R_x30, R_xv; at most 20 sets) write 100
>    new texts each. For each set, B must lie above all 100 and z against that set's own mean and SD must be at least 3.09.
>
> **NOT REPRODUCED OVER HIS RANGES:** B is certified (p < 0.01) and all three parts hold for R. **REACHED:** B is certified and,
> for some candidate set, B's R is at or below the 97.5th percentile of its 100 texts; the set is named. **UNRESOLVED:** B is not
> certified. **QUESTIONABLE:** otherwise. The rule is applied to R_nr, R_x30 and R_xv in the same way, for the wording only.

Add the limit to the reading: "0 of 200 means that at most about 1.5% of settings, as sampled, would reach B (95% bound)."

In section 9, the stop for stage 0 becomes: "Q2 has its label. Q1 continues whatever it is." In section 6, if stage 3 disagrees,
both labels are reported and stage 3 speaks only for the fitted sets.

**4. BLOCKING. Planted sizes (section 8, G4).** *My error:* I set these without computing arm S's thresholds.
> Plants: R 0.010, R_x30 0.012, R_xv 0.30, against the reference ensemble under PHASE_825's rule. If R fails, Q2 stops. If R_x30
> or R_xv fails, only that word is lost.

- R 0.010 is below the lower end of B's published 8,000-pair windows (0.0112), and power should be about 0.9.
- R_x30 0.012 is about what B could show at this size. Power will probably be near 0.6, so **expect to lose "routing"**. Do
  not lower the bar or raise the plant to rescue it.
- These figures rest on 43 texts with another exemplar. The gate decides.

**5. BLOCKING. Specify the G3 and G4 device (section 8).**
> **Stocks:** consecutive lines of ZL paragraph text, cut at line ends into chunks of at least 450 words, from all Currier A
> pages and all Currier B pages outside the two arms (24 A and 14 B chunks). Each of arm S's 22 sides gets its own chunk, drawn
> without replacement.
> **Text:** PHASE_825's `device_text` rule (next word drawn from the chunk given the last unit, first unit and zone), with near
> copies at rate 0.0069. The functions are copied into this phase's library; `pilot825.py` is not imported.
> **G3:** 400 device texts, K = 1,000, labelled against the reference ensemble.
> **G4:** PHASE_823's substitution plant on the first 200 of those texts at p = 0.04, 0.06, 0.08, 0.10, 0.13, 0.17, 0.22 and
> 0.28. The equivalent size is the median, over texts, of planted minus unplanted value, separately for each statistic. Power at
> the target is read by linear interpolation. A target outside the grid is a failure.

**6. BLOCKING. Specify the 200 parameter sets.**
> Set 1 is the published herbal A set. Sets 2–100 draw each of the 17 parameters uniformly from its range. Sets 101–200 put each
> parameter at its lower or upper limit with probability 1/2. `minlen` is 1 and `maxlen` is arm S's constant. The sets are drawn
> once from `random.Random(826)` and saved before any text is written.

**7. BLOCKING. Degenerate texts.**
> A statistic is scored only if at least 1,000 pairs remain for it and both the previous word's penultimate unit and the next
> word's first unit take at least two values. Otherwise it is "not scored" for that text. Counts of unscored texts are reported
> for each statistic. A set is a candidate only for statistics that were scored.

**8. IMPORTANT. Fix the pair set and the constants (section 4).**
> Without the exemplar, arm S has 8,254 certain-space pairs, and Q2 uses these.
> The constants are taken from the fitting half without the exemplar lines. `maxlen` is the word length at position
> int(0.999 n) − 1 of the sorted lengths. If no paragraph starts with p or f, 0.83 is kept.

**9. IMPORTANT. Freeze the numerical details.**
> Seeds: fitting-half text i uses 826,100,000 + i and test-half text i uses 826,200,000 + i; the envelope, candidate, device and
> plant streams each have their own block, listed in the code. The null draw for each statistic has its own generator keyed by
> stream, set and text. Every text's sha256 and type count are saved.

G1 should also cover the search code, since the main table does not touch it:
> With his original loss and herbal A settings, the wrapper's loss equals `fit.EvolutionarySearch.loss` for three parameter sets
> at the same seeds.

## 4. Edits needed before stage 1

**10. BLOCKING. Exact p_bound (section 6).** The form in v0.1 is right but can be coded in more than one way.
> Let m, s be the mean and SD of each metric over a set's 1,000 test-layout texts t_i, and m_f the mean over its 1,000
> fitting-layout texts f_i. t_i and f_i come from separate scribes with separate seeds.
> - **B:** T = Σ ((x − m) / s)².
> - **Null:** T_i = Σ ((t_i − m − (f_i − m_f)) / s)², over the same 18 metrics.
> - **p_bound** = (1 + number of T_i ≥ T) / 1,001.
>
> B's own T is not widened, and B is not in the pool. For p_fit and p_test, B is in the pool: mean, SD and T are computed over all
> 1,001 texts, and p is the share with T at least B's, B included.
> A generated text with an undefined metric is dropped and counted. If more than 1% are dropped, or B has an undefined metric,
> that set gives no p.

Add that p_bound allows for fitting error only up to the size of the fitting half's own noise.

**11. BLOCKING. G2's scoring (section 8).** *My error:* "200 fresh pairs of halves". A fresh fitting half was never fitted, so its
p_fit means nothing. The 70% bar was also misplaced (section 2).
> Each fitted set gets one p_fit, on the text it was fitted to, and p_test and p_bound on 200 fresh **test halves** from the true
> parameters. **Pass:** all three p_fit ≥ 0.05, and DOES NOT FIT at most 5% averaged over the three. The NOT DISTINGUISHED rate is
> reported as Q1's power to accept a true scribe. If it is below 50%, the user is told before stage 2 that UNCLEAR is the likely
> result even for a true scribe.
> Known sets: the published herbal A set, the set of his Appendix F, and his published Naibbe set.
> Naibbe control: exemplar words 1–361, fitting text from word 1,000, test text from word 10,000.

His own Naibbe offsets do not fit here: the text has 34,764 words, and a test half from word 30,000 needs 35,496. `lay_out` would
silently leave short lines.

**12. IMPORTANT. Loss and choice (section 5).** *My error in both parts.*
- **Penalty:** replace the bullet with "The part of his penalty that compares spreads between sheets is dropped, because it
  cannot be calibrated on three sheets (at a tolerance of 5 it no longer acts). The part that stops one word taking over the pages
  is kept as published. The four spreads are reported."
- **Choice:** T18 is measured in each set's own SDs, so a set that varies more looks better. Replace with "The set with the
  smallest **loss** over 100 re-runs (fixed scales, as in the search) is chosen."

**13. IMPORTANT. Specify C2077's two kills before freeze B (section 7).** C2077 was measured on another transcription and skeleton.
Name the scripts, and compute B's values and the scribe's on the same arm S text.

## 5. Minor

**14.** Finish M4: "His equation 10 table uses the page-side jackknife. It counts the sampling error twice, and its errors are too
small for h2, word length and glyph order."

**15.** In question Q2 and in the readings table, change "at any setting in his ranges" to "at the settings sampled from his ranges",
and use the label NOT REPRODUCED OVER HIS RANGES.

**16.** Section 7: store the envelope texts' line-start values in stage 0 and show B's beside them only in stage 3.

**17.** Section 12: my trial took about 4.5 s per text for three statistics at K = 100. G4 at K = 1,000 (1,600 texts) is the largest
part of stage 0. Time ten texts first. "Hours at most" may be low.

## 6. Can stage 0 be coded from v0.1?

**No.** Missing or ambiguous: the constants' source and timing (1, 2, 8), the ensemble that G3 and G4 are scored against and what
happens at stage 0 (3), the device and plant grid (5), the parameter sets (6), degenerate texts (7), and seeds (9). Edits 1–9 supply
all of these.

## 7. Computed here, and taken from files

**Computed** (one process, Idle, PYTHONHASHSEED = 0, about six minutes): the p_bound trials and penalty tolerances from the first
audit's texts; 43 texts at the published parameters and 32 extreme sets on arm S; arm S's pair count without the exemplar; chunk
counts for the stocks; the Naibbe text's length.

**Taken from files:** B's window values (PHASE_823), PHASE_825's device and label code.

**Not tested:** the device on arm S, the plant grid, the candidate step, and any real search. The power figures are normal
approximations from the SDs above, not simulated power.

Scratch scripts: `r1_rule.py`, `r2_env.py`, `r3.py` in
`C:\Users\epilectrik\AppData\Local\Temp\claude\s\227561445104\scratchpad`.
