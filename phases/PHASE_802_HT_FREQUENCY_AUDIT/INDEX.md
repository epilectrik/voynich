# PHASE_802 — Human-track / dark-pipeline frequency audit; provenance of the 480-type grammar and its 49 classes

**Bookkeeping:** COMPLETE (v7.49, 2026-12-07). The Tier-0 sentence was restated (human sign-off). C121 and C124 Tier 0 → 2 (a defined partition; a coverage measurement); C209, C221, C1139 and C1148 Tier 2 → 3; notes on C331, C566, C740, the HT rows and the dark-pipeline rows. No constraint row. The status lines below are as recorded at the run.

**Status:** EXPLORATORY audit, phase record only. Rigor-reviewed once by lean-expert; its findings are applied below,
and nothing it raised is left open. No registry change. C121 and C124 are Tier 0, so changes to them need human
sign-off. Bookkeeping not done.

**Why.** The human track (HT) and the dark pipeline were described as layers or channels. HT is defined by exclusion
from the 480-type grammar vocabulary (C740, C566). So this phase first reproduces how those 480 types and their 49
classes were made (A0). It then checks:
- what depends on the classes (B0);
- whether the class clause of Tier 0 describes anything unusual (B1, B2);
- which HT and dark-pipeline row families are more than rare-word behaviour (B4, B5).

Reading rules for B2 part 2 and B4 are in `PLAN.md`, each written before the Voynich value it reads. The statistics
added after the review (S5L, S7, B's own cut, the corrected B5 population) are post hoc and descriptive, read by the
same rule.

## A0. Provenance of the class map (`scripts/a0_reproduce_phase20a.py`; `results/a0_phase20a_reproduction.json`)
**Source.**
- Script: `phases/01-09_early_hypothesis/phase20_operational_normalization.py`, function
  `phase20a_operator_equivalence`.
- Its output: `results/phase20a_operator_equivalence.json`.
- `phases/CLASS_COSURVIVAL_TEST/results/class_token_map.json` (read by `scripts/voynich.py`) is built from that
  output.

**The 480 grammar types are the 480 most frequent words of the whole manuscript.**
- Rule: `token_freq.most_common(480)`. The counts cover the H track, all languages and all placements (labels
  included), with words containing '*' or '?' left out. There is no Currier B filter.
- The rebuilt list equals the class map's 480 types exactly.
- The 480th and 481st words both occur 11 times. The cut falls inside that tie and is settled by order of first
  appearance in the file.
- So HT/UN (C740: 4,421 types, 7,042 tokens in B) is, by definition, every B word outside the manuscript's 480 most
  frequent words. C566 names the right population, but the rule that makes it is a frequency cut, not a cosurvival
  test.

**The 49 classes are a Ward clustering of hand-coded features, and 49 is the end of the search range.**
- Features per token:
  - convergence: a constant 0.03 (see the provenance note below);
  - membership in hand lists: kernel {k, h, e}; hub {k, h, e, t, daiin, ch, ol}; bridge {chedy, shedy, o, aiin, ar,
    chol, or, al};
  - an "operator type" from the first two letters: qo 1.0; ch/sh 0.8; da/al/ar 0.6; ot/ok 0.4; ct/ol 0.2; else 0;
  - frequency rank;
  - word length, capped at 8 letters.
- Rebuilding these features and the Ward linkage reproduces the partition in use exactly: adjusted Rand index (ARI)
  1.0 against the stored output and against the class map.
- The class count maximizes between-cluster / within-cluster sum of squares over k in `range(5, 50)`.
  - Total SS is fixed, so B/W = T/W − 1. Splitting a cluster in a Ward tree cannot raise W, so the ratio can only
    rise. Here it rises at every step from k = 5 to 479 (2.25, 29.08 at 49, 91 at 100, 4.5 million at 479), since
    all 480 feature vectors differ.
  - The maximum is therefore always the last k tried. **49 is the upper bound of the loop, not a property of the
    text.**
- Transition behaviour is not among the features. C121's evidence lines "merge to 49 classes preserving transition
  structure" and "asymptotic: further merging loses structural information" do not describe this computation.

**Provenance note: two different 49-class partitions** (found by the review; checked here against git).
- The original Phase 20A output (commit 243bd922, 2025-12-31) was computed with real Phase 19A convergence values
  (class means 0.03–0.0575) and a stored score of 25.31.
- The map in use comes from the re-run of 2026-01-16 (commit 0ae06968, "Fix transcriber filtering bug"). The Phase
  19A input file was then absent, and its loader (`except: return None`) fell back silently to a constant. This is
  the silent-fallback failure class of C233–C240.
- The two partitions share 459 of 480 types and agree only at ARI 0.603 on those. Both stopped at k = 49.
- C121's write-up was made against the first partition. Every later class-level row uses the second.

**Later work does not validate the partition as a discovered structure** (from the review's registry search):
- C121's "cross-validated" line is C330, a leave-one-folio-out check of word-bigram entropy. It involves no classes.
- C331's report calls the count "not based on transition clustering" and "somewhat arbitrary". Its evidence is a
  silhouette near zero for all k.
- C411: the 49 classes reduce to 29 at ≤ 1% transition-entropy cost per merge.
- C1004 compares outcome spaces of different sizes and never against random or prefix partitions.
- C976 and C1010 take the partition as input; spectral ARI 0.059.
- C631 and C633 find the classes internally continuous.
- PHASE_733 consumed the partition as input, and C2094 reduces class-pair dependence to the boundary rules.
- The partition is a useful defined grouping and nothing more.

## B0. What depends on the classes (from reading the scripts; spot-checked by the review)
- **C2077 (Timm & Schinner excluded).** Rests on K2 (token-string Levenshtein between adjacent and non-adjacent
  lines) and K4 (signed e-depth lag correlations, `atomize().e_depth`). Neither uses class labels.
- **C2080 (Naibbe excluded).** Rests on D2 (edge-glyph mutual information), D3 (adjacent repetition of word types)
  and D6 (line-zone dependence of word types), which exclude all 64 variants (`PHASE_757/scripts/panel_stats.py`).
  None uses class labels.
- **Where the class map does enter, it is only as a control generator,** which is harmless: a generator built on any
  fixed partition is a valid B-like control.
  - The class Markov M1 certifies discriminators in `panel_run.py`.
  - The 49-class Markov M2 carries C2077's argument that the K4 failure is specific to copying.
- **Other Tier-0 basis rows.**
  - Measured without classes: C357 (line-length CV), C956 (zone-exclusive token types), C1212/C1563 (glyph-slot
    chaining), C531, C1790.
  - C956's "STRUCTURAL" clause, however, rests on a synthetic corpus built from class roles.
- Only the clause "49 classes covering 69.5%" (C121, C124) depends on the class map. C2082 and C2094 use it as a
  defined partition and are not in the Tier-0 basis.

## B1. Top-480 coverage at matched size (`scripts/b1_coverage.py`; `log_b1_coverage.txt`)

| Text | Coverage by its own 480 most frequent types |
|---|---|
| Currier B P text (21,610 tokens) | 0.717 (by the manuscript's top 480: 0.696) |
| 25 PHASE_800 works, first 21,610 tokens | min 0.518, median 0.790, max 0.947; 5 below B |
| Whole manuscript (37,785 tokens) | 0.659 |
| 14 works at 37,785 tokens | min 0.644, median 0.779; 1 below |

- About 70% coverage by the top 480 words is ordinary for texts of this size. B's frequent vocabulary is less
  concentrated than the median real text, not more.
- Caveat: the real works are sampled contiguously from their start, which is topically narrower than B's spread
  over sections. That biases real coverage slightly upward and does not change the reading.

## B2. Do the classes group words by context? (`scripts/b2_classes.py`)
**Context vector.** For each word, the distributions of the preceding and following words over the sample's 60 most
frequent words plus OTHER, within a line (Voynich) or within an entry (real works). Hellinger embedding.

**Part 1. Held-out share of context variance explained (R²).**
- Setup: Currier B; 20 random folio half-splits; about 187 grammar types with ≥ 8 occurrences in each half; about
  32 of the 49 classes have such a word. `log_b2_part1.txt`.

| Partition | R² (mean of 20 splits; min–max) |
|---|---|
| C121 classes | 0.307 (0.283–0.327) |
| Random, same group sizes | 0.238 |
| PREFIX6: the six Phase 20A first-two-letter groups | 0.129 |
| Random, PREFIX6 sizes | 0.049 |
| C121 labels permuted within PREFIX6 groups | 0.296 (C121 above it at p 0.02–0.47, mean 0.18) |
| k-means, k = 49, fitted on the other half (out of sample) | 0.502 |

- Corrected for chance, C121's excess (+0.069) is no larger than PREFIX6's (+0.080). The classes' context
  information is about that of their first-two-letter groups. The finer split by frequency and length adds about
  0.01, which is not detected in most splits.
- A partition fitted to context on held-out folios explains about 1.6 times as much.

**Part 2. Discreteness.**
- Setup: words with ≥ 30 occurrences; first 10 principal components; k-means for k = 2..12; silhouette against 100
  Gaussian samples with the same covariance. This detects clustered (non-Gaussian) structure, not discreteness as
  such.
- Results (`log_b2_part2_real.txt`, `log_b2_part2_voynich.txt`):
  - **Real works (25):** max_k z 11.7–26.5 (median 15.5); silhouette at the maximum 0.22–0.42; k at the maximum
    2–12.
  - **Currier B:** max_k z **7.8** (k 8; silhouette 0.167; above the null's 99th percentile at 9 of 11 k).
  - **Currier A:** 1.6 (53 words; not read).
- Under the PLAN rule, **Currier B's frequent words have context structure, but less than every real work.**
- B's lower value is not a word-count effect: B has 123 words, the most of any text. Nor is it a context-coverage
  effect: real works with top-60 coverage of 0.27–0.41 reach z 11.7–20.5, and B's coverage is 0.395 (from the
  review).
- No class count is read. B's silhouette is flat across k (0.14–0.17), consistent with C331.

## B4. Human-track row families on the same rarity cut (`scripts/b4_ht_rows.py`; `log_b4_ht_rows.txt`)
**Setup.**
- HT in B is 30.4% of P tokens. In each control the rarest 30.4% of tokens play the role of HT.
- Line controls keep their real line breaks: Aberdeen Bestiary pages (31,839 tokens), Brunschwig 1500 paragraphs
  (157,574) and Gaskell–Bowern gibberish blocks (9,558).
  - Line-final pieces of hyphenated words are blanked in every statistic. The first run blanked them in S2 only;
    blanking everywhere changed no reading.
- Entry controls: 25 PHASE_800 works at 21,610 tokens.
- B's own rarest-30.4% cut agrees with the class-map cut on 96.2% of tokens.

| Statistic (rows) | Currier B | Line controls | Entry controls [min, median, max] | Reading |
|---|---|---|---|---|
| S1 first-line HT share / rest (C747, C840, C844, C851) | folio 1.68, paragraph 1.69 (p 0.0005 each); own cut 1.75, 1.71 | 1.00, 1.08, 0.81 | — | B ABOVE ALL (descriptive, 3 controls) |
| S1e first 10 tokens / rest | folio 1.66, paragraph 1.68 | 0.80–1.02 | [0.36, 0.95, 1.67] | top edge: only Libro de las Cruces (table-like headings) reaches it; next 1.37 |
| S2 line-edge HT share / line middle, body lines (C803) | first 1.68, last 1.74; own cut 1.68, 1.77 | first 0.92–1.47, last 0.88–1.34 | — | B ABOVE ALL (descriptive) |
| S3 HT–HT token adjacency, O/E within-line shuffle (no row; see S7) | 0.94 | 0.87–0.99 | [0.66, 0.88, 1.24] | GENERIC |
| S4 HT length / other length (C170, C610, C612, C618) | 1.324 glyph units; 1.318 letters; own cut 1.307 | Aberdeen 1.678, Brunschwig 1.567, gibberish 1.317 | [1.52, 1.79, 2.08] | B BELOW ALL real texts, level with gibberish (against the rows' direction) |
| S5 hapax share of HT types; one-folio share (C566) | 0.741; 0.747 | 0.55–1.00; 0.57–1.00 | [0.52, 0.62, 0.83]; [0.59, 0.69, 0.84] | GENERIC (line range size-driven) |
| S5L hapax share of first-line HT types (C870) | 0.640 | 0.718, 0.234, 1.000 | — | GENERIC |
| S6 HT density dispersion across folios/pages (C746, first leg) | 7.68 | 3.42–70.6 | [1.51, 3.98, 177] | GENERIC (low power: the line maximum is gibberish by 38 writers) |
| S7 adjacent-folio sharing of HT types, adjacent / non-adjacent Jaccard (C453) | 2.05 (all types 1.33) | Aberdeen 9.19, Brunschwig 15.1 (all 1.55, 1.71) | [1.09, 2.01, 8.78] (all [1.03, 1.29, 1.97]) | GENERIC: rare types cluster in neighbouring units more than all types in every text |

**Corrections from the review.**
- PLAN.md mapped S3 to C453 in error. C453 measures adjacent folios sharing HT types (Jaccard 0.061 vs 0.036,
  1.69×), not adjacent tokens. S7 is the right test and was added after the review.
- S4 was first labelled GENERIC. It is below every real text.
- C746's second leg (anti-correlation with coverage, r −0.376) is not tested. C870 is about first-line HT, which S5L
  covers.

**Reading.**
- Most of what the human-track rows measure is what the rarest 30% of tokens does in any text:
  - once-only use;
  - confinement to one page;
  - uneven spread over pages;
  - sharing between neighbouring pages;
  - no clustering into runs.
  C453's "session coherence" reading has no support beyond that.
- Three facts are specific to B. Two lie above every line control: rare vocabulary concentrates on the first line of
  folios and paragraphs (1.7×) and at both ends of body lines (1.7×). The third lies below every real text: B's rare
  words are longer than its frequent words by less than in any real text (1.3×), level with gibberish.
- None of this shows that the rare words form a layer written by a different hand or for a different purpose.

## B5. Two dark-pipeline rows (`scripts/b5_dark_checks.py`; `log_b5_dark_checks.txt`)
**Population.**
- Under today's MIDDLE parser the dark MIDDLE list also matches frequent grammar types (qokeedy 297, qokeey 250, …).
- A dark token is therefore a token with a dark-list MIDDLE whose word is outside the 480 grammar types: 1,476
  tokens over 249 MIDDLEs (C1137: 1,696 over 300).
- The first run, which also counted grammar types, is kept as `*_v1_all_dark_middles.*`. It is superseded.
- Comparator: other rare tokens, i.e. outside the 480, with a MIDDLE that is neither dark nor bridge (8.1% of
  tokens).

**C1146 (dark vs bridge density across folios, r −0.865).**
- Dark: r −0.685, and −0.357 with the bridge share taken among non-dark tokens.
- Other rare: r −0.752, and −0.370.
- The anti-correlation is mostly the shares summing to nearly 1. The remainder (about −0.36) is the same for other
  rare tokens: folios richer in rare words have fewer frequent ones. Nothing in it is specific to the dark list.

**C1148 ("hyper-modulated", JS 0.483 = 3.9× a baseline).**
- Dark MIDDLEs: mean pairwise section JS 0.522, against 0.427 with section labels permuted among the same tokens.
  The excess is +0.095.
- At the same token count:
  - bridge MIDDLEs (62 types): excess +0.057;
  - other rare MIDDLEs (857 types, mostly once-only): excess +0.042.
- Most of the raw value is sampling sparsity. Whether dark MIDDLEs vary by section more than other vocabulary of
  their frequency is UNRESOLVED: no comparator matched on both tokens and types exists, because other rare MIDDLEs
  mostly occur once.

## Proposed registry changes (NOT applied; Tier 0 needs human sign-off; registry edits only with bookkeeping)
1. **Tier-0 restatement.**
   - Changes from the current wording:
     - drop the class clause;
     - name the subject of the rival exclusions ("Currier B is not reproduced", not "this structure");
     - drop "share these rules": routing weights are set by section (C1029, C1721), and zone exclusivity drops to
       30–55% within sections (C1042);
     - drop "carrying their own vocabulary": by S5 this is what rare vocabulary does in any text. C531 and C1790
       stay as Tier-2 measurements;
     - add the class-free line-start avoidance (C2101).
   - Recommended draft:
     > Currier B is organised by line: word forms depend on position in the line, a word's final glyph constrains
     > the next word's first glyph, and consecutive lines avoid beginning with the same glyph. Currier B is not
     > reproduced by copy-and-modify generation or by the Naibbe cipher as published.
   - Basis: C357, C956 (measurement), C1212/C1563 (with PHASE_761), C2101–C2103, C2077, C2080.
2. **C121 and C124 out of Tier 0.** Keep the class map as a defined partition and a tool. Its status line should say:
   - Phase 20A; the manuscript's top 480 words;
   - Ward clustering on a first-two-letter code, frequency rank, length and hand lists;
   - k = 49 is the loop bound;
   - the partition in use is the 2026-01-16 re-run with a silent constant fallback (ARI 0.60 to the original);
   - C330's cross-validation is word-level;
   - not a discovered class structure.
   - C124's 100% holds by construction, and 69.5% is ordinary top-480 coverage (B1). Correct "479" to 480.
3. **C331.** Its evidence says there is no natural class count. Drop "confirmed" from its label.
4. **C566.** Correct the mechanism: a frequency cut over the whole manuscript (all languages, labels included), not
   a cosurvival threshold.
5. **HT rows.**
   - **Scope-annotate as rare-word properties:** C453 (S7), C566's statistics, C746's first leg, C870 (S5L).
   - **C170, C610, C612, C618 (length):** restate. B's rare words are longer than its frequent ones, but by less than
     in any real text.
   - **Stand, restated as rare-vocabulary position:** C747/C748/C750/C840/C842/C844/C851 and C803.
   - **Tier 3 (interpretive verdict rows):** C209 (its table line says "6/8 wins", its entry says 4/8,
     UNDERDETERMINED) and C221.
   - **Measurement rows:** keep the measurements; demote only the HT-layer readings, naming the flaw per row.
     - C341's grouping rests on "waiting profiles", i.e. LINK read as waiting, withdrawn under C1174.
     - C405, C459, C796–C800 and C766's "identification vocabulary" read a frequency cut as a layer.
6. **Dark-pipeline rows.**
   - C1137: true by definition under the parser it was defined with.
   - C1139 ("separate channels"): disjoint by construction, since bridges are frequent and dark MIDDLEs rare.
   - C1146: mostly closure, with a residual shared by all rare tokens.
   - C1148: mostly sparsity; the remainder is UNRESOLVED.
   - The other dark rows were not re-tested.

## Files
- `PLAN.md`: reading rules for B2 part 2 and B4 (with the S3/C453 mapping error noted).
- `scripts/common802.py`: loaders.
- `scripts/a0_reproduce_phase20a.py`: A0.
- `scripts/b1_coverage.py`, `b2_classes.py`, `b4_ht_rows.py`, `b5_dark_checks.py`: B1–B5.
- `results/`: JSON outputs and logs; `*_v1_all_dark_middles.*` holds the superseded first B5 run. Numbers and Voynich
  words only, no corpus text.
