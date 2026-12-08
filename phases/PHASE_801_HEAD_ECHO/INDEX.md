# PHASE_801 — Head echo and page locality of rare words (exploratory)

**Bookkeeping:** COMPLETE (v7.49, 2026-12-07). No constraint row (exploratory). Cited in the C531 note. The status lines below are as recorded at the run.

**Status:** EXPLORATORY, phase record only. No constraint, no lock and no expert audit. The reading rule for the
head-echo statistic (`PLAN.md`) was written after the real-book calibration and before any Voynich value. The
follow-ups (sections 3–6) were chosen after seeing the head-echo result. Bookkeeping not done.

**Why.** PHASE_800 found that real herbals are recognized almost only through the head of the entry (the plant's
name). PHASE_780 found the same through Brunschwig's picture link. This phase asks whether the head of a Voynich page
behaves like a heading that names something the page then talks about.

**Data.**
- Comparison works: the 45 PHASE_800 works (cleaned text outside the repo), under the PHASE_800 encoding forms
  E0–E4, plus V8/V16/V32 (k random spellings per word, no chunking).
- Voynich: H track, P placements, uncertain tokens dropped. Lines are in numeric order. Units are folios and
  paragraphs by language and section.
- **Size matching (sections 2–6):** real entries ≥ 40 tokens, cut to their first 80 tokens, 95 entries per work.
  The Currier A herbal folios (A-H) have a median of 81 tokens, and there are 95 of them.

## 1. Head echo (`scripts/probe801.py`; `results/log_real.txt`, `log_voynich.txt`)
echo(W) is the share of the 8-token window W whose word is private to the entry (it occurs in no other entry) and
occurs again in the entry outside W. D = echo(head window) − mean echo(interior windows).

**Real books.**
- Herbals have a head echo; no other genre does.
  - With printed titles: median D +0.064 (E0); 5/7 works have a CI above 0.
  - Without titles: +0.028, 5/7 works.
  - ASTRO, REGIMEN, TREATISE and RECORDS sit near 0; RECIPE is weak.
- The echo survives several spellings per word (E1 +0.017) and sub-word chunks (E2 +0.012, E3 +0.009).
- It disappears when openings are written differently (E4, exact level). It is back once the opening mark is
  removed (+0.008).

**Voynich.**
- **No head echo in any unit at any level** (exact; articulator removed; MIDDLE).
- A-H folios: echo of the head window **0.000** at all three levels.
  - D −0.002 [−0.004, −0.001] exact; −0.000 [−0.001, +0.000] at the MIDDLE level.
  - About 280 opening tokens are private to their page (privacy 0.37 at the head vs 0.20 in the interior, as in
    C794/C870 for B), and **none of them recurs** on its page.
- Under the PLAN rule, A-H is **NO HEAD ECHO DETECTED** at all three levels: the CI includes 0 or lies below it, and
  the upper end is below +0.008.

## 2. Page-private words almost never recur on their page (`results/log_sens_L80_N95.txt`, `log_f0_*.txt`)
The statistic is the share of page-private word types that occur at least twice on their page.

**Voynich.**
- **A-H: 9 of 1,708 = 0.53%** (Wilson 95% 0.28–1.0%); 0.44% when cut at 80.
- MIDDLE level 0.23%.
- B-H 1.0%, B-S 1.7%, B-B 1.3%, A-P 1.2%. B-S and B-B folios are 3–5 times longer.

**Real works, size-matched, without titles.**

| Form | All works, min / median | Herbals, median (min) |
|---|---|---|
| E0 | 0.9% (Annales Fuldenses) / about 4–7% by genre | 6.8% (2.6%) |
| E3 | — | 2.8% (1.4%) |
| E4 | — | 1.5% (1.0%) |
| V16 | — | 0.68% (0.46%) |

The A-H value is below every plain work and below every herbal under E0–E4. It is matched only at ≥ 16 random
spellings per word.

## 3. Twice-occurring words: same page, × chance (`log_f1_locality.txt`, `log_f2_*.txt`)

| Text | Same page, × chance |
|---|---|
| **Voynich A-H** | **2.51** (8 of 287 pairs; Poisson 95% about 1.1–4.9) |
| Voynich, other units | B-H 2.0, B-S 2.3, B-B 1.5, A-P 1.2 |
| Real works E0 | min 3.2, median 11.7 |
| Real herbals E0 | median 22.8 (5.5–34.5) |
| Real herbals E3 | 9.8 (2.2–18.5) |
| Real herbals E4 | 5.8 (2.4–13.5) |
| Real herbals V16 | 4.3 (1.5–8.2) |

- By page distance, A-H gives 2.51 / 1.65 / 0.34 / 1.54 / 0.87 (same page, then 1–4 pages apart). Real herbals: one
  sharp same-entry peak, about 1 elsewhere.
- At the MIDDLE level the A-H rare MIDDLEs show no same-page peak: 1.25 / 1.98 / 1.35 / 2.05 / 0.70, n = 72.

## 4. No simple disguise fits all three A-H numbers (`log_f3_disguise_models.txt`)
The A-H numbers are page-private share 0.22, private repeat 0.4–0.5%, same-page × chance 2.5. Results on real
herbals:
- Plain and E3 have the right private share but repeat far too often.
- V16 matches the repeat rate (0.68%) and roughly the locality (4.3), but doubles the private share (0.41).
- Varying only rare words (≤ 3, 5 or 10 occurrences, 16 spellings each) matches the repeat rate but leaves the
  locality high (9.5–19). The variants of a rare word stay on its page.

## 5. Near-spellings stay on the page (`log_f4_*.txt`, `log_f5_*.txt`)
The statistic is the share of page-private types that have a type at edit distance 1 on the same page. Voynich
distances are counted in EVA glyph units (ch, sh, benched gallows and i-runs as single units); real books in
letters.

| | Same page | Other pages | Ratio |
|---|---|---|---|
| Voynich A-H | 0.287 | 0.173 | 1.66 |
| Voynich, other units | | | B-H 1.30, B-S 1.24, B-B 1.12 |
| Real works E0 | | | 1.4–6.1 |
| Real herbals E0 | | | 1.6–5.8 (median about 2.5) |

- By page distance, A-H gives 1.60 / 1.14 / 1.05 / 0.98 / 1.07 against far pages. That is a same-page peak like the
  real herbals' (2.2–6.6 / 1.05–1.7), at the low end.
- The Voynich's base rate of near-spellings is 4–10 times the real books' (dense vocabulary), so the ratios are the
  comparable quantity.

## 6. The Voynich's same-page look-alikes sit close together (`log_f6_near_closeness.txt`)
The statistic is the share of pairs (page-private type, same-page neighbour at distance 1) whose nearest occurrences
are within 5 tokens, against a within-page shuffle (200 shuffles).

| Text | Within 5 tokens vs shuffle | p |
|---|---|---|
| Voynich A-H | 0.184 vs 0.141, × 1.30 | < 0.005 |
| Voynich B-H | × 1.20 | 0.035 |
| Voynich B-S | × 1.56 | < 0.005 |
| Real herbals | × 0.24–1.43 (median about 1.1) | only Turner above chance (1.43, p 0.025; English inflection) |

## 7. Currier B against rival productions on B's own page skeleton (`scripts/f7_generators.py`; `log_f7_*.txt`)
**Setup.** PHASE_757 harness. The generators were poured into B's P-line skeleton, so folio sizes are identical.
Seeds: 3 for each generator, 2 for each Naibbe text.

**Columns.**
- priv: page-private token share.
- rep: share of page-private types that repeat on their page.
- loc2: twice-occurring words on the same page, × chance.
- near: page-private types with a one-glyph look-alike on the same page, relative to other pages.
- close: look-alike pairs within 5 tokens, relative to a within-page shuffle.

All 83 B folios:

| Text | priv | rep | loc2 | near | close |
|---|---|---|---|---|---|
| **Currier B** | **0.146** | **0.008** | **2.66** | **1.71** | **1.56** |
| Timm & Schinner self-citation (as fitted, C2077) | 0.75 | 0.40 | 55–56 | 22–23 | 1.07–1.12 |
| Class Markov M1 | 0.06 | 0.007–0.017 | 0.75–1.69 | 1.18–1.22 | 0.75–1.04 |
| Edge-keyed resampler GEdge | 0.08 | 0.006–0.012 | 0.78–1.59 | 1.23–1.28 | 0.98–1.07 |
| Naibbe GV1 on Pliny NH 16 / Dante (a cipher of real text) | 0.09–0.10 | 0.005–0.009 | 0.61–1.26 | 1.19–1.26 | 0.89–1.08 |

The B-H and B-S subsets give the same ordering (`log_f7_generators.txt`).

**Reading of section 7.**
- B's low repeat rate of page-private words is also produced by every production without page memory, including a
  published cipher of real text. In those productions, rare forms are rare draws, not page topics.
- Timm's self-citation as fitted is far too page-local: 40% of its page-private words repeat, against B's 0.8%.
- B keeps a modest page component that the memoryless productions lack: loc2 2.7, near 1.7.
- B's sequential closeness of look-alikes (1.56) is reproduced by none of these productions and by none of the real
  herbals but Turner. It is probably the adjacent near-repeat excess of PHASE_764, seen from another side.

## Reading
- **No herbal-type head on Voynich herbal pages.**
  - Real herbals name the plant at the head of the entry and repeat it in the entry. That survives spelling
    variation and sub-word chunking.
  - The opening words of Voynich herbal pages are usually unique to the page, but are never repeated on it, in whole
    or as a MIDDLE.
- **Rare words barely cluster by page in the Voynich.**
  - Exact repeats are below every plain real book and below the real herbals under every PHASE_800 form.
  - What is page-local is one-glyph-different near-spellings, and these sit close together in the text.
  - This pattern is closer to local production of variants (cf. the near-repeat excess, PHASE_764: 0.049 vs 0.010 in
    meaningful text) than to a name re-mentioned across an entry.
- **Where B sits (section 7).**
  - On page locality B lies between the memoryless productions (about 1) and real books (median 12; herbals 23).
  - On repeats of page-private words, B is with the memoryless productions and the Naibbe cipher, not with real text.
  - This sharpens C531/Tier 0's "folio units with their own vocabulary": a folio's own vocabulary consists almost
    entirely of words used once, not of words the page keeps returning to.
- **Not shown.**
  - Whether the pages are herbals.
  - Whether a disguise with unstable spellings could produce the A-H numbers: no tested model fits all three.
  - Which production gives B's middle position. No tested production does. Candidates: page-level drift of a
    generator's settings, or real text under a word-level disguise that changes form on nearly every use.
  - The A-H locality (2.5) rests on 8 pairs.
- **If the herbal pages carry herbal text,** then a plant name is not written twice the same way on its own page, and
  its variants differ by about one glyph and stay close together. Any decipherment or generation claim for these
  pages has to reproduce that.

## Files
- `PLAN.md`: the reading rule, written before the Voynich values.
- `scripts/probe801.py`: head echo, size-matched sensitivity, Voynich units.
- `scripts/f0_*.py`–`f6_*.py`: follow-ups.
- `results/`: `real801.json`, `real801_sens_L80_N95.json`, `voynich801.json`, `voynich801_privrep_L80.json` and the
  logs.
