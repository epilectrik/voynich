# PHASE_825 — results check

**Verdict: ACCEPT WITH EDITS** (0 BLOCKING, 6 IMPORTANT, 8 MINOR). The pre-registered label NOT REPRODUCED is correct
under the frozen rule and reproduces. The edits concern what may be said about it: neither "ending" nor "routing" is
licensed by the frozen wording rules, and the A1 dependence must be stated beside the label.

**Reviewer:** a general-purpose agent working under lean rules (constraints, statistics and frozen text only; no
interpretive layer). It is **not the lean-expert**. A lean-expert was asked first but could not read files, so no
lean-expert results check exists. This is a same-model review: it clears rigor, nulls, denominators, tier and wording
only. Exclusion wording and any registry row need the user's sign-off. 2026-12-21.

## 0. What was recomputed and what was taken from files
**Recomputed here** (scratch scripts outside the repository; one process, Idle, PYTHONHASHSEED = 0):
- sha256 of the 19 frozen files, and their git state against commit 01728bfd;
- from `gen.jsonl`: every label and its mean, SD, max, min, z, p_MC, threshold and certification share, for the 11
  variants and R_xv; the NOT ROBUST and below-power flags; both jackknife SDs; both equation-10 z values;
- ensemble shape, placement after rescaling, and covariate checks (sections 4 and 5);
- **R by an independent implementation** (own pair table, strata, entropy and permutation; it shares only
  `g825.herbal_material()` and his text parser) on the manuscript (primary, x30, all pairs) and on generated text 0.
  Text 0 was regenerated for this one check, and its hash equals the cached one. The ensemble was not regenerated.

**Taken from the files, not recomputed:** the manuscript's R_nr, R_len3, his-units, leaf, bifolio, fine-bin, half and
R_xv values; the jackknife replicates; generated texts 1–999; all pilot figures.

**Not done:** no new junction statistic was computed on the manuscript beyond re-measuring registered ones.

## 1. The figures and the run
**All recomputed figures match `run825.json`: 0 mismatches at 1e-12.**

| Variant | Label | R_ms | p_ms | gen mean | gen SD | gen max | z | generated ≥ R_ms | p_MC | threshold |
|---|---|---|---|---|---|---|---|---|---|---|
| **primary** (5,487 pairs) | **NOT REPRODUCED** | 0.0104 | 0.001 | 0.00001 | 0.0025 | 0.0076 | 4.15 | 0 | 0.002 | 0.0077 |
| R_nr (5,098) | NOT REPRODUCED | 0.0116 | 0.001 | 0.0001 | 0.0025 | 0.0080 | 4.53 | 0 | 0.002 | 0.0080 |
| R_x30 (2,658) | UNRESOLVED | 0.0079 | 0.019 | −0.0001 | 0.0035 | 0.0113 | 2.28 | 18 | 0.038 | 0.0113 |
| all pairs (6,482) | NOT REPRODUCED | 0.0134 | 0.001 | 0.0001 | 0.0023 | 0.0077 | 5.85 | 0 | 0.002 | 0.0077 |
| R_len3 (4,748) | QUESTIONABLE | 0.0100 | 0.001 | 0.0000 | 0.0026 | 0.0105 | 3.80 | 1 | 0.004 | 0.0105 |
| his units | NOT REPRODUCED | 0.0110 | 0.001 | 0.0000 | 0.0026 | 0.0081 | 4.21 | 0 | 0.002 | 0.0081 |
| fine bins | NOT REPRODUCED | 0.0091 | 0.001 | 0.0000 | 0.0020 | 0.0075 | 4.57 | 0 | 0.002 | 0.0075 |
| leaf (leaks) | NOT REPRODUCED | 0.0118 | 0.001 | 0.0001 | 0.0030 | 0.0093 | 3.87 | 0 | 0.002 | 0.0094 |
| bifolio (leaks) | NOT REPRODUCED | 0.0140 | 0.001 | 0.0001 | 0.0035 | 0.0120 | 3.99 | 0 | 0.002 | 0.0120 |
| test half (2,733) | UNRESOLVED | 0.0094 | 0.019 | 0.0003 | 0.0042 | 0.0117 | 2.17 | 10 | 0.022 | 0.0133 |
| fitting half (2,754) | QUESTIONABLE | 0.0101 | 0.009 | −0.0002 | 0.0040 | 0.0149 | 2.60 | 3 | 0.008 | 0.0149 |
| R_xv | QUESTIONABLE | 0.1315 | 0.001 | 0.0017 | 0.0422 | 0.1526 | 3.08 | 2 | 0.006 | 0.1526 |

- **Independent R.** Manuscript primary 0.0103 (null SD 0.0026, p 0.001), x30 0.0079 (p 0.026), all pairs 0.0134.
  Generated text 0: 0.0016, against 0.0016 cached. The differences are Monte Carlo error of the null mean.
- **Freeze.** All 19 hashes match. The 15 files held in commit 01728bfd are unchanged since it. The other four (his zip,
  code, transcription and parameters) are git-ignored, so the hash alone fixes them (M1).
- **Run.** The log shows one start, no cached texts and all four stages in order. The commit is at 18:29:57 and the run
  starts at 18:30:04. The cache holds 1,000 unique indices, 1,000 unique texts, one K and the right freeze tag.
- **Rule.** `label()` (`run825.py` 272–292) and `places_differently()` (298–305) implement section 6 as written.
- **Same measurement on both sides: yes.** One function, `measure()` (168–193), scores both, with the same slot mask,
  page-side blocks, line types, full-line zones and unit mapping. Identical layout and pair counts are asserted.
- **K (1,000 against 200).** It changes only the Monte Carlo error of the null mean. That inflates sd_g by about 0.25%,
  which is slightly conservative.
- **No code fault affecting the result was found, and no undisclosed deviation from the decision rule.**

## 2. Qualifiers
**NOT ROBUST: correctly not triggered.** Section 6 (lines 158–162): "A variant whose label differs only because it loses
certification or the 3.09 bar on its smaller or sparser pair set … is reported as 'below power', with its pair count,
singleton share, R_ms and z_gen, and does not trigger NOT ROBUST." R_x30 has p_MC 0.038, under the 0.05 trigger.
- This is not a wide margin. 18 generated texts reach R_x30 and 25 would have triggered NOT ROBUST. The Monte Carlo 95%
  interval on the two-sided p is about 0.021–0.057.

**"Routing": not licensed.** Section 8 (line 274): "'routing' only if R_nr and R_x30 agree (E5)".
- R_nr agrees. R_x30 is UNRESOLVED and does not.
- "Agree" is not defined in v1. The edit it cites is explicit: "requires the same label on R_nr and R_x30"
  (`lean_design_audit.md`, edit 5).
- The confirmation pass (B2) relaxed the NOT ROBUST trigger, the R_xv sentence and the fine-bin reading. It left this
  condition alone. For R_xv, the parallel case, "below power" means the word is **not claimed**.
- The two rules do different jobs: section 6 decides the label, section 8 decides the word. Reading "below power" as
  agreement would loosen a wording rule after the result.
- **Supported wording:** "'routing' not claimed: R_x30 below power (2,658 pairs, singleton share 0.77, R 0.0079,
  z 2.28, p_ms 0.019)". This does not say that frequent pairs carry R.
- **What R_x30 can show.** An undiminished R of 0.0104 would give z of about 3.0 there, with roughly a 40% chance of
  clearing the 0.0113 threshold. The variant could not settle the matter either way.

**"Ending": not licensed.** R_xv is QUESTIONABLE (z 3.08 against 3.09, and 2 generated texts above). Section 6 gives the
wording: "'ending' not claimed: R_xv below power". The near miss on z must not be argued up: the maximum fails too.

**Leaf and bifolio.** Descriptive only. Bifolio blocks gave a false NOT REPRODUCED on 54% of routing-free devices, and
leaf blocks on 6.5%. They add no support.

**Fine bins.** Places the same way, so the shortfall is not read as positional composition at that resolution.

**R_len3 and his units.** Reported, not decision-bearing. R_len3 is QUESTIONABLE because one generated text exceeds it.

**Halves.** Neither half alone reaches NOT REPRODUCED. The point estimates agree (0.0094 and 0.0101). His own test
layout, the held-out half, is UNRESOLVED. The label needs both halves pooled, as pre-registered.

**His equation 10.** "Questionable" on both halves (z −2.71) and "match" on his test half (z −1.40). It is conservative
because it counts the sampling error twice. It still means that **his own yardstick does not reject his model on R**.

## 3. Amendment A1
- **The label was not callable under the original gate.** P1 failed as coded (`P1_pass` false: power 0.78 at 0.0096).
  With leaf blocks leaking, section 7 stops the phase at calibration. Only the later interpolated reading (0.802)
  passes, and the A-only devices give 0.75. The run exists because of A1.
- **A1 does not raise the false-positive risk of this label.** The rule and thresholds did not change. NOT REPRODUCED
  requires p_ms < 0.01 against the manuscript's own null, and the devices gave 0 false calls in 200 on each device
  type at the primary block (1 in 200 at the higher near-copy rate). The decision came before any decisive value.
- **What low power does affect is the size estimate.** R_ms (0.0104) is below the working MDE (0.012) and above the
  realized threshold (0.0077). Results that pass a test near its power limit tend to overstate the effect. Quote R with
  its jackknife SD (0.0029), not as a precise size.
- **Required disclosure:** "The pre-registered power gate failed in the pilot (0.78 against 0.80) and would have stopped
  the phase; the user relaxed it before any decisive value was computed (A1). The decision rule was unchanged."

## 4. Reporting p_MC and z
- **p_MC.** The code is two-sided with add-one (`run825.py` 276–278), so its smallest possible value is 2/1,001 = 0.002.
  The primary sits on that floor. Report "0 of 1,000 generated texts reach R_ms; two-sided p_MC = 0.002, the smallest
  attainable". The 95% upper bound on the exceedance rate is 0.3%.
- **p_ms.** Also at its floor (1/1,001).
- **z.** Report 4.15 as a distance in ensemble SDs. Do not turn it into a normal tail probability: 1,000 draws say
  nothing about the tail beyond about 3 SD.
- **Shape.** Close to normal: skew 0.12, excess kurtosis 0.02, Shapiro–Wilk p 0.25. The largest draw is at 3.05 SD. The
  mean is 0.2 standard errors from zero.
- **Exposed seeds.** Dropping texts 0–99, whose test halves repeat the reproduction's, gives z 4.12 and the same max.

## 5. Other explanations of the gap
**Addressed by existing outputs**

| Explanation | Evidence |
|---|---|
| Sparsity or finite-sample bias | R subtracts each text's own null mean. Singleton share is 0.588 against a generated mean of 0.609, and R does not track it (r 0.01). The 230 generated texts within 0.01 of the manuscript's share have max 0.0074. |
| Different null spread | R divided by its own null SD: 3.86 against a generated max of 3.39. |
| Different first-unit entropy | H(F1 given L1) is 3.27 against 3.20, inside the generated range. Normalised R is 0.0032 against a max of 0.0024. |
| Near copies | The manuscript has more (7.1% against 5.4%), but R_nr is higher, not lower. |
| Unit mismatch | His units give the same label. |
| Uncertain spaces and drawing breaks | Masked from the primary. |
| Page composition | Blocks are page sides, where the routing-free device passed. |
| Coarse line position | Fine bins place the same way. |
| One bifolio | Every delete-one value lies in 0.0094–0.0115. |
| First-order junction coupling | Conditioned out: the last unit is fixed in the strata. |

A regression of generated R on singleton share, first-unit entropy, near share and null SD explains 0.2% of its
variance; the adjusted z is 4.14.

**Partly addressed**
- **Vocabulary and word length.** His table matches hapax share (0.266, 0.265) and mean length (3.64, 3.71). The masked
  pairs hold 2,283 word types in the manuscript and 2,194 in generated text 0. That is one text: type counts were not
  stored for the ensemble.

**Open**
1. **Recurring word pairs.** R includes word-pair memory (PHASE_823 INDEX). R_x30 and R_xv are the controls for it, and
   both are below power. This is the main open alternative, and it is why neither word is licensed.
2. **Another property of word t.** The strata do not fix t's length or whole form. R shows dependence on something that
   goes with the penultimate unit, not that this unit is what matters.
3. **Drift within a page side.** The strata fix the page, not the place on it, and the pilot device has no within-page
   drift.
4. **Parameters.** One published set was run. His other searches and a refit with R as a target are untested.
5. **Python version.** The texts are not shown to be identical to his (pre-registration section 4).

## 6. Findings
### BLOCKING
None.

### IMPORTANT
- **I1. "Routing" must not appear in the reading** (`PRE_REGISTRATION.md` 274; `INDEX.md` 7–8). INDEX records R_x30 as
  below power but not the consequence. Add "'routing' not claimed: R_x30 below power". "Ending routing" may stay only as
  the phase title and the name of PHASE_823's statistic; in results say "R".
- **I2. State A1 beside the label** (`INDEX.md` 6–12), with the wording in section 3.
- **I3. The outcome was largely fixed by construction.** Section 8's preamble (268–270) must go with the reading: the
  generator sees word t only through its last glyph, so its R near 0 was expected, and the result rests mainly on the
  manuscript's R being certified. NOT REPRODUCED was the anticipated outcome.
- **I4. Report the results that do not favour the label:** test half UNRESOLVED, fitting half QUESTIONABLE, R_len3
  QUESTIONABLE, his equation 10 "questionable" and "match". INDEX omits the fitting half, R_len3 and his units.
- **I5. Mark leaf and bifolio as leaking** (`INDEX.md` 8–9). They now read as support. Give the device false-call rates
  or drop them from the status line.
- **I6. Name recurring word pairs as the main open alternative** (section 5, open item 1).

### MINOR
- **M1.** His four external files are git-ignored (`.gitignore` 126). Say that the hashes and the Zenodo DOI fix them.
- **M2.** "The text it was fitted to" (`INDEX.md` 16; `PRE_REGISTRATION.md` 13) is loose. The parameters were fitted on
  the 11 fitting-half bifolia; 12 of the 23 scored are held out. R is outside the fit on both.
- **M3.** Give p_MC as the attainable floor (section 4).
- **M4.** Give the R_x30 trigger margin (18 texts, 25 needed).
- **M5.** Give R_ms with its jackknife SD, and note that it is below the working MDE.
- **M6.** The manuscript stage took 728 s; section 10 (296–297) says under a minute. No effect on results.
- **M7.** Vocabulary size was not stored per generated text. Store it in any follow-up.
- **M8.** `INDEX.md` 10 awaits a "lean-expert results check". Name this check as what it is.

## 7. Proposed reading (for the user's sign-off; not registered)
> **NOT REPRODUCED (anticipated).** On herbal Currier A (Scribe 1; 23 bifolia, 5,487 certain-space pairs), the first
> unit of a word depends on the preceding word beyond that word's last unit, and Markelov's (2026) published scribe, run
> with its published parameters on the same layout, does not produce this. R is 0.0104 bits (jackknife SD 0.0029,
> p 0.001); the 1,000 generated texts average 0.0000 (SD 0.0025, max 0.0076) and none reaches it (z 4.15; p_MC 0.002,
> the smallest attainable). The generator sees the preceding word only through its last glyph, so this was expected.
> "Routing" and "ending" are not claimed: R_x30 and R_xv are below power, so recurring word pairs are not ruled out.
> Neither half alone reaches the label, and his own equation 10 gives "questionable" on both halves and "match" on his
> test half. The pre-registered power gate failed in the pilot and was relaxed before any decisive value was computed.

**Must not be claimed:**
- that copying, or self-copying as a class, is excluded, or that a scribe with a longer habit memory would fail;
- that his model fails his own test, or that his 19-metric result is overturned;
- anything about other parameter sets, or a refit that includes R;
- that the penultimate unit is the cause, or that the dependence is "ending routing";
- anything about meaning (human gibberish also shows R: PHASE_823 R6, descriptive);
- anything about Currier B, C2077 or the Tier-0 sentence.

**Registry.** A phase record is enough. If the user wants a row, it should be a Tier 2 measurement about this generator
as configured, with the reading's limits in the row and no exclusion of a class. That A has last-unit to first-unit
coupling is already C2106 and C2107; the addition here is dependence beyond the last unit on herbal A, and this
generator's lack of it.

**Most useful follow-up:** a word-pair control with enough power. Existing data cannot supply it at this size.
