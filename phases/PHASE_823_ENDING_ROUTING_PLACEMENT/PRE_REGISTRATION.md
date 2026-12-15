# PHASE_823 — Ending routing outside Currier B: placement among natural texts and the standing grille survivors

**Status: v1 FROZEN (2026-12-14).** The confirmation pass and its diff check cleared it (section 15); the freeze is
`freeze823_hashes.json` (every script, this document, the pilot outputs and every input the run reads), committed
with this document before the run. v1 carries:
- the lean-expert design audit's edits (`results/audit/lean_design_audit.md`; 5 BLOCKING, 7 IMPORTANT, 3 MINOR;
  dispositions in section 11);
- the development changes D1–D3 (section 12);
- the power pilot's results (section 13);
- the amendments A1–A9 (section 14) and the confirmation dispositions (section 15). Rule text changed by an
  amendment or a confirmation edit carries its tag.

No statistic of section 4 has been computed on B, on any decisive natural text or on either survivor. The decisive
texts' sizes are known (section 13.2), as section 3.2 allows.

## 1. Why this test
C2082 (Tier 2, PHASE_763) found that in Currier B the glyphs of word t predict the class of word t+1 beyond the
glyph-edge coupling (C1212/C1563). Its post hoc decomposition puts this in the ending of word t: once the last two
glyph units of t are conditioned on, the effect is gone. Neither Naibbe GV1 nor Timm–Schinner reproduces C2082's
triad contrast E. That is one of several features they miss; C2115/C2116, C2101, D2 and D6 are others. The research
agenda asks for ending routing to be characterised (item 5) and lists open rivals (item 2).

**R (section 4) re-operationalises C2082 for use across texts.**
- Its target is the first unit of t+1, not t+1's class (a class is roughly a word's first two letters, PHASE_802).
- It conditions on the last unit of t and on the strata of section 4.1, in place of C2082's first glyph of t and
  its N5 null.
- C2082's generator results say nothing yet about R.

Ending routing in this form has never been measured outside B (section 2). Two questions follow:
1. **Q1 (rivals).** PHASE_778 left two table-and-grille variants NOT EXCLUDED. Does B lie outside their ensembles on
   ending routing, with a discriminator certified before it sees them? This is PHASE_778's stated follow-up
   (INDEX.md:115–117). It is a separate phase with one discriminator; it does not re-decide PHASE_778.
2. **Q2 (natural texts).** Where does B's R sit among written natural-language texts: inside their range, above
   every one, or below every one? (R_xv is reported descriptively, A9; "ending" is reserved for Q1, 4.2.)

### 1.1 Pre-stated readings (fixed before any section-4 value on B, a decisive text or a survivor)
| Outcome | Reading | What it does not show |
|---|---|---|
| **B-null:** B's full-skeleton R or R_xv has p > 0.01 (section 5.6) | under the exact conditional null, that statistic does not detect B's routing in this form; it is not a discriminator, Q1 gives placements only, and Q2 on R is descriptive if R is the one | that C2082 is wrong: C2082 is a different quantity |
| Q1: OUTSIDE on R and R_xv in the same direction, R independently certified (confirmation edit) | B lies outside the survivor's ensemble on R and on R_xv; natural texts reach B's R (INSIDE under every required variant). Direction reported. No exclusion wording without human sign-off. | that the grille cannot produce B; that B carries meaning; that R_xv's direction orders B and the rival by routing strength (R_xv is non-monotone on B's units, A9). PHASE_778's verdict is unchanged. |
| Q1: OUTSIDE on R and R_xv, R not independently certified | B lies outside the survivor's ensemble. If R's Q2 label is ABOVE or BELOW, no tested natural text reaches B's R. If it is EDGE or SCALE-DEPENDENT, whether natural texts reach it is not established (natural-like values get EDGE or SCALE-DEPENDENT often, 13.3). | as above; not usable toward an exclusion |
| Q1: NOT OUTSIDE (on R or on R_xv) | B's value lies within the survivor's ensemble on the statistic(s) named in the label. On R_xv, OUTSIDE needs B's R_xv beyond about 0.3–0.35 against PUBLISHED-like ensembles (P6 SD 0.07–0.09); R2L gives 0.40 (SD 0.04) at S4. NOT OUTSIDE on R_xv alone is expected for routing weaker than R2L's. | that the survivor reproduces B's routing mechanism; it stays outside on D5/D6 descriptively |
| Q2: INSIDE (R) | B's R (association of t's penultimate unit with t+1's first unit beyond t's last unit, t's first unit, zone, line type and page; it may include word-pair memory) is not unusual among the tested texts (not assured: a natural-like value is INSIDE on raw R in 15 of 22 pilot leave-one-out placements, on both R and coarse R in 13 of 22) | anything about meaning or language |
| Q2: ABOVE (R) | B's R exceeds every tested text's window range, as B's junction coupling sits at or above the top (C2108) | which junction-rule system (notation, cipher, habit); that routing per re-pairable pair differs (R's scale depends on the share of pairs in singleton strata, 4.5) |
| Q2: BELOW (R) | B's R is weaker than every tested text's | anything about meaning; that routing per re-pairable pair differs (4.5) |
| Q2: SCALE-DEPENDENT / EDGE (R) | B's R is not placed; these outcomes are common for natural-like values and do not indicate an unusual value | — |
| Q2 on R_xv | descriptive only (A9): B's values and the texts' ranges are reported without a label | — |

Human-improvised gibberish (Gaskell–Bowern) is descriptive only (section 3.5). No outcome speaks for "every
meaningless generator".

## 2. Blindness inventory (survey 2026-12-14; audit edit 13)
- **B is partly unblinded on this family:**
  - PHASE_764 S2: I(L2; F1(t+1) | L1) on ZL, within-segment shuffle null, raw excess 0.0086 bits (top-4 binned 0.016).
    That null also destroys the L1 → F1 coupling, so B's R under the conditional null of section 4 is not known.
  - C2082 and its decomposition (e z 9.68 → 1.86 with L2 conditioned).
  - PHASE_779: raw MI(last two units; next first unit) 0.328, and the R2aL vs R2L D5 contrast.
  - PHASE_776: about 0.015 bits of class-pair dependence attributable to two-unit routing.
  - PHASE_775: dS_K1 at null within ending contexts.
  - C1721/C1724–C1726: TERM→HEAD routing by section and position.
  - C2107: B's T1/T2/H.
  - C2108/PHASE_793: B's junction coupling J at or above the NL top; J/T2/H also computed on the Gaskell–Bowern
    meaningful texts.
- **Decisive natural texts:** blind on every ending-beyond-last-unit statistic. They were exposed on line-edge
  statistics in PHASE_821/822 (G_edge, G_EB), and their sizes are known.
- **The PHASE_778 survivors:** blind on R and R_xv. Their D2–D6 are known, including D5 0.494 / 0.493 with B below
  all; D5 is whole-word prediction beyond the last unit, a different and larger quantity.
- **PHASE_778 PUBLISHED-tier walks from other walk groups:** exposed in the pilot (section 6, P6). This is disclosed
  partial exposure of the method family. The survivors and the d2 alternates are never used in the pilot.
- **Gaskell–Bowern gibberish:** S2 computed, uninterpretable at 68–404 pairs.
- **Currier A, the PHASE_815 cipher, the Codex Seraphinianus:** blind.

## 3. Material
### 3.1 Currier B
- **Primary skeleton (Q2, certification, B-null):** H track, P placement, Currier B; lines by `token.line_key` and
  ordered by `token.line_seq`; 2,321 lines, 21,632 non-empty tokens.
- **Q1 skeleton:** the PHASE_757/778 skeleton (grille778.skeleton: lines keyed by (folio, line number); 2,299 lines,
  11 of them merging two blocks), because the survivors are regenerated on it exactly as locked. B's Q1 value is
  computed on this skeleton, like for like.
- **Common rules:**
  - Uncertain tokens are blockers. A blocker breaks its line: no pair is formed across it.
  - Glyph units are `c[tkpf]h|[cs]h|i+[nrlm]|.` (PHASE_764).
  - Pages are folios.
  - Line type: paragraph-first (`par_initial` on the line's first token) or body.
- **Reported only:**
  - ZL 3b with uncertain spaces merged (PHASE_764 loader).
  - B in EVA characters. It is not required to agree: n sits inside minim groups 98.7% of the time (C1209) and h
    inside the bench 98.9% (C1440), so L2 is then nearly fixed by L1.

### 3.2 Natural texts (decisive panel)
- **Panel:** the PHASE_821 decisive panel (`decisive_final`, 20 texts: class L verse 15, class N run-on 5) and the
  PHASE_822 decisive class S (11 texts), as built. Lines are retained by `g821.retain` (PHASE_821 section 3), and
  pages are the builders' pages.
- **Units:** letters, after NFC normalisation and case folding.
  - Characters that are not Unicode letters are removed from a token.
  - A token left empty, a null token or a filler token (`filler_idx`) becomes a blocker.
  - No digraph merging.
- **Labelled texts:** a text is labelled if it holds at least N within-line pairs (N from the pilot, section 6).
  Smaller texts are reported descriptively. Decisive-text sizes are not blind; the counts at each candidate N are
  reported with the pilot.
- **Variant with required agreement (edit 8):** orthographic normalisation. u/v → u, i/j → i, long s → s, and
  abbreviation marks dropped (Unicode category Mn and the characters U+A770–U+A7FF removed).
- **Reported only:** diacritics stripped (NFD, combining marks removed).
- **Page block (section 4.1, S4):** the builders' pages, split into pseudo-pages of consecutive retained lines of at
  least 270 tokens, cut at line ends. A remainder under 135 tokens joins the previous block.
- **Line type:** the first retained line of a builder page, or any other line.

### 3.3 Pilot texts (held out; never decisive)
- **Pool:** PHASE_822 `alternates_S` and the PHASE_821 texts with an `alt_rank`.
- **Exclusions:** any text sharing a `work` or a `ref_Fnnn` number with a decisive text (for example ref_F116,
  ref_F092, ref_F262, ref_F281).
- **Selection (fixed before any value):**
  - eligible texts hold at least **8,000** within-line pairs on retained lines (N_min for the pilot is the largest
    candidate N, so every candidate is evaluated on the same texts);
  - the four largest per (language, class).
- **Coverage:** the pool yields Castilian, German and Middle Low German in classes L and S. The pilot does not cover
  the decisive panel's other languages, which is declared.

### 3.4 Generators
- **Rivals (Q1; a family of two):** PHASE_778 variants vi 18 (EXTENDED/random) and vi 24 (STEELMAN/chain). Settings
  are in PHASE_778 INDEX.md:36–41.
  - They are regenerated by `grille778.generate` with the locked configuration, on the Q1 skeleton, with PHASE_778's
    seeds 778,000,000 + 10,000·vi + m + offset: offset 0 for m < 1,000 (first pass) and offset 5,000,000 (rerun),
    pooled M = 2,000.
  - Before any R is computed, the D2–D6 of members m = 0–19 (offset 0) must reproduce `panel_raw778_offset0.npz`,
    and those of members m = 0–4 at offset 5,000,000 must reproduce `panel_raw778_offset5000000.npz`, to 1e-9 with the
    same missing-value pattern (edit 12; confirmation edit 8). The check runs in stage 1 of 5.5, before any B value
    (diff check D1). Otherwise the phase stops.
- **Placement only (no label; variants fixed by A7):**
  - Naibbe GV1, PHASE_757 variant GV1 / P-REC / STREAM / no space removal / V0, with PHASE_757's member seeds
    757,000,000 + 10,000·vi + m;
  - Timm–Schinner (PHASE_757 `Timm`, seeds 757,930,000 + m);
  - the PHASE_815 modified Naibbe, family A / P-REC, with PHASE_815's seeds [815, vi, m] and noise;
  - each at M = 200, members m = 0–199. All three generate on the Q1 skeleton (checked: PHASE_757's and PHASE_815's
    skeletons equal grille778's lines and folios), so B's Q1 value is their comparison value.
- **Size controls (C1; edit 2):**
  - **G-EDGE:** PHASE_757 `GEdge`, with t+1 drawn given (last character of t, zone).
  - **G-EDGE2:** new. t+1 is drawn from real tokens given (last glyph unit of t, first glyph unit of t, zone),
    backing off to (last unit, zone), then to zone.
  - **R2aL:** PHASE_779 `generate_mh(rung='R2a', stock='L')`, with stocks, zones and one-unit routing, but no
    two-unit routing.
- **Power control:** PHASE_779 R2L, which has two-unit routing built in.

### 3.5 Descriptive only
- **Currier A:** H track, P placement, the same construction.
- **Gaskell–Bowern:** gibberish (38) and meaningful (71) as sets.
  - R is computed per sample, with K = 1,000.
  - The pair-weighted set means are reported next to B chunk sets of matched sizes (the PHASE_764 design).
  - No label.

## 4. Statistics
### 4.1 R and its null
For within-line adjacent pairs (t, t+1) with no blocker between them:
- L1(t) is the last unit of t.
- L2(t) is the penultimate unit of t, or `#` if t has one unit.
- F1(t+1) is the first unit of t+1.
- F1(t) is t's first unit, used in full (D2: coarsening to the top five plus OTHER leaked start → start dependence
  on G-EDGE2).
- The pair zone is "first" if t is at line position 0, "last" if t+1 is the line's final token, and "interior"
  otherwise; "first" takes precedence.

**R** = Î(L2(t); F1(t+1) | L1(t))_observed − mean over K stratified re-pairings, using plug-in entropies in bits.
- A **stratified re-pairing** permutes the successor tokens t+1 among the pairs of one stratum.
- Every stratum fixes L1(t). The re-pairing therefore keeps the multisets (L1, L2) and (L1, F1(t+1)) exactly, and
  R = mean_null Ĥ(L1, L2, F1) − Ĥ_obs(L1, L2, F1).
- Each null draw is asserted to preserve those margins and the per-stratum multiset of successors.
- One-sided p = (1 + #{null CMI ≥ observed CMI}) / (1 + K).

**Strata menu (edits 1–2; fixed order, coarse to fine).** Every level fixes F1(t).
- S1: L1 × F1(t)
- S2: S1 × pair zone
- S3: S2 × line type
- S4: S3 × page block

The pilot (P2) takes the coarsest level at which C1 passes on all three size controls. If none passes, the phase
stops at the pilot. The chosen level is used for every text, every generator and every statistic.

### 4.2 R_xv: cross-vocabulary ending routing (edit 3; form changed by D1)
For one split:
- Predecessor word types are ranked by frequency in the window or skeleton (ties broken by a split-specific random
  key) and taken in consecutive pairs of ranks. One type of each pair goes to half A and the other to half B, at
  random. This gives a frequency-balanced split.
- For each half X, the **departure table** over all cells (l1, l2, f) is
  D_X(l1, l2, f) = c_X(l1, l2, f) − c_X(l1, l2) · c_X(l1, f) / c_X(l1), counting pairs whose predecessor is in X.
- The split's **transfer** is the correlation r = Σ D_A D_B / √(Σ D_A² · Σ D_B²).

R_xv_raw is the mean r over 20 splits. **R_xv** = R_xv_raw − its mean over K stratified re-pairings (the same strata
and the same splits). Its one-sided p is computed as for R.

Pair memory (specific word → word pairings) does not transfer across disjoint predecessor vocabularies; a rule on
ending units does. **The word "ending" in any reading rests on R_xv, and so appears only in Q1 readings (A9).**

### 4.3 Scales (edit 8)
- **Raw:** R and R_xv in bits.
- **Rn** = R / Ĥ(F1(t+1) | L1(t)).
- **Coarse:** L2 and F1(t+1) coarsened to the text's (or skeleton's) 11 most frequent values plus OTHER (the C2108
  precedent). R and R_xv are recomputed on the coarse scale.

### 4.4 Windows
- Per text, W = 200 windows of N consecutive within-line pairs. A window starts at the first pair of a line chosen
  uniformly among feasible starts, takes pairs in order and does not wrap.
- A text's Q2 value is its window median, with the 2.5–97.5% window interval.
- B is windowed the same way on the primary skeleton.
- **B's Q2 CI (edit 7; resampling changed by A3, K by A5):** folio half-sampling.
  - There are 200 replicates. Each draws ⌊F/2⌋ of B's F folios (41 of 83) without replacement, keeps them in
    manuscript order with each folio's line order, and windows (W = 50, K = 100) and scores the result as B.
  - A replicate with no feasible N-pair window is redrawn from the same generator.
  - The CI is the 2.5–97.5% interval of the replicate window medians.
  - Every required variant of 5.2 is computed in each replicate window.
- Windows use K = 200, except the bootstrap (K = 100, A5). Full-skeleton values (B-null, Q1) use K = 1,000 for B and
  the size controls, and K = 200 per rival and placement member.

### 4.5 Secondary and sensitivities (reported, not verdict-bearing unless section 5 says so)
- **R_len3:** only pairs whose t has at least three units.
- **R_x30:** pairs where t or t+1 is among the window's 30 most frequent types are removed. A type's frequency is the
  number of pair slots (as t or as t+1) it fills in the window.
- **R_F2:** the target is the first two units of t+1.
- R by pair zone.
- **The top-20-pair share:** the drop in R when the 20 most frequent (t, t+1) type pairs are removed, as a share of R.
- **Edge-trimmed:** each line's first and last pair dropped (edit 15).
- B on ZL, B in EVA characters, NL with diacritics stripped.
- **Diagnostics (confirmation edits 4, 12):** per window, the share of pairs in singleton strata, the number of
  strata, and the pair counts of the R_len3 and R_x30 subsets, for every labelled text and for B (median and
  2.5–97.5%).

## 5. Rules
### 5.1 Certification of the instrument (controls and pilot only; before B, the decisive texts and the rivals)
- **C1 size (thresholds changed by A2):** on G-EDGE and G-EDGE2 members on the primary skeleton and R2aL members on
  the PHASE_779 (= Q1) skeleton (M = 200 each; K = 1,000; level S4), for R and R_xv, raw and coarse. That is 12
  checks (3 controls × 4 statistics), each Bonferroni-adjusted over the 12:
  - the one-sided p is uniform (KS p > 0.05/12 = 0.0042);
  - |mean| < 2.87 SE (two-sided 0.05/12).
- **C2 power, built in:** on R2L members (M = 200; K = 1,000), p < 0.01 for R in at least 95% of members. R_xv is
  reported.
- **C3 power (B side; moved by D3; run settings by A4):** on R2aL windows at the chosen N (B's script and
  composition, no two-unit routing), the substitution plant of section 6 at the target equivalent R (0.010 bits) is
  detected (p < 0.01) in at least 80% of windows, with unplanted windows detected in at most 5%. Otherwise the Q2
  labels are descriptive.
  - At the run: M = 100 members, one window each, K = 200; p over {0.05, 0.06, 0.07, 0.08, 0.1}; C3 is read at the p
    whose median realised equivalent R is nearest 0.010 bits. Base detection uses the same members' unplanted
    windows.
  - The plant on natural windows (P3) is reported as a sensitivity only.
- **C4 code:**
  - Two independent implementations. The observed CMI and R_xv_raw agree to 1e-10 on 5 pilot windows and 5 control
    members. The null means agree within 4 SE.
  - Fixed seeds reproduce R exactly.
  - The margin assertions of 4.1 hold on every null draw.
- **Gates at the run (A6):**
  - C1, C2 or C4 failing stops the phase after stage 1 of 5.5 (phase record only; nothing further is computed).
  - C3 failing makes the Q2 labels descriptive; the stages still run.
  - Independent certification (5.3) is read from the Q2 label as computed, whatever C3's outcome: it asks whether
    natural texts reach B's value, not whether B's routing is detectable. Both facts are reported.

### 5.2 Q2 label (for R; R_xv is descriptive, A9)
The labelled decisive texts are those with at least N pairs.
- **ABOVE:** B's CI lower bound **and** B's own 2.5% window quantile both exceed every labelled text's 97.5% window
  quantile (confirmation edit 3, as amended in section 15).
- **BELOW:** B's CI upper bound **and** B's own 97.5% window quantile are both below every labelled text's 2.5% window
  quantile.
- Whether B's window median lies inside its CI is reported (flag CI-MISCENTRED when it does not); it does not gate
  the label.
- **INSIDE:** B's window median lies inside the [2.5%, 97.5%] window interval of at least 2 labelled texts, from at
  least 2 languages and at least 2 classes.
- **EDGE:** otherwise.

**Agreement:** a label stands only if it is the same under every required variant of R (raw, Rn, coarse, R_len3,
R_x30 and the NL orthographic normalisation); otherwise it is **SCALE-DEPENDENT**.

**R_xv (A9):** reported for raw, coarse and the orthographic normalisation as B's window median, window interval and
CI, with the texts whose window interval contains B's median and the texts' overall range. No label.

**Class labels:** issued only for classes with at least 8 labelled texts (at N = 8,000, class L only); the same
rules within one class, without the two-class clause. They carry the panel's status (C3 and B-null): descriptive
when the panel's R label is.

**Operating characteristic (descriptive, stage 4 of 5.5, no B; confirmation edit 5):** each labelled decisive text,
its window median and window interval standing for B's median and CI, is placed among the other labelled texts under
every required R variant and under the agreement rule. The counts are reported beside B's label.

**Singleton-share-matched placement (descriptive; confirmation edit 4):** B's R placed by the same rule among the
labelled texts whose median singleton share is within 0.10 of B's. No label.

### 5.3 Independent certification of a discriminator (at the run, after stage 4 of 5.5, before any rival)
- R is independently certified if its Q2 label is INSIDE under every required variant of 5.2 and B's R passes the
  B-null check (5.6).
- R_xv is not certified (A9).
- Verse texts count toward the 2-text, 2-language, 2-class condition, but they cannot meet it alone (the 2-class
  clause).

### 5.4 Q1 placement (rivals; family of two)
- Each survivor has M = 2,000 members; R and R_xv are computed per member on the Q1 skeleton.
- B's value is its **full-skeleton** R and R_xv on the Q1 skeleton (K = 1,000), not a window median (edit 12).
- B is outside on a statistic if it lies beyond the ensemble [min, max] **and** |z| > z* = Φ⁻¹(1 − 0.0005/2) = 3.48.
  This is two-sided 0.001 over the family of two survivors.

Labels:
- **OUTSIDE ON R AND R_xv** (direction: rival above or below B; R independently certified: yes / no). This requires B
  outside on both statistics, in the same direction.
- **NOT OUTSIDE** otherwise, reported with each statistic's outside / not outside and both directions (confirmation
  edit 6).

No exclusion label is issued. Any exclusion wording, including any combination with PHASE_778's D2–D6, goes to
human sign-off. The placement-only generators get (z, rank) with no label.

### 5.5 Order of computation at the run
Each stage's outputs are hashed and logged before the next stage starts.
1. The survivor regeneration check (3.4; it computes only the already-exposed D2–D6), then C1–C4 at the frozen
   settings.
2. Decisive natural texts.
3. B, on the primary skeleton and the Q1 skeleton (full-skeleton values, p, windows, bootstrap).
4. B-null check (5.6), Q2 labels and independent certification (5.3).
5. The rivals and placements.
6. Descriptives: Currier A, Gaskell–Bowern, and the ZL and EVA variants.

### 5.6 B-null (edit 6)
If B's full-skeleton R or R_xv on the primary skeleton has p > 0.01 (K = 1,000), that statistic is not a
discriminator. Q1 then reports placements only, without labels, and Q2 on that statistic is descriptive.

## 6. Power pilot (before the freeze; B, the decisive texts and the survivors untouched)
Run on the pilot texts (3.3), the controls (3.4) and the PUBLISHED-tier variants of P6 only.
- **P1, window size.** For N ∈ {2,000, 4,000, 8,000}:
  - sd_w(N) is the median over pilot texts of the window SD of raw R;
  - sd_b(N) is the SD of the pilot texts' window medians.
  - Choose the smallest N with sd_w(N) ≤ 0.25 · sd_b(N). If none qualifies, N = 8,000 and the Q2 labels are flagged
    LOW-RESOLUTION.
  - The same is reported for R_xv; the N choice uses R.
  - The decisive-text counts at each N are reported. This is B-independent (edit 11); 0.0086 stays descriptive.
- **P2, strata.** The coarsest level of the 4.1 menu that passes C1 on all three controls, for R and R_xv on both
  scales.
- **P3, plant.** In a pilot window, each eligible pair (t of at least 2 units) is planted with probability p:
  - word t+1 is replaced by a word drawn from the text's own vocabulary (by token frequency) with the same unit length
    and first unit m(L2(t), L1(t));
  - m is a fixed random map per text (seeded), drawn from the text's F1 distribution;
  - if no such word exists, the pair is left unchanged.
  - The realised equivalent R (planted window R − unplanted window R) is reported.
  - p is scanned over {0.02, 0.05, 0.1, 0.2, 0.3}. C3 is read at the p whose median realised equivalent R is nearest
    0.010 bits (the target; a declared round figure of the order of B's known S2, a mild declared coupling, edit 11).
- **P4, B-side window power.** The same plant into R2aL members on the PHASE_779 (= Q1) skeleton, windowed at N: the
  detection rate at the target.
- **P5, code checks.** C4.
- **P6, family pilot (disclosed partial exposure).**
  - Four PUBLISHED-tier variants from walk groups other than d2 (the first four by vi), 50 members each, on the Q1
    skeleton.
  - R, R_xv and their ratio are reported: does walk memory inflate R, and does R_xv neutralise it?
  - The survivors and the d2 alternates are not used.
- **Runtime:** of a full run at the chosen settings.

The pilot's numbers go into a frozen v1. Any rule they change is listed as an amendment, and v1 gets a
confirmation pass before the freeze.

## 7. What this test cannot show
- That B carries meaning. Every Q2 outcome is compatible with a rule-built notation.
- That no grille or table method produces B. Only the two locked survivors are placed, and PHASE_778's verdict stands.
- That natural language is or is not excluded. Q2 is a placement label; C132 stays at Tier 3 and agenda 1d stays
  parked.
- Anything about C2082's class-target form beyond R's re-operationalisation.
- That B and a text differ in routing per re-pairable pair (confirmation edit 4). R counts only association the S4
  null cannot reproduce, and the share of re-pairable pairs differs: about 0.25 of pairs sit in singleton strata in
  R2aL windows (which keep B's page stocks; G-EDGE windows, with random word draws, 0.37–0.43), 0.25–0.58 in the
  pilot texts, and natural-text R falls as that share rises (Spearman −0.50,
  22 pilot texts, descriptive). S4 also absorbs part of genuine routing (R2L from S2 to S4: R 0.050 → 0.032, R_xv
  0.81 → 0.40). An ABOVE may be partly mechanical; a BELOW is conservative.
- That R_xv orders B and a natural text by routing strength (A9).

## 8. Compute and announcement
- Pilot: single process at Idle priority, under 4 GB (run at 1, then 4 workers; section 13).
- Run (A8): up to 6 workers at Idle priority, announced to oracle-a8 with its start and expected end. Estimated
  about 200,000 CPU-seconds (section 13.7), about 12 hours on 6 workers.
- The run is `scripts/run823.py`. It checks every file and setting in `freeze823_hashes.json` before computing
  anything and writes each stage's output and its sha256 before the next stage starts
  (`results/run/run823_stage_hashes.jsonl`). It is resumable from a per-task cache. Members and windows are seeded
  individually, so an interruption changes no value.

## 11. Audit dispositions (v0 → v0.1)
All 15 edits are adopted:
- Edit 1: F1c(t) in every stratum.
- Edit 2: strata menu; G-EDGE2 and R2aL added to C1.
- Edit 3: R_xv; Q1 requires both statistics.
- Edit 4: placement labels without exclusion wording; readings restated.
- Edit 5: certification by at least 2 texts' window intervals, 2 languages and 2 classes, under every variant.
- Edit 6: B-null outcome.
- Edit 7: B's bootstrap CI; ABOVE/BELOW against the texts' window quantiles; class labels only at 8 or more texts; the
  INSIDE reading.
- Edit 8: coarse scale; orthographic variant; EVA reported only.
- Edit 9: R_len3 and R_x30 required for R; top-20-pair share.
- Edit 10: R named as a re-operationalisation; section 1 corrected.
- Edit 11: N menu including 8,000; N_min for pilot selection fixed at 8,000; B-independent resolution anchor; plant
  by real-word substitution with a fixed target; P4; two implementations; P6.
- Edit 12: survivor regeneration check; B's full-skeleton value for Q1.
- Edits 13–15: blindness additions; family z* = 3.48 with K = 1,000; edge-trimmed variant.

**Departures from the edits as written:**
- The pilot pool covers 3 languages, not 5. The pool has no others with at least 8,000 pairs outside the decisive
  works.
- Gaskell–Bowern is kept descriptive rather than power-gated.

## 12. Smoke and development changes (before the pilot; controls and one held-out text only)
- **D1, R_xv form.**
  - The v0.1 held-out log-gain with additive smoothing went strongly negative on a held-out text: on hsms_CZM at
    N = 4,000, R_xv was −0.03 to −0.07 with p ≈ 1 (`results/smoke823.json`, first run). Its overfitting penalty grows
    with word-specific structure that does not transfer, so it conflated "no transfer" with "much pair memory".
  - It is replaced by the departure-table correlation of 4.2, whose null expectation is about 0 under pure pair
    memory.
  - Development check on controls (`results/devcheck823.json`): R2L (two-unit routing built in) gives R_xv 0.82,
    against a null SD of 0.11 (p at the floor). R2aL and G-EDGE2 give about 0.
- **D2, F1(t) in full.**
  - With F1(t) coarsened to the top five plus OTHER, G-EDGE2 (t+1 drawn given the full first unit of t) gave a mean R
    of 0.0030 (SE 0.0004), with 60% of members at p < 0.05 at S2/S3.
  - With the full first unit, it gave 0.0006 (SE 0.0003), with 5–10% at p < 0.05. G-EDGE was clean under both
    (`results/devcheck823_f1c.json`; M = 20).
  - The strata use the full first unit.
- **Reporting fix.** The smoke's "units 257" counted two-unit target codes too. The pilot texts' letter inventories
  are 22–46.
- **D3, C3 moved to the B side.** In the dry run, every unplanted natural window already had R at p < 0.01 (NL
  routing beyond the last letter is strong: R about 0.08–0.12 bits on the smoke text). Plant detection on natural
  windows is therefore uninformative. C3 is read on the R2aL plant (P4), where unplanted windows detect nothing. The
  natural-window plant (P3) stays as a sensitivity with W = 10. The pilot runner is resumable (a per-task cache in
  `results/pilot_cache/`).

## 13. Power pilot results (2026-12-14; held-out texts, controls and PUBLISHED variants only)
Script `scripts/pilot823.py`; output `results/pilot823.json`, log `results/pilot823_log.txt`, per-task cache
`results/pilot_cache/`. Run at Idle priority: 1 worker under an oracle-a8 light hold, then 4 workers from the cache.
A reporting bug at the end of P3 (a leftover name from before D3) stopped the run once; the 1,100 P3 tasks were
cached, the line was fixed, and P3–P6 were resumed. No value changed.

### 13.1 P5 (C4): PASS
CMI and R_xv agree with the reference implementations to about 1e-15 on 5 pilot windows and 5 G-EDGE2 members; the
null means agree (|z| at most 2.3); fixed seeds reproduce R.

### 13.2 P2 (strata): level S4
| Level | G-EDGE | G-EDGE2 | R2aL | R2L power (R) |
|---|---|---|---|---|
| S1 | fails mean (R z 2.5; R_xv z 2.5) | passes | fails: R 0.0017, 34% of members p < 0.05; R_xv 0.137 | 1.0 |
| S2 | fails mean (R z 2.5; R_xv z 2.0) | passes | fails: R 0.0016, 31%; R_xv 0.138 | 1.0 |
| S3 | fails mean (R z 2.3; R_xv z 2.1) | passes | fails: R 0.0010, 18%; R_xv 0.132 | 1.0 |
| S4 | passes (R z 0.4) | passes | passes (R −0.00003, 4%; R_xv −0.013, KS p 0.09) | 1.0 |

(M = 100 per control, K = 200; R2L M = 50.) Reading: without the page block, R and R_xv read page-level
composition as routing on the routing-free device control. The page-stratified null removes it. S4 is used
throughout. **Consequence, descriptive:** B's earlier S2 figure (PHASE_764, 0.0086 bits, within-segment shuffle null)
may contain a page-composition share. C2082 is not affected: it compares kernel glyphs with matched control glyphs
within B under the N5 null, so a page effect enters both sides. The D3 note's "0.08–0.12 bits" for natural windows
was measured before page strata; at S4 the pilot texts' window medians are 0.011–0.052 (13.3). S4 also absorbs part of genuine routing: on R2L (two-unit routing built in), from S2 to S4, R 0.050 → 0.032 and
R_xv 0.81 → 0.40.

### 13.3 P1 (window size): N = 8,000, not LOW-RESOLUTION
Median window SD over the median-spread between texts (sd_w / sd_b):

| N | R | R coarse | R_xv | R_xv coarse |
|---|---|---|---|---|
| 2,000 | 0.96 | 1.06 | 1.82 | 2.13 |
| 4,000 | 0.50 | 0.64 | 1.09 | 1.17 |
| 8,000 | **0.21** | 0.36 | 0.59 | 0.61 |

N = 8,000 meets the 0.25 criterion on R. R_xv resolves natural texts less well (0.59), and on B's script it does
not resolve them at all (A9). Pilot texts at N = 8,000 (22 texts): R window medians 0.011–0.052 bits (median about
0.022); R_xv −0.008 to 0.063; R detected (p < 0.01) in every window of 21 texts and in 0.98 of one text's windows.
Several texts' R_xv is near 0: their routing beyond the last letter is not detected as transferring across
predecessor halves. Pair memory is one reading of that; it is not tested.

**Decisive-text sizes at each N** (`scripts/counts823.py`, `results/decisive_counts823.json`; pairs only):

| N | labelled texts | L | N | S | languages |
|---|---|---|---|---|---|
| 2,000 | 27 | 11 | 5 | 11 | 9 |
| 4,000 | 24 | 10 | 5 | 9 | 8 |
| 8,000 | **20** | **9** | **4** | **7** | 8 |

At N = 8,000, 20 decisive texts are labelled (8 languages); 11 are reported descriptively. Only class L reaches the
8 texts a class label needs (5.2); classes N and S are descriptive.

**Operating characteristic (leave-one-out on the pilot texts; window interval as a stand-in for the CI;
`scripts/oc823.py`, `results/oc823_pilot.json`).** A pilot text placed among the other 21: INSIDE 15/22 on raw R,
18/22 on coarse R, 22/22 on R_xv, 21/22 on coarse R_xv; EDGE otherwise; never ABOVE or BELOW. On raw and coarse R
together: INSIDE 13, SCALE-DEPENDENT 7, EDGE 2. INSIDE is therefore reachable for a natural-like value but not
assured. Independent certification of R needs INSIDE under all six required variants, so it is less likely still.
The pilot covers only the scales P1 computed; the run reports the full six-variant figure on the decisive texts
(5.2).

### 13.4 P3 (plant on natural windows; descriptive, W = 10)
Every unplanted natural window detects R (p < 0.01). Median realised equivalent R: p 0.02 → −0.0004; 0.05 → 0.0020;
0.1 → 0.0097; 0.2 → 0.0389; 0.3 → 0.0823 bits. R_xv detection: 0.19, 0.35, 0.88, 1.00, 1.00.

### 13.5 P4 (C3, B-side plant on R2aL windows): PASS
| p | equivalent R (median) | detected (R) | detected (R_xv) |
|---|---|---|---|
| 0.02 | 0.0015 | 0.05 | 0.00 |
| **0.05** | **0.0074** | **0.80** | 0.80 |
| 0.1 | 0.0192 | 1.00 | 0.95 |
| 0.2 | 0.0675 | 1.00 | 1.00 |
| 0.3 | 0.1292 | 1.00 | 1.00 |

Unplanted windows: 0 of 20 detected. C3 is read at p = 0.05 (nearest the 0.010 target) and passes at exactly 0.80
(16/20) at an equivalent R of 0.0074, below the target, so power at the target is at least this. With M = 20 the
interval on 0.80 is wide; A4 sets the run's C3 check.

### 13.6 P6 (PUBLISHED grille variants, Q1 skeleton, 50 members each, S4, K = 200)
| vi | R mean (SD) | members R p < 0.01 | R_xv mean (SD) | members R_xv p < 0.01 |
|---|---|---|---|---|
| 40 | 0.0024 (0.0014) | 32% | 0.036 (0.070) | 6% |
| 41 | 0.0022 (0.0017) | 26% | 0.032 (0.067) | 6% |
| 48 | 0.0042 (0.0015) | 74% | 0.064 (0.091) | 10% |
| 49 | 0.0037 (0.0014) | 64% | 0.047 (0.082) | 8% |

Walk memory raises R on table-and-grille walks; R_xv mostly does not respond. This is why Q1 requires both
statistics.

### 13.7 Runtime (`run823.py --bench`, single process, no contention)
A window with every variant: 6.3 s at K = 200, 3.0–3.8 s at K = 100; window base only 5.3 s; full control member at
K = 1,000: 62 s; full member at K = 200: 12 s; grille generation 0.2 s. The run (C1/C2 800 members; C3 600
windows; 8,000 decisive windows; 200 B windows and 10,000 bootstrap windows; 4,000 rival and 600 placement members;
descriptives) totals about 200,000 CPU-seconds.

### 13.8 Run-script smoke (`PHASE823_SMOKE=1`; `results/smoke_run/`)
Every stage of `run823.py` was run at tiny sizes on stand-ins: pilot texts for the decisive panel, a G-EDGE member
for B, and the already-exposed PUBLISHED variants vi 40/41 for the survivors (their regeneration check reproduced
PHASE_778's D2–D6 exactly, max |diff| 0). The smoke also computed the placement-only generators (2 members each,
K = 20) and 6 Gaskell–Bowern samples, which is disclosed partial exposure of those descriptive arms. No real B, Currier
A or decisive text was scored. The smoke found the bootstrap bias that A3 fixes.

**Pre-freeze survivor regeneration check** (diff check D1; `scripts/regen_prefreeze823.py`,
`results/regen_prefreeze823.json`; single process). vi 18 (EXTENDED/random/d2/continue/keep/noredraw/full/V0) and
vi 24 (STEELMAN/chain/d2/continue/keep/noredraw/full/V0): members m = 0–19 at offset 0 and m = 0–4 at offset
5,000,000 reproduce PHASE_778's stored D2–D6 exactly (50 members, max |diff| 0, same missing-value pattern). Only
D2–D6, already exposed in PHASE_778, were computed; no R or R_xv. The run repeats the check in stage 1.

## 14. Amendments v0.2 → v1 (before the freeze; all B-blind)
- **A1, pilot-fixed settings.** Level S4 (13.2); N = 8,000 (13.3). Labelled decisive texts: the 20 with at least
  8,000 pairs in both the primary and the orthographic units.
- **A2, C1 multiplicity.** The v0.2 gate (12 checks, each |mean| < 2 SE and KS p > 0.01) fails by chance alone with
  probability of the order of 0.25–0.45 when every control is exactly calibrated (each mean check 5% two-sided,
  partly correlated across scales). Each check is now Bonferroni-adjusted over the 12 (|mean| < 2.87 SE; KS
  p > 0.0042). With M = 200 the mean check still flags any bias above about 0.0002–0.0003 bits, a small fraction of
  the 0.010-bit target and of the pilot texts' values (0.011–0.052). The pilot's level choice (P2) used the v0.2
  thresholds. Under A2's thresholds G-EDGE's S1–S3 mean z (2.3–2.5) would pass, but R2aL fails S1–S3 decisively
  (18–34% of members at p < 0.05, KS p down to 1e-16), so the level stays S4. For R_xv the mean check flags a bias of
  about 0.025 (2.87 × member SD 0.12 / √200), about 0.2 null SD.
- **A3, B's CI by folio half-sampling.** The v0.2 with-replacement folio bootstrap duplicates folios. Duplicated
  triples raise the plug-in CMI of the window, while the page-stratified null permutes each copy separately. On a
  G-EDGE stand-in whose own windows give R 0.0001 (2.5–97.5%: −0.0011 to 0.0006), the replicate medians were
  0.006–0.009 bits; with half-sampling they are −0.0027 to 0.0048 (CI −0.0027 to 0.0042). Half-sampling never
  duplicates a folio. Its windows, however, take about 83% of a half-sample and so mix folios from every section,
  whereas B's own windows (like every text's) are contiguous; under section-dependent routing (C1721) the replicate
  values can be centred away from B's window median. B-blind check (`scripts/hscheck823.py`,
  `results/hscheck823.json`; two composites of two pilot texts in different languages, about B's size, builder
  pseudo-pages as folios): MLG + Castilian, contiguous median 0.0251 outside the half-sample CI 0.0141–0.0245;
  German + Castilian, contiguous median 0.0159 inside the CI 0.0123–0.0289 but below its centre 0.0195. The CI is
  therefore used only together with B's own window interval (5.2), which treats B exactly like a text.
- **A4, C3 at the run.** M = 100 (from 20), K = 200 (windows), p grid {0.05, 0.06, 0.07, 0.08, 0.1}: the pilot's
  equivalent R was 0.0074 at p = 0.05 and 0.0192 at p = 0.1, so the target lies between; the finer grid measures
  power near the declared target rather than below it. The target (0.010 bits) and the reading rule are unchanged.
- **A5, bootstrap K = 100.** The null-mean error at K = 100 is about null SD / 10 ≈ 0.0003 bits against window SDs
  of 0.0008–0.008 bits on natural texts. It adds under about 1% of variance to a replicate median and halves the
  bootstrap's cost.
- **A6, gates at the run** (5.1): C1, C2 or C4 failing stops the phase; C3 failing makes the Q2 labels descriptive;
  certification is read from the Q2 label as computed.
- **A7, placement-only generators fixed** (3.4): Naibbe GV1 / P-REC / STREAM / sr 0 / V0, Timm–Schinner, PHASE_815
  A / P-REC; their own seeds; the Q1 skeleton.
- **A8, workers.** Up to 6 workers (section 8).
- **A9, R_xv descriptive in Q2 (confirmation edit 1).** P1's resolution criterion applied on B's script (unplanted
  R2aL windows from P4; B-blind): R 0.0021 / 0.0102 = 0.21 (passes); R_xv 0.106 / 0.018 ≈ 5.8 (fails; the bar is
  0.25). R_xv's scale depends on the unit inventory: B's glyph units give far fewer (l1, l2, f) cells than letters.
  It is also non-monotone in routing strength on B's units (P4 plant: 0.07, 0.29, 0.45, 0.27, 0.15 for p 0.02–0.3;
  R2L 0.81 at S2, 0.40 at S4), while on letters the plant response is monotone (P3). In Q2, R_xv is reported without
  a label and carries no certification. Its role in Q1 is unchanged: there B and the survivors share skeleton and
  units, and R_xv guards against pair memory (P6).
- **Implementation details (not rule changes):**
  - Secondaries (4.5) are computed once per decisive text and for B on the full text or skeleton at K = 200, not
    windowed: R_F2, R by pair zone, edge-trimmed (= the interior zone), the top-20-pair share, and NL with
    diacritics stripped (and the orthographic variant's full-text value).
  - The 11 unlabelled decisive texts are reported by their full-text values (K = 200).
  - Gaskell–Bowern: each sample's segments are lines, cut into pseudo-pages of at least 270 tokens; R at S4,
    K = 1,000. The B comparison is 20 sets of contiguous B windows matched to each sample's pair count (K = 200),
    reported as pair-weighted set means.
  - ZL B: segments as lines, folios as pages, no line type (all body). EVA B: the primary skeleton in EVA characters.
  - Seeds are tuples per purpose (for example [seed, 7] for a control member's statistics), so no member's
    statistics stream equals another member's generation stream.
  - The run asserts PYTHONHASHSEED=0. The Naibbe, PHASE_815 and PHASE_779 skeletons are asserted equal to the Q1
    skeleton.
  - The freeze covers the scripts, this document, the pilot outputs, the transcripts (H and ZL), the decisive and C4
    pilot texts, the PHASE_757/778/779/815 code and results used, the Naibbe and Gaskell–Bowern inputs, and
    PHASE_815's own input list.
  - Class labels (5.2) apply the same rules within one class, without the two-class clause.

## 15. Confirmation pass (lean-expert, 2026-12-14; `results/audit/lean_confirmation_v1.md`): FREEZE WITH EDITS
Three BLOCKING, three IMPORTANT and six MINOR findings. Dispositions:

| # | Finding | Disposition |
|---|---|---|
| 1 | BLOCKING: R_xv cannot be placed among natural texts on B's script | adopted as A9 (R_xv descriptive in Q2, not certified; kept in Q1); 4.2, 5.2–5.4, 1.1 |
| 2 | BLOCKING: readings 1.1 misleading | adopted: rows replaced as proposed (INSIDE and EDGE frequencies, R's definition, R_xv's power in Q1, NOT OUTSIDE detail) |
| 3 | BLOCKING: half-sample CI centred on an all-section mixture | adopted in substance, **amended**: the proposed rule (ABOVE/BELOW only if B's median lies inside its CI) would, by the B-blind check in A3, often suppress both labels whatever B's value. v1 instead requires B's CI bound **and** B's own contiguous window interval to clear every text; the containment is reported as a flag. A miscentred CI then cannot by itself produce ABOVE or BELOW. Sent back to the reviewer for a diff check. |
| 4 | IMPORTANT: R's scale depends on stratum fineness | adopted: diagnostics in 4.5, section 7 limit, singleton-share-matched descriptive placement (5.2), readings 1.1 |
| 5 | IMPORTANT: operating characteristic partial, script missing | adopted: `scripts/oc823.py`, `results/oc823_pilot.json` (13.3); full six-variant leave-one-out on the decisive texts at the run (5.2) |
| 6 | IMPORTANT: NOT OUTSIDE should name the statistic | adopted (5.4, code) |
| 7 | MINOR: class labels ignore C3 / B-null status | adopted (5.2, code) |
| 8 | MINOR: regeneration check NaN-blind; rerun offset unchecked | adopted: same missing-value pattern required; m = 0–4 at offset 5,000,000 added (3.4) |
| 9 | MINOR: PYTHONHASHSEED, seed reuse, skeleton asserts | adopted (implementation details, A-list) |
| 10 | MINOR: freeze coverage | adopted (implementation details) |
| 11 | MINOR: wording (P4 skeleton, detection 0.98, pair memory untested, A2 rationale and R_xv bias, S4 absorption) | adopted (6, 13.2, 13.3, A2) |
| 12 | MINOR: subset pair counts for R_len3 / R_x30 | adopted (4.5 diagnostics, code) |

The run-script smoke was re-run after the edits (`results/smoke_run/`, stand-ins only): every stage ran; the
regeneration check on the stand-in variants reproduced D2–D6 exactly.

**Diff check (same reviewer, after the edits): FREEZE WITH EDITS, nothing blocking.** The finding-3 replacement is
accepted (stricter than a CI-only rule; matches the 1.1 reading; containment as a flag). Edits:
- D1 (important): the survivor regeneration check moves to stage 1 of 5.5, so a mismatch stops the phase before any
  B value exists; also run once before the freeze. Both done (3.4, 5.5, 13.8; run823.py `regeneration_check`).
- D2: the half-sampling docstring's variance claim removed. Done.
- D3: section 7's singleton-share figure corrected (R2aL windows about 0.25; G-EDGE windows 0.37–0.43). Done.
- D4: the Q2 question in section 1 now names R, not "ending routing". Done.
- D5: a comment in `oc823.py` explains why its containment-gated form equals the run's rule there. Done.
The smoke of stage R1 with the moved check passed (stand-ins vi 40/41).
