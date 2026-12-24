# PHASE_826 — design audit of draft v0

**Verdict: REDESIGN (limited).** The question, material and generator can stay. The Q1 decision rule, the fitting loss, the
Bio arm's role, Q3 and gate G2 cannot be used as drafted, and the phase should be staged. Audit v0.1 again before any gate
is run.

**Reviewer:** a general-purpose agent working under lean rules (statistics, constraints and code only; no interpretive
layer). It is **not the lean-expert**, which cannot read files. This is a same-model review: it clears rigor, nulls,
denominators and wording only. Exclusion wording and any registry row need the user's sign-off. 2026-12-21.

**Blindness kept.** None of his 19 metrics, R, or a line-start statistic was computed on Currier B text, and nothing was
fitted or compared to B. On B I took layouts, counts and predecessor-side strata only. All simulated texts were written by
his scribe with a **herbal A** exemplar on B's layouts.

## 1. Main findings

| # | Finding | Evidence |
|---|---|---|
| 1 | Q1's p-value ignores fitting error, so it can reject a true scribe far more often than 1% | section 2 |
| 2 | "All six sets" is weak protection: the six are fitted to the same few sheets and share the same error | section 2 |
| 3 | On three sheets his stability penalty punishes the true parameters | section 3 |
| 4 | Bio's test half (two sheets) breaks his code, and one metric is a constant | section 3 |
| 5 | Q3 names a null that holds its own statistic fixed | section 5 |
| 6 | Q2 and Q3 can be answered over his whole parameter range without any search | section 4 |
| 7 | G1 cannot pass as written, and patched constants do not reach Windows worker processes | section 6 |

## 2. Is Q1 decidable?

**Not with the drafted rule.** The placement is valid only if the fitted parameters equal the true ones. They are fitted to
one realised text of three sheets, using 17 parameters on 19 metrics.

I simulated a true scribe (published parameters, arm S layouts, 130 texts per half) whose predicted means are displaced by a
fraction λ of the fitting half's own noise. λ = 0 is no fitting error. λ = 1 is a fit that follows the fitting half's noise
completely, a rough worst case. Island stability is left out (18 metrics).

| λ | Arm S: true scribe at p < 0.05 | Arm S: p < 0.01 | Bio: p < 0.01 |
|---|---|---|---|
| 0.25 | 0.08 | 0.02 | 0.03 |
| 0.50 | 0.19 | 0.08 | 0.08 |
| 0.75 | 0.43 | 0.26 | 0.19 |
| 1.00 | 0.72 | **0.54** | 0.38 |

- **λ is unknown.** Only recovery runs can show where the search lies.
- **All-six rule.** The six sets share the target, so they share this displacement. The rule guards against a bad search,
  not against fitting error.
- **"FITS" is weak evidence.** With no fitting error, a scribe that is wrong by 3 ensemble SDs on one metric still gets
  p ≥ 0.05 in 0.69 of cases, and on two metrics in 0.34.
- **A corrected test is honest but blunt.** If λ = 1 is built into the null, p < 0.01 needs gross misfit: 4 metrics off by
  5 SD gives 0.96, 4 metrics off by 3 SD gives 0.02, one metric off by 8 SD gives 0.39.
- **The fitting half gives a better rejection test.** There, tuning can only pull the scribe towards the text, so a
  misfit is conservative evidence against the model, provided the search converges.
- **T itself.** Correlation is not a serious problem: two metric pairs have |r| > 0.5, and the effective number of
  metrics is about 14. A simulated null handles that.
- **Leave-one-out p** is valid for exchangeable texts. Computing it with B included in the pool of 1,001 is exact.

These figures use one parameter set and the herbal A exemplar. They show the size of the problem, not B's error rates.

## 3. Is the adaptation fair to his model?

**Stability penalty.** It compares SDs across sheets. With three sheets the target SD has two degrees of freedom. Penalty
at the **true** parameters:

| Fitting layout | Sheets | Median | Mean | 90% | Max |
|---|---|---|---|---|---|
| Herbal A (his) | 11 | 0.0 | 0.4 | 1.0 | 6.9 |
| Arm S | 3 | 6.1 | 19.0 | 55.5 | 165 |
| Bio | 3 | 9.1 | 20.0 | 48.9 | 137 |

His best total losses on herbal A were 11.1 to 14.4. On the new arms the penalty alone could drive the search.

**Island stability.** With three sheets it is a correlation of three points (arm S 5–95%: 0.27 to 1.00 on the fitting
layout). With two sheets it is always 0, so its ensemble SD is 0 and T divides by zero. His bifolio jackknife raises
`ZeroDivisionError` on Bio's test layout.

**Page-side jackknife as the loss scale.** On ten scribe texts, its error relative to the true SD (medians):

| Too small (metric overweighted) | Too large (metric underweighted) |
|---|---|
| h2 0.31, glyph order 0.32, word length 0.37, length spread 0.47, bifolio island 0.50, gallows share 0.50 | shared glyphs above 2.20, junction across line 2.01, same word above 1.75, immediate repeat 1.73, shared glyphs left 1.69 |

Page sides of one sheet share its habit shift, so the jackknife misses the between-sheet part. h2 would get about ten
times its proper squared weight.

**Exemplar and split.** Carving 361 words out of the first sheet is fair. It matches his control texts, and dropping the
sheet would leave two to fit on. The cut falls mid-line in both arms: f103r line 36, word 3 of 8; f75r line 41, word 4 of 7.

**[AUDIT] items settled**
- **Sheet-level metrics and penalty:** drop island stability from the loss and T, recalibrate the penalty, and replace the
  jackknife scale (B2).
- **Line-start glyphs:** keep y, d, s, t and re-derive only their weights. The set is part of his edit design, and he gives
  no rule for choosing it. If "line edges" fails, say that this hand-set list may be the cause.
- **Q3 statistic:** use PHASE_786's, not PHASE_811's (B4).

**Constants**

| Quantity | Action | Note |
|---|---|---|
| Line-start weights 107, 85, 37, 26 | re-derive | counts on **non-paragraph** lines of the fitting half (reproduced; all lines give 108, 85, 38, 53) |
| p share 0.83 | re-derive | a literal inside `decorate_line`; paragraph-start lines (34 p, 7 f reproduced) |
| `maxlen` | re-derive | his 0.1% rule; gives 8 on herbal A |
| Front-glyph, final-glyph and gallows weights | automatic | computed from the exemplar; missing from the draft's list |
| Edit tables, final m, `minlen`, 30 words at hand, 3 candidates, 3 attempts, alphabet 30, smoothing, 1/2 shares | keep | hand-set or Timm's; missing from the draft's list |
| Search ranges | keep | report any chosen value within 2% of a boundary |

Thirty words at hand means something different on sheets of 1,000 to 2,260 words. That is a limit of the transfer, not
something to retune.

## 4. Q2

**Pairs (counts only).** Certain-space pairs, first sheet included: arm S 8,558, Bio 5,014, pooled 13,572. After the x30
mask, 6,462 pooled pairs remain (predecessor-side singleton share 0.36). Removing the exemplar takes about 300 off the
pooled figure.

**Expected power is high.**
- In 30 random parameter sets over his full ranges (14,204 unmasked pairs, K = 100), generated R has mean 0.0000, SD 0.0012
  and max 0.0020. None had p < 0.01.
- B's published windows give a median R of 0.0160 at 14,000 pairs, 0.0151 at 10,000 and 0.0142 at 7,000 (PHASE_823).
- R_x30 is 0.016 on all of B. R_xv is 0.56 to 0.61 on all of B; its generated maximum was 0.086 in the ten sets where I
  computed it.
- Arm S alone should be enough, so Q2 does not need Bio.

**So Q2 is nearly fixed by construction and needs no search.** Random and extreme parameter sets answer the broader
question of whether any setting in his ranges reaches B. The fitted sets add one check at the end.

**Gaps in the draft**
- "All six sets" is undefined for two separately fitted arms (36 combinations).
- "R computed within arm and page side" could mean two different statistics.
- The planted sizes for R_x30 and R_xv are not given.
- A target of 0.012 is far above the likely threshold (about 0.004), so that gate would test little.

## 5. Q3

- **The named null cannot work.** PHASE_811's null keeps each paragraph's same-start count, which is the Q3 statistic. The
  observed value would equal every null draw.
- **The right test is C2101's (PHASE_786):** same-start adjacent pairs, paragraph-first line dropped, at least three
  remaining lines, lines shuffled within the paragraph.
- **Dropping the first line matters.** His paragraph rule puts p or f there. On scribe texts, observed over expected is
  0.99 to 1.02 without the first line and 1.04 to 1.06 with it. Keeping it creates a false excess that would hide
  avoidance on B's side.
- **The scribe cannot avoid.** The word at a line start is chosen without the line above, and the decoration is an
  independent draw. Over the 30 random sets the ratio averaged 1.02 (0.92 to 1.24).
- **Known on B (C2101):** ratio 0.65, z −6.9 on 1,382 pairs; hand 2 0.58, hand 3 0.70; Stars 0.79, Balneological 0.55.
  These arms hold 944 pairs, about 900 without the exemplar, so roughly z −5.5 by scaling.
- **Registry limits.** C2117 already says of another copier that it lacks the avoidance "by construction". Its fired
  implication bars citing the *off-diagonal* dependence (C2115) against copy-and-modify generation. Q3 must not blur the two.

Q3 is worth a line of arithmetic, not a labelled question.

## 6. Gates

- **G1** cannot pass. PHASE_825 found third-decimal differences from the paper under Python 3.11.4. The target must be
  PHASE_825's own reproduction.
- **Worker processes.** I changed `LINE_START_WEIGHTS` in the parent and read it in a `ProcessPoolExecutor` worker: the
  worker still had 107, 85, 37, 26. A wrapper that patches only the parent would silently search with herbal A constants.
- **G2** gives one yes or no. A sound rule fails it 5% of the time, and a rule that rejects half of all true scribes passes
  it half of the time. One search can instead be scored against many fresh texts at almost no cost.
- **No gate shows that Q1 can reject anything.** A non-scribe text is needed.
- **G3** covers Q2 and Q3 only, and gives no number of texts. At 200 texts, an observed 1% has an upper bound of 3.6%.
- **Leakage:** none found, if gate texts use only B's layout and exemplar words. "Never B's 19 metrics" ends when the search
  starts; say so.

## 7. Edits

### BLOCKING

**B1. Replace the Q1 rule (section 6).**
> T18 is the sum over 18 metrics (island stability excluded) of squared distances from the chosen set's ensemble mean, in
> ensemble SDs. p_fit places B's fitting half among 1,000 texts of a set on the fitting layout. p_test does the same on the
> test half. p_bound repeats p_test with the null widened for fitting error: each null text's deviations have subtracted
> from them those of an independent fitting-half text of the same set, in test-half SDs.
> - **DOES NOT FIT B:** p_fit < 0.01 for all six sets; or p_bound < 0.01 for the chosen set and p_test < 0.01 for all six.
> - **NOT DISTINGUISHED FROM B:** not the above, and p_fit ≥ 0.05 and p_test ≥ 0.05 for the chosen set.
> - **UNCLEAR:** otherwise.

**B2. Change the loss for three-sheet layouts (sections 4 and 5), and call it a changed loss.**
> Island stability is excluded from the loss, the choice among sets and T18, and is reported only. Each metric's scale is
> its SD over 200 scribe texts on the same layout at the published parameters, with his floors (3% and 0.01). The penalty's
> tolerance is set, on scribe texts only, so that at known parameters its 90th percentile is at most 1 (his herbal A
> value). These are fixed before B's fitting half is measured.

Delete "His `EvolutionarySearch` unchanged" and "reproduces his 19 metrics". Write "18 of his 19 metrics".

**B3. Bio does not carry a Q1 label.**
> Bio's test half has two sheets, on which his jackknife and island stability are undefined. Bio is optional and runs only
> on the user's word after arm S is read. Its Q1 result is a table without a label.

For a replication of Q1, swapping arm S's halves is sounder: three test sheets, and his own cross-validation.

**B4. Remove Q3 as a labelled question.**
> The scribe has no rule that looks at the line above, so it cannot produce C2101's avoidance. This is checked, not tested:
> PHASE_786's statistic and null (paragraph-first line dropped, at least three remaining lines) are run on the envelope
> texts and the fitted sets and reported beside B. PHASE_811's null is not used, because it holds the same-start count
> fixed. Nothing here is cited as evidence against copying as a class.

**B5. Replace G2.**
> - **Recovery:** three texts written with different known parameter sets on arm S's layout, one full search each. Each
>   fitted set is scored on 200 fresh pairs of halves from its true parameters. Pass: DOES NOT FIT at most 5% and NOT
>   DISTINGUISHED at least 70%, averaged over the three, and p_fit ≥ 0.05 for each search's own target.
> - **Negative control:** his Naibbe text laid out on arm S, one full search. Pass: not NOT DISTINGUISHED. If it fails, Q1
>   can only return DOES NOT FIT or UNCLEAR.

In B5 a single search stands in for the six. His paper gives the Naibbe text 17 of 19 metrics with p 0.001, so it is a hard
control. The 5% and 70% figures are my choices; fix them before any search.

**B6. Fix G1 and the wrapper.**
> G1: with herbal A settings the wrapper reproduces PHASE_825's `results/repro_main_table.txt` exactly (Python 3.11.4,
> PYTHONHASHSEED = 0). Changed constants are set in every worker's initializer, and each worker returns them with its first
> result; the run stops on any mismatch. The 0.83 literal is replaced through an overridden `decorate_line`.

### IMPORTANT

**I1. Stage the phase, with stops.**

| Stage | Work | Stop |
|---|---|---|
| 0 | Envelope: 200 random and extreme parameter sets, R, R_x30, R_xv and the line-start check. No search | If no set reaches B, Q2 is answered over his ranges; the rest is for Q1 only |
| 1 | G1, G5, then G2 (4 searches) | G2's recovery part fails: Q1 stops |
| 2 | Arm S, six searches; p_fit only | All six p_fit < 0.01: DOES NOT FIT; the test half is still reported |
| 3 | Arm S test half; Q2 at the fitted sets | — |
| 4 | Optional: swapped halves or Bio | user's word |

**I2. Specify Q2.**
> R is computed once by `g823` on certain-space pairs with S4 strata (page side as block). Arm S alone decides. If Bio is
> run, the arms' pair tables are concatenated, and the arms' sets are matched by rank on the fitting half (first with
> first, and so on), giving six pooled ensembles.

**I3. Give G4 real sizes.** Plant R 0.007, R_x30 0.008 and R_xv 0.25 on arm S's masked layout, each needing power of at
least 0.80. These are about half of B's published values and are proposals. If R_x30 or R_xv fails, only that word is lost.

**I4. Give G3 numbers.** Use 400 property-free texts: at most 1% NOT REPRODUCED, with the Wilson upper limit below 3%. Build
them from page stocks outside the two arms, as in PHASE_825.

**I5. State the generation protocol.** One text is a fresh scribe on the fitting layout plus a fresh scribe on the test
layout, as in PHASE_825. In G2 also score texts written continuously over the whole arm and then split. The real manuscript
could have been written that way, and the habit memory would then differ.

**I6. Exemplar rule.** "Whole lines up to and including the line that holds word 361." That gives 366 words for arm S and
364 for Bio. The rest of a cut paragraph is left out of the line-start check.

**I7. Tier-0 wording.** Add to section 2:
> The Tier-0 sentence says B "is not reproduced by copy-and-modify generation". Its basis is C2077, which tested the
> Timm–Schinner class. If Q1 comes out NOT DISTINGUISHED, that wording is broader than its basis, and this is put to the
> user. No outcome changes it automatically.

C2077's own two kills (adjacent-line copy-explainability and e-count lag 1) have not been run on this scribe. Running them
on the fitted sets would be more informative than Q3, because their outcome is not fixed by the code.

**I8. Complete the blindness statement.** Add:
> Registry values related to his metrics are known for B: junction coupling (C1212, C1563), line-start avoidance (C2101)
> and the surface values in C2077. B's fitting half is measured on his metrics when the arm S searches start, and the test
> half only after the six sets and the choice are saved.

Also add R_x30 (0.016) and the second R_xv value (0.557 on 19,270 pairs) to the known list.

### MINOR
- **M1.** Replace "This would be a real success for the model" with "This would extend his result to one hand and section
  of B, at the power stated by G2".
- **M2.** In the readings, change "does not reproduce B on his own metrics" to "on 18 of his metrics, with the changed loss".
- **M3.** Report the largest single-metric deviation with its own simulated p, so that a failure can be named.
- **M4.** Label his equation 10 table as his yardstick. It counts the sampling error twice, and its page-side errors are too
  small for h2, word length and glyph order.
- **M5.** Arm S's sheets T1 and T2 have three selected sides, not four (f116v and f115r are absent); Bio's M2 also has three.
- **M6.** Store the search trace, all eight survivors and per-text type counts. PHASE_825's results check asked for the last.
- **M7.** Changing his worker count from 8 to 4 does not change results: seeds are set per candidate and order is kept.

## 8. Longer-memory scribe

Leave it out. If the longer memory is given B's own two-unit habits, the answer is again fixed by construction: PHASE_823's
device with B's routing table reached R 0.032. An open version would learn the habits only from the 361-word exemplar. That
is a separate design, worth writing only if arm S is NOT DISTINGUISHED.

## 9. Is it worth the compute?

**As drafted, no.** It spends 200 to 500 core-hours, by its own estimate, on two answers that are nearly fixed by the code
and one whose rule can reject a true scribe or accept a wrong one.

**Staged, yes, for arm S.** Whether this scribe can match B even on the pages it is fitted to is open, and a failure there
would be clear. Stage 0 costs hours at most and settles most of Q2 and Q3. At the published parameters I measured 0.73 s per
text on arm S's fitting layout, or about 9 core-hours per search (44,800 texts). The draft measured 11 to 36, so G5 must
decide. Ten searches (four for G2, six for arm S) would be roughly 90 to 360 core-hours.

**The likely disappointment:** NOT DISTINGUISHED would be weak support with three test sheets. The phase is better at
showing a failure than at confirming a success.

## 10. Computed here, and taken from files

**Computed** (scratch only; one process, Idle, PYTHONHASHSEED = 0, about nine minutes):
- layouts, pair, paragraph and line-start pair counts, and predecessor-side singleton shares for the two arms;
- herbal A's constants under his counting rules;
- 440 scribe texts on five layouts (130 + 130 arm S, 60 + 60 Bio, 60 herbal A) with his metrics and sheet spreads;
- the error-rate, penalty and power figures in sections 2 and 3, by resampling those texts;
- the page-side jackknife on ten scribe texts;
- 30 random parameter sets with R and the same-start ratio, ten of them with R_xv;
- the worker-process check and the jackknife failure on two sheets.

**Taken from files:** all values of R, R_x30, R_xv and the line-start statistics on B (PHASE_823, PHASE_786, C2101); his
published tables, losses and recovery check; PHASE_825's results; the draft's run times.

**Not checked:** the draft's timing runs, any real search, and how far his search follows the fitting half's noise (λ).
The proposed B1 and B2 rules have not been run through a search. G2 has to show that they work.

Scratch scripts: `C:\Users\epilectrik\AppData\Local\Temp\claude\s\227561445104\scratchpad` (`a_sizes.py`, `c_sim.py`,
`e_an.py`, `f_an.py`, `d_env.py`, `g_jk.py`, `h_spawn.py`).
