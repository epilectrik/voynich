# PHASE_809 — lean-expert results check (after the locked run)

**Scope.** (1) Does the call in `results/locked/run809_log.txt` / `run809.json` follow PRE_REGISTRATION v2.1 §6–8?
(2) Do the numbers in `INDEX.md` (c2410178) match the result files? (3) Does the wording claim more than the
statistics carry? Nothing new was run on Currier B. Read-only checks: `git diff phase809-lock c2410178` (only INDEX,
locked results, posthoc809.py and its outputs changed; `run809.py`, `core809b.py`, `gen809.py` and
`scripts/voynich.py` unchanged since the lock), and two scratch scripts on the committed JSON files (controls, plus
B's three already-committed split-seed z values). The scratch numbers quoted in §3 are controls-only and are not
committed; if the write-up adopts any of them, add them to `posthoc809.py` and its outputs first.

Lean-expert scope: I can clear the call, the bookkeeping and the statistics. I cannot clear the readings in
"Reading" items 2–3; where they go beyond the numbers, that is flagged below as interpretation, not cleared.

---

## 1. The call — CORRECT

| Rule (pre-reg) | Locked result | OK |
|---|---|---|
| Lock before run | tag `phase809-lock` = 53e9f630 (22:46); raw results 493f0c2d (23:06); runtime 1,184 s; `guard()` requires the tag | yes |
| Library pin, skeleton (§3, audit v2 edit 5) | sha256 9d807cb42cab5ffa…; `check_inputs` asserts 80 pages, 21,610 tokens | yes |
| Primary: winsorised Pearson, raw, M 20, seed 809, R 10,000 (§4, §6) | `locked` block: variant raw, resid winsor, M 20, R 10,000 | yes |
| UNRESOLVED if any primary fit margin error ≥ 0.05 (§6, §7) | primary fit_log {fits 80}: no `nonconverged` or `err_ge_0.05` key; core809b increments these only when err ≥ 0.01 / ≥ 0.05, so all 80 fits < 0.01 (also the 2 × 80 split-seed fits) | yes |
| Transfer only on the not-detected branch; recompute if B's null sd is larger than the k ≤ 4 range | B 0.02683 < 0.02752 (the range's minimum); no recomputation; K* 4 | yes |
| SEED-UNCERTAIN if a split seed's call differs | z 1.47 (8091), 0.47 (8092), both ≤ 4.41 | yes |
| Decision z vs Z_CRIT 4.41 | z +0.677 ≤ 4.41 | yes |
| Label (§7, audit v2 edit 3) | "NOT DETECTED (bounded: k <= 4; unpowered at the B-matched k, 8 of 17 works)" | exact |
| Null-sd position vs three ranges (§6, §8) | inside the size set (0.0222–0.0292); below both other ranges | yes |
| Secondaries at R 2,000 (§8) | expanded, H-2, distant pairs, pair products all reported | yes |
| Expansion evaluability (> 8 of 80 fits ≥ 0.05 → not evaluable) | 1 of 80 ≥ 0.05 (max 0.093), 32 ≥ 0.01: evaluable; reading not applied (NOT DETECTED) | yes |

Call order in `run809.py` (UNRESOLVED fits > UNRESOLVED K* > SEED-UNCERTAIN > DETECTED / NOT DETECTED) matches §7.

---

## 2. Numbers in INDEX.md

All values below match the result files: W/null mean/null sd/z for the primary and both split seeds; per-block +0.015
(B-2) and +0.020 (S-3) (block order B-2, S-3 confirmed in run809.py); 424 pairs; 21 settings × 8 = 168 size runs;
435 coded runs (29 stretches × 15 code/k cells); K* 4; B-matched k 8–32, median 16; power 8/17; 25 audit edits
(14 + 11); null sd 0.0268 against 0.0222–0.0292 and 0.0275–0.0376; expanded W +0.0110, z +0.43, ratio 0.60, 32/80
and 1/80; H-2 −0.049 / −1.36; distant pairs n 276, +0.044 / +1.33; all eight pair-product means and both pair counts;
post hoc 44% (0.435), median +0.48; CB-S 1/29, median +4.36; CB-SR 0/29, median +4.08; "no coded run at k ≤ 8";
k 32 10–14%; registry "28 of 29 and 29 of 29".

Mismatches and imprecisions (none changes a result):
- **Date.** "RUN COMPLETE (2026-12-10)": the lock, run and write-up commits are dated 2026-12-09 (local, −0600).
- **"All 240 primary register fits converged".** 240 = the primary's 80 + 80 per split seed. "Primary" in the
  pre-registration means the seed-809 run. Write "All 240 register fits (primary and both split seeds, 80 each)".
- **"at k = 32, 10–14% are".** k = 24 also gives 10–14% (CB-S 0.138, CB-SR 0.103); k ≥ 24 pooled 12% (14 of 116).
- **Runtimes** "about 45 min" and "about 100 min" are not checkable from the committed logs (per-run seconds only).
- **Dry run "through every code path including the transfer recomputation".** The dry run executed the recomputation
  function (forced at 1.6× the panel's largest null sd, giving K* 1 / 0), not the UNRESOLVED, SEED-UNCERTAIN or
  DETECTED call branches.

---

## 3. Wording

### 3.1 What the post hoc numbers carry (controls-only checks on committed JSON)
The placement itself is arithmetically correct and holds across the three locked split seeds: CB-S at the B-matched k
has 1 of 29 runs ≤ B at every seed; CB-SR has 0, 2 and 0 (seeds 809, 8091, 8092); the size-set share at or above B
is 0.44, 0.21 and 0.51. B's margin under CB-SR is thin: the two lowest CB-SR runs are at z 0.95 and 1.00.

Three facts limit what it can be called:
1. **The B-matched k is the top edge of B's band, defined on CB-S only.** It is the smallest k at which a work's CB-S
   median page repeat rate falls to 0.020, the upper bound of B's band (0.012–0.020). The CB-SR runs at that k are not
   matched to B at all: rep 0.022–0.031 (0 of 29 inside B's band) and loc2 3.64–5.33 (0 of 29 inside 2.03–3.22). The
   CB-S runs at that k have rep in B's band in 90% of runs but loc2 in B's band in only 41%.
2. **Moving into B's band lowers the coded z.** At the smallest k where a work's CB-S rep is ≤ 0.016 (mid-band), 2 of
   23 CB-S and 3 of 23 CB-SR runs are at or below B (medians +3.31, +2.66; 2 works never get there by k 32); at
   ≤ 0.012 (bottom of band), 3 of 18 for each code (medians +2.85, +2.23; 6 works never get there). Coded z falls with
   k throughout, and k > 32 was not run.
3. **How the coded controls were built.** Each plaintext word gets k distinct B types adjacent in B's frequency order
   (`gen809.cb_synth`), so a word's spellings share no MIDDLE and scatter over both halves of the family split, the
   easiest case for a cross-half statistic. Spelling is uniform or follows B's page signature profile. There are no
   added habits, and the texts are 17 topical works in four genres and five languages. Not covered: stem codes,
   spellings linked to the word through glyph features the register model absorbs, spellings steered by registers on
   unmodelled features, homophones, k > 32, other genres, non-topical content.

So "B lies below nearly all coded runs at the top-of-band k" is defensible as a labelled post hoc placement. "Unlike
almost every coded topical text, including codes with as many spellings as B's page repeat rate implies" is not: it
generalises from two constructions to coded topical text, and from the top edge of B's band to B's repeat rate.
"Behaves like the no-message productions" states a non-exclusion as a resemblance; inside the size set is the null
outcome for anything without cross-page topical recurrence, meaningful non-topical text included.

### 3.2 REQUIRED fixes

**R1. Design, the B-matched k definition.**
- Quote: "The **B-matched k** is the spelling count at which a coded text's page repeat rate enters B's band: 8–32,
  median 16."
- Replace: "The **B-matched k** of a work is the smallest k at which its CB-S median page repeat rate falls to 0.020,
  the top of B's band (0.012–0.020): 8–32, median 16. CB-SR runs at the same k repeat more than B."

**R2. Secondaries, the S-3 pair-product sentence** (a production mechanism read from a mean with no null; internally
contradictory; at odds with Reading 3, where the sheet-order production at the tested strength gives z 10–12; B-2
runs the other way).
- Quote: "The S-3 contrast would fit writing sheet by sheet (the sheet-order boundary production), but it is small,
  was not tested and is not tested here."
- Replace: "No null was computed for these means, and they are not read. In S-3 the 33 same-leaf-or-conjugate pairs
  average +0.214 against −0.009 for the others; in B-2 the 27 such pairs average −0.006 against +0.019, the opposite
  direction."

**R3. Post hoc placement, the summary sentence.**
- Quote: "So on this statistic B behaves like the no-message productions and unlike almost every coded topical text,
  including codes with as many spellings as B's page repeat rate implies."
- Replace: "So on this statistic B's z lies inside the no-message size set and below 28 of 29 CB-S and 29 of 29 CB-SR
  coded runs at each work's B-matched k (1 and 0–2 of 29 at or below B across the three split seeds). That k is the
  top edge of B's repeat-rate band; the CB-SR runs there still repeat more than B, and at k 24–32 10–14% of coded runs
  are as low as B. Lying inside the no-message set is a non-exclusion, not a resemblance."
- If the band-middle / band-bottom figures of §3.1 are added, commit them through `posthoc809.py` first.

**R4. Post hoc placement, the rule sentence.**
- Quote: "…would have excluded the code family here…"
- Replace: "…would have excluded the two tested code constructions at that k in these 17 works…"

**R5. Reading 2, opening** (asymmetric weighting of an unregistered comparison; misdescribes the statistic as a count
of recurring vocabulary; "glyph habit" names a mechanism for what the register model removes; an absence claim from a
NOT DETECTED).
- Quote: "**The post hoc placement is the substantive observation.** B shows no recurring vocabulary across its pages
  beyond glyph habit, of the kind coded topical text shows even at 8–32 spellings per word. Pages alike in one half of
  the vocabulary are not alike in the other."
- Replace: "**Beyond the registered call, the post hoc placement (unregistered, descriptive) is where B's value carries
  information.** Page pairs alike in one half of B's MIDDLE families are not detectably alike in the other half beyond
  the fitted glyph-feature register model, the hand block and transcript-order distance (W +0.018, z +0.68; split
  seeds +1.47, +0.47; distant pairs +1.33). The tested coded controls at the top-of-band k (8–32 spellings) show this
  consistency at a level above B's in 28 of 29 and 29 of 29 runs."

**R6. Reading 2, "What this fits"** (echo-class: relates a structural measurement to what the pages are about;
asymmetric: reads a non-exclusion as a fit; factual: family weights act on word families, not glyphs).
- Quote: "**What this fits:** productions whose page-to-page variation runs through glyph-level settings (registers,
  dials, family weights), not through what the pages are about."
- Replace: "**What it does not distinguish B from:** the computational no-message productions of the size set (class
  grammar, per-page word and family weights, coinage, drift in bound order, registers at B-matched strength). Not
  being distinguished from them is not evidence that B is such a production."

**R7. Reading 2, "What it does not exclude"** (the post hoc placement's scope must carry the gaps of §3.1).
- Quote: "**What it does not exclude:** content that is not topical in this sense (lists, tables, entries that do not
  reuse vocabulary across pages); codes whose spellings share a stem (all of a unit's spellings fall in one half);
  spelling choice steered by registers on unmodelled features; letter-level ciphers."
- Replace: "…; letter- or syllable-level ciphers; homophone codes; codes with more than 32 spellings per word; codes
  whose spellings carry the word in glyph features the register model absorbs; genres and languages outside the 17
  works."

**R8. Reading 3, the code rival** ("register-steered" reads as covering the uncovered class; the update rests partly on
an unregistered comparison).
- Quote: "The topical-text-under-a-code rival with random or register-steered spellings loses support it might have
  had."
- Replace: "By the locked rule, topical text under a code is excluded only up to four random or B-profile-steered
  spellings per word. At the spelling counts matched to the top of B's repeat-rate band the locked test excludes
  nothing; post hoc, B lies below nearly all coded runs there, which counts against those two constructions but is
  unregistered and cannot now be tested blind on this statistic family."

**R9. Reading 3, the improvisation rival** (no human improvisation was in the panel, §10).
- Quote: "The improvisation rival is not confirmed: it simply produces this pattern, as do several other no-message
  productions."
- Replace: "The improvisation rival is not confirmed: the computational no-message productions of the size set give z
  values like B's, but no human improvisation was tested (§10 of the pre-registration), and not being distinguished
  from a production is not evidence of generation."

**R10. Registry row** (audit v2 edit 3 requires the full label; the scope, the post hoc label and the seed range are
missing).
- Quote: "Cross-half page-pair association beyond a glyph-register model is NOT DETECTED in Currier B (z +0.68 against
  a calibrated 4.41). Bounded exclusion: topical word codes with up to 4 random B-like spellings per word. Post hoc: B
  lies below 28 of 29 and 29 of 29 coded runs at the B-matched k."
- Replace (Tier 2 is right for the measurement and the locked call; the post hoc clause stays descriptive): "Cross-half
  page-pair association beyond a glyph-feature register model (fitted per MIDDLE-family half; hand blocks B-2, S-3;
  one dummy per transcript-order distance) in Currier B: NOT DETECTED (bounded: k ≤ 4; unpowered at the B-matched k,
  8 of 17 works). W +0.018, z +0.68 against a size-calibrated 4.41 (split seeds +1.47, +0.47). Excluded: topical text
  written as a word code with up to 4 random or B-page-profile-steered B-like spellings per word (herbal, recipe,
  regimen and treatise works in Latin, German, English, French and Spanish; assumes topical content). Not excluded:
  codes at the spelling counts matching B's page repeat rate (8–32; detected in about half the works), stem codes,
  spellings steered by registers on unmodelled features, homophone codes, letter- or syllable-level ciphers,
  non-topical content, meaningless text. Post hoc (descriptive, unregistered; B unblinded for this statistic family):
  B's z lies inside the 168 no-message size-set runs (44% at or above it) and below 28 of 29 CB-S and 29 of 29 CB-SR
  coded runs at each work's B-matched k (the smallest k at which CB-S page repeat rate reaches the top of B's band)."

**R11. STATUS_BRIEF proposal** (CB-SR, steered by B's page profile, is covered, so "register-steered spellings … open"
is wrong; moving the whole class to "tested" hides that k 8–32 is not excluded; the post hoc wording generalises).
- Quote: "move 'word-level codebooks with two or more spellings per word' from untested to 'tested (PHASE_809):
  bounded exclusion k ≤ 4; post hoc placement unlike coded topical text at B-matched k; stem codes, register-steered
  spellings and non-topical content open.'"
- Replace: "In §4 'Untested', change 'word-level codebooks with two or more spellings per word' to 'word-level
  codebooks with more than four spellings per word'. Add under rivals tested: 'Topical text under a word code with up
  to four random or page-profile-steered spellings per word: excluded on cross-half page-pair association (PHASE_809,
  C####; bounded, unpowered at the B-matched k, 8 of 17 works). At the spelling counts matching B's page repeat rate
  the locked test excludes nothing; post hoc (descriptive) B lies below 28 of 29 and 29 of 29 coded runs there. Open:
  more spellings, stem codes, spellings steered by registers on unmodelled features, homophone codes, non-topical
  content.'"

### 3.3 Optional notes
- **Expansion sentence.** "computed only to show the code path" is inaccurate (it is a pre-registered secondary).
  Suggest: "reported as pre-registered; it lies outside the coded range (0.66–1.09), but at LEAN z +0.68 it is a ratio
  of two noise-level excesses and is not read (the reading applies only to a DETECTED)."
- **Locked reading.** Restore the pre-registered "(8–32 per word in these texts)" after "B's page repeat rate".
- **Reading 1.** "far more than B": CB-S at k 4 has rep 0.027–0.056 against B's upper bound 0.020 (1.4–2.8×); give the
  numbers.
- **Reading 3, boundary sentence.** "They did not appear" → "B's z is far below theirs (9.6–13.5 per run)", and name
  the tested strengths (MOOD R 3 κ 1; AR-T κ 0.25 ρ 0.9, quire-shuffled and sheet order).
- **Question.** "Repeat statistics are blind to it (C2092)" → "mostly blind", as in C2092 and STATUS_BRIEF §4.
- **The one coded run at or below B** at the B-matched k is CB-S k 32, brunschwig_1500_herbal stretch 1 (z −2.05).
- **Differential flag.** R5–R9 concern interpretation, not arithmetic. The numbers support "B lies low against these
  coded controls". They do not, by themselves, support what that implies about content or production. Per CLAUDE.md
  that step needs an external test or the human.
