# PHASE_821 scoping memo: lean-expert rigor audit (2026-12-13)

**Verdict: REVISE SCOPE.** Corpus scouting can go ahead now, since it is light work and computes no B statistic.
Pre-registration v1 should wait until findings 1–6 are settled.

Scope of this audit: I read `SCOPING.md` and `INDEX.md` only. Facts about earlier phases come from the registry rows
and the status brief (C132, C2091, C2114, C2101–C2105, C2108, C956, C1417, C1486, C2016, C2089; PHASE_782, 764, 819
and 820). I computed no Currier B statistic and ran no script.

---

## Findings (ranked)

### 1. R_NL leaves out NL written one unit per line, and the "open part" needs the exact union
- R_NL as stated is "any NL, one fixed spelling per word". That includes NL laid out **one unit per line**: verse
  written one verse per line, lists, glossaries, and recipe or charter collections whose entries begin lines ("Item",
  "Recipe", ℞).
  - These texts carry strong word × line-position dependence: rhyme words at line end, entry words at line start.
  - They are the NL class most like B's line organisation (C357, C956).
  - The memo files Dante as "a separate class" but does not say what the verdict does with that class.
  - **Change:**
    - Classify every candidate text by layout (run-on or line-unit) from metadata, before computing anything.
    - Then either include line-unit texts in the decisive panel, or scope the exclusion explicitly to **run-on
      layouts** and name line-unit NL as an open part.
- **State the open part as the complement of the union of the existing rows:**
  - C2091 covers P5 ≥ 8. Its raw repeat count is invariant under any one-to-one word map, so for R_NL it is in effect
    map-free.
  - C2114 covers topical text with k ≤ 4. Its scope is bounded: herbal, recipe, regimen and treatise works in Latin,
    German, English, French and Spanish, and it was not powered where topic varies little from page to page.
  - The open part is therefore P5 < 8 AND (non-topical, OR topical outside C2114's genres and languages, OR topical
    below its detection power).
  - **Change:** fix C2091's P5 rule before any line-position statistic. Make the decisive panel subset the texts with
    **P5 < 8**, so the new test covers the complement rather than re-excluding what C2091 already excludes.
- **Define "word" as the written form in the most diplomatic layer available**, so abbreviated and full forms count as
  distinct words. R_NL defined on normalised forms is a weaker rival, easier to exclude. It is not the target, because
  a real scribe's own variation belongs to the rival.
- R_NL also includes any deterministic verbose substitution that keeps word spaces. That is fine; say so explicitly.

### 2. Line-position dependence has ordinary NL scribal sources, and the merge variant points the wrong way
- **NL mechanisms that raise word-form × line-zone dependence:**
  1. **No-split wrapping to a margin.** If words are never split, the line end selects for short words. B splits no
     words: 0 against 0.2 expected (PHASE_820). Under R_NL, B's writer therefore used exactly the convention that
     produces this effect.
  2. **Line-end abbreviation and suspension.** For example, the Latin macron for final -m/-n is commoner at line end.
     Compare B's line-final -m forms (C1486, C1435).
  3. **Line-end fillers.**
  4. **Line-initial capitals and paragraph marks.**
  5. **For line-start avoidance (C2101):** compositors' and scribes' avoidance of "stacks", that is, the same word or
     letter beginning consecutive lines. C2105 records, descriptively, that Brunschwig 1500 has the same first letter
     at the overhead position less often than chance (z −5.1).
- **The merge variant is anti-conservative.** The memo's variant merges allograph and abbreviation classes on the NL
  side. That removes exactly these conventions, which lowers NL's values and makes exclusion easier.
  - **Change:** the decisive comparison uses the **unmerged, unexpanded diplomatic NL**. The merged variant is
    descriptive only.
- **Record per-text metadata before computation:**
  - whether the layer used expands abbreviations (expansion destroys mechanism 2);
  - the line-end split rate;
  - whether the line breaks are the manuscript's or an edition's.
- **Set panel minimums in advance:** a fixed number of manuscripts with a near-zero split rate and unexpanded
  abbreviations.
- **The most relevant rival is under-represented.** That rival is Latin or German written by hand in the 14th–15th
  centuries. The current candidates are ReM (1050–1350), Old Norse, and DTA prints from 1600–1900.
  - **Change:** also scout ReF (Early New High German, 1350–1650) and ReN (Middle Low German), both diplomatic with
    line positions (verify), and charter corpora that encode line breaks. Charter formulae are themselves line-unit
    structure, so classify them by layout.
- **Mechanism ceiling (descriptive):** re-wrap NL with greedy no-split wrapping to a fixed width, once with and once
  without abbreviating line-final words to fit. This shows how much position dependence mechanisms 1 and 2 produce
  mechanically.

### 3. The primary statistic as specified is unsound, the unit-level statistics cannot carry the verdict, and the table has errors
- **Problems with word identity × zone as plug-in excess MI per 30-line chunk:**
  - The table is V × Z with V in the thousands, and a chunk holds about 270 tokens, so sparsity dominates the plug-in
    value.
  - The permutation-centred excess then tracks each corpus's type-token profile (inflected MHG, Old Norse and Latin
    against B), not only positional dependence.
  - "Match lines and words per chunk" cannot be met when words per line differ between corpora.
- **Proposal:** G_edge, the held-out gain in bits per token for predicting that a token is line-initial (and,
  separately, line-final).
  - Model: logit P(edge | type, L) = logit(1/L) + β_type, with β ridge-shrunk.
  - Vocabulary: types covering a fixed share X of tokens in each corpus keep their identity. X is fixed in advance
    (for example 60%), so coverage is matched rather than type count. All other types are pooled into corpus-frequency
    bands (1, 2–4, 5+).
    - Type identities and frequency bands are **invariant under any one-to-one word map**.
    - The L offset absorbs differences in line length between corpora.
  - Estimation: fit on half the pages, evaluate on the other half, swap, and average.
  - Null: within-line permutation of the evaluated lines, which keeps the words and L. Report G minus the null mean,
    and gate each corpus on its null being centred at 0 (PHASE_819/820).
  - Line filters, identical for B and NL:
    - keep lines with L ≥ 5, or L in a common window;
    - drop paragraph-first and paragraph-last lines (in B these carry gallows openers and p/f forms, C864 and C1788;
      in NL, initials, rubrics and short last lines);
    - drop labels, rubrics, and lines interrupted by initials or drawings (B's `<->` breaks, C2089).
  - Size: a fixed number N of analysable tokens per corpus, with a page-block bootstrap at that same N for B and every
    text.
- **Unit-level statistics can only be descriptive** for R_NL. These are first unit × zone, boundary coupling and
  D_rot. They are not invariant under a one-to-one word map, because a map can move a word's position information into
  its first glyph.
  - A data-processing-inequality route (B's unit-level value against NL's word-level value) would be map-free only if
    the NL estimate were an upper bound. Held-out estimators give lower bounds, so this route must not decide.
- **Table corrections:**
  - **Line-start avoidance does have NL anchors:** Aberdeen Bestiary 1.16 and Brunschwig 1500 0.95 (C2101), plus
    C2105's descriptive result.
  - **Boundary coupling is already inside or at the top of the NL range.** C2108: B's raw J is +0.183, level with the
    Tagalog NT at +0.181, and B is 2nd on T2. Drop coupling as a candidate discriminator.
  - **B's word-level line-position dependence is partly known as well.** C956 reports 192 of 334 types zone-exclusive,
    2.72× shuffle.

### 4. Panel size, margin, the single-text rule, and a feasibility gate
- **Panel size.**
  - With n exchangeable texts, a new NL text falls above the panel maximum with probability 1/(n + 1). Two anchors
    mean nothing, and n ≈ 10 still gives 9%.
  - **Require** at least 20 texts, 6 languages and 12 independent manuscript hands, at most 3 texts per language or
    hand cluster, and at least 3 genre classes, with layout classified for every text.
- **Decision rule.** B is "outside" only if both conditions hold:
  - (a) B's lower 2.5% bound (matched-N bootstrap) exceeds the upper 97.5% bound of the highest NL text;
  - (b) B exceeds the 99% upper prediction bound for a new text in a new language, under a hierarchical model (text
    within language) on log G.
  - Fix both formulas before any NL value is computed.
- **Single text.** Any NL text that passes its instrument null and reaches B blocks re-establishment for its class.
  C2108's Tagalog case is the precedent.
  - No text may be trimmed except by a rule computed on its null alone.
  - That class is then reported as a gap in the scope.
- **Feasibility gate**, before the lock. If the scouted corpora cannot meet these minimums, stop and rescope C132 to
  C2091 + C2114, an outcome declared acceptable in advance. The minimums cover original line breaks, complete marking
  of word breaks, and unexpanded abbreviations.

### 5. Non-blindness: "new panel, rule fixed on NL alone" is necessary but not sufficient
- **Declare the known B values:**
  - first unit × zone 0.234 (PHASE_782);
  - line-start avoidance 0.65 and 0.67 (C2101, C2103);
  - coupling (C2108);
  - D_rot (C2016);
  - C956's token-level zone exclusivity;
  - the edge carriers (C803, C1417, C1486).
  - Edge zones were chosen knowing B is extreme there. That does not bias the NL side, but the claim is placement on
    a chosen axis, not a discovery.
- **Freeze before any NL statistic:**
  - the corpus list, with inclusion applied from metadata only (commit a hash);
  - the layer used for each corpus;
  - the line filters and zone definitions;
  - X, the frequency bands, the shrinkage and N;
  - the bootstrap blocks;
  - the margin and prediction-interval formulas;
  - **one** decisive variant;
  - the handling of null failures;
  - the scope sentence for each outcome.
- **After NL values are seen:** add no text except under a replacement rule declared in advance, and report every
  text computed.
- **B is placed once.** Fix the B track in advance: for example ZL with uncertain spaces merged as decisive and H
  descriptive, or the reverse. B pooled is decisive; per-section results and Currier A are descriptive.

### 6. The positive controls need specifying
- **The one-to-one-map invariance check is exact for the word-level G by construction.** Label it a code check. Its
  real use is on the unit-level statistics: an adversarial map that concentrates positional information into the
  first glyph shows that those statistics depend on the map.
- **The positional-code control is ill-posed as written**, since any statistic detects a strong enough code.
  - **Specify it on every panel text:** each word gets one fixed line-initial variant and one fixed line-final variant,
    applied to edge tokens with probability p ∈ {0.05, 0.1, 0.2, 0.4, 1.0}.
  - Report the detection rate against p, and p80 (the p detected 80% of the time). Run initial and final controls
    separately.
  - Define a B-matched strength from B's own edge-form shares: C1417 (articulated starts 0.164 against 0.023 mid-line)
    and C1486 (the -m share at line end). Use it for the power statement only.
- **Floor check.** The statistic must rank line-unit NL above run-on prose. If it does not, it is not measuring line
  organisation.
- **Descriptive anchors:** Gaskell–Bowern human gibberish, the Codex Seraphinianus (with its OCR caveat, PHASE_782),
  and Currier A.

### 7. Corpus-specific concerns
- **ReM.**
  - Confirm that "line" means the manuscript line, not the edition line.
  - Much MHG is verse, so classify layout.
  - Check how word breaks at line ends are marked.
  - Check whether the diplomatic forms keep abbreviation signs or expand them.
  - Scribal word joins change each text's type profile; coverage matching handles that.
- **Menota.**
  - Use the level that keeps abbreviations unexpanded. The facsimile level is understood to keep them and the
    diplomatic level to expand them; verify.
  - Separate skaldic verse from prose.
  - The line-begin milestones should be manuscript lines; verify.
- **DTA.**
  - Use the original layer, not the normalised one.
  - Drop catchwords, custodes, running heads and marginalia.
  - Check how completely hyphens are marked.
  - These are prints from 1600–1900: useful for breadth, but not the target rival.
- **Aberdeen.** Usable only with a complete model of word breaks. PHASE_782 kept only 38% of its lines.
- **Brunschwig 1500.** Not usable: PHASE_820's repair has recall 0.42, and the instrument's null fails.

### 8. Other gaps
- **B's word identity depends on the transcription:** H or ZL, and how uncertain spaces are treated. Run both and make
  one decisive.
- **B is a compilation** across sections and hands. Include NL compilations or miscellanies in the panel.
- **Use one code path for B and NL**, with no corpus-specific tuning (PHASE_810's equal-fit lesson).
- **Write the "inside" outcome now:** C132 is restated to the union of C2091 and C2114, with the exact scope sentence
  and the resulting tier.

---

## The pre-registration must contain
1. The scope of R_NL:
   - "word" defined as the diplomatic written form;
   - the layout class covered;
   - the union with C2091 and C2114;
   - the decisive panel subset (P5 < 8, by C2091's rule).
2. A corpus list frozen by metadata (with hash), and per-text records of:
   - layout;
   - abbreviation expansion;
   - split rate;
   - whether line breaks are the manuscript's or an edition's;
   - language, hand and genre.
3. Composition minimums and a feasibility gate whose failure means "rescope".
4. One decisive statistic, fully specified:
   - the held-out G_edge model;
   - zones and line filters;
   - coverage X and frequency bands;
   - N and the page-block bootstrap;
   - the within-line permutation null, with a per-corpus centring gate.
5. A decision rule fixed in advance:
   - non-overlap with the highest NL text, plus a hierarchical prediction bound;
   - the single-text blocking rule;
   - trimming only on null failure.
6. The decisive variant: unmerged diplomatic NL. Merged, unit-level and avoidance results are descriptive only.
7. Positive controls with stated strengths:
   - the positional-code sweep, with p80 and the B-matched strength;
   - the adversarial map for the unit-level statistics;
   - the floor check, line-unit above run-on.
8. The non-blind declaration listing B's known values, plus a single B placement on a stated track.
9. A scope sentence for each outcome, including the "inside" rescope of C132.
