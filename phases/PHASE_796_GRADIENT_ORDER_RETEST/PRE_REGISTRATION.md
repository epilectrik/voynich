# PHASE_796 — C1259 and C1260 re-tested with the lines in numeric order

**Status:** PRE-REGISTRATION v3 (two lean-expert audit rounds applied; see Revision record). No numeric-order statistic
has been seen, apart from C965's own values, which equal its registered values by construction (below).

## Question
PHASE_795 found that C1258's loader sorts line ids as text, so '10' comes before '2'. The same loader is in the two
scripts behind C1259 (`gradient_decomposition.py`) and C1260 (`mode_b_state_tracking.py`), and in C1259's C965
follow-up (`c965_prefix_retest.py`). Several registry entries rest on these:
- **C1259** (Phase 451) re-tested six earlier rows split by suffix mode.
  - The v7.26 registry cascade used its verdicts to demote **C932** (body rarity gradient), **C933** (prep-verb early
    concentration) and **C965** (h/e share gradient) to Tier 3.
  - It called **C1227** (FL resets) and **C676** (suffix trajectory) GENUINE within Mode B, and **C1228** (PREFIX
    switching) a MIXTURE.
  - Its T1 ("Mode A share is flat through the body") is cited by C1341.
- **C1260** registered that energy variables "propagate" along the Mode B lines of a paragraph. Its 2026-06 scope
  note (NEGATIVE_AUDIT Disposition 5) says this is paragraph-level homogeneity, not line-to-line carryover. The
  script behind that note is not in the repository, so its line order cannot be checked.

The question: with the lines in numeric order and exact permutation nulls, do C1259's and C1260's registered
results hold?

## Known before the lock (disclosed)
**Replication.**
- Under the registered parser (git 90ddca37, PHASE_795's stored copy, SHA-256 485deee7…079f0) and text order, the
  original functions reproduce the committed JSON of both scripts field for field, except T3's `perm_p` (below).
- My re-implementation matches 44 registered values to 4 decimals.
- C965's own statistic (re-implemented from `07_kernel_diversity_collapse.py`, transcript order, registered parser)
  reproduces its JSON exactly: 573 paragraphs, 187 of ≥ 5 lines, 1,261 lines, h and e to 6 decimals.
- The transcript's first-seen line order differs from numeric order in 1 of 82 folios. The numeric arm's C965
  population has the same 187 paragraphs and 1,261 lines (575 paragraphs in all). So the numeric-order C965 values
  are C965's registered values (+0.1005, −0.0863) or very close to them. The new information on that leg is the
  within-paragraph null.

**C1259 T3's permutation is not a test.**
- It permutes the positions of the prep-verb tokens on Mode B lines and takes the mean of all of them. That is the
  same mean up to rounding (|difference| < 1e-15).
- The p counts rounding outcomes: 0.639 when registered, 0.999 now. C933's demotion cites this p.
- 21 prep-verb tokens sit on Mode B lines.

**In C1259's scrambled data the prep verbs were not early even before the mode split.** Per-MIDDLE mean positions
were te 0.568, tch 0.614, pch 0.462 and lch 0.491, against C933's 0.394–0.445.

**What the originals of C932 and C933 measured.**
- Their scripts (`scratchpad/spec_exec_vocabulary_test.py` and `scratchpad/prep_verb_position_test.py`) are on disk,
  but not tracked in git.
- They sort lines numerically. But they define a "paragraph" as a run of consecutive line numbers of ≥ 8 lines,
  which is in effect a whole folio, headers included.
- C933 matches the MIDDLE exactly (te, pch, tch, lch) under an earlier parser that found 1,751 such tokens. Under the
  registered parser the same rule finds 305 in all of B and 74 in the numeric P8 set; the PREFIX rule finds 265
  there.
- C1259 re-tested both rows as positions within paragraph bodies, a different measure, and in scrambled order.
- The cascade's critique of C932 ("header lines in Q0") is a v7.26 assertion, not checked here.

**C965.**
- Its kernels come from the PREFIX (k in prefix; ch or sh in prefix; otherwise e), not from the MIDDLE as in C1259
  T4. `c965_prefix_retest.py` says so itself.
- That follow-up also sorts line ids as text and uses different centroids. Its "WEAKENED +0.058" result, cited in
  C965's file, comes from scrambled data.
- C965's own shuffle was one-tailed negative: e p 0.001; h p 0.999, since h is positive and was never tested in its
  own direction.

**How much the text sort changed** (structure only):
- 117 of 456 text-order paragraphs are out of numeric order; numeric order gives 462 paragraphs.
- Of the 63 "8+ body line" paragraphs C1259 used for T1–T4, 45 have bodies combining lines of two or more real
  paragraphs. In numeric order there are 49 such paragraphs.
- For C1260's set (≥ 4 body lines), 96 of 174 text-order bodies are such mixtures.

**Dry run v1 (leaky, deleted unread).**
- A first dry run used a surrogate that shuffled tokens but kept each line's length in its real slot.
- Its output would have carried numeric-order line-length statistics: T2.ntok_rho exactly, and an attenuated
  B4.rho_n_toks.
- The output files were deleted without being opened; only the progress lines were printed. The surrogate is fixed
  (see Dry run).

**PHASE_795 (corrected order, registered parser).**
- No C1258 track statistic exceeded its nulls, including T2B, the within-B continuity of k/h/e letters. This bears
  on B1 and is disclosed as prior knowledge.
- Mode A/B is a split of the lines' terminal share, not shown to be a line type.

## Arms
| Arm | Parser | Line order | Role |
|---|---|---|---|
| registered_text | registered (90ddca37) | text (as registered) | the registered evidence, now under valid nulls |
| **registered** | registered (90ddca37) | numeric | **decides** |
| current | today's `scripts/voynich.py` | numeric | secondary; differences reported as parser-dependent |

- Mode labels use C1231's registered centroids in the registered arms.
- In the current arm they use the centroids C1231's own procedure gives under the current parser (PHASE_795): A
  [0.611, 0.020, 0.073, 0.296], B [0.314, 0.030, 0.073, 0.583].
- Labels, suffix categories, the FL map, PREFIX families, rarity classes and paragraph splitting are the original
  scripts' own.

## Data sets (sizes from the structure check: registered_text / registered / current)
| Set | Definition | Size |
|---|---|---|
| P8 | paragraphs with ≥ 8 body lines (T1–T3, C1259 T4) | 63 (770 lines) / 49 (634) / 49 (634) |
| P6 | ≥ 6 body lines (T5) | 98 / 84 / 84 |
| P3 | ≥ 3 body lines (T6) | 257 / 272 / 272 |
| P4 | ≥ 4 body lines (C1260) | 174 / 187 / 187; B subsequences of ≥ 3 lines 134 / 133 / 138 |
| F8 | folios with ≥ 8 lines, all lines incl. headers (T7; folio-level C932/C933) | 79 / 79 / 79 |
| C965 | C965's own: all B tokens, split on par_initial and par_final, ≥ 5 lines | 165 (1,043 lines) / 187 (1,261) / 187 (1,261) |

Body = the lines after the paragraph's first line. A line's position is index / (n_body − 1). For F8 it is the index
among the folio's lines / (n − 1), and C932's quintile is int(5·index / n).

## Statistics
**C1259 T1** (P8). Registered values from text order in brackets.
- **T1.rho_isA**: Spearman of body position against "line is Mode A", over labelled lines [−0.027].
- **T1.rho_term**: Spearman of body position against terminal share, no labels.
- Ti1.*: both on interior lines (first and last body lines dropped, positions renormalised).
- Descriptive: T1.quint_rho, the registered quintile form [−0.70].

**C932** (P8).
- **T2.rare_tok**: mean body position of RARE-MIDDLE tokens (MIDDLE in 2–5 folios) minus that of all MIDDLE tokens.
  Token-weighted, as in C932.
- Ti2.rare_tok: the interior version.
- T2f.rare_tok: the same over F8 folio positions (the original measure).
- Descriptive: line-level RARE and UNIVERSAL Spearman; the registered quintile r [RARE −0.054, UNIVERSAL −0.893];
  the folio quintile r; tokens per line; bare share. C932's terminal leg is T1.rho_term.

**C933** (P8), two token sets.
- MIDDLE ∈ {te, pch, tch, lch}: the rule in both originals' code. PREFIX ∈ the same set: the registry's usage.
- **T3.prep_mid** and **T3.prep_pfx**: the token-weighted mean body position of each set.
- Ti3.*: interior versions.
- T3f.*: folio-level versions (the original measure).
- Descriptive: the Mode-B-only versions [MIDDLE 0.473] and the share on Mode A lines.

**C965** (its own population, method and formula).
- **T4c.h** and **T4c.e**: the partial Spearman of body position against the PREFIX-kernel h and e shares,
  controlling for classifiable tokens per line. Each variable is OLS-residualised on line length, then Spearman.
  Registered values +0.1005 and −0.0863.
- T4ci.*: interior versions.
- Descriptive: C1259 T4's MIDDLE-letter h and e (gd's formula) [−0.019, +0.055].

**C1227 leg** (P6).
- **T5.diff**: the FL regression rate of B→B adjacent pairs minus the mean of the A→B and B→A rates [0.497 − 0.405 =
  +0.091].
- Regression means the next line's first FL stage ranks below this line's last.
- Descriptive: the overall rate (C1227: 36.4%).

**C1228 leg** (P3).
- **T6.diff**: the mean PREFIX-family JSD of cross-mode adjacent pairs minus within-mode pairs [0.352 − 0.326 =
  +0.026].

**C676 leg** (F8).
- **T7.bare_rho_B**: Spearman of folio position against bare share, Mode B lines [+0.072].
- Descriptive: all lines for bare, qo and e-family shares (C676: +0.095, −0.085, −0.087).

**C1260** (B subsequences of P4).
- **B1**: lag-1 Pearson r between consecutive B lines, pooled over B subsequences of ≥ 3 lines (S5's form). Registered
  r: e 0.385, ke 0.250 (p 0.002), qo 0.209, k 0.152.
  - **B1.omni**: the largest of the four standardised values (e, ke, qo, k).
  - Each variable is family-tested at 0.0025.
  - Descriptive: terminal, bare and mean FL; adjacent-only (B1a) and A-separated (B1s) pairs; Spearman for ke.
- **B2**: S2/S3's form (every B→B pair) [e 0.376, ke 0.228, qo 0.186, k 0.139, terminal 0.145, bare 0.092].
  - **B2F.omni** against null F: is the B lines' association within paragraphs larger than among B lines of the same
    folio?
  - The registered G null is reported only.
- **B3.fl_rho**: Spearman of a B line's last FL stage against the next B line's first [0.026].
- **B4.rho_v**: Spearman of ordinal position in the B subsequence against each variable.
  - Energy family: e, ke, qo, k [−0.011 to 0.067].
  - **B4.rho_n_toks**: shortening [−0.243].
  - B4x.rho_n_toks: the same with each paragraph's last body line removed.
  - Descriptive: terminal, bare and mean FL.
- **B5** (descriptive, no labels): lag-1 r over all labelled body lines of P4.
- **B6** (descriptive): lag-1 minus lag-2 r.

## Nulls (2,000 replicates per null per arm)
- **P**: the order of each paragraph's body lines is permuted; each line keeps its tokens and label. The order of each
  F8 folio's lines, and of each C965 body, is permuted the same way. This is exact for "position or adjacency carries
  nothing beyond the unit's set of lines".
- **PI**: P on the interior lines only (first and last body lines fixed), for the interior statistics.
- **PS**: P among lines of the same label: A among A slots, B among B slots, short (unlabelled) lines among their own
  slots.
  - For T3 it asks whether the position effect is carried by where the mode labels sit.
  - For C1260 it is a random order of each B subsequence: the exact null for order dependence beyond within-paragraph
    exchangeability.
  - The 2026-06 note says a within-paragraph shuffle "over-controls the negative". That does not hold against PS: the
    permutation is applied to the null, not the data, and runs in the data raise the real lag-1 above the null.
    Lag-1 minus lag-2 is a weaker check and is kept as descriptive.
- **N0**: tokens shuffled among a paragraph's body lines, line lengths kept; labels, FL ends and PREFIX profiles
  recomputed.
- **N1** (C1228 leg primary): the PREFIX, and everything derived from it, permuted among the tokens of a paragraph body
  that carry the same suffix string. Suffixes, labels and the token-level PREFIX–suffix pairing are kept exactly; any
  further line-level PREFIX organisation is broken.
- **F** (C1260): B lines permuted among the B slots of all P4 paragraphs of the same folio.
- **G**: S2's own null, for B2 only (descriptive).

Seeds: `SeedSequence(796)` spawned per arm, then per null.

## Tests, labels and bars
p_emp = (1 + #null at least as extreme) / (1 + R).
- Upper: null ≥ real. Lower: null ≤ real.
- Two-sided: 2 × the smaller one-sided p, capped at 1.

Labels: **EXCEEDS** p ≤ bar; **WITHIN** p > 0.05; MARGINAL otherwise.

Bars:

| Role | Bar |
|---|---|
| primary | 0.01 |
| co-primary (two statistics decide one leg) | 0.005 each |
| B1 per variable and the B4 energy family | 0.0025 |
| interior, secondary, original-measure, descriptive | 0.01 |

| Leg | Statistic | Null | Side | Role |
|---|---|---|---|---|
| C1259 T1 | T1.rho_isA, T1.rho_term | P | two | co-primary |
| C1259 T1 | Ti1.rho_isA, Ti1.rho_term | PI | two | interior |
| C932 | T2.rare_tok | P | two (claim negative) | primary |
| C932 | Ti2.rare_tok / T2f.rare_tok | PI / P | two | interior / original measure |
| C933 | T3.prep_mid, T3.prep_pfx | P | lower | co-primary |
| C933 | the same | PS | lower | mode check |
| C933 | Ti3.* / T3f.* | PI / P | lower | interior / original measure |
| C965 | T4c.h (claim +), T4c.e (claim −) | P | two | co-primary |
| C965 | T4ci.* | PI | two | interior |
| C1227 leg | T5.diff | P | upper | primary; N0 secondary |
| C1228 leg | T6.diff | N1 | upper | primary; N0 and P secondary |
| C676 leg | T7.bare_rho_B | P (folio) | two (claim positive) | primary |
| C1260 carryover | B1.omni | PS | upper | primary |
| C1260 carryover | B1.r_{e, ke, qo, k} | PS | upper | family (0.0025) |
| C1260 homogeneity | B2F.omni | F | upper | secondary |
| C1260 FL | B3.fl_rho | PS | two | primary |
| C1260 ordinal | B4.rho_{e, ke, qo, k} | PS | two | family (0.0025) |
| C1260 shortening | B4.rho_n_toks | PS | two (claim negative) | primary; B4x interior |

**Detectable size.** Every test except the two omnibus statistics carries an approximate size detectable with 80%
power at its own bar: (bar quantile − null mean) + 0.84 × null SD, a normal approximation, not a plant.

**Multiplicity.** About 12 legs are decided, each at its own bar. Under a global null about 0.1 false EXCEEDS is
expected. Each leg re-tests a separate registered claim, so there is no overall verdict.

## Power gate
Each leg has a reference effect on its own scale:

| Leg | Reference |
|---|---|
| T1 | |rho| 0.10, the size of the aggregate gradients T1 is cited to rule out (C676 0.095, C965 0.10) |
| C932 | 0.028 of mean position: C932's RARE 4.3% → 3.1% as a linear decline |
| C933 | 0.08 below the null mean: C933's pooled 0.42 |
| C965 | h 0.1005, e 0.0863 |
| C1227 leg | 0.091 |
| C1228 leg | 0.026 |
| C676 leg | 0.072 |
| C1260 FL | rho 0.10 |
| C1260 ordinal | rho 0.10 |
| C1260 shortening | 0.243 |
| C1260 carryover | the registered ke lag-1 (0.2498) minus the text-order PS null mean, with ke's detectable size at 0.0025 |

When a leg is WITHIN and its detectable size exceeds the reference, it reads "NOT DETECTED (below power for the
registered size)", never "upheld" or "stands". Withdrawing a positive C1259/C1260 reading on WITHIN is allowed as "not
supported", with the power note attached.

Notes on the references:
- 0.091 (C1227) and 0.026 (C1228) are raw registered differences, measured against label-shuffle nulls. They are
  upper bounds on the excess over P and N1.
- C932's primary is expected to read "below power". About 122 RARE tokens sit on numeric P8 lines, so its detectable
  size is near 0.09 against a reference of 0.028. The folio-level measure is also expected to be underpowered.

**Interior checks.** For T1, C932, C933, C965 and shortening, a full-body EXCEEDS is qualified by its interior version
(PI; B4x for shortening):
- **Interior EXCEEDS with the same sign:** no qualifier.
- **Interior WITHIN and powered:** ", CARRIED BY BODY BOUNDARY LINES" (for shortening, "THE LAST BODY LINE"). Powered
  means its detectable size at its bar is no larger than the full statistic's observed excess |real − null mean|.
- **Anything else** (interior MARGINAL, opposite, or WITHIN but underpowered): "; INTERIOR UNRESOLVED".

## Rules (registered arm decides; applied by `dispositions()` in `run796.py`)
**C1259 T1.**
- Either co-primary EXCEEDS: GRADIENT PRESENT, with the interior qualifier (see Power gate); the statistic and the
  direction are named.
- A rho_term EXCEEDS is a terminal-share gradient, whatever the dichotomised label shows.
- Both WITHIN: FLAT UPHELD if both are powered for 0.10; otherwise NO GRADIENT DETECTED (below power).
- Otherwise: FLATNESS NOT ESTABLISHED.

**C932** (covers its RARE leg only; the other legs are reported with labels).
- T2.rare_tok EXCEEDS negative: BODY RARITY GRADIENT PRESENT, with the interior qualifier. C1259 T2's
  non-replication was an order artifact, and the demotion note is rewritten.
- EXCEEDS positive: OPPOSITE DIRECTION.
- WITHIN: NO BODY RARITY GRADIENT DETECTED, with the power note.
- MARGINAL: UNRESOLVED.
- The folio-level original measure is reported with its label.

**C933**, per token set (MIDDLE-exact, PREFIX), each at 0.005.
- P EXCEEDS (early): EARLY CONCENTRATION PRESENT, with the interior qualifier. Then the mode check:
  - PS EXCEEDS: NOT EXPLAINED BY MODE;
  - PS WITHIN and PS absorbs ≥ half the excess, (mean_P − mean_PS) / (mean_P − real) ≥ 0.5: ACCOUNTED FOR BY MODE-SLOT
    POSITIONS;
  - otherwise MODE SHARE UNRESOLVED.
- P WITHIN: NO EARLY CONCENTRATION DETECTED, with the power note.
- MARGINAL: UNRESOLVED.
- The folio-level original measure is reported with its label.
- **Combined row disposition:**
  - EARLY CONCENTRATION PRESENT if either set EXCEEDS, naming the set(s); flagged as discordant if the other set is
    WITHIN.
  - NO EARLY CONCENTRATION DETECTED only if both sets are WITHIN.
  - Otherwise UNRESOLVED.
- The record always notes that C1259 T3's p was not a test. Its token set differs from C933's (unrecoverable parser),
  so the disposition is worded "on the registered parser's token sets".

**C965**, h and e each at 0.005.
- **Per leg:**
  - EXCEEDS in the claimed direction: REPLICATES, with the interior qualifier;
  - EXCEEDS in the opposite direction: OPPOSITE DIRECTION;
  - WITHIN: NOT REPLICATED, with the power note;
  - MARGINAL: UNRESOLVED.
- **Combined row disposition:**
  - REPLICATES (h and e) if both replicate;
  - PARTIAL, naming the leg, if one does;
  - NOT REPLICATED if both are WITHIN;
  - otherwise MIXED, with both legs listed.
- **If either leg replicates:** the non-replication basis is withdrawn for that leg. The row stays Tier 3 for the
  kernel reading (C2082); its measurement is restated as a PREFIX-family share gradient.
- **In the text arm:** the C965 statistic is C965's method on text-sorted lines, which approximates the data of
  `c965_prefix_retest.py`. C965's own evidence is the transcript order, which is the numeric arm up to one folio.

**C1227 leg.** T5.diff (P):
- EXCEEDS: B-B REGRESSION EXCESS BEYOND LINE CONTENT. The leg stands, restated without "track".
- WITHIN: NO SEQUENCE EFFECT DETECTED, with the power note. Withdraw "FL resets are a B-track process".
- MARGINAL: UNRESOLVED.
- A P/N0 disagreement (EXCEEDS against WITHIN) is flagged.

**C1228 leg.** T6.diff (N1):
- EXCEEDS: LINE-LEVEL PREFIX ASSOCIATION BEYOND TOKEN PAIRING.
- WITHIN, the N1 null mean reproducing ≥ half the real difference, and powered for 0.026: TOKEN-LEVEL PAIRING
  ACCOUNTS FOR IT.
- WITHIN otherwise: NO EXCESS OVER TOKEN PAIRING DETECTED, with the power note.
- Either WITHIN: withdraw "MIXTURE, partly mode alternation".
- MARGINAL: UNRESOLVED.
- The N0 and P labels, and N1's within and cross means, are reported.

**C676 leg.** T7.bare_rho_B: EXCEEDS positive: MODE B TRAJECTORY UPHELD; WITHIN: MODE B LEG NOT SUPPORTED, with the
power note; EXCEEDS negative: OPPOSITE; MARGINAL: UNRESOLVED. C676's own aggregate is reported, not decided.

**C1260.**
- **Carryover.** B1.omni:
  - EXCEEDS and every B4 energy p > 0.05: LINE-TO-LINE CARRYOVER. The 2026-06 note is contradicted and revised.
  - EXCEEDS otherwise: ORDER DEPENDENCE (carryover vs drift not separated).
  - WITHIN: NO CARRYOVER DETECTED BEYOND PARAGRAPH EXCHANGEABILITY, with the ke power note.
  - MARGINAL: UNRESOLVED.
- **Homogeneity wording** (B2F.omni against F). Carryover also raises within-paragraph association, so:
  - B2F EXCEEDS and B1.omni WITHIN: PARAGRAPH-LEVEL HOMOGENEITY BEYOND FOLIO;
  - both EXCEED: WITHIN-PARAGRAPH ASSOCIATION BEYOND FOLIO (homogeneity and carryover not separated);
  - B2F EXCEEDS and B1.omni MARGINAL: WITHIN-PARAGRAPH ASSOCIATION BEYOND FOLIO (carryover unresolved);
  - B2F WITHIN: NOT DETECTED BEYOND FOLIO. The power note applies when e_frac's detectable size under F exceeds the
    registered S2 e_frac (0.376) minus its text-order F null mean.
  - B2F MARGINAL: UNRESOLVED.
- **ke_ratio claim** (registered p 0.002).
  - p ≤ 0.0025: UPHELD.
  - p > 0.05: NOT SUPPORTED, with the power note when its detectable size exceeds the ke reference.
  - Otherwise: UNRESOLVED.
  - The per-variable B1 labels for e, qo and k are subordinate to the omnibus; no rule uses them.
- **FL.** B3 WITHIN: FL DOES NOT PROPAGATE (upheld) if powered for 0.10, otherwise NOT DETECTED (below power).
  EXCEEDS: FL PROPAGATES (withdraw). MARGINAL: UNRESOLVED.
- **Ordinal.**
  - Any energy variable p ≤ 0.0025: ORDINAL PROGRESSION PRESENT (withdraw "none").
  - All > 0.05: NONE DETECTED; "upheld" if powered for 0.10, otherwise "below power".
  - Otherwise: UNRESOLVED.
- **Shortening.**
  - B4.rho_n_toks EXCEEDS negative: SHORTENING PRESENT, with the interior qualifier from B4x ("CARRIED BY THE LAST
    BODY LINE" when B4x is WITHIN and powered).
  - B4x under PS is slightly conservative, because the real last line moves through the null.
  - EXCEEDS positive: OPPOSITE DIRECTION.
  - WITHIN: NOT SUPPORTED, with the power note.
  - MARGINAL: UNRESOLVED.

**Parser.** Where the current arm's disposition differs from the registered arm's, the record lists both as
parser-dependent. The registered arm's stands.

**Text arm.** Its labels show whether the registered evidence beat a valid null in its own order; they decide
nothing.

Registry changes follow only at bookkeeping, on the user's word.

## Dry run
- **Surrogate.** In each paragraph body the line order is permuted, then the tokens are shuffled among the lines, so
  neither lengths nor contents stay in their slots. F8 folio and C965 line orders are permuted.
- **R = 100**, all arms.
- **Pass conditions:**
  - the run completes;
  - every test has 100 non-missing draws;
  - the dispositions compute;
  - the share of p ≤ 0.05 across tests is near 5%, within the spread expected from correlated tests.
- **Excluded from the share:** F- and G-null tests. The surrogate keeps each paragraph's token mix, so those nulls are
  not nulls on it, and their rows would preview real paragraph homogeneity.
- **The code enforces "only summaries are read":** it writes only a summary file and deletes the draws.
- **Result (v3 code):**
  - **PASSED.** 72 s for R = 100 on three arms in parallel; every test has 100 draws; the dispositions compute.
  - The share of p ≤ 0.05 is 0.050 over 258 tests (F and G excluded).
  - The share of p ≤ 0.01 is 0, as expected: with R = 100 the smallest two-sided p is 0.0198.
  - `results/dryrun/phase796_dry_summary.json`.
  - The locked run at R = 2,000 should take about 25 minutes.

## Limits
- **Mode labels.** Mode A/B is a terminal-share split, not a type (PHASE_795). C1260's "track" is the subsequence of
  low-terminal-share lines; B5 and the B1a/B1s split give the label-free and adjacency versions.
- **Nulls.** All are within paragraph (within folio for F8 and F); folio-level structure is not tested.
- **Detectable sizes.** Normal approximations, not plants.
- **C932 and C933 token sets.** C933's original token set cannot be rebuilt (earlier parser), and C932's other legs
  are descriptive. The "paragraphs" of the C932/C933 originals were folio blocks; the original-measure statistics use
  F8 (labels excluded), which approximates those blocks.

## Revision record
- **v1** (draft): audited by lean-expert. Required edits R1–R14, all applied:
  - **R1** dry-run leak: disclosed, outputs deleted unread, surrogate fixed.
  - **R2** C965's own variable, population and formula; h and e co-primary.
  - **R3** C933 token sets: MIDDLE-exact and PREFIX co-primary. The auditor took the C932/C933 scripts to be missing:
    they are on disk, untracked, and show folio-block positions.
  - **R4** power gate.
  - **R5** C933 PS rule with the absorbed-share criterion; Mode-B-only version made descriptive.
  - **R6** N1 null for the C1228 leg.
  - **R7** C1260 wording; F null added for the homogeneity wording; ke at 0.0025; no detectable size for the omnibus.
  - **R8** three-way ordinal rule; detectable sizes at the family bar.
  - **R9** PS description corrected.
  - **R10** interior checks; B4x for shortening.
  - **R11** T1.rho_term co-primary.
  - **R12** provenance wording.
  - **R13** token-level C932 primary.
  - **R14** parser and T3 notes added to the output.
  - Optional edits taken: O2 (adjacency split), O3 (Spearman for ke), O4 (two-sided as twice the one-sided), O5
    (multiplicity), O6 (discordance flag for T5), O8 (dry-run share check), O9 (C932 scope).
  - Not taken: O1 (plants), O7 (T7 body-only).
- **v2**: re-audited by the same auditor. R1–R14 verified as applied. Seven further required edits, all applied:
  1. The interior qualifier no longer turns low interior power into a boundary claim.
  2. Combination rules for the C933 and C965 co-primary pairs.
  3. The dry run excludes F/G nulls from its share, writes only summaries and deletes its draws.
  4. Runner bug: `all_stats` was called once per key, about 120× slower, results unaffected. Fixed.
  5. C1228 WITHIN wording requires an absorbed share and power.
  6. Power note on ke "not supported".
  7. Homogeneity wording conditioned on B1.omni.
  - Optional edits taken: N1 within/cross means reported, references stated as upper bounds, C932 expected below
    power, C965 text-arm wording, B4x conservativeness, B1 per-variable labels subordinate.
  - A second dry run (v2 surrogate, before edit 4) was stopped and its outputs deleted unread.
- **v3**: this document.

## Files
- `scripts/order796.py` (library), `scripts/run796.py` (runner).
- `results/check796.json`, `results/check_stdout.txt`.
- `results/dryrun/` (v2 surrogate), `results/locked/`.
