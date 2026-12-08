# PHASE_806 — Where in the word do Currier B's same-page look-alikes differ?

**Bookkeeping:** COMPLETE (v7.49, 2026-12-07). No constraint row (exploratory). The status lines below are as recorded at the run.

**Status:** EXPLORATORY.
- **Reading rule.** PLAN.md was committed and tagged `phase806-lock` (97922a42) before any decomposition was
  computed.
- **Run fix.** The first Part A run stopped at an import error (`common802` not on the path) before computing anything.
  It was fixed and re-run.
- **Review.** Not externally reviewed.
- Phase record only; no constraint; no bookkeeping.

**Question.**
- A page-private word in B has a one-glyph look-alike on its own page more often than on other pages: near about
  1.7, against 1.4–6.1 in real books.
- **Part A:** does that excess lie at the front of the word, at the back, or both, and how does B compare with real
  books?
- **Part B:** PHASE_805's mixed-source coinage model can be tuned to near. Does it also match B on the front/back
  profile, which was held out from the tuning?

**Statistic** (`scripts/pos806.py`).
- **The near ratio, computed exactly.** It uses all other pages, with no sampling of comparison pages, and is split by
  where the one-unit edit lies.
- **Edit position.** It is taken in the longer word, at a run's midpoint for insertions and deletions. FRONT means
  relative position r < 0.5; BACK means r > 0.5.
- **Q = near_BACK / near_FRONT.** Q > 1 means the page-specific variation sits at word ends.
- **Units.** Glyph units for Voynich text, letters for the controls.
- **Uncertainty.** A page bootstrap, 2,000 draws.

## Part A — B against real books (`scripts/look806.py`)

| Text | near (all) | near FRONT | near BACK | Q [95%] | call |
|---|---|---|---|---|---|
| **B-80** (80-token folio windows, primary) | 1.51 | 1.57 [1.41, 1.73] | 1.76 [1.54, 1.99] | **1.12 [0.96, 1.31]** | BALANCED |
| B-full (whole folios) | 1.69 | 1.83 [1.68, 1.98] | 1.89 [1.69, 2.06] | 1.03 [0.93, 1.14] | BALANCED |
| Currier A herbal (80-token windows) | 1.64 | 1.62 [1.43, 1.81] | 1.86 [1.61, 2.10] | 1.15 [0.96, 1.36] | BALANCED |
| Gaskell–Bowern gibberish | 6.93 | 8.42 | 7.21 | 0.86 [0.69, 1.09] | BALANCED |
| Aberdeen Bestiary (Latin) | 4.72 | 2.07 | 7.26 | 3.51 [2.22, 5.92] | BACK-carried |
| Real books (44 works), median | | | | 1.58 (range 0.73–3.34) | 18 BACK, 26 BALANCED, 0 FRONT |

### B and Currier A
- **B is BALANCED, with an excess on both sides.** near_FRONT and near_BACK are both above 1 in both B forms. B-full
  puts the whole-folio near (1.69, computed exactly) at its PHASE_801 value.
- **Placement among real books.** B's Q lies inside their range, sixth from the bottom of 45: five real books are
  lower.
  - 31 of 44 real books have Q above B-80's upper bound.
  - 38 of 44 have Q above B-full's upper bound.
- **Currier A herbal behaves like B** (Q 1.15).

### The controls
- **Real books mostly carry the excess at the back.**
  - Q > 1 in 40 of 44, which meets the pre-registered expectation of at least two thirds.
  - near_BACK's interval lies above 1 in 40 of 44 books; near_FRONT's lies above 1 in only 21.
  - Not met: English works are not the weakest. The books with the lowest Q are mostly small samples, many of them
    Spanish or English almanacs and regimens:
    - Erra Pater, 28 pages, 0.73;
    - Granollachs' lunary, 17 pages, 0.81;
    - Méndez, 0.87;
    - Judizios, 0.97;
    - Forme of Cury, 1.03.
- **Aberdeen** (Latin) is the most back-heavy text measured (Q 3.51).
- **Human gibberish is BALANCED** (Q 0.86). Its look-alike excess is very large overall (6.9): people inventing words
  vary them at both ends.

## Part B — held-out test of the mixed-source model (`scripts/gen806.py`)

Medians of 200 half-samples. \* = inside B's band.

| Setting | priv | rep | loc2 | near | close | FRONT | BACK | five | held-out |
|---|---|---|---|---|---|---|---|---|---|
| **B band** | 0.174–0.206 | 0.012–0.020 | 2.03–3.22 | 1.56–1.72 | 1.32–1.66 | 1.63–1.89 | 1.76–2.06 | | |
| G0 | 0.122 | 0.013 * | 1.00 | 1.18 | 1.14 | 1.21 | 1.24 | 1/5 | fails |
| G2 κ = 0.25 (family drift) | 0.130 | 0.057 | 4.13 | 1.51 | 0.94 | 1.74 * | 1.60 | 0/5 | fails |
| word, page source (PHASE_805) | 0.190 * | 0.017 * | 2.57 * | 3.00 | 1.47 * | 3.04 | 3.79 | 4/5 | fails |
| word, mix π 0.15 | 0.187 * | 0.012 * | 1.83 | 1.56 * | 1.14 | 1.58 | 1.65 | 3/5 | fails |
| word, mix π 0.25 | 0.184 * | 0.012 | 1.74 | 1.73 | 1.27 | 1.71 * | 1.95 * | 1/5 | passes |
| family, mix π 0.15 | 0.188 * | 0.012 * | 1.79 | 1.64 * | 1.03 | 1.66 * | 1.76 * | 3/5 | passes |
| family, mix π 0.25 | 0.188 * | 0.013 * | 1.96 | 1.73 | 1.11 | 1.76 * | 1.93 * | 2/5 | passes |

All rows are in `results/log_gen806.txt`.

- **Check.** π = 1 reproduces PHASE_805's page-source corpus token for token.
- **No mixed setting reproduces B's five statistics, so no confirmation run was made.**
- **Mixing fixes near, and the held-out profile follows.**
  - near comes into band at π = 0.15 (1.56 and 1.64). The plan expected π ≈ 0.25; that gives 1.73.
  - Three settings also pass the held-out front/back profile. So the position profile is not what fails.
  - Those passes are not a test result, because none of those settings matches the five statistics.
- **What breaks.** Mixing loses the two statistics that a full page source had matched:
  - loc2 falls to 1.74–1.96, against a band from 2.03;
  - close falls to 1.03–1.31, against a band from 1.32.
- **Within this model family, one parameter moves three statistics together.** The share of page-sourced coinages
  raises near, loc2 and close at once. B combines:
  - the same-page pairs (loc2) and look-alike closeness (close) of a mostly page-sourced model;
  - with the look-alike rate (near) of a mostly self-sourced one.

## Post hoc: which edits make B's same-page look-alike pairs (`scripts/desc806.py`; not in the reading rule)
- **Generic.** In B-full the excess is spread over many edit types, each at roughly twice the other-page rate. It is
  not carried by a few alternations.
  - The most frequent front edits are a private word equal to a same-page word plus one extra unit in the front half:
    l, o, ch, e, y, sh, p, q.
  - That asymmetry partly reflects rare words being longer than common ones (PHASE_802: length ratio 1.32).
- **The highest ratios are few.**
  - Back substitutions a→o (×7.0, 14 pairs) and r→l (×6.1, 14 pairs).
  - Front insertion of o (×3.75, 15 pairs).

## Reading
1. **B's page-specific look-alikes vary at the front of the word as much as at the back.**
   - Most real books put that variation at word ends, as expected of inflected topic words: the median Q is 1.58,
     and 31–38 of 44 books lie above B's interval.
   - B's balance is shared by Currier A's herbal pages, by human gibberish, and by a minority of real books (mostly
     small samples).
   - So the profile does not separate B from real text. It does show that B's page-level variation is not
     ending-dominated, which is where most of the real books' variation lies.
2. **The front/back profile does not distinguish the generators that matter.**
   - Uniform one-glyph coinage gives a balanced profile, as B has. MIDDLE-family drift leans to the front.
   - The held-out statistic passed wherever near was matched, so it cannot decide between them.
3. **The coinage family cannot meet B's three page-locality statistics together.**
   - Page-sourced copying that gives B's same-page pairs and closeness gives near of about 3, against B's 1.64.
   - Reducing it to B's look-alike rate loses the pairs and the closeness.
   - In this family, B's page-local word structure shows more as exact second uses (loc2) and as look-alikes placed
     close together (close) than as look-alike abundance (near).
4. **Where the generator line stands (PHASE_804–806).**
   - B's page-level rare-word profile needs an open vocabulary (about 9% of tokens one-off forms) and some page-level
     source.
   - The remaining gap could be closed by adding a parameter: a small local preference at low π, or stronger drift.
     Each addition can be tuned, so a further fit would only mean something with new held-out statistics, and the
     front/back profile has proved too weak for that.
   - The generator fits have reached the point where a match costs a parameter. The measured structure is the result.
5. **Limitations.**
   - Real books are cut to 80-token entries, and many have wide intervals.
   - Units differ between EVA glyphs and letters, though Q is a ratio within each text.
   - B-80 windows are one random draw per folio.
   - Part B uses one κ, one μ and two seeds per setting.
   - near in the five statistics carries PHASE_801's hash-order noise. The exact near agrees with it (B 1.693 against
     1.687).

## Files
- `PLAN.md`, committed before the runs.
- `scripts/pos806.py` (the statistic), `look806.py` (Part A), `gen806.py` (Part B), `desc806.py` (post hoc).
- `results/look806.json`, `log_look806.txt`, `run_look806.out`.
- `results/gen806.json`, `log_gen806.txt`, `run_gen806.out`.
- `results/desc806.json`, `log_desc806.txt`.
- Statistics only; no corpus text.
- Runtimes: Part A 23 s; Part B 465 s (6 workers at Idle priority).
