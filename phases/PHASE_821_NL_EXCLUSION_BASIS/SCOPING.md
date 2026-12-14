# PHASE_821: scoping a measured basis for the natural-language exclusion (C132)

**Status:** SCOPING v2 (2026-12-13), revised after the lean-expert scoping audit (`results/audit/lean_scoping_audit.md`,
REVISE SCOPE; findings 1–8 adopted). Not a pre-registration. No Currier B statistic is computed until a
pre-registration is locked. Origin: the v7.51 review flag on C132 and RESEARCH_AGENDA Tier A item 1d. Started under
the user's "proceed as you see fit" (2026-12-13). v1 is in git history (b89b207a).

## 1. The rival, and the open part
- **Rival R_NL.** Currier B is a natural language written one token per word, with one fixed spelling per word, in an
  invented script. That is any one-to-one map from an NL text's written words to tokens, including a deterministic
  letter or verbose substitution that keeps word spaces.
- **"Word" is the written form in the most diplomatic layer available.** Abbreviated and full forms are different
  words, because a real scribe's own variation belongs to the rival. A rival defined on normalised forms would be
  weaker and easier to exclude.
- **Layout classes.** Run-on prose, and line-unit texts (one verse, entry, item or formula per line: verse, lists,
  glossaries, recipe and charter collections). Line-unit NL is the NL class most like B's line organisation (C357,
  C956). Every text's layout is classified from metadata before anything is computed. The pre-registration either puts
  line-unit texts in the decisive panel or limits the exclusion to run-on layouts and names line-unit NL as open.
- **What the existing rows cover:**
  - C2091: P5 ≥ 8 (8 or more repeated 5-word windows in B's skeleton). The repeat count is unchanged by any one-to-one
    word map, so for R_NL the row needs no particular map.
  - C2114: topical text with up to four spellings per word, in herbal, recipe, regimen and treatise works in Latin,
    German, English, French and Spanish, and only where it had detection power.
- **The open part** is P5 < 8 AND (non-topical, OR topical outside C2114's genres and languages, OR topical below its
  power). C2091's P5 rule is applied first. The decisive panel is the subset with P5 < 8, so the new test covers what
  is left rather than re-excluding what C2091 already covers.

## 2. The decisive statistic (proposal, from the audit)
- **G_edge:** the held-out gain, in bits per token, for predicting that a token is line-initial, and separately
  line-final.
  - **Model:** logit P(edge | type, L) = logit(1/L) + β_type, with β ridge-shrunk. The L offset absorbs differences in
    line length between corpora.
  - **Vocabulary:** the types covering a fixed share X of tokens (for example 60%) keep their identity. All others are
    pooled into frequency bands (1, 2–4, 5+). Type identities and bands are unchanged by any one-to-one word map, so for
    R_NL the statistic needs no particular map.
  - **Estimation:** fit on half the pages, score on the other half, swap and average.
  - **Null:** within-line permutation of the scored lines, which keeps the words and L. Report G minus the null mean. A
    per-corpus gate requires the null to be centred at 0 (the PHASE_819–820 lesson).
  - **Line filters, identical for B and NL:**
    - L ≥ 5, or a common window;
    - paragraph-first and paragraph-last lines dropped (in B, gallows openers and p/f forms, C864 and C1788; in NL,
      initials, rubrics and short last lines);
    - labels, rubrics and lines interrupted by initials or drawings dropped (B's `<->`, C2089).
  - **Size:** a fixed number N of analysable tokens per corpus, with a page-block bootstrap at the same N for B and every
    text.
  - **One code path for B and NL**, with no corpus-specific tuning (PHASE_810).
- **Descriptive only:**
  - Unit-level statistics: first unit × zone (PHASE_782), boundary coupling, D_rot. A word map can move a word's
    position information into its first glyph, so they cannot decide for R_NL. Coupling is in any case level with the
    top of the NL range (C2108: B's raw J +0.183, Tagalog New Testament +0.181).
  - Line-start avoidance. It already has NL anchors: C2101 gives Aberdeen 1.16 and Brunschwig 1500 0.95, and C2105
    records Brunschwig's descriptive avoidance of the same first letter overhead (z −5.1).
  - The merged variant (allograph and abbreviation classes merged on the NL side). It removes NL's own line
    conventions and would make exclusion easier, so it can never decide.

## 3. NL sources of line-position dependence, and how the design keeps them
- **The mechanisms:**
  1. No-split wrapping to a margin, which selects short words at line end. B splits no words (PHASE_820), so under R_NL
     its writer used exactly this convention.
  2. Line-end abbreviation and suspension (compare B's line-final -m, C1486, C1435).
  3. Line-end fillers.
  4. Line-initial capitals and paragraph marks.
  5. For line-start avoidance: avoiding stacks of the same first word or letter.
- **How the design keeps them:**
  - The decisive comparison uses the unmerged, unexpanded diplomatic NL.
  - Each text records, before computation: whether its layer expands abbreviations; its line-end split rate; whether its
    line breaks are the manuscript's or an edition's; its language, hand and genre.
  - Panel minimums are set for manuscripts with a near-zero split rate and unexpanded abbreviations.
- **Mechanism ceiling (descriptive):** re-wrap NL with greedy no-split wrapping to a fixed width, with and without
  abbreviating line-final words to fit. This shows how much dependence mechanisms 1 and 2 produce by themselves.

## 4. Panel, decision rule, feasibility gate
- **Composition minimums:**
  - at least 20 texts, 6 languages and 12 independent manuscript hands;
  - at most 3 texts per language or hand cluster;
  - at least 3 genre classes;
  - compilations or miscellanies included (B is a compilation);
  - layout classified for every text.
- **"Outside" requires both conditions:**
  - (a) B's lower 2.5% bound (matched-N bootstrap) is above the upper 97.5% bound of the highest NL text;
  - (b) B is above the 99% upper prediction bound for a new text in a new language, under a hierarchical model (text
    within language) on log G.
- **Blocking rule.** Any NL text that passes its null and reaches B blocks re-establishment for its class (C2108's
  Tagalog precedent). No text is trimmed except by a rule computed on its null alone. Every computed text is reported.
- **Feasibility gate, before the lock.** If the scouted corpora cannot meet the minimums (original line breaks, word
  breaks completely marked, unexpanded abbreviations), stop. C132 is then rescoped to C2091 + C2114, an outcome
  accepted in advance.

## 5. Non-blindness and freezing
- **Declared known B values:**
  - first unit × zone 0.234 (PHASE_782);
  - line-start avoidance 0.65–0.67 (C2101, C2103);
  - coupling (C2108);
  - D_rot (C2016);
  - token-level zone exclusivity (C956);
  - the edge carriers (C803, C1417, C1486).
  The edge zones were chosen knowing B is extreme there. The claim is placement on a chosen axis, not a discovery.
- **Frozen before any NL statistic:**
  - the corpus list, with inclusion applied from metadata only (hash committed);
  - the layer used for each corpus;
  - the filters and zones;
  - X, the bands, the shrinkage and N;
  - the bootstrap blocks;
  - the margin and prediction-bound formulas;
  - one decisive variant;
  - the handling of null failures;
  - the scope sentence for each outcome.
- **After NL values are seen:** no text is added except under a replacement rule declared in advance.
- **B is placed once, on a stated track.** For example: ZL with uncertain spaces merged is decisive, H is descriptive.
  B is pooled; per-section results and Currier A are descriptive.

## 6. Controls
- **One-to-one-map invariance.** For G_edge this is a code check, exact by construction. The adversarial version (a map
  that packs position information into the first glyph) shows that the unit-level statistics depend on the map.
- **Positional-code sweep, on every panel text.**
  - Each word gets one fixed line-initial variant and one fixed line-final variant, applied with probability
    p ∈ {0.05, 0.1, 0.2, 0.4, 1.0}.
  - Report the detection rate against p, and p80, the p detected 80% of the time; initial and final separately.
  - A B-matched strength, from B's edge-form shares (C1417 articulated starts 0.164 against 0.023 mid-line; C1486), is
    used for the power statement only.
- **Floor check.** G_edge must rank line-unit NL above run-on prose; otherwise it is not measuring line organisation.
- **Descriptive anchors:** the Gaskell–Bowern human gibberish, the Codex Seraphinianus (OCR caveat) and Currier A.

## 7. Outcomes, written now
- **Outside:** the exclusion is re-established for R_NL in the layout classes and conventions the panel represents
  (scope sentence names the panel), at Tier 2 as a measurement row; C132 is annotated with it.
- **Inside, or feasibility gate failed:** C132 is restated to the union of C2091 and C2114, with its unscoped part at
  Tier 3 and the open part named. This is not evidence for natural language.
- **Blocked by a class:** re-established for the other classes; the blocking class is named as open.

## 8. Corpora to scout (light work: metadata, licences, small samples; no B data)
- **ReM** (Middle High German, 1050–1350), **ReF** (Early New High German, 1350–1650), **ReN** (Middle Low German):
  diplomatic layers with page and line positions. Verify that "line" means the manuscript's, how word breaks are
  marked, and whether abbreviations are kept. Classify layout (much MHG is verse).
- **Menota** (Old Norse manuscripts): use the level that keeps abbreviations unexpanded (facsimile level, to verify).
  Line-begin milestones should be manuscript lines. Separate skaldic verse from prose.
- **DTA** (German prints, 1600–1900): original layer only. Drop catchwords, running heads and marginalia; check hyphen
  marking. Breadth only, not the target rival.
- **Other languages with line-by-line diplomatic transcriptions, to find:** Old Spanish (HSMS semi-paleographic
  transcriptions), Greek documentary papyri (papyri.info, line-numbered, word breaks and abbreviations marked), Middle
  Dutch (Corpus Gysseling), Latin and vernacular charters with encoded line breaks, Middle English and Old French
  diplomatic editions, Hebrew or Arabic manuscripts if available.
- **Local:** Aberdeen Bestiary (usable only with a complete word-break model); Brunschwig 1500 (not usable: repair
  recall 0.42, null fails).

## 9. Scouting result and decisions (v2.1, 2026-12-13)
Scouting: `data_scout/MANIFEST.md`.
- **Result.** 23 candidate texts in 8 languages from 23 manuscripts. Every §4 minimum looks reachable except
  14th–15th-century Latin: no Latin set of that period keeps manuscript lines, recoverable splits and unexpanded
  abbreviations at 2,000 tokens or more.
- **Descriptive observation, not a finding.** B splits no words across lines (PHASE_820). Latin-script prose
  manuscripts of the period split words on 10–35% of lines. Texts that split almost none are mostly verse, registers
  and non-Latin-script prose.

**Decisions on the manifest's open questions**, under the user's delegation of methodology. They are frozen into the
pre-registration before any NL statistic.
- **Q1, split policy: option (c).**
  - The decisive panel admits only texts with a line-end split rate of 0.03 or less per line, measured from metadata
    counts already taken. Under R_NL, B's writer never split words, so this compares the same convention.
  - Higher-split texts form a descriptive class: a split word is rejoined and assigned to the line where it begins.
  - The no-split re-wrap of high-split prose (§3) stays descriptive.
- **Q2, units for the "at most 3" cap.**
  - MHG and ENHG count as one language (German); Middle Low German is separate.
  - One witness per work in the decisive panel; other witnesses of the same work (the Mishnah; Libro de buen amor) are
    descriptive.
  - Texts sharing a codex, and charter groups that pool writers, count as one hand cluster.
- **Q3, written form.** Base letters plus one generic abbreviation mark per marked expansion; sign shapes are kept where
  the corpus keeps them. Texts whose documentation states that word division is editorial are descriptive only.
- **Q4, line fillers.** Kept as tokens in the decisive comparison, because they are the rival's own line-end convention.
  The variant with fillers dropped is descriptive.
- **Q5, two verses per manuscript line.** The manuscript line is the unit in every text; the layout class is line-unit
  (paired).
- **Q6, licences.** Corpora stay out of git (the data folders are ignored). Only code, per-text SHA-256 hashes,
  metadata and derived statistics are committed. Sources and licences are recorded in the manifest; non-commercial
  licences permit this research use.
- **Q7, human-mediated access: the user's decision.** Menota (Old Norse) through its web app; the MEG-C / MELD 15th-c.
  English Medica, Herbal and Cookery samples by browser download; written permission from Cardiff (Middle Welsh) and
  SEENET (Piers Plowman).
- **Q8, Latin.** One more focused search (Himanis, monasterium.net CEI charters, Latin herbals and glossaries in
  diplomatic line-by-line editions). If nothing meets the requirements before the freeze, the phase proceeds and the
  scope sentence names Latin as open. Aberdeen is descriptive only.
- **Q9, ReM verse.** Only texts whose manuscript lines are the primary lineation; edition-primary verse is excluded.
- **Q10, blindness.** Acceptable and declared. The per-text counts seen (tokens, lines, tokens per line, line-end split
  rate) condition on no word's line position.
- **Q11, period.** Out-of-period texts (Hebrew, Arabic, Syriac) enter the decisive panel, because R_NL is any natural
  language. Period and script are recorded, and an in-period-only result is reported descriptively.
- **Q12, transcription quality.** Hand-corrected ground truth only; HTR-only layers are excluded.
- **Q13, deduplication.** By shelfmark, before the freeze.

**Panel count under these rules.** About 16 decisive texts are usable now:
- German 2 (+1 alternate);
- Middle Low German 3;
- Castilian 3;
- Italian 1;
- Middle English 1;
- Middle Dutch 1;
- Hebrew 1;
- Arabic 3;
- Syriac 1.

That is below the minimum of 20. The candidates to reach it are Middle Dutch texts 22 and 23 (unmarked splits to
verify), Old Norse (Menota) and MEG-C (both need a person to download), and any Latin text the search finds. If 20 is
not reached, the feasibility gate (§4) applies.

**Follow-up scouting** (MANIFEST §(d)).
- **The decisive count is 23 texts in 11 languages** under the §9 rules, and 27 with more work:

  | Language | Decisive |
  |---|---|
  | German | 2 |
  | Middle Low German | 3 |
  | Castilian | 3 |
  | Italian | 3 |
  | Middle English | 1 |
  | Middle Dutch | 2 |
  | Latin | 2 |
  | French | 2 |
  | Hebrew | 1 |
  | Arabic | 3 |
  | Syriac | 1 |

- **Every §4 minimum is met without the human-mediated sources.** Q7 is now optional breadth, not a requirement.
- **Latin enters only as verse:**
  - BnF lat. 6395, Seneca, *Medea*, 14th c., 3,171 tokens, split rate 0.000;
  - Arsenal 1046, Ovid, *Metamorphoses* I, 15th c., 2,464 tokens, split rate about 0.003.
  - No low-split Latin prose of the period was found; about 20 CATMuS Latin prose manuscripts split too often. The
    scope sentence will say this.
- **Texts 22 and 23 (Middle Dutch) fail the split rule** (0.201 and 0.13) and go to the descriptive class. Texts 10 and
  21 are verified at 0.0002 and 0.000.
- **To declare at the freeze:**
  - 17 of the 23 are 14th–15th century;
  - 15 of the 23 are verse written one or two verses per line;
  - low-split prose in Latin script is German and Middle Low German only;
  - five texts hold 2,135–3,910 tokens, near the floor, so N for the matched bootstrap must be chosen with them in view.
- **One source excluded on access grounds.** The Corpus Middelnederlands robots.txt disallows ClaudeBot by name, so
  every file fetched from it was deleted and the source is excluded.
