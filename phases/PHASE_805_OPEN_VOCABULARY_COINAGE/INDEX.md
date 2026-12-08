# PHASE_805 — Open-vocabulary coinage as a production of Currier B's page-level rare-word profile

**Bookkeeping:** COMPLETE (v7.49, 2026-12-07). No constraint row (exploratory). The status lines below are as recorded at the run.

**Status:** EXPLORATORY. The reading rule (PLAN.md) was committed and tagged `phase805-lock` (0a9b68d9) before any
generator was run. Not externally reviewed. Phase record only; no constraint; no bookkeeping.

**Question.** PHASE_804 excluded closed-vocabulary productions, and its binding failure was the page-private share.
Does a production that coins new forms by one-glyph edits reach B's band on PHASE_801's five page-level statistics?

**Generators** (`scripts/gen805.py`).
- **Backbone.** PHASE_804's M1 class Markov on B's P skeleton (80 folios, 21,610 tokens). Drift is none, word drift
  (G1, κ = 1) or MIDDLE-family drift (G2, κ = 1).
- **Coinage.** At a slot where the backbone emits a word outside the 480 grammar types (30.4% of B's tokens), with
  probability μ ∈ {0.15, 0.3, 0.45} the word is replaced by one glyph-unit edit of a source word.
- **Source.**
  - **self:** the backbone's own draw for the slot.
  - **page(ρ):** a rare word from earlier on the same folio. With probability ρ ∈ {0, 0.2, 0.5} it is one of the
    previous 5 tokens.
- 36 settings, two seeds each. Scoring, half-samples and B's band are PHASE_804's (`gen804.score`, imported).

## Result
Medians of 200 half-samples. \* = inside B's band; the last column is the number of statistics matched.

| setting | priv | rep | loc2 | near | close | |
|---|---|---|---|---|---|---|
| **B band** | **0.174–0.206** | **0.012–0.020** | **2.03–3.22** | **1.55–1.72** | **1.32–1.66** | |
| G0 (M1, no coinage) | 0.122 | 0.013 * | 1.00 | 1.19 | 1.14 | 1 |
| none, μ 0.3, self | 0.186 * | 0.006 | 0.92 | 1.21 | 0.99 | 1 |
| none, μ 0.3, page ρ 0 | 0.188 * | 0.012 * | 1.82 | 2.89 | 1.45 * | 3 |
| none, μ 0.15, page ρ 0 | 0.156 | 0.011 | 1.26 | 2.06 | 1.38 * | 1 |
| word, μ 0.3, self | 0.186 * | 0.013 * | 1.91 | 1.24 | 1.07 | 2 |
| **word, μ 0.3, page ρ 0** | 0.190 * | 0.017 * | 2.57 * | **3.01** | 1.47 * | **4** |
| word, μ 0.3, page ρ 0.2 | 0.185 * | 0.014 * | 2.13 * | 2.95 | 3.39 | 3 |
| family, μ 0.3, self | 0.187 * | 0.013 * | 1.88 | 1.30 | 1.02 | 2 |
| **family, μ 0.3, page ρ 0** | 0.187 * | 0.018 * | 2.76 * | **3.04** | 1.58 * | **4** |
| family, μ 0.45, page ρ 0 | 0.217 | 0.023 | 4.34 | 3.84 | 1.62 * | 1 |

All 36 settings, with full-corpus values, are in `results/log_gen805.txt`.

### Reproduction
**No setting reproduces B's profile, so no confirmation run was made.**
- No setting matches near.
- Two settings match the other four statistics: word or family drift at κ = 1, μ = 0.3, page source with no local
  preference. Both fail only on near (3.01 and 3.04 against 1.55–1.72, 7.6–7.8 band widths).
- The closest settings by summed distance are self-source settings (family μ 0.3, 2.48; word μ 0.3, 2.62). Their
  binding statistic is also near, which sits below the band. close and loc2 are also short.

### Each statistic
- **priv: open vocabulary is enough.**
  - At μ = 0.3, 8.9–9.3% of tokens are coined and priv is in band in all 12 drift × source combinations.
  - μ = 0.15 is below the band (0.153–0.160) and μ = 0.45 is above it (0.212–0.219).
  - 13–18% of coined forms happen to equal an existing B type.
- **rep: coinage dilutes it, as expected.**
  - Self-source coinage without drift falls below the band (0.006 at μ = 0.3).
  - Drift plus coinage is in band (0.013), where drift alone was above it in PHASE_804.
  - Not expected: without drift, page-source coinage gives 0.010–0.017 (in band in 4 of 9 settings), against
    0.005–0.009 for self sources. Coined forms from the same source occasionally repeat on the page.
- **loc2: page sourcing adds more than expected.**
  - With self sources, drift gives 1.7–1.95, below the band.
  - Page-source coinage adds forms that occur twice on one page. With drift at μ ≤ 0.3 this gives 2.1–2.8 (in band).
    μ = 0.45 overshoots (3.4–4.3).
  - The plan expected only "a little" from page sourcing.
- **near: there is a gap, and B lies inside it.**
  - Self sources give 1.17–1.31, as G0 (1.19).
  - A page source gives 2.06–3.85, above the band at every μ. That includes μ = 0.15, where priv is already below
    the band. The plan expected an overshoot only at high μ.
  - The nearest setting below the band is 0.24 short of it, and the nearest above it is 0.34 over.
- **close: no local preference is needed.**
  - A page source with ρ = 0 gives 1.25–1.62, in band in 8 of 9 settings.
  - Any local preference overshoots: 2.5–3.9 at ρ = 0.2, and 4.4–7.2 at ρ = 0.5.
  - The plan expected about 1 at ρ = 0, on the grounds that a source drawn uniformly from earlier on the page is
    placed like a random pair. That was wrong. Early on a page there are few earlier words to copy from, and they
    are all close by. A simulation of the source rule alone (270-token pages, 30.4% rare, 4,000 pages) puts the
    coined form within 5 tokens of its source 2.25 times as often as a random pair.

### Check against PHASE_804
The pre-registered exact check failed:
- band: maximum difference 0.009;
- G0: maximum difference 0.0016.

The cause is identified, and no conclusion depends on it.
- **The four other statistics reproduce exactly.** priv, rep, loc2 and close are identical to PHASE_804 for B and for
  both G0 corpora, in every half-sample. So the generator reproduces PHASE_804's corpora.
- **Only near differs.** The difference is up to 0.012 on the full corpus and 0.024 per half-sample.
- **The cause.** PHASE_801's `stats` gives each page-private type its 20 comparison folios from one shared random
  stream, in set order, and set order follows Python's string-hash seed.
- **Verification** (`scripts/check805_hashseed.py`). B's full near is 1.6905, 1.6905, 1.7054 and 1.6714 under hash
  seeds 1, 1, 2 and 3; the other four statistics are identical.
- **Size.** This noise (about ±0.02) is far smaller than the gaps above (0.24 and 0.34).
- **It also affects PHASE_801 and PHASE_804.** PHASE_804's G4 κ = 1, λ = 0.15 near (1.724) matched that run's band
  by 0.001 and would not match this run's band. No PHASE_804 conclusion changes.

## Reading
1. **The binding statistic moves from priv to near.**
   - Coining about 9% of tokens as new forms gives B's page-private share. With drift or page sourcing, rep and loc2
     follow.
   - The open vocabulary that PHASE_804 pointed to is sufficient for priv. That is not specific to one-glyph edits:
     any open-vocabulary process would raise priv.
2. **B's same-page look-alike excess is intermediate.**
   - Coining from the page's own rare words at the rate B's priv needs gives near of about 3, against B's 1.64. It
     still overshoots at half that rate (2.06–2.25).
   - Coining from the backbone's own draw gives no excess.
   - So within this family of productions, if B's one-off forms were one-glyph edits, most of their sources could not
     have been rare words already on the page.
   - A mix of the two sources would be expected to reach B's value at roughly a fifth to a quarter page-sourced, if
     near is about linear in the mix. That was not tested.
   - Other constructions are not tested either: forms built from page-specific parts, or edits of more than one
     glyph. This is a reading of the generators, not a tested claim about how B was written.
3. **B's mild closeness of look-alikes needs no local respelling.**
   - Copying from earlier on the same page already gives closeness in B's range, simply because a source is always
     earlier on the page.
   - A preference for the last 5 words overshoots, as PHASE_804's local respelling did.
4. **The next model and its pitfall.**
   - A mixed-source model has one free parameter aimed at near, so matching all five statistics would be nearly built
     in.
   - A test of it needs statistics held out from the fitting, chosen before the runs. Candidates:
     - the distance profile from page-private types to their nearest same-page form;
     - which units the look-alike pairs differ in;
     - whether a look-alike partner is itself rare or common.
   - Not run.
5. **Bearing on Tier 0:** none. Nothing reproduced, so the scope question in PLAN.md does not arise.
6. **Limitations.**
   - One grid, two seeds per setting.
   - near carries hash-order noise of about ±0.02.
   - The band is B's own half-sample range.
   - The backbone has no line position.
   - Coined units are drawn from the unit frequencies of B's rare words only.
   - No rival exclusion (C2077, C2080) is re-tested.

## Files
- `PLAN.md`: the reading rule, committed before the runs (tag `phase805-lock`).
- `scripts/gen805.py`: the generators, the scoring via `gen804.score`, and the check against PHASE_804.
- `scripts/check805_hashseed.py` and `results/log_check805_hashseed.txt`: near's dependence on the string-hash seed.
- `results/gen805.json`: every run's full and half-sample statistics, the generation counts, B's band, the summary
  and the PHASE_804 check.
- `results/log_gen805.txt`; `results/run_gen805.out` (the progress log).
- Runtime: 1,945 s (6 workers at Idle priority).
