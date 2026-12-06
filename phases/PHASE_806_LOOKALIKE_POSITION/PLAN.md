# PHASE_806 — Where in the word do Currier B's same-page look-alikes differ? (exploratory)

**Status:** reading rule written before any part of this decomposition was computed, on B or on any control.
- **Already seen:** B's undecomposed near ratio (PHASE_801: 1.69–1.71; PHASE_805 band 1.55–1.72). Also PHASE_803's
  line-edge findings, which concern line position, not page-level look-alikes.
- **Not seen:** no front/back split of the near excess has been computed for any text.

## Question
- **Background.** A page-private word in B has a one-glyph look-alike on its own page more often than on other pages
  (near about 1.7; real books 1.4–6.1). PHASE_805 showed that a production coining one-glyph edits reaches near only
  if a free source-mix parameter is tuned to it. That match would be built in unless the model is also tested on
  statistics held out from the tuning.
- **Questions.**
  - **A (measurement):** in which part of the word does B's same-page look-alike excess lie: the front, the back, or
    both? How does that compare with real books, human gibberish and Currier A?
  - **B (held-out test):** does a mixed-source coinage model tuned to B's five page statistics also match B's
    front/back profile?
- **Why the front/back split discriminates:**
  - In inflected real text, the look-alikes of a page's topic words are mostly different endings of the same word.
    That puts the excess at the back.
  - Coinage by uniform one-glyph edits spreads it over both halves.
  - Page drift of MIDDLE families varies the parts around a shared MIDDLE, so it puts excess at both ends.

## Statistic (identical for every text)
- **Units.** EVA glyph units (`GL`) for Voynich text; letters for the controls.
- **Pages.** A page is a folio (Voynich), an entry (PHASE_800 works), a page (Aberdeen) or a block (gibberish).
- **Words counted.** Page-private types with at least 3 units. A neighbour is any type of the same text at unit edit
  distance 1.
- **Edit position of a pair.**
  - The position is taken in the longer word (either word, for a substitution).
  - When an insertion or deletion could fall anywhere in a run of identical units, the run's midpoint is used.
  - Relative position r = p / (L − 1).
- **Classes.**
  - **FRONT:** r < 0.5.
  - **BACK:** r > 0.5.
  - **MID:** r = 0.5, the middle unit of an odd-length word. Reported, but not part of the comparison.
- **Secondary classes** (PHASE_803's scheme): FIRST (the run includes the first unit), LAST (it includes the last
  unit), INNER (otherwise).
- **near_X.** The share of private types with a class-X neighbour on their own page, divided by the mean over all
  other pages of the share with a class-X neighbour on that page.
  - Computed exactly over all other pages, so there is no sampling of comparison pages and no hash-order noise.
  - near_all, over all classes, is reported beside it.
- **Primary statistic.** The asymmetry **Q = near_BACK / near_FRONT**.
- **Descriptive only:**
  - near by edit kind (substitution vs insertion or deletion);
  - near by partner frequency. A frequent partner is in the text's own top types covering 1 − 0.3041 of tokens,
    PHASE_802's cut.
- **Uncertainty.** A page bootstrap of the per-page sums (2,000 draws), with each private type's other-page rate held
  fixed.

## Part A — texts
- **B-80 (primary for the comparison with real books).** One contiguous window of 80 certain tokens per B folio,
  placed at random (seed 806), on the PHASE_757 P skeleton (80 folios). This is size-matched to the real-book entries.
- **B-full.** The 80 whole folios, as in PHASE_801 §7, PHASE_804 and PHASE_805.
- **Currier A, herbal (A-H).** PHASE_801's folio units, with folios cut to 80 tokens in the same way.
- **Real books.** Every PHASE_800 work with at least 20 entries, headings removed and numerals dropped. Entries of at
  least 40 tokens are cut to their first 80, and at most 95 entries are sampled (seed 806). This is PHASE_801 f4's
  rule, applied to all genres.
- **Aberdeen Bestiary** (pages) and **Gaskell–Bowern gibberish** (blocks of at least 40 tokens), from PHASE_802's line
  controls with hyphenated line-final pieces removed. Each is cut and sampled the same way.

## Part A — reading
- **B's profile, from B-80, with B-full as a check.**
  - **BACK-carried:** Q's 95% interval lies above 1.
  - **FRONT-carried:** Q's 95% interval lies below 1.
  - **BALANCED:** the interval includes 1. Then also report whether near_FRONT and near_BACK each have intervals
    above 1, i.e. an excess on both sides, on one side or on neither.
- **Placement.** B's Q against the real books: below all, inside the range (with its rank), or above all. The same
  for A-H, Aberdeen and gibberish.
- **Expectations (pre-registered):**
  - Most real books (at least two thirds, by point estimate) have Q > 1, because they are inflected. English works
    should be weakest.
  - For B, A-H and gibberish, no prediction.

## Part B — held-out test of a mixed-source coinage model
- **Generators.** All on B's full skeleton, two seeds each (804, 805).
  - **References:**
    - G0 (M1);
    - G2 κ = 0.25 (PHASE_804, the strongest family drift; near 1.51);
    - PHASE_805's two 4-of-5 settings (word or family drift κ = 1, μ = 0.3, page source, ρ = 0).
  - **Mixed source.** As PHASE_805 page ρ = 0, but each coinage takes its source from the page with probability π and
    otherwise from the backbone's own draw.
    - Drift: word or family, κ = 1.
    - μ = 0.3.
    - π ∈ {0.15, 0.25, 0.35}.
    - That gives 6 settings.
    - The script checks that π = 1 reproduces PHASE_805's page ρ = 0 corpora token for token.
- **Scoring.**
  - The five statistics with `gen804.score`, B's half-sample band, and the REPRODUCES rule of PHASE_804/805.
  - The held-out statistics near_FRONT and near_BACK, computed exactly on the same 100 half-samples for B and for
    each corpus. B's held-out band is the 2.5–97.5% range of B's half-sample values. A setting's value is its median
    over 200 half-samples.
- **Labels.**
  - **PASSES HELD-OUT:** both held-out medians lie inside B's held-out bands.
  - **Confirmation.** A mixed setting that REPRODUCES is regenerated with seeds 806/807 and re-scored on all seven
    statistics. Its labels stand only if they hold again.
- **Expectations (pre-registered):**
  - π ≈ 0.25 brings near into B's band, from PHASE_805's interpolation.
  - The mixed model edits at uniform positions. So it passes the held-out profile only if B's excess is spread over
    both halves of the word.
  - G0 should show near_FRONT ≈ near_BACK ≈ 1.
  - G2 κ = 0.25 and the coinage references should show excess in both halves.
- **What the labels mean.**
  - REPRODUCES plus PASSES HELD-OUT is a label: "not excluded on five page statistics and the held-out position
    profile". It is not a generation claim, and it does not bear on C2077 or C2080.
  - REPRODUCES with a failed held-out profile means the five-statistic match was produced by tuning: B's look-alikes
    differ from uniform one-glyph edits in where they vary.
- **No extension.** If no mixed setting reproduces, the closest is reported. No grid is extended in this phase.

## Machine
- Part A runs in a single process; Part B in 6 workers. Both run at Idle priority, with 4 GB of RAM kept free.
- Research-only corpus text stays in the git-ignored `external/`. Only statistics are written to `results/`.
