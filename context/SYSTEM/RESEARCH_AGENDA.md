# Research Agenda — open questions and the tests that would move them (v7.53, 2026-12-14)

**Companion to** `SYSTEM/STATUS_BRIEF.md` (what stands) and `SYSTEM/STRATEGIC_REVIEW_2026-09-27.md` (review record).
**Principle:** after ~760 phases on one corpus there is no untouched holdout. New channels are the only genuinely
out-of-sample evidence: second transcriptions, images, external corpora, generator panels and prospective anchors.
Rank tests by what they would **resolve**, and pre-register each one (lean-expert design audit before lock).

---

## The question
What produced Currier B's grammar: a language written in an unfamiliar way, a cipher, a notation for procedures, or
text made to look meaningful? And, if it carries content, what content?

**Where things stand:**
- The grammar is real and specific. It survives copy-and-modify generation (C2077) and the Naibbe cipher (C2080), and
  it has measured line-level and word-boundary structure: C956, C1212/C1563, C2081, C2082.
- Against meaningless text, one generator has been tested:
  - Timm & Schinner's self-citation (copy-and-modify) generator, the main academic "meaningless" hypothesis, is
    excluded (C2077).
  - Human-improvised gibberish was tested at folio scale in PHASE_764: unresolved (below). The Rugg grille has
    not been tested.
  - The older "glossolalia ruled out by 100% coverage" argument was circular (the 100% is the grammar's own vocabulary)
    and is retired.
  - C420's "ruling out gibberish" shows internal consistency only.
  - No measurement yet positively shows that the text carries meaning.
- Nothing ties the text to an external source.
- The working interpretation (procedural notation) is unconstrained by current measurements.

---

## Tier A — decides whether the grammar is evidence of meaning at all

1. **Human-gibberish control.** Done: PHASE_764 returned MIXED / UNRESOLVED at folio scale.
   - B's coupling exceeds most samples (AUC 0.825), but the lower bound missed 0.80.
   - Meaningful text is equally far below B, so this is not a meaning discriminator.
   - Lead: B's position-in-line dependence far exceeds gibberish (descriptive AUC 0.986). It needs new data to
     confirm.
     - PHASE_782 (Codex Seraphinianus, OCR transliteration): UNRESOLVED; the Codex's value lies in the band the
       design could not separate (about 0.02 to at least 0.15 bits) because its noise is unknown. Descriptively the
       Codex carries a line-position dependence of its own (0.097 bits; B 0.234; Brunschwig print 0.04-0.05,
       Aberdeen Bestiary 0.007, not like for like). Next: measure the transliteration's first-character error by line
       zone on a hand-transliterated sample outside Ponzi's training words, then degrade B to the measured
       zone-specific rates instead of the conservative heavy setting; or use a clean second book-length
       pseudo-script. Either needs a new pre-registered phase.
   - The original design follows.
   - What: run the full discriminator panel on text people produced deliberately without meaning. The Gaskell & Bowern
     corpus (github.com/danielgaskell/voynich) is the natural source.
   - Panel: PHASE_757 D2–D6; C2082 word-ending routing; the C2081 zero-cell structure; line zones.
   - Resolves: if human gibberish reproduces B's profile, the grammar is evidence of a *writing process*, not of content.
     If it doesn't, we have the first measured contrast between B and *human-produced* meaningless text. The
     algorithmic kind is already excluded (C2077). Gaskell & Bowern report that human gibberish shares several
     Voynich statistics, which makes it the strongest meaningless rival still standing.
   - Kill conditions and discriminator thresholds must be set on controls before looking at B again (calibration rule).
1b. **Step-notation comparison.** Done: PHASE_765, C2083 — NOT SUPPORTED.
    - B's low-level profile is nearest to improvised gibberish and farthest from knitting notation and assembly
      code.
    - Open: procedures written as fluent word-like tokens, and structure at line, paragraph and page level
      (line position is B's strongest difference from gibberish, PHASE_764).
1c. **Token-unit (syllable) test.** Done: PHASE_767, C2085 — plain syllable writing EXCLUDED on unit inventory.
    - B has 5,141 types per 20,000 tokens; syllable-written controls 685–1,338; k* > 16 spellings per syllable.
    - Open: syllables written with spelling variation, morpheme-sized units (item 2).
1d. **Re-establish the natural-language exclusion.** Attempted as PHASE_821 and its redesign PHASE_822, which
    **both stopped at calibration** (v7.52, v7.53). **Parked** (v7.53): not queued for a third design.
    This is a scheduling decision, not a finding: the stop is specific to the frozen design, and whether a design with
    other choices could call is untested. C132 was demoted to Tier 3: natural language written one token per word is excluded by measurement only
    in the cases of C2091 (phrase-repeating text, one spelling per word) and C2114 (topical text, word code with up to
    four spellings per word).
    - **What PHASE_821 found, descriptive and NL only.** On its word-level line-edge statistic (G_edge) the 20 NL
      manuscript texts span 0.007–0.380 bits per token at N = 1,800. The 99% new-language bounds were 0.56 for verse
      and 0.42 for other text, and B was not placed.
    - **Why it stopped.** The positional-code check failed: the map-invariant features pool rare positional variants
      into frequency bands, so the statistic barely sees codes on rare words. As frozen, the decision rule had
      essentially no power against planted codes of that kind (0 of 20 planted runs OUTSIDE); B's own value is unknown.
    - **A redesign would be NL-unblind and stays B-blind** (B was never placed). It needs:
      - a map-invariant statistic sensitive to positional codes on rare words, for example held-out type-specific edge
        rates under empirical-Bayes shrinkage, with no identity cut-off;
      - a rule with measured power against the observed NL bar;
      - the plant re-specified as a sensitivity report;
      - NL comparators with low phrase repetition in prose, which the panel lacked.
    - **PHASE_822 (the redesign, v7.53)** was designed to meet those four needs. It used an empirical-Bayes type-level
      edge gain (G_EB), a rule to be selected by measured power on plants (none qualified), the plant as a power
      measurement rather than a code check, and a split-marked run-on class (11 texts, 7 with P5 < 8). The code checks, the floor check and own-class leave-one-out size all passed. But no class
      reached full-label power 0.80, even at p = 1.0, so no class was callable; B was not placed.
    - **Why PHASE_822 stopped** (post hoc, NL only; results check `phases/PHASE_822_NL_EXCLUSION_REDESIGN/results/audit/
      lean_results_check.md`). Frozen design choices bound together, unranked:
      - the pooled bound model's between-language variance, mostly convention-dependent on the 18 texts with a
        case-folded, fillers-dropped variant (τ̂² 0.0169 with case kept, 0.0032 folded; case and fillers not separated);
      - shared variance components, which set the split-marked run-on class's (S's) bound (0.239) from verse's spread
        (fitted on S alone it would be 0.078; descriptive, size not checked);
      - for R1 and R2′ in L and N, z against two high window-spread texts (Hartebok, Runtinger);
      - the P5 subset rule;
      - a plant that adds little to some lower-half verse hosts.
    - **Design facts for any successor (not a rescue).**
      - case-folded comparators, given B's caseless script;
      - class-specific or interaction variance components;
      - a treatment of high window-spread texts in the z part;
      - hosts beyond the lower half;
      - a power pilot on held-out real texts before the freeze. In both phases a power expectation formed before the
        freeze did not hold on real texts (PHASE_821's formal trigger was its failed code check).
      - Any successor is NL-unblind on both G_edge and G_EB. It stays B-blind, since B was never placed.
    - **Why parked.** The results check advises against queuing a successor as a rescue. A third line-edge design would
      be NL-unblind on both statistics, so it would carry weight only if calibrated and size-checked on held-out real NL
      texts outside the decisive panel. Some fixes have costs of their own: a more homogeneous panel narrows what an
      OUTSIDE covers, and per-class variance components estimated from four or five languages risk size. C132 (demoted
      to Tier 3 in v7.52) stays there, with its open part named.
    - **Removing a basis is not evidence for natural language.**
2. **The untested rival generators.**
   - What: the Rugg grille (done: PHASE_778, C2096, below), a word-level codebook, a syllable codebook with spelling variation
     (one spelling per syllable is excluded, C2085) and a modified verbose cipher, each through the PHASE_757
     harness with noise parity.
   - Word-level codebooks (PHASE_774):
     - excluded with one spelling per word, for plaintexts that repeat their phrases (C2091);
     - with two or more spellings per word, repeat statistics at B's size cannot see them (C2092). They remain open
       for the discriminator panel; up to four random or page-profile-steered spellings per word are excluded for topical text by page association
       (PHASE_809, C2114, below).
   - A cipher keyed by the previous word's ending (PHASE_775, C2093): no signature by rank decoding. The test is
     detection-only, so this is no exclusion.
     - Descriptively, B's local order is carried by the glyph edges; within ending contexts, neighbours' ranks are
       independent.
     - Possible follow-up: rerun under a corpus-wide EF to test why B-fitted generators show more neighbour dependence
       than B.
   - One letter per word at the first or second glyph unit, the rest rule-built filler (PHASE_777, C2095): NO
     START-POSITION PAYLOAD. Second unit clean NONE (excluded for every tested plaintext, up to 10% corruption); first
     unit in the pre-registered residual band (noise-free payloads excluded only).
     - Open: the word end (needs a null keyed on the following token's ending; EF-L keeps only its first unit);
       payloads in a subset of words or over several positions; the source of the F1 residual (no-payload habits and
       corrupted payloads both land there).
   - Table-and-grille generation (PHASE_778, C2096): PUBLISHED EXCLUDED (PARTIAL FITS ONLY); EXTENDED and STEELMAN
     NOT EXCLUDED under the locked rule, one fitted variant each (the d = 2 / keep walks, V0; V1 borderline;
     d2/reset/keep UNSTABLE-TO-FIT). Tier 0 unchanged.
     - Open: a follow-up is a new pre-registered phase whose discriminator is certified on controls before it sees
       these variants; extending PHASE_778's N or adding discriminators to re-decide it is not allowed. Grilles with
       boundary or line-position rules are untested.
   - The minimal device (PHASE_779, C2097): a Metropolis sampler of page × line-type stocks, zone tables and
     two-unit routing is INCOMPLETE on D5; B lies outside it on five of eight registered regularities (line
     glyph-unit homogeneity, paragraph PREFIX composition, e-run persistence, qo/ch-sh alternation, e-run medial
     gradient: not shown to follow from the rules as sampled, missing structure not identified) and is outside
     neither the sampler nor the within-cell shuffle on three (hapax dispersion, the C2056 lane, pair zeros).
     Layer map only; no production claim.
     - Open: whether the D5 shortfall belongs to the rules or to the sampler (a sequential with-replacement variant
       is not outside on D5 but differs in two ways; a new phase with a whole-token order statistic in its fidelity
       gate decides); which added rule (line memory, paragraph
       palette, interior e-run rule, family alternation) accounts for each extra layer, one plant at a time, each
       a pre-registered phase; the C1435 and C1811/C1812 definition checks still stand.
   - Word codes with several spellings per word (PHASE_809, C2114): cross-half page-pair association beyond a
     glyph-feature register model is NOT DETECTED (bounded: k ≤ 4; unpowered at the B-matched k, 8 of 17 works).
     Topical text under a code with up to four random or page-profile-steered spellings per word is excluded; at the
     spelling counts matching B's page repeat rate (8–32) the locked test excludes nothing.
     - **This statistic family is now unblinded on B** (the post hoc placement against coded runs was read). A rule of
       the form "B below the 5th percentile of coded runs at the B-matched k" cannot now be tested blind on it.
     - Open: more spellings, stem codes, spellings steered by registers on unmodelled features, homophone codes,
       non-topical content, human improvisation (not tested), weaker forms of the boundary productions (moods, drift).
   - A modified verbose cipher (PHASE_815, C2119): Naibbe GV1 tables with homophone choice steered by B-fitted
     junction, zone, line-state and avoidance conventions, without nulls: NOT REPRODUCED (a placement label, not an
     exclusion; D3 anticipated, D5 certified only by a control that builds it in, types and the single-occurrence
     share never certified).
     - Open: designs with one or three reserved nulls (did not pass fit verification under v2.2; untested, not shown
       incapable); other conventions, units and table families; the WRAP layout; a deck instead of independent card
       draws.
   - Position-keyed carriers (PHASE_816, C2120): rank decoding keyed by zone and by slot band with the last slot is not
     PRESENT at measured, not certified, sensitivity; the slot-band arm has no call.
     - Open: tables that vary only token edges (invisible under EF-P); letter carriers at B's per-place type count;
       carriers like the missed ones (O 0.036–0.092); homophonic, random and junction-steered tables beyond the power
       map. Its Q2 (residual conditional entropy under one model) is exploratory, stays in the phase record, and is not a
       capacity or payload bound.
   - Running-word-count (running-key) carriers (PHASE_817, C2121): not PRESENT within paragraphs (P 5–40) and pages
     (P 5–120); sensitive only to keys on every token counted exactly on H's word division.
     - **Main open item for the carrier idea:** a running-key statistic tolerant of count slips (gap windows, or a count
       re-synchronised at line starts). Without it the expected case, a key on the scribe's own division (η about
       0.04), cannot be reached.
     - Also open, each a new phase: the λ boundary between 0.5 and 1; P > 120 and the literal 383/384 cycle on the 25
       pages long enough to hold it; carriers at P 2–4 with a pre-registered parity or period-2 test and its own
       controls; running line-count keys, which need a null that does not fix line distance; halves by quire or hand;
       B's placement among no-key controls as a registered descriptive; F's and H's z profiles compared.
     - Any test aimed at P 68, at F's UF arm or at multiples of 4 would be partly unblinded and needs P fixed by an
       argument made before seeing the result.
   - Resolves: which generating mechanisms can and cannot produce the measured grammar. C2082 is new here: neither
     Naibbe nor Timm reproduces it, so it may be the sharpest discriminator available.
3. **Unit and transliteration invariance of the Tier-0 measurements.**
   - What: re-measure C121/C124 coverage, C956, C1212/C1563 and C2082 on ZL (done in part: PHASE_761, PHASE_763) and on
     at least one more transliteration (GC or CD). Also measure them on glyph units, with uncertain spaces treated both
     ways (Rozanova & Temerev: uncertain spaces are mostly word-internal).
   - Resolves: whether the core measurements are properties of the manuscript or of the EVA/H transcription.

## Tier B — structure that would constrain what kind of content it is

4. **Long-range sequence structure under the right null.** Done: PHASE_776, C2094 — ROUTING-REDUCIBLE.
   - The class-pair dependence and the λ2/λ3 eigenstructure reduce to junction coupling, two-unit ending routing and
     folio × line-type composition (an exact null, EF-K2, replacing the N5 chain).
   - Open: a within-line residual beyond two-unit routing (descriptives at nominal p < 0.05, uncorrected) as its own
     pre-registered question; longer boundary keys; narrow token-level effects (C549, C2056).
5. **Word-ending routing, characterised.**
   - What: which endings route to which next classes; whether this is one mechanism with C1212/C1563 (a two-glyph
     boundary context) or a separate one; whether it holds within scribes or quires.
   - Resolves: whether this is the grammar's main sequential rule. It is the positive lead from PHASE_763.
6. **Currier A ↔ B relation after the audits.**
   - What: restate the A-side characterisation (June corrections) against the live registry.
   - Resolves: whether A and B are two notations, two registers of one, or one system with two scribal conventions.
   - Done (PHASE_791–794): A has B's junction coupling at about half the size, ordinary for language (C2106–C2108);
     by page group the rule-like properties follow the language descriptively, the vocabulary-like ones move with
     both language and subject (C2109, MIXED).
   - Page-level rare words (PHASE_801, 804–806; exploratory): among the productions tested, only open-vocabulary
     coinage (about 9% of tokens new forms) reaches B's page-private share; B's look-alike excess lies between
     self-sourced and page-sourced coinage; no tested production reproduces the profile, and the generator line
     now buys each match with a parameter. A further fit needs new held-out statistics chosen first.
   - Genre by entry organisation (PHASE_800): stopped at Stage 1; in plain text organisation identifies genre above
     chance but below the bar and no better than composition, and not once words are disguised. A narrower question (astrological/calendar book or not) would need new books
     and its own plan; the PHASE_800 books are spent.
   - Next: B against the language range with its own pre-registered margin; more pages where one hand writes both
     A and B (hand 3 is two pages); the attested-join excess (7.3% of A's junctions join into a ZL word, language
     median 0.7%) against combinatorial vocabularies and the uncertain-space marks.

## Tier C — content (only with prospective, blind designs)

7. **Prospective anchors.**
   - What: pre-register specific predictions from a candidate source (e.g. the *Testamentum* tradition) about folios
     not yet examined, with a genre baseline (other alchemical and pharmacy texts) and blind scoring.
   - Resolves: whether any content correspondence exists. The chapter matching carries no signal (PHASE_762, C2052).
8. **Pictures and text, powered.**
   - What: label-to-image grounding with blind image coding, with labels re-transcribed from IIIF first (C2004/C2005
     gaps). The earlier nulls had n ≈ 30 and little power (VIS, ILL-TOP-1).
   - Resolves: whether the text refers to what is drawn.
   - First test done: PHASE_766, C2084 — NO SIGNAL (bounded). No pharmaceutical fragment label recurs on the
     herbal page of its visually matched plant (13 pairs; MDE80 = 2 pairs). Next: designs that do not assume a
     label is a word of the herbal text (e.g. label agreement within the pharmaceutical section across fragments
     of the same plant), which needs more text-blind plant identifications.
   - Precondition met: PHASE_769, C2086: the e-run dial has a folio-level component shared across words, with no
     per-procedure setting.
   - PHASE_770, C2087: it survives removal of the preceding token's two-glyph ending. Its shape, sharing and
     page-turn continuity are unresolved under the pre-registered rules; descriptively, static page settings fit
     poorly.
   - The picture gate passed. Next: a blind picture-coding test within one section and hand that codes page
     regions or position-resolved features, not only whole folios, and that tests multi-step copying and
     writing-session drift as rival sources.
   - **Herbal pages, whole-page features (PHASE_780, C2098): NOT DETECTED (unpowered).** Blind two-set coding of the
     91 hand-1 herbal drawings against page text, with drift, quire, sheet, layout, spelling-dial and style controls
     and a matched Brunschwig 1500 positive control (genre power 0.61, an upper bound; its link runs mostly through
     plant names).
     - Open: power is the limit; no fresh herbal population of comparable size exists (V-B2 has N = 20, another
       hand). The head-of-page form was tried next (PHASE_781, below) and is weaker still; these 91 pages have now
       been seen, so any further test on them is not independent of PHASE_780 (including its line-interior
       companion).
     - **Head of the page (PHASE_781): stopped at its pre-registered gate.** On the Brunschwig 1500 herbal, a
       head-of-page text–picture test at 91 entries and the Voynich first-line lengths detected the herbal's own link
       in at most 18% of samples (Wilson 13–24%; bar 85%). The Voynich first lines were not tested against the
       drawings and remain unexposed. This is a fact about the test's power, not about the Voynich.
     - **Next for this route:** the PHASE_780/781 statistic family does not reach the 85% bar against Brunschwig
       1500's link at N = 91 in the whole-page form (0.61, an upper bound; C2098) or the first-line form (at most
       0.18); it is powered only against dense planted descriptors (C2098: 80% at about one descriptor per coded
       feature per page). No more hand-1 herbal pages exist (V-B2: hand 2, N = 20). A further test needs a different
       statistic with its own power gate. If the statistic is chosen after seeing Brunschwig's ablations, the gate
       must use an illustrated herbal other than Brunschwig 1500, and should first show that any statistic reaches the
       bar at N = 91. One untested candidate: a statistic aimed at links concentrated in a few page pairs (for example
       nearest-neighbour retrieval), which covers only naming systems that share name parts.
     - PHASE_780 and PHASE_781 are the planned family of text–picture tests on these 91 pages; the family bound
       (≤ 0.02 for at least one false positive) has been spent only by PHASE_780. Exposure record: whole-page text
       exposed (C2098 and its companions, including the line-interior value); first lines unexposed. Any further test
       on these pages must be justified on controls and carry the family bound.
   - **The zodiac crib** (PHASE_772, C2090): the labels are not a repeated per-sign set (no numeral crib of the simple
     kind).
     - PHASE_773 (the figures against medieval per-degree tables) stopped at design. The blind-coded attributes vary by
       page, not by figure, so no comparison was computed.
     - The degree tables stay unread, ready for a better-coded, figure-level attribute set.
     - PHASE_785 (C2100) ran the label side instead: labels of degrees in the same table category are not more
       alike than others (NOT DETECTED, bounded for codes on half the labels or more).
     - PHASE_783 (C2099): the 12-part diagram sets of f67–f68 share no cyclic order (bounded at 6 of 12 identical
       forms per pair); the 8-part sets are unpowered. Closed sets of known count have so far given no anchor.
   - **Merged spellings** (PHASE_774, C2091/C2092):
     - no recurring 5-token phrase in B;
     - interchangeable spellings mostly defeat repeat statistics.
     - Content therefore needs an external anchor (known plaintext at a known place), not more internal statistics of
       this kind.
   - Labels (PHASE_771, C2088):
     - label o-words fit no mixture of ordinary o-words, dropped-q qo-words and "o + word";
     - next, pre-register AZC ring text as the reference for AZC labels (s7 fit ordinary o-words alone), and test the
       s2 / s8 dependence of the qo weight.
   - Line organisation (PHASE_771, C2089):
     - the edge index at drawing breaks is unresolved;
     - next, check the post-break aiin and pre-break -m cases on H and the scans;
     - split post-break articulators into C1898's opener and embedded groups.
   - Line starts (PHASE_786–789, C2101–C2105):
     - consecutive lines avoid the same first glyph; the mechanism is not identified (moved breaks and a glyph put in
       front are not detected, within bounds; the avoidance holds among ordinary words);
     - next, a locked test of word order inside Currier A lines (PHASE_790, exploratory: word-junction coupling
       against within-line shuffles at z +22 with uncertain spaces merged; no excess of displaced words inside the
       line), with uncertain spaces merged and position bands, before any constraint;
     - A's interior shortfall against the first glyph of the line above (PHASE_790 section 3) is a lead only;
     - the line-2 opening order (C2104) needs a powered test that includes p-headed paragraphs.
   - Line-start dependence (PHASE_811–814, C2115–C2118):
     - in B paragraph interiors a line's first glyph depends on the line above's beyond the avoidance, directionally;
       nothing two lines back. Seven rival generator ensembles as configured do not reproduce it (C2116); Timm &
       Schinner's released generator does not in its released settings but does, on G2/ASYM z, with the start above
       offered at every line start (a stress setting, not a published form; C2117), so the dependence is not evidence against copy-and-modify generation with aligned
       starts; beneath the first glyph B lacks the likeness copies at the released copier's count would leave
       (C2118, GLYPH-LEVEL, anticipated);
     - next (PHASE_811): telling a message from other ordered processes with adjacent-line memory needs a test with a
       pre-registered lag-2 or longer-range criterion, or an external channel (the lag-2 placement is post hoc; mapped
       streams outside the planted form, such as homophonic, syllabic or reduced alphabets, are untouched); lag 3 is
       not tested;
     - next (PHASE_812–813): generators with line-start memory; Naibbe's WRAP layout and its other variants; other
       grille fits; Timm & Schinner's published description as such; other morphers, seed lines and layouts for the
       released generator; whether the dependence and the avoidance are independent measures. A cell-pattern test
       would need its own pre-registration (a locked statistic, a calibration on B-derived plants, stated power), and
       it could not re-decide PHASE_813's implication;
     - next (PHASE_814): fewer copies, heavier rewriting (kin 0.60 read GLYPH-LEVEL in 0.090 of worlds), copies from
       other words of the line above or from further up, and copies that coin words B does not use are not covered;
       where C2102's likeness lies is not addressed;
     - no copy count, share or rate for B is to be inferred from any of these, and no mechanism, message or
       operational reading is supported.
   - Pending:
     - the blind scan check of 100 minim groups (PHASE_770 section 14, human-coded), before any minim-dial claim;
     - the floor ("every hand drifts") as its own phase: one hand, known page order, 60 or more pages, 3,000 or more
       within-frame choices.
9. **Physical structure.**
   - What: PHASE_752 v2 steps 2–3 (bifolium and quire effects on the second transcription), for Malta (video due
     2026-11-09). The Aberdeen negative control is SPECIFIC (PHASE_759).
   - Resolves: whether page layout carries structure, and whether binding order can be used at all.

## Methodological debts (re-checks owed before relying on these rows)
- **PHASE_760:** its N_EDGE arm ran at β = 4, which does not mix (PHASE_756). Re-run at β = 2.
- **C2045 and the other sequence claims** validated only against a character 5-gram: re-test under token shuffle or
  N5 (C2066 window-blindness).
- **The 41 rows with parser-reliability notes** (PHASE_758): re-measure the ones still cited.
- **C2031/C2032:** an N-matched, length-stratified re-run with lag2 − lag1 (PHASE_755).
- **Measurement/gloss split** (strategic review §6): C1195, C1196, C1934, C1388–C1392, C1925, C1926, C1958 (the last three already demoted to Tier 3, PHASE_762) and the
  mapping clauses of C929/C931 mix a measurement with a gloss. Split each into a Tier-2 measurement row and a Tier-3
  gloss row; `ATOM_GLOSSES` in `scripts/voynich.py` are labels meanwhile.
- **Registry decisions left open by the v7.26 cascade:** C1005 (Tier 4, possibly a Tier-1 falsification); C179
  (4-regime clustering: scope-tagged, demotion defensible); C311/C456 (possibly retract like C434/C435); C193–C195;
  the C894 row's numbers are stale (C894 demoted to Tier 3 in v7.26) (its detail file moved the signal to REGIME_2); two LINK definitions coexist
  (C861 class 29 vs C609 'ol'); OPS correlations partly built in (C190, C180, C188).
- **Rows resting on the Currier A "block" construct** (invalidated with C250): C256, C259, C263, C264 are live
  Tier 2 and have not been audited (seen during PHASE_790).
- **Script faults (PHASE_797–798; flagged v7.49).** `token.line` is a string, and `sorted()` puts line 10 before line
  2, which scrambles adjacency and glues paragraphs together. It broke C1258–C1260 and C1259 [C1258 retracted v7.48; C1259/C1260 superseded by C2111, v7.48]'s re-tests (v7.48).
  - PHASE_797 reviewed 225 flag-selected live rows: 91 AFFECTED, 4 POSSIBLY AFFECTED, each flagged in its row.
    PHASE_798 re-ran the 28 line-sort rows in numeric order: most verdicts held; C1400 and C963 were demoted;
    C1403, C1200 and C1341 moved.
  - Owed: locked re-tests of the rows whose conclusion fails or reverses on PHASE_797's reconstructions (C993, C1214,
    C1257, C1295, C763/C764, C485/C487, C1007–C1009, C1292, C1311, C1384, C1160/C1167/C1168, C420, C1580);
    C963 (demoted to Tier 3 in v7.49; sign-off 2026-12-09): its own statistic under a lock with enough permutations
    for its α (script 08), and scripts 02 and 04–07 (C2112 measured a different qo statistic).
  - C1400 (demoted to Tier 3 in v7.49; sign-off 2026-12-09): done, PHASE_808 (locked). The state clause is
    UNRESOLVED and parser-dependent, with both estimates null; the −0.161 alternation is withdrawn (within its null).
    It cannot be bounded on the deciding arm: 109 truly adjacent pairs under a null that keeps position classes
    leave too little power, and P2 and P3 stay unbounded in both arms. State carry-over and page-level drift are not
    separable here.
  - C1785 (Tier 2, flagged v7.50): its residualised −0.093 uses the same folio-mean construction as the −0.161 of
    C1400 (Tier 3). Re-test under a proper null, or demote.
  - Semantic faults recorded for some rows PHASE_797 called NOT AFFECTED (e.g. C677, C680, C681: trends inflated by
    merged placements, directions survive) are in its verdict files and are not flagged.
  - Not yet reviewed: 129 weakly linked rows with unflagged scripts; rows whose scripts were never flagged
    (semantic faults are invisible to the scan); C934's source and PARAGRAPH_STATE_COLLAPSE scripts 02 and 04–07.
  - Library faults in `scripts/voynich.py`: fixed in the v7.50 library (611bf55a, 2026-12-09).
    `BFolioDecoder.analyze_folio_lines` ordered lettered line ids last; `RecordAnalyzer` sorted Currier A records by
    line id as text; lines keyed by `(folio, line)` without placement merged separate text blocks. Lines are now keyed
    by `token.line_key` and ordered by `token.line_seq`; registered results reproduce at their own commits.
- **C932/C933 headers: done** (PHASE_807, C2113; C932 demoted v7.26). C933's te/pch/tch/lch MIDDLE set is not carried by paragraph
  first lines, and C933 returned to Tier 2 (human sign-off); C932 (demoted v7.26, still Tier 3) is carried by the
  folio's first line on the registered parser, a parser-dependent call. Open: whether te/lch/tch tokens also stand
  early within their paragraphs (PHASE_796: below power), and why the two parsers differ on C932 (demoted v7.26).
- **The first-line rare-word residual** (PHASE_803): after each text's own first-line glyphs are removed, B's
  first-line rare share is still 1.16 (controls at most 1.05), spread over the whole line. Unresolved; it bears on
  whether "and in the paragraph" belongs in Tier 0 (left out on 2026-12-07).
- **Source-file defects found in PHASE_800:** `sources/brunschwig_1512/brunschwig_1512_assembled.txt` repeats
  passages where page ranges overlap (earlier word counts on it counted them twice);
  `sources/antidotarium_nicolai/antidotarium_nicolai_latin_plain.txt` keeps footnote digits and folio marks and
  includes 7 recipes from the 1581 edition (earlier Section S matching used it).
- **Rows using the Mode A/B label** (C1230, C1246, C1256, C1279, C1290, C1309, C1382 and others; scope-noted v7.48):
  re-test the most cited as associations with terminal share on a continuous scale, under a within-paragraph null.
- **C1229 [C1229 demoted to Tier 3, v7.48]'s other measurements** (continuous suffix gradient, FL resets vs suffix changes) and C1227's own
  measurements are not re-tested; C1260 [C1260 superseded by C2111, v7.48]'s carryover question is underpowered on this corpus.
- **C763, C764 (f57v ring):** flagged in v7.47; re-measure on ZL before citing the period or the R1
  correspondence (PHASE_784).
- **C2015 (demoted to Tier 3 in v7.50, PHASE_810) and the PHASE_691 language models.**
  - Route back for C2015 (demoted): the §5.1 transformer re-run. Pre-register it with a fit gate: train the PHASE_691
    architecture on each corpus until its validation cloze is at or below the n-gram's on the same positions, or
    report that it cannot; then score glyph units (G0 and G2) on identical positions. It needs GPU training.
  - Review flags on C2022 and C2016: CLOSED by PHASE_819 (v7.51); both rows Tier 3.
    - C2016 (line-position U-shape; demoted to Tier 3): under an equal fit Voynich's line-position excess (D_rot +0.303) exceeds five of
      six NL texts; the sixth, GER-BR1500, whose source holds about 2,200 line-end word breaks not rejoined by
      PHASE_810's build, fails the instrument's own rotation null after repair (PHASE_820, stopped at calibration;
      unrepaired, it passed PHASE_819's Bonferroni gate at |z| 1.93, though its 95% interval excluded 0). Route back: re-run the locked D_rot
      statistic against NL comparators whose lines hold whole words and on which the rotation null holds (a print
      or manuscript transcribed line by line with complete hyphenation marking); for the figure, the fit-gated
      transformer re-run above.
    - C2022 (restated to its TinyLlama items, no control; demoted to Tier 3): route back is the same fine-tuning on shuffled Voynich
      and on NL and enciphered-NL controls. Its NL-contrast clause needs a sensitive order probe: cased and
      punctuated NL, a masked or span-corruption scoring mode matched to ByT5's pretraining, and plain-NL positive
      controls that pass (PHASE_819's passed 2 of 6).
    - PHASE_810's GER-BR1500 compression figures were built from the same fragment-laden lines (PHASE_819 E1,
      PHASE_820); their effect on C2015's demotion is not assessed (C2015 was demoted on other grounds).
  - Descriptive, from PHASE_810: in glyph units, with the minim groups counted as glyphs, Voynich's per-glyph cloze
    predictability is lower than in every one of six NL texts; abbreviated manuscript Latin is not in the NL set; why
    the NL transformers fit worse (training length, capacity, the masking objective) is not diagnosed.
  - Not done in v7.50: PHASE_810's R17 edit to `SPECULATIVE/engineered_substrate_triad.md` (mark the axis of
    C2015, demoted, as not reproduced), held because that file carries uncommitted changes outside the bookkeeping.
- **Residual unannotated citations of non-live constraints:** see `SYSTEM/REGISTRY_INTEGRITY_REPORT.md`, and regenerate
  after every registry change.
- **Working rules not yet in place:** a test ledger (script hash, null, kill, outcome for every confirmatory test) and
  sheet-blocked cross-fitting for anything fitted (strategic review §7).

## What would change the working interpretation
- **Toward "meaningless but systematic":** Tier A #1 or #2 reproduces B's discriminator profile.
- **Toward "notation for procedures":** (#4 is done and found nothing beyond the boundary rules, C2094) a new,
  pre-registered sequence measurement beyond the boundary rules would be needed, *and* a
  prospective content anchor lands (#7).
- **Toward "language or cipher of language":** a rival from #2 that encodes real text reproduces B's profile, or the
  unit re-analysis (#3) finds word-like units with natural-language statistics.
