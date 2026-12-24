# PHASE_826 — Markelov's copying scribe refitted to Currier B

**v1, ready for freeze A (2026-12-21): Q2 (sections 4, 6-Q2, 8 and the stage 0 code). Q1 stays open until freeze B.** After the design audit (`results/audit/design_audit.md`, REDESIGN (limited)) and the re-audit of
v0.1 (`results/audit/design_reaudit.md`, EDITS NEEDED); all edits of both adopted, and those of the
code check (`results/audit/stage0_code_check.md`). Gates run (section 8a). Nothing measured on B beyond section 3's list.

## 1. Questions
Refit the copying scribe of Markelov (2026; code 10.5281/zenodo.25258612) to Currier B, arm S (hand 3, Stars):
- **Q1 (his own test):** does the refitted scribe match B on 18 of his 19 metrics, on the pages it was fitted to and on
  held-out pages?
- **Q2 (out of fit):** can the scribe, at the settings sampled from his ranges, reach B's R (PHASE_823: dependence of the next
  word's first unit on the previous word beyond that word's last unit)?

Line-start avoidance is a **check**, not a question (section 7).

## 2. Why, and what is open
- The paper names Language B as untested (its limitation 1). PHASE_825 tested the published parameters on herbal A only.
- **Q1 is open.** Nobody has fitted this scribe to B. The design is better at showing a failure than at confirming a
  success, because there are only three test sheets.
- **Q2 is nearly fixed by construction:** the scribe sees the previous word only through its last glyph. It is answered
  at settings sampled from his ranges in stage 0, without a search.
- **Registry.** C2077 excludes the fitted Timm–Schinner class on B; C2116 and C2117 concern line starts under other
  generators. This is a different copying family.
- **Tier 0.** The Tier-0 sentence says B "is not reproduced by copy-and-modify generation". Its basis is C2077, which
  tested the Timm–Schinner class. If Q1 comes out NOT DISTINGUISHED, that wording is broader than its basis, and this is
  put to the user. No outcome changes it automatically.

## 3. Blindness
- **Known for B:** R 0.0167 (19,292 pairs) and its window medians; R_x30 0.016; R_xv 0.611 and 0.557; line-start avoidance
  (C2101); junction coupling (C1212, C1563); the surface values in C2077.
- **Not computed:** his metrics on B in his formatting; any fit or generated text judged against B. Drafting and audit
  took layouts, counts and run times only.
- **Measured on B at the start of stage 0:** three constants from the fitting half (counts of y, d, s, t at the start of
  non-paragraph lines; p against f at paragraph starts; the 0.1% word length). They are inputs, not metrics.
- **Measured on B at the end of stage 0:** R, R_x30, R_nr and R_xv on both halves. The number and share of near-copy pairs,
  R_nr's singleton share and the number of word types are saved to a sealed file and not shown until stage 3. If R_nr is
  not scored, that alone shows B's near-copy share is above 15%.
- **Smoke runs** used a device text in place of B, never B. The first ones used the real envelope sets and seeds for 12 sets
  and a few reference, device and candidate texts; smoke mode now has its own seeds.
- **His metrics:** the fitting half when the arm S searches start; the test half only after the six sets and the choice are
  saved. B's line-start statistic on arm S is measured in stage 3.

## 4. Material
His transcription (ZL3b) and parser.

| Arm | Hand, section | Bifolia (words each) | Certain-space pairs |
|---|---|---|---|
| **S (decides)** | 3, Stars | T1–T6 (1521, 1331, 1607, 1905, 1766, 2260) | 8,558 |
| Bio (optional, no Q1 label) | 2, Balneological | M1–M5 (1436, 994, 1226, 1047, 1548) | 5,014 |

Pair counts include the exemplar. Without it arm S has 8,254, and Q2 uses these. Herbal B (2,359 words) is too small. T1, T2 and M2 have three selected sides, not four.
- **Exemplar:** whole lines of the first bifolio up to and including the line that holds word 361 (366 words for S, 364 for
  Bio). The rest of a cut paragraph is left out of the line-start check.
- **Split:** alternate bifolia, as his. S fits on T1 (rest), T3, T5 and tests on T2, T4, T6.
- **Bio's test half has two sheets**, on which his jackknife and island stability are undefined. Bio runs only on the user's
  word after arm S is read, and its Q1 result is a table without a label.

**His constants** (from the fitting half without the exemplar lines)

| Quantity | Treatment |
|---|---|
| Line-start weights (y, d, s, t) | re-derived on non-paragraph lines of the fitting half; the glyph set is kept |
| p share at paragraph starts (0.83) | re-derived on paragraph-start lines of the fitting half; 0.83 is kept if none starts with p or f |
| `maxlen` | re-derived by his 0.1% rule: the length at position int(0.999 n) − 1 of the sorted lengths |
| Front-glyph, final-glyph and gallows weights | computed from the exemplar by his code |
| Edit tables, final m, `minlen`, 30 words at hand, 3 candidates, 3 attempts, alphabet 30, smoothing, 1/2 shares | kept |
| Search ranges | kept; any chosen value within 2% of a boundary is reported |

If "line edges" fails, the hand-set line-start glyph list is named as a possible cause.

## 5. Fitting, with a changed loss
His `EvolutionarySearch` settings are kept: 17 parameters, 32 sets, 20 texts each, 70 generations, six seeds. Generation
workers are 4 instead of 8 (no effect on results). His loss does not work on three sheets, so it is changed:
- **Island stability** (a correlation of three points here) is left out of the loss, the choice among sets and T18. It is
  reported only.
- **Scales:** each metric's scale is its SD over 200 scribe texts on the same layout at the published parameters, with his
  floors (3% and 0.01).
- **Stability penalty:** the part that compares spreads between sheets is dropped, because it cannot be calibrated on three
  sheets (at a tolerance of 5 it no longer acts). The part that stops one word taking over the pages is kept as published.
  The four spreads are reported.

These are fixed before B's fitting half is measured. **Choice:** the set with the smallest loss over 100 re-runs (fixed
scales, as in the search) is chosen. All six are kept, with the search trace and the eight survivors.

**Wrapper.** His files stay read-only. The constants are passed to each scribe object, not set on his
class. Each text records the constants it used, and the run stops on a mismatch. The 0.83 literal is replaced through an overridden
`decorate_line`.

**Generation.** One text is a fresh scribe on the fitting layout plus a fresh scribe on the test layout, as in PHASE_825.
Every text's sha256 and type count are saved.
**Seeds.** Fitting-half text i uses 826,100,000 + i and test-half text i uses 826,200,000 + i. The envelope, candidate,
device and plant streams each have their own block, listed in the code. R and R_xv share one null draw; R_nr and R_x30 have their
own. Each is keyed by stream, set and text.

## 6. Decision rules
**Q1.** T18 is the sum over 18 metrics of squared distances from a set's ensemble mean, in ensemble SDs.
- **p_fit** places B's fitting half among 1,000 texts of a set on the fitting layout. **p_test** does the same on the test
  half. B is in the pool: mean, SD and T are computed over all 1,001 texts, and p is the share with T at least B's, B
  included.
- **p_bound** widens the test-half null for fitting error. Let m, s be the mean and SD of each metric over a set's 1,000
  test-layout texts t_i, and m_f the mean over its 1,000 fitting-layout texts f_i (separate scribes, separate seeds).
  - B: T = Σ ((x − m) / s)².
  - Null: T_i = Σ ((t_i − m − (f_i − m_f)) / s)², over the same 18 metrics.
  - p_bound = (1 + number of T_i ≥ T) / 1,001. B's own T is not widened, and B is not in the pool.
  - It allows for fitting error only up to the size of the fitting half's own noise. In the re-audit's test a true scribe
    was rejected in 0 to 1.4% of cases up to that size, and in 7% at 1.25 times it.
- A generated text with an undefined metric is dropped and counted. If more than 1% are dropped, or B has an undefined
  metric, that set gives no p.

| Label | Rule |
|---|---|
| **DOES NOT FIT B** | p_fit < 0.01 for all six sets; or p_bound < 0.01 for the chosen set and p_test < 0.01 for all six |
| **NOT DISTINGUISHED FROM B** | not the above, and p_fit ≥ 0.05 and p_test ≥ 0.05 for the chosen set |
| **UNCLEAR** | otherwise |

Why not a plain held-out p: it ignores fitting error. In the audit's simulation a true scribe was rejected at 1% in 2% to
54% of cases, depending on how closely the fit follows the fitting half's noise.

Also reported: the largest single-metric deviation with its own simulated p, and his equation 10 table, as his
yardstick. That table uses the page-side jackknife. It counts the sampling error twice, and its errors are too small for h2,
word length and glyph order.

**Q2.** R is computed once, by PHASE_823's method (`g823`), on arm S's certain-space pairs, both halves, S4 strata, page sides as blocks.
B is measured at K = 1,000 and generated texts at K = 200.
`scripts/fast826.py` computes the same statistics over occupied cells only, with the same random draws. It matches `g823` to
5e-15 with identical p-values on six cases (`results/check_fast826.json`).

**Stage 0** has three parts:
1. **Reference:** PHASE_825's rule (B certified at p < 0.01, above every text, z ≥ 3.09) against 1,000 texts at the published
   parameters.
2. **Envelope:** 200 parameter sets, one text each. B must lie above every scored text. No z is computed, because the sets are
   not one ensemble.
3. **Candidates:** the five sets with the highest value of each statistic (R, R_nr, R_x30, R_xv; at most 20 sets) write 100
   new texts each. For each set, B must lie above all 100, and z against that set's own mean and SD must be at least 3.09.

| Label | Rule |
|---|---|
| **NOT REPRODUCED OVER HIS RANGES** | B is certified and all three parts hold for R |
| **REACHED** | B is certified and, for some candidate set, B's R is at or below the 97.5th percentile of its 100 texts; the set is named |
| **UNRESOLVED** | B is not certified |
| **QUESTIONABLE** | otherwise |

The rule is applied to R_nr, R_x30 and R_xv in the same way, for the wording only.
- **Parameter sets:** set 1 is the published herbal A set. Sets 2–100 draw each of the 17 parameters uniformly from its
  range. Sets 101–200 put each parameter at its lower or upper limit with probability 1/2. `minlen` is 1 and `maxlen` is arm
  S's constant. They are drawn once from `random.Random(826)` and saved before any text is written.
- **Degenerate texts:** a statistic is scored only if at least 1,000 pairs remain for it and both the previous word's
  penultimate unit and the next word's first unit take at least two values. Otherwise it is "not scored" for that text.
  Counts are reported. A set is a candidate only for statistics that were scored.
- **Near-copy limit:** R_nr is scored only if at most 15% of the text's certain-space pairs are near copies, for B and for
  every generated text. Above that, removing near copies and re-pairing freely creates a false positive R_nr. If B is not
  scored, "routing" is not claimed.
- **Short candidates:** for each statistic, a candidate set is judged on its scored texts if there are at least 50. Otherwise
  it is listed as "not judged". If one of that statistic's own top five is not judged, the label cannot be NOT REPRODUCED OVER
  HIS RANGES.
- **Stage 3:** PHASE_825's rule against 1,000 texts of each of the six fitted sets; the label must hold for all six. If it
  disagrees with stage 0, both labels are reported, and stage 3 speaks only for the fitted sets.
- "Routing" is used only if R, R_nr and R_x30 are all NOT REPRODUCED OVER HIS RANGES, G4 passed for R_x30, and G3 passed for
  R_nr and R_x30. "Ending" needs the same for R_xv, with G3 and G4 passed for R_xv.
- If Bio is run, pair tables are concatenated and the arms' sets are matched by rank on the fitting half.

## 7. Checks without labels
- **Line starts:** his scribe has no rule that looks at the line above, so it cannot produce C2101's avoidance. PHASE_786's
  statistic and null (paragraph-first line dropped, at least three remaining lines) are run on the envelope texts and the
  fitted sets. The envelope values are stored in stage 0, and B's is shown beside them only in stage 3. This is not evidence against copying as a class.
- **C2077's two kills** (adjacent-line copy-explainability and e-count lag 1) are run on the fitted sets. The code does not
  fix their outcome. They are descriptive here. The scripts are named before freeze B, and B and the scribe are measured on
  the same arm S text, because C2077 used another transcription and skeleton.

## 8. Gates (on scribe-written, synthetic or out-of-arm text; never B's metrics)
- **G1 code:** with herbal A settings the wrapper reproduces PHASE_825's `results/repro_main_table.txt` exactly
  (Python 3.11.4, PYTHONHASHSEED = 0). With his original loss, the wrapper's loss equals `fit.EvolutionarySearch.loss` for
  three parameter sets at the same seeds.
- **G2 recovery:** three texts from known parameter sets on arm S's layout (the published herbal A set, the set of his
  Appendix F, his published Naibbe set), one full search each. Each fitted set gets one p_fit, on the text it was fitted to,
  and p_test and p_bound on 200 fresh **test halves** from the true parameters. **Pass:** all three p_fit ≥ 0.05, and DOES
  NOT FIT at most 5% averaged over the three.
  - The NOT DISTINGUISHED rate is reported as Q1's power to accept a true scribe. If it is below 50%, the user is told
    before stage 2 that UNCLEAR is the likely result even for a true scribe.
  - Texts written continuously over the whole arm and then split are scored too, and reported.
- **G2 negative control:** his Naibbe text laid out on arm S (exemplar words 1–361, fitting text from word 1,000, test text
  from word 10,000), one full search. **Pass:** not NOT DISTINGUISHED. If it fails, Q1 can only return DOES NOT FIT or
  UNCLEAR.
- In G2 one search stands in for the six.
- **Device for G3 and G4.** Stocks are consecutive lines of ZL paragraph text, cut at line ends into chunks of at least 450
  words, from all Currier A pages and all Currier B pages outside the two arms (24 A and 14 B chunks). Each of arm S's 22
  sides gets its own chunk, drawn without replacement. Text follows PHASE_825's `device_text` rule (next word drawn from the
  chunk given the last unit, first unit and zone), with near copies at rate 0.0069. The functions are copied into this
  phase's library; `pilot825.py` is not imported.
- **G3 false alarms (Q2):** 400 device texts, K = 1,000, labelled against the reference ensemble by PHASE_825's rule. At most
  1% NOT REPRODUCED, Wilson upper limit below 3%.
- **G4 power (Q2):** PHASE_823's substitution plant on the first 200 of those texts at p = 0.04, 0.06, 0.08, 0.10, 0.13, 0.17,
  0.22, 0.28 and 0.36 (the last added before any G4 run, on the code check's advice). The equivalent size is the median, over texts, of planted minus unplanted value, separately for each
  statistic. Power is read by linear interpolation at R 0.010, R_x30 0.012 and R_xv 0.30, and must be at least 0.80. A target
  outside the grid is a failure. If R fails, Q2 stops. If R_x30 or R_xv fails, only that word is lost.
  - R_x30 will probably fail (expected power about 0.6). The bar and the plant are not changed to rescue "routing".
- **G5 cost:** the first G2 search, timed.

No gate is relaxed after its result is seen.

### 8a. Gate results (`results/stage0_826.json`; 2026-12-21)
- **G1 PASS:** 19 of 19 rows; search loss identical on three sets.
- **G3 PASS** (400 texts): NOT REPRODUCED rate for R 0.75% (Wilson 0.26–2.2%); R_nr 0.75%, R_x30 0.25%, R_xv 0%.
- **G4:** R **PASS**, power 0.82 at 0.010. R_x30 **FAIL**, power 0.44 at 0.012. R_xv **FAIL:** the plant's size never
  reached 0.30 (highest 0.25), and power was 0 at every rate.
- **Consequence:** Q2 goes ahead on R. **"Routing" and "ending" cannot be claimed in stage 0, whatever B shows.** R_x30 and R_xv
  are still reported.
- Reference ensemble thresholds: R 0.0060, R_nr 0.0075, R_x30 0.0130, R_xv 0.479.

## 9. Stages and stops

| Stage | Work | Stop |
|---|---|---|
| 0 | G1, G3, G4; envelope of 200 parameter sets. No search | Q2 has its label. Q1 continues whatever it is |
| 1 | G2 (four searches), with G5 | G2 recovery fails: Q1 stops |
| 2 | Arm S, six searches; p_fit only | All six p_fit < 0.01: DOES NOT FIT; the test half is still reported |
| 3 | Arm S test half; Q2 at the fitted sets; section 7 | — |
| 4 | Optional: swapped halves of arm S, or Bio | user's word |

**Order in stage 0:** (a) take the three constants from B's fitting half; (b) G1; (c) reference ensemble; (d) G3 and G4;
(e) **freeze A** (sections 4, 6-Q2 and 8, and the stage 0 code), committed on the user's word; (f) envelope and candidates;
(g) B's R; (h) label.

**Freeze B** covers everything for Q1. It follows G2 and is committed on the user's word before B's fitting half is measured
on his metrics. Between the freezes, Q1's rules may change only in response to G2 and only on scribe-written or control
texts. B's R is not used in Q1. Stages 1 and 2 each need the user's go-ahead for the compute.

## 10. Readings

| Outcome | Reading | Does not show |
|---|---|---|
| DOES NOT FIT B | On 18 of his metrics, with the changed loss, this scribe does not match this hand and section of B; the failing metrics are named | that copying as a class fails, or that a scribe with other edit rules would |
| NOT DISTINGUISHED FROM B | This would extend his result to one hand and section of B, at the power stated by G2. Weak support | that B was made by copying, or is meaningless |
| UNCLEAR | No reading either way | — |
| Q2 NOT REPRODUCED OVER HIS RANGES (anticipated) | B carries this dependence and the scribe does not produce it at the settings sampled from his ranges. 0 of 200 means that at most about 1.5% of settings, as sampled, would reach B (95% bound) | that a scribe with a longer memory would fail |

Exclusion wording and any registry row need the user's sign-off.

## 11. Known weaknesses
- One hand and one section. Three test sheets.
- The edit rules were designed on herbal A; a Q1 failure may come from them and not from copying.
- "30 words at hand" means something different on sheets of 1,300 to 2,260 words.
- The changed loss and the p_bound rule are untested inside a real search until G2.

## 12. Compute
Stage 0: timed at 4.7 s per reference text, 7.4 s per G3 text and 5.9 s per G4 text, so about 70
minutes for the gates at 4 Idle workers. The envelope and candidates add about 45 minutes. Each search: about 9 core-hours by the audit's timing, 11 to 36 by the draft's; G5 settles it. Ten
searches (four in stage 1, six in stage 2) are about 90 to 360 core-hours, or 1 to 4 days at 4 Idle workers. Searches
checkpoint each generation and obey the hold flags.

## 13. Not in this phase
A scribe with a longer memory. Given B's own two-unit habits, its answer would again be fixed by construction. A version
that learns them only from the exemplar is worth designing only if arm S is NOT DISTINGUISHED.
