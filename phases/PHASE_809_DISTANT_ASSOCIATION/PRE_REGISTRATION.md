# PHASE_809 — Recurring word association across pages: content under a multi-spelling code, or habit?

**Status: DRAFT v1 (not locked).** No statistic of this phase has been computed on Currier B. B has supplied only its
skeleton (pages, line lengths, uncertain-token blockers), its page blocks (section, Davis hand, quire), global
marginals (token and glyph-unit counts, the PHASE_804 class-Markov tables) and, for the REG-B and CB-SR controls, its
page × signature-cell composition (the table the signature null of pilot v2 preserves). Pilots v1–v4 ran on
controls only (§9).

## 1. Question
The two strongest rivals still standing for Currier B (STATUS_BRIEF §4 "untested"; RESEARCH_AGENDA Tier A2) are:
- **H_C, content under a code:** real text whose units (words, or stems) are each written with one of several
  spellings. Repeat statistics go blind to this at two or more spellings per word (C2092, PHASE_768, PHASE_774).
- **H_I, practised improvisation:** forms produced by writing habits (glyph-level rules, page and line settings,
  drift, priming, coinage) with no message.

**The discriminator.** Real text is *about* something, and its subject matter recurs. A word (any of its spellings)
comes back wherever its topic comes back, together with the other words of that topic, on pages far apart. Spelling
variation thins this signal per pair of forms but does not remove it, because it lives in which *units* share pages,
not in which strings repeat. Habit acts on *glyph features* (which letters, endings, lengths, e-runs a page prefers),
on time (drift) and on recently written forms (priming, near-variants). The test asks whether B's pages share
*word identities* across unrelated forms beyond what glyph-level page settings, scribal hand and distance explain.

## 2. What each rival predicts
| Production | Identity-level association beyond glyph registers, hand, distance |
|---|---|
| H_C: topical text under a word code with k spellings (B-like forms) | present; power falls with k (pilot §9) |
| H_I: class grammar, per-page word or family weights, local respelling, coinage | absent (pilot) |
| H_I: page registers on glyph features | absorbed by the register model to the extent its features cover the register (§9: leak for strong registers on unmodelled features) |
| H_I: recurring "moods" over unrelated word families (steelman) | present: indistinguishable from topics at the page-pair level |
| H_I: word-level drift over production time with pages out of production order | present: indistinguishable unless page order is known |

So the test is **asymmetric**. A clear absence (with certified power) excludes topical text under codes up to K*
spellings per word; a presence leaves H_C, recurring word-group moods and disordered drift, which make further
predictions (§7, secondaries).

## 3. Data and units
- Currier B, H track, P placements, uncertain tokens left out (the PHASE_757 skeleton: 80 pages, 21,610 tokens).
  Page order = transcript order. Today's library (v7.50 line-order fix) for MIDDLE family keys.
- **Blocks:** (section, Davis hand) groups with ≥ 10 pages: B-2 (19 pages, quire M), H-2 (20, quires D–G), S-3 (23,
  quire T; the one page marked "2, 3" goes to hand 3). Smaller blocks (C-2 5, H-3 6, H-5 6) are left out: the register
  model leaves them no residual degrees of freedom. All pairs of pages within a block are analysed (614 pairs).
- **Family key** (for the vocabulary split): the library MIDDLE with e-runs collapsed; the e-collapsed word if no
  MIDDLE. All types of a family fall in the same half, so habits acting on a family cannot appear in both halves.
- **Analysed types:** block count ≥ 2 and outside the corpus's 50 most frequent types. The register model is fitted
  on all of a block's tokens.

## 4. Primary statistic (V5)
Per block:
1. Counts N (pages × all types of the block).
2. **Register model** fitted by iterative proportional fitting: log E[N_pt] = a_p + b_t + Σ_f g_{p, f(t)}, where f
   runs over glyph-feature partitions of the types: first, second, last and second-last glyph unit (13 commonest
   levels + other), e-class (0/1/2+), gallows class (k/t/pf/none), bench (ch/sh/both/none), length in units (2..7+),
   longest minim run, and presence of each of o, a, d, l, r, s, y, q, k, t, ch, sh, e. [Planned before lock, §8:
   add presence of the 20 commonest within-token glyph bigrams.] The fit reproduces every page's count in every level
   of every partition, and every type's block total.
3. Pearson residuals r_pt = (N_pt − E_pt)/√E_pt.
4. For each of M = 50 random family splits into halves V1/V2 (analysed types only): S1_pq = Σ_{t∈V1} r_pt r_qt and
   S2_pq likewise, for every page pair; least-squares removal of an intercept, page main effects and distance bins
   (|Δ| = 1, 2, 3–4; ≥ 5 reference).
5. SVC = correlation of the S1 and S2 residuals over the pairs of all three blocks, averaged over the M splits.

**Null:** parametric bootstrap from the fitted register model: each page redrawn as a multinomial of its size from its
row of E, the register model refitted, SVC recomputed. R = 2,000 for B. p = (1 + #{null ≥ obs})/(1 + R), one-sided.

## 5. Calibration panel (controls only; all poured into B's skeleton, the same blocks)
**H_C (power).** PHASE_800 works of the HERBAL, RECIPE, REGIMEN and TREATISE genres (cleaned texts outside the repo),
a contiguous stretch of 21,610 tokens each, three stretches per work, encoded in B-like forms:
- CB-S(k): k distinct spellings per word type (B's types by frequency rank, then new strings from a glyph-unit
  trigram model of B's type list); each occurrence takes one at random.
- CB-SR(k): CB-S with the spelling choice following B's own page register (P_B(signature | page)).
- CB-D(k): word#spelling units mapped many-to-one onto B's token types reproducing B's token frequency profile
  (homonymy; a stress test, since a usable code would avoid homonyms).
- k ∈ {1, 2, 4, 8, 16}.

**H_I (size).** PHASE_804/805 class-Markov family fitted to B's global tables: G0; G1 (κ 0.25, 1); G2 (κ 0.25, 1); G3
(λ 0.15); COIN (PHASE_805's closest setting); REG-B (M1 reweighted by B's page × signature profile); REG and REGX
(recurring random registers on modelled and unmodelled features) at strengths up to B's measured register strength
(§8); AR-T bound-order drift at strengths up to the bound in §8. Ten seeds per setting.

**Boundary productions (reported, not certifying):** MOOD (recurring moods over MIDDLE families), AR-T/AR-F with
pages shuffled within quires, registers stronger than B's.

## 6. Certification (before the lock, on controls)
- **Size:** pooled over the size set, rejection at α = 0.01 ≤ 0.02, and no setting with mean z > 1.0 or rejection
  rate > 0.10 over its seeds.
- **Power:** K*(code) = the largest k at which ≥ 80% of that code's runs (works × stretches) reject at α = 0.01.
  Reported for CB-S, CB-SR and CB-D separately. The exclusion scope on a NOT DETECTED is CB-SR's K* (the code with B's
  registers); if CB-SR's K* < 2 there is no exclusion and the phase reports only.
- **Transfer:** B's bootstrap null mean and sd must lie inside the range of the calibration corpora's (the PHASE_774
  M-arm failure). If not, the primary is UNRESOLVED.
- **Seed band:** if B's p lies within ±0.003 of 0.01, rerun at R = 10,000; if still within ±0.001, SEED-UNCERTAIN.

## 7. Decision rule on B
- **DETECTED:** p < 0.01. Reading: B's pages share word identities across unrelated forms beyond glyph registers, hand
  and distance, as coded topical text does; among the no-message productions only recurring word-group moods or
  word-level drift with disordered pages produce this. This is an echo-class statement about content: no tier above
  the measurement without the human's sign-off.
- **NOT DETECTED:** p ≥ 0.01 with transfer and certification passed. Reading: topical text under a word code with ≤ K*
  spellings per word, in B-like forms with B's registers, is excluded (in the tested genres). Not excluded: codes
  with more spellings, letter- or syllable-level ciphers, non-topical content (lists, tables, labels), meaningless
  text.
- **UNRESOLVED:** transfer fails, or certification fails at B's register strength.

**Secondaries (no verdict):** per-block z; residual local excess (|Δ| = 1 vs ≥ 5) as the drift diagnostic; SVC
without the bigram partitions; family key from glyph units (first and last unit removed) instead of the library
MIDDLE; top-100 exclusion; plain within-block permutation null on the same residual statistic.

## 8. Planned before the lock
1. Add bigram-presence partitions; re-check the REGX leak with registers on features outside the extended model.
2. **Register strength** (a composition measure, not the association statistic): per block and partition, Pearson
   χ²/df of the page × level table; mean of log over partitions and blocks. Computed for B and for every generator
   setting; the size set contains the REG/REGX settings with strength ≤ B's.
3. **Drift bound:** AR-T settings in bound order up to the strength at which the residual local excess (|Δ| = 1 vs
   ≥ 5) exceeds 3 times its null sd in the generator. (Stronger drift would announce itself in the secondary.)
4. Full calibration (§5) with R = 200 per control run, then the lean-expert lock audit.

## 9. Design history (controls only)
| Pilot | Change | Finding |
|---|---|---|
| v1 | plain SVC, type split, plain permutation null | real texts z 9–19 plain, 2–13 at 16 spellings (all pairs); per-page family weights (G2) and drift fire |
| v2 | family split; signature-preserving null; distance bins | G2 absorbed; registers on signature features partly (z 3–5), on other features not (z 14–16); disordered drift z 7–12; MOOD z 6–12; CB-S k=16 z 1.5–7.2; CB-D k=16 undetected |
| v3 | pair covariates for glyph-profile similarity | registers reduced but leak (z ≈ 5): covariates measured with noise |
| v4 | register model by IPF, parametric bootstrap (V5); 6 works, 1 stretch each, R = 100 | see below |

Pilot v4 (V5, one seed per setting, z against the bootstrap null; α = 0.01 one-sided ≈ z > 2.33):

| Control | z |
|---|---|
| G0 / COIN / REG-B | −1.17 / −0.58 / +0.94 |
| G2 κ 0.25 (per-page family weights, strong) | +2.07 |
| REG R 3 κ 0.5 / R 5 κ 0.25 (signature features) | +2.50 / −0.98 |
| REGX R 3 κ 0.5 / R 5 κ 0.25 (ch, sh, length, a, 'ol') | +2.61 / +8.62 |
| AR-T bound order κ 1 ρ 0.7 / κ 0.25 ρ 0.9 | +1.48 / +4.54 |
| AR-T / AR-F, pages shuffled within quires | +14.42 / +10.34 |
| MOOD R 3 κ 1 | +13.64 |
| CB-S k = 1 / 4 / 16 | 6.8–12.0 / 3.5–7.1 / 2.1–6.4 (detected 6/6, 6/6, 3/6) |
| CB-SR k = 4 / 16 | 3.7–6.3 / 1.2–3.8 (6/6, 5/6) |
| CB-RX k = 4 / 16 (strong random registers on unmodelled features steer the spelling) | 6.3–11.9 / −1.0–0.9 (6/6, 0/6) |
| CB-D k = 4 | 0.2–5.4 (4/6) |

Scripts: `scripts/pilot809.py`, `pilot809b.py`, `pilot809c.py`, `pilot809d.py`, `core809.py`, `gen809.py`. Results:
`results/pilot/`.

## 10. Scope and limits
- The H_I panel is computational. No book-length human improvisation exists in usable form: the Gaskell–Bowern
  samples are short, and the Codex Seraphinianus transliteration has about 18% character error, which destroys word
  identity.
- Real-text controls are 16th-century and earlier works in Latin, German, English, French and Spanish; content of the
  manuscript's kind is assumed to be topical like them.
- The test is blind to letter-level ciphers (a unit per token below the word carries little topic).
