# Status Brief — what currently stands (v7.53, 2026-12-14)

This page is the short, authoritative orientation to the current state of the model. Living documents written before
the September 2026 review may still present withdrawn claims as structure; where they conflict with this brief, this
brief and the generated registry win.

**Authority order:**
1. `context/CONSTRAINT_TABLE.txt` (generated): a constraint missing from it is dead; Tier 3 in it means demoted or
   speculative.
2. `context/CLAIMS/INDEX.md` rows: they give the reason for each status.
3. This brief.
4. Everything else.

Full record of the review: `SYSTEM/STRATEGIC_REVIEW_2026-09-27.md`. Changelog: `SYSTEM/CHANGELOG.md`.

---

## 1. Tier 0 (restated 2026-09-28 and 2026-12-07, human sign-off)
> Currier B is organised by line: word forms depend on position in the line, a word's final glyph constrains the next
> word's first glyph, and consecutive lines avoid beginning with the same glyph. Currier B is not reproduced by
> copy-and-modify generation or by the Naibbe cipher as published.

Basis (Tier-2 measurements): C357, C956; C1212, C1563 (with PHASE_761); C2101–C2103; C2077, C2080. The 49-class map (C121, C124; now a defined tool at Tier 2) and folio vocabulary (C531: folio-private vocabulary, within the range of the tested real texts at word level; C1790: no duplicate lines or paragraphs, not compared with real texts) left the basis on 2026-12-07 (PHASE_802; human sign-off).
No registry row carries Tier 0: the sentence is the Tier-0 statement and its basis rows are measurements. The
2026-12-07 restatement dropped the class clause (the 49 classes are a Ward clustering whose k is the end of the search
loop, and 69.5% coverage is within the range of real texts of this size: 0.52–0.95, median 0.79, 5 of 25 below B), "share these rules" (routing is set by
section, C1029, C1721; zone exclusivity falls within sections, C1042) and "carrying their own vocabulary"; it added
the line-start avoidance. "And in the paragraph" was left out (human decision). The p/f first-line clustering (C1788) runs through the first line, not only its opening word (PHASE_803 Part B, post hoc); about a quarter of the first-line rare-word excess is UNRESOLVED (PHASE_803 Part D); whether the way paragraphs are delimited (the transcript's par_initial marks; 81.5% gallows-initial, C864) contributes is not tested. Fifteen rows that still carried a leftover Tier-0 label (C670–C681,
C747, C748, C750) were re-tiered to Tier 2 on 2026-09-28.

**Working interpretation (Tier 3):** the grammar is read as procedural notation (a family of programs for a
process). No current measurement distinguishes this reading from other constrained notations. The supports it used
to have (a kernel of core operators, closed-loop control, hazard avoidance, convergence) are withdrawn (section 3).

## 2. Measurements that stand (Tier 2 unless noted)
- **The class map is a defined tool, not a finding** (C121, C124, Tier 2 since v7.49; PHASE_802).
  - The 480 grammar types are the manuscript's 480 most frequent words; they cover 69.5% of B tokens, which is
    ordinary for a text of this size (B 0.717 on its own top 480; real works median 0.790).
  - The 49 classes are a Ward clustering of those words on hand-coded features (first two letters, frequency rank,
    length, hand lists). k = 49 is the end of the search loop; no natural class count exists (C331). Held out, the
    classes carry about as much context information as their first-two-letter groups.
  - The map in use is a 2026-01-16 re-run with a silently missing input (ARI 0.60 to the original). Rows that use
    classes (C2082, C2094 and others) use a defined grouping, which is legitimate as a control or a label.
  - HT/UN is every B word outside those 480 words: a frequency cut (C566, C740 as restated).
- **Line organisation:**
  - positional zones (C956);
  - line regularity (C357);
  - boundary glyph coupling, i.e. the last glyph of a token predicts the first glyph of the next (C1212, C1563). This
    is robust to spacing uncertainty and replicated on ZL (PHASE_761).
- **Currier A has a word-junction coupling like B's** (C2106–C2108, PHASE_791–793; ZL, uncertain spaces merged).
  - Inside A lines a word's last glyph unit predicts the next word's first unit (excess +0.085 bits, z +16.5),
    in the written direction only, with largely the same favoured and avoided junctions as B's table (r +0.70);
    whether the two share a mechanism is not shown.
  - It is not carried by a few recurring word pairs or by the frequent words (+0.075 with each pair counted once;
    +0.079 without the 30 most frequent words), and different halves of the vocabulary share it (C2107).
  - It is ordinary for written language: within the range of 37 texts in 19 languages laid on A's line
    skeleton, ranking 4th to 11th of 38 (C2108). B sits at or above the top of that range (descriptive).
  - So word order inside an A line is not free (the retracted C234 is now contradicted), and C2025's
    "bag-of-line" holds at the class layer only. Nothing here is about meaning.
- **Currier A against B by page group** (C2109, PHASE_794; MIXED): word length and ending variety differ between A
  and B and also change with page subject within one scribe; junction coupling and line-start distinctiveness take
  the language's value on herbal pages but the within-scribe contrasts are too wide to certify it (UNRESOLVED);
  descriptively, one scribe (hand 3) writes A-like values on two A pages and B-like values on B pages.
- **Word-ending routing (C2082):** a token's two-glyph ending predicts the next token's class beyond that coupling,
  above composition, zones and edge counts. Neither Naibbe nor Timm reproduces it.
- **Common-token zero bigrams reduce** to line composition, zones and boundary coupling (C2081). No prohibition layer
  remains.
- **Family preference:**
  - qo tokens are rich in the gallows k, and ok tokens in e (C1313);
  - qo tokens alternate with ch/sh tokens above composition (C549);
  - qok→ok/oke above composition (C2056).
- **Folio vocabulary:** 98.8% of B folios have a unique MIDDLE (C531); folio-private word types lie within the range
  of the tested real texts (PHASE_802, exploratory, word level); no duplicate lines or paragraphs (C1790). Both left the Tier-0 basis on 2026-12-07.
- **Rare vocabulary (the "human track") by position** (PHASE_802–803; v7.49; HT = the words outside the 480 most
  frequent).
  - Most HT row families measure what the rarest 30% of tokens does in every tested text (PHASE_802, exploratory;
    25 works and three line controls): once-only use, confinement to one
    page, uneven spread, sharing between neighbouring pages, no clustering into runs (C453, C566, C746, C870 as
    restated). The HT-layer readings are withdrawn (section 3).
  - Specific to B, above three line controls (Aberdeen Bestiary, Brunschwig 1500, Gaskell–Bowern gibberish): rare
    words concentrate on the first line of folios and paragraphs (1.7×; C747, C840, C844, C851) and at both ends of
    body lines (1.7×; C803).
  - Carriers. About three quarters of the first-line excess is rare tokens containing p or f (C1788); a residual
    (1.16 after each text's own first-line glyphs are removed, controls at most 1.05) is UNRESOLVED. The line-end
    excess is carried by m-final tokens and the line-start excess by s-, y- and p-initial tokens; with each text's
    own edge glyphs removed, both fall within the controls' range (the start only at k = 3).
  - The rare edge and first-line words are mostly not one-glyph respellings of common words.
  - B's rare words are longer than its frequent words by less than in any real text (1.32× against 1.52–2.08),
    level with gibberish (C170, C610, C612, C618 as restated).
- **The e-run dial is set above the word** (C2086, PHASE_769).
  - With the word frame, position, paragraph length, section and hand fixed, the choice of e vs ee still varies
    by folio, shared across different words (z 4.3; confirmed on ZL and on runs both transcribers read alike).
  - There is no per-procedure (paragraph) setting.
  - It survives removal of the preceding token's two-glyph ending (C2087, PHASE_770), so neighbour context
    combined with folio vocabulary does not produce it.
  - Its shape over the page is unresolved under the pre-registered rule (the gate failed narrowly). Descriptively,
    static page-setting models fit poorly, but no mechanism is distinguished.
  - Sharing with ch/sh, k/t or the minim count is unresolved (the test is underpowered).
  - No carry-over across page turns is detected, but that test is uninformative.
  - Its source (content, writing session, pen, copying) is not identified.
- **Minim counts** (1 vs 2+, ain vs aiin) are read alike by H and ZL (kappa 0.97, PHASE_770 design check); the
  older F transcription reads extra minims (kappa 0.42 against H) and is not used for minim statistics.
  e-run lengths are reliable (kappa 0.95-0.96, PHASE_758).
- **Labels' initial o** (C2088, PHASE_771; ZL; MIXED / UNRESOLVED, fragile).
  - Label o-words are not "o added in front of an ordinary word": w_add 0.00, and ≤ 0.03 in every analysis.
  - With the primary references they are not a pure dropped-q qo class (w_qo 0.19, CI up to 0.42), though the qo
    weight depends on how the references are weighted.
  - They sit nearest ordinary o-words, but no mixture of the three length-matched references fits (p 0.0005). There
    are fewer o-l and o-k than the best fit.
  - The zodiac-led departure may be an AZC property.
- **Line-edge forms at drawing breaks** (C2089, PHASE_771; ZL; UNRESOLVED).
  - Words beside a `<->` break sit between mid-line and line-edge profiles (edge index 0.37 to 0.74).
  - Descriptively, articulated starts follow a break at 57–69% of the line-start rate.
  - Line-final *-m* follows the line end, not the break.
  - No mechanism is distinguished.
- **Herbal text against its drawings: tested, unresolved (NOT DETECTED, unpowered)** (C2098, PHASE_780).
  - On the 91 hand-1 herbal pages, no co-variation was detected between text similarity and the similarity of the
    blind-coded plant drawings, beyond position, quire, sheet, layout, spelling settings, style and length (T1 Z
    +0.73, T2 +0.11, threshold 2.96).
  - The test is underpowered: the same procedure detects the Brunschwig 1500 herbal's own text–picture link in only
    61% of samples (an upper bound), and that link runs mostly through plant names at the head of each entry.
  - It bears only on links at least that strong. It is not evidence that the text is unrelated to the drawings or
    content-free, and it does not extend C137/C138/C140 to Currier A.
  - PHASE_781 stopped at its pre-registered gate: on the Brunschwig 1500 herbal, a head-of-page text–picture test
    at 91 entries and the Voynich first-line lengths detected the herbal's own link in at most 18% of samples
    (Wilson 13–24%; bar 85%). The Voynich first lines were not tested against the drawings and remain unexposed.
    This is a fact about the test's power, not about the Voynich. No constraint row.
- **Zodiac labels are not a repeated per-sign set** (C2090, PHASE_772; ZL; partly unblinded).
  - Most labels occur in no other sign: 77% at N1, 65% at N2. A 1–30 set repeated in every sign (degree or day
    numbers) is excluded under the modelled spelling variation.
  - Repeats lean within-sign, but PALETTE was not called.
  - Partial inventories, affixed or running counts, names and descriptions remain.
- **Consecutive lines avoid the same first glyph** (C2101–C2105, PHASE_786–789; ZL, the same on H).
  - In a paragraph, adjacent lines begin with the same glyph unit far less often than under shuffled line order:
    ratio 0.39 in Currier A (z −9.3), 0.65 in Currier B (z −6.9). Only the first glyph shows it (the second unit of
    the first word weakly, in A only).
  - Words 3 to n−1 of interior lines carry no detectable trace of the line's first glyph, and nothing is detected two
    or three lines back (bounded). Text controls (Aberdeen Bestiary, Brunschwig 1500, human gibberish, Codex
    Seraphinianus) sit at 0.95–1.16, and B lies below every member of seven generator ensembles (descriptive).
  - It survives with line position held fixed (C2103: 0.39 and 0.67 within section and position class; 0.42 and 0.60
    among interior lines alone).
  - It holds among first words the interior uses as they stand (C2105: 0.33 in A, 0.59 in B). Moved line breaks are
    not detected (at most about 13% of the avoidance in A, 42% in B, relative to the calibration's alternatives); a
    glyph put in front on a clash is not detected (bounded at 71% in A, a third in B) (C2102, C2105).
  - In B, first words of neighbouring lines are slightly more alike beneath the first glyph (C2102; p 0.0088,
    fragile).
  - The middle of the line shows nothing specific to the word overhead (C2105).
  - Separately, a paragraph's second line has its own first-glyph distribution (C2104): `d` in A (68 against 40),
    `o` in B (66 against 37), with `q` held to line 3 (descriptive). Secondary tests, low power, t and k heads only.
  - **Which glyph follows which is structured** (C2115, PHASE_811; ZL, the same on H; T1 partly not blind). In
    paragraph interiors a line's first glyph depends on the first glyph of the line above beyond the avoidance (a
    within-paragraph permutation keeping each paragraph's same-start count): G2 z +6.38, directional (ASYM z +3.76;
    +3.22 without the interior's end slots). Nothing is detected two lines back (G2L2 z −0.26). The largest cells,
    `q`→`sh` and `q`→`ch`, were partly exposed before the lock. Currier A shows a lag-1 dependence too (descriptive,
    largely not blind). Strength and direction do not distinguish a message from other ordered processes; no message
    claim.
  - Seven generator ensembles as configured (the Timm port, Naibbe GV1 stream, the minimal device, four grille
    variants; none fitted to line starts) do not reproduce it: B's G2 is above all 6,995 members; on direction B is
    outside six ensembles but not Naibbe's (C2116, PHASE_812). No exclusion is added.
  - Timm & Schinner's released generator does not reproduce it in its released settings; with the start of the line
    above offered at every line start (a stress setting, not a published form) it does, on G2/ASYM z (C2117,
    PHASE_813). **The line-start dependence is not evidence against copy-and-modify generation with aligned starts,
    and it is not cited for the Tier-0 negative clause, which rests on C2077.**
  - Beneath the first glyph, B's interior start pairs with different first glyphs are no more alike than in a no-copy
    version of B, and less alike than with copies of the start above at the released copier's count (B below all
    1,000 plant members; reading GLYPH-LEVEL, anticipated; not blind in direction) (C2118, PHASE_814). Fewer copies,
    heavier rewriting, copies from other words or further up, and copies that coin words B does not use are not
    covered. GLYPH-LEVEL names a placement outcome, not a mechanism.
  - These are measurements of how line starts are arranged. Why the starts differ is not identified. The rows that
    call consecutive lines independent (C1233, C1429) did not test the first glyph or its dependence on the line
    above, and are qualified there only.
- **Diagram label sets of equal count share no cyclic order** (C2099, PHASE_783; ZL). Among the six 12-part sets of
  the f67–f68 foldouts no pair aligns under any rotation or reflection (NOT DETECTED, bounded: 6 of 12 identical
  forms in a pair without the sector texts would have been caught). The 8-part sets are unpowered. Different
  properties, variable spellings and sharing below the bound remain.
- **Zodiac labels against medieval degree tables: NOT DETECTED (bounded)** (C2100, PHASE_785; ZL). Labels of
  degrees in the same category (masculine/feminine, light/dark, terms, faces, monomoiria; Alcabitius, Paulus) are
  not more alike than others (omnibus p 0.54). Bounded for codes carried by half the labels or more; nothing at a
  tenth.
- **Currier B paragraph bodies, with lines in numeric order** (C2110, C2111, PHASE_795–796; v7.48).
  - Lines differ in terminal-suffix share a little more than a within-paragraph shuffle gives (spread 1.22 against
    1.01, registered parser), not explained by PREFIX family. Two line types and a continuous spread cannot be told
    apart; "Mode A/B" anywhere in the registry means the high and low ends of terminal share, not a line type.
  - Terminal-heavy lines thin out through the body (registered parser: terminal share rho −0.12, Mode A share
    −0.11, interior lines too; today's parser −0.08, marginal). Lines get shorter (rho −0.335 along the low-terminal
    lines, not only the last line).
  - **Composition drifts through paragraph bodies beyond line length** (C2112, PHASE_799; today's parser,
    pre-registered): the terminal-suffix share falls (−0.185) and so does the qo-prefix share (−0.180), against both
    a within-paragraph permutation and a random-reversal null (p 0.0001), surviving removal of each line's first and
    last token. The terminal-share fall mostly restarts with each paragraph (today's parser; unresolved on the registered one); where the qo fall lives is unresolved;
    interior lines alone are marginal. Later paragraphs of a folio have shorter lines (−0.222). The folio-level
    differences may sit mainly in the folio's first paragraph (descriptive, below power). C963 (demoted v7.49; "body lines are
    homogeneous") is demoted to Tier 3: its support is not established in numeric line order (PHASE_798).
  - **te/pch/tch/lch tokens stand early in the folio, beyond paragraph first lines** (C933, Tier 2 again since v7.49
    by human sign-off; C2113, PHASE_807). Body lines alone: 0.096 earlier than a within-folio permutation
    (p 0.0001); with paragraph first lines held to their slots: 0.063 (p 0.0002); both parsers. te shows it most
    clearly (post hoc, per MIDDLE); pch is a paragraph-first-line token. Post hoc, the paragraphs rich in them come early in the folio. The
    "prep verb" reading is a gloss.
  - **Rare vocabulary early in the folio: carried by the folio's first line on the registered parser** (C932, demoted v7.26,
    Tier 3, restated; C2113): removing that one line takes the shift from 0.041 to 0.017 (p 0.12; a residual
    below 0.037 is not excluded). The call is parser-dependent: under today's parser the effect survives removal
    of that line (0.031, p 0.002) and in body lines (0.033, p 0.006).
  - The ch/sh-prefix share rises and the share of tokens with neither a k nor a ch/sh prefix falls across the
    body (C965, +0.10 and −0.086; Tier 3, the kernel reading withdrawn); the rise sits in the first and last body
    lines.
  - The bare-suffix rise holds on low-terminal lines (C676 leg, registered parser). Carryover of energy variables
    from one low-terminal line to the next is not detected (underpowered).
- **Occupancy:** 57.8% of folios end in their dominant macro-state (C074, measurement only).
- **Class-level sequence reduces to the boundary rules** (C2094, PHASE_776). Fix each word's edges, the previous
  word's two-unit ending and the page's composition, and the class-pair dependence left is +0.004 bits (at most about
  0.009), below every class chain fitted to B (≥ +0.016). What carries the dependence beyond own edges is the ending
  routing (C2082).
  - The eigenstructure of C2061/C2067 is real against a character 5-gram but is **not shown** to be sequence beyond
    the boundary rules: the routing-preserving null reproduces 97% of λ2's excess over the shuffle floor. That reading
    is Tier 3; the measurements stand.
  - With C2091 (no recurring 5-token phrase) and C2093 (rank-level neighbours independent within ending contexts), the
    three searches for sequence in B all come back to the boundary rules.
- **Physical layout:** the Aberdeen negative control shows the bifolium pipeline is SPECIFIC (PHASE_759). The
  Voynich bifolium contrast is reported but not registered.

## 3. Withdrawn or demoted — do not present as structure
| Construct | Status | Where |
|---|---|---|
| Kernel k/h/e as the "core" of the grammar | Superseded. At glyph level k shows nothing; e/bench signal = word-ending routing | C089 → C2082; C085, C103–C105 Tier 3 |
| "Closed-loop" control; operational purpose class | Tier 3, all four legs withdrawn | C171, C120 |
| LINK as a monitoring operator (38%) | 13.2% true density; morphological artifact of "ol" | C609, C1174 |
| 17 forbidden transitions, 5 hazard classes, hazard topology, "safety architecture" | Class level demoted; taxonomy imposed; 13 class-level violations; token zeros reduce | C783, C2060, C2063, C2081 (C957 superseded), C109 scoped, C216 |
| Convergence to STATE-C / MONOSTATE as a target; completion gradient | Withdrawn: occupancy only; no sequential convergence; section confound | C074 (T2 measurement), C079 and C084 (demoted), C1401–C1403 |
| Recovery architecture, execution clamp vs recovery freedom | Demoted: frequency shadow | C458, C105 |
| MIDDLE incompatibility "X% of pairs forbidden" | Demoted: sparsity denominator | C475 (and dependants) |
| Hub savings | Broken baseline (dead) | C476 |
| Testamentum chapter ↔ folio matching, recto/verso chapter pairs, section = book part | No correspondence signal; 20 rows Tier 3 | C2052, PHASE_762, C1882–C1975 triage |
| "Nobody has tested…" / closure banners ("ANALYSIS CLOSED", "explanatory saturation", "definitively irrecoverable") | Retired language | Strategic review §5 |
| EVA-letter statistics inside ch/sh, benched gallows, minim groups | Transliteration identities | C1440, C1209, C1207, C1484, C521 (partly orthographic) |
| e-run class claim C1225 | Parser artifact | PHASE_758 |
| R-series ordering, S/R division | Transcription artifact (retracted) | C434, C435 |
| Currier A as a "registry" or "database" of line-atomic, position-free, flat, marker-tagged entries | Retracted v7.46: the CAS source scripts grouped rows by word and folio, not by line, so every value held by construction (PHASE_790). Real A lines have a median of 7 words, mix marker prefixes and differ by position. The opposite claims are not established | C233–C237, C240 retracted; C238 Tier 3; C239 rescoped |
| REGIME as 4 crisp classes; REGIME = fire degree | Retired (the fire-degree gloss absorbed a sign flip; C1872 records the sign convention and stays live) | C1712, C2070 |
| C2031/C2032 section alternation contrast | Length-confounded | PHASE_755 |
| Mensural-notation hypothesis | Falsified | project memory; C2032 axis |
| Virtual-apparatus family as manuscript knowledge | Model diagnostics, not text facts | C1581–C1680 (review §5) |
| Two suffix modes of B lines as line types; "parallel mode tracks"; the Mode B "thermal state track" | Withdrawn v7.48: the two-cluster evidence is reproduced by random lines; the track evidence was built in by the labelling and computed on line ids sorted as text (in numeric order nothing exceeds any null); Mode B carryover not detected (PHASE_795–796) | C1229, C1231 Tier 3; C1258 retracted; C1259, C1260 superseded by C2111 |
| C1259's demotions of C932, C933, C965 ("not replicated", "Mode A artifact") | Reasons withdrawn v7.48: scrambled line order, a non-test p, a different variable, a different position unit; the originals replicate as measured (PHASE_796). v7.49: C933 back at Tier 2 (C2113, human sign-off); C932 is a first-line effect | C932, C965 Tier 3; C933 Tier 2 |
| 49 classes as a discovered class structure; "49-class minimality confirmed"; the class clause of Tier 0 | Withdrawn v7.49: a Ward clustering of the 480 most frequent words with k at the end of the search loop; no natural class count; coverage ordinary (PHASE_802) | C121, C124 Tier 0 → 2 as a defined partition and a coverage measurement; C331 |
| The human track as a separate layer (attentional pacing, skill practice, anticipatory compensation, causal decoupling, identification vocabulary, dual control); the dark pipeline as a separate A→B channel, "hyper-modulated" | Withdrawn v7.49: HT is a frequency cut and most HT row families are generic rare-word behaviour; the dark-pipeline rows are definition, construction, closure and sparsity (PHASE_802) | C209, C221, C1139, C1148 Tier 3; C341, C405, C459, C766, C796–C800, C1137, C1146 scope-noted |
| Paragraph body lines are homogeneous (C963); paragraph state does not predict the next paragraph (C1400) | Demoted v7.49 on a named flaw (paragraphs built from line ids sorted as text): re-run in numeric order (PHASE_798), C1400's 0/8 becomes 3/8, and C963's support is not established (its flips are SEED-UNCERTAIN). C2112 measures body drift on a different statistic. v7.50: C1400's locked re-test (PHASE_808) is UNRESOLVED, parser-dependent, with both estimates null; its −0.161 "alternation" lies within its own null and is withdrawn, and the numeric-order T6 positive does not survive a null that keeps folio composition. C1785's −0.093 uses the same folio-mean construction (flagged, not tested). The six v7.49 demotions (C209, C221, C963, C1139, C1148, C1400) stay at Tier 3 by human sign-off (2026-12-09) | C963, C1400 Tier 3; C1785 flagged |
| C2015's "Voynich is about 2× more compressible at the character level than matched natural language" | Demoted v7.50 on a named flaw (PHASE_810, post hoc, a declared deviation from its §5.1): unequal fit of the comparison estimators. On C2015's own positions a smoothed n-gram beats the NL transformers by 0.44–0.49 bits per letter; on the best bounds EVA Voynich lies between English and Latin. Not a claim that Voynich is as predictable as natural language. Route back: a fit-gated transformer re-run. PHASE_819 (v7.51): C2016 Tier 3 as a whole; C2022 restated to its TinyLlama items and at Tier 3 | C2015 Tier 3 |
| C2016's "line-position entropy U-shape externally distinct from natural language" | Demoted v7.51 (PHASE_819, pre-registered and locked): under an equal fit, the line-position measure (D_rot) separates Voynich from five of six NL texts but not from GER-BR1500 print-line fragments, and the raw contrast is not reproduced against Latin on the row's own lines (unequal fit of the comparison estimators). PHASE_820: GER-BR1500's source holds about 2,200 line-end word breaks not rejoined by PHASE_810's build, most unmarked, and the corpus fails the instrument's own null check after repair, so it can neither confirm nor refute the contrast; the same lexical rule flags no line-split words in Voynich (0 of 4,675 line pairs, against 0.2 by chance; descriptive). Not a claim that Voynich lines lack position structure (C956, C357 stand). Routes back: the D_rot result against NL comparators with whole-word lines; a fit-gated transformer re-run | C2016 Tier 3 |
| C2022's "learnable structure that contradicts natural-language priors" | Withdrawn v7.51 (PHASE_819): item 3 (ByT5 real 6.96 against shuffled 6.65; the 67% classifier) is void, a sampler artefact shown on letter-shuffled lines; the paired replacement made no call (ByT5-small passed 2 of 6 plain-NL positive controls). The remaining TinyLlama items have no control (a floor, not a discriminator) | C2022 restated to items 1–2, Tier 3 |
| C132's "natural language written one token per word: excluded" as a general claim | Demoted v7.52: no stated measurement; its documented legs (X.5's tainted 0.19%, C2015, C2022) do not stand; PHASE_821's pre-registered word-level line-edge test against 20 NL manuscript texts stopped at calibration (a code check failed; B not placed), and so did its redesign PHASE_822 (v7.53: checks passed, but no class reached the pre-registered power; B not placed). The exclusion holds by measurement only for phrase-repeating text written one spelling per word (C2091) and for topical text under a word code with up to four spellings per word (C2114) | C132 Tier 3; C2091, C2114 Tier 2 |
| Rows whose scripts carry a known fault (line ids sorted as text, wrong or missing columns, unfiltered tracks, nulls at the wrong level, labels built from the compared tokens) | Flagged v7.49, not demoted: PHASE_797 reviewed 225 rows selected by flags (91 AFFECTED); PHASE_798 re-ran the 28 line-sort rows in numeric order, and most verdicts held | flags in the INDEX.md rows |
| Rows resting on the constructs above (registry cascade, v7.26) | 31 demoted to Tier 3; 67 scope-tagged at Tier 2 (they measure a defined set, e.g. the 17 zero pairs or 'ol' tokens, not a hazard or monitoring layer) | See CHANGELOG v7.26 |

## 4. Rivals excluded (negative knowledge, scoped)
- **Natural language written one token per word: excluded only in two measured cases**: a one-spelling-per-word
  rendering of phrase-repeating text (P5 ≥ 8; C2091), and topical text as a random or page-profile-steered word code
  with up to four spellings per word (C2114, k = 1 included). The general exclusion (C132) was demoted to Tier 3 in v7.52. Its documented legs do
  not stand (X.5's 0.19% is tainted; C2015 and C2022 are Tier 3), and two pre-registered line-edge tests
  (PHASE_821 and its redesign PHASE_822) stopped at calibration without placing B. Open: NL with low phrase repetition that is non-topical or not written
  as C2114's tested codes (e.g., ordinary stem-sharing orthography), and NL with more than four spellings per word
  or at the B-matched counts 8–32, where C2114 is unpowered. This is not evidence for natural language.
- Token ≈ word codes, atom-level polyalphabetic ciphers, three published decipherments (C1976, C2017).
- The Naibbe verbose homophonic cipher as published (C2080).
- Timm & Schinner copy-and-modify (C2077). The line-start dependence (C2115) is not evidence against copy-and-modify
  generation with aligned starts (C2117) and is not part of this exclusion.
- A table walk over a coordinate lookup (C2079).
- **"B looks like a modern step notation":** not supported (C2083, PHASE_765).
  - On coupling, repetition and near-repetition, B is nearest to improvised gibberish, then constrained
    generators. Knitting notation and assembly code are the farthest classes.
  - In all 11 needlework books, the book's prose is nearer to B than its notation.
  - The "discrete operations" reading loses this support, not its standing.
- **Fragment labels as words of their plant's herbal page:** not found (C2084, PHASE_766).
  - In 13 visually matched pharmaceutical–herbal pairs, no fragment label recurs on its plant's herbal page,
    exactly or within one glyph. The test would detect 2 of 13 such pairs (80% power).
  - Labels as codes, contents or differently written names are not excluded.
- **Human-improvised gibberish** (Gaskell & Bowern, 38 modern volunteers): **tested at folio scale, unresolved**
  (PHASE_764).
  - B's boundary coupling exceeds most samples (AUC 0.825, 95% CI 0.71–0.92; variants 0.81–0.98), but the
    pre-registered bar was not met.
  - Meaningful text sits about as far below B (AUC 0.775) and is indistinguishable from gibberish on this statistic.
  - Descriptively, B is more rule-bound than both groups: stronger position-in-line dependence, more adjacent
    repetition and near-repetition, and a narrower word-initial choice.
- **A book-length pseudo-script (Codex Seraphinianus, Ponzi's machine transliteration): tested, UNRESOLVED**
  (PHASE_782). On the dependence of a word's first unit on its line zone, the Codex (0.097 bits; 0.059 with probable
  OCR fragments removed) sits level with B under heavy simulated noise (AUC 0.53) and below clean B (0.234 bits, AUC
  0.82); its transliteration noise is not known well enough to place it, and PHASE_764's descriptive contrast is
  neither confirmed nor removed. No constraint row.
- **Syllable writing, or a syllable codebook, with one spelling per syllable:** tested and excluded on unit
  inventory (C2085, PHASE_767).
  - B has 5,141 types per 20,000 tokens. The syllable-written controls (Mandarin Pinyin, Vietnamese, Lahu Si and
    five syllabified European texts) have 685–1,338.
  - Syllable texts need more than 16 random spellings per syllable to reach B's vocabulary.
  - This does not say B's tokens are words or language.
- **A whole-word code with one spelling per word, of a text that repeats its phrases:** excluded (C2091,
  PHASE_774).
  - B's P-text has no within-line 5-token sequence that recurs at all: 0 windows, against an exact permutation null
    mean of 0.04. B-fitted first-order generators usually give 0 too.
  - Every tested plaintext with 8 or more repeated 5-word windows would show them: pharmacy prose, six NT
    translations, and the recipe, alchemy and verse segments.
  - Not excluded: two or more spellings per word, stem codes of low-repetition text, letter-level ciphers, lists,
    names and meaningless text.
  - With interchangeable spellings, repeat statistics mostly go blind. Merges recover hidden units only in special
    cases (C2092).
- **"The word-boundary rule is a cipher key":** no signature (C2093, PHASE_775; detection-only, no exclusion).
  - Re-labelling tokens by rank within the previous ending gives a negative key gain on B, like every no-key control.
  - The test misses some keyed ciphers, so this is not an exclusion.
  - Descriptively, once glyph edges and folio composition are fixed, B's neighbour dependence among frequent tokens is
    small, and within ending contexts it is at null.
- **"One glyph per word is the message, the rest rule-built filler":** no payload at the word start (C2095,
  PHASE_777).
  - Repeated 7-runs of the first or second glyph unit within lines, under an exact null that keeps the junction
    coupling and the two-unit routing and scrambles the start symbol: second unit z7 1.6 (clean NONE), first unit 3.3
    (the pre-registered residual band, not a payload call, source unidentified); every payload control gave ≥ 18.
  - Excluded at the second unit for every tested plaintext, also with up to 10% of symbols corrupted; at the first unit
    for noise-free payloads only. Not excluded: subsets of words, several positions, short-token carriers, units larger
    than letters, homophonic spellings, end-of-word positions (descriptive only).
- **Table-and-grille generation (Rugg): tested, NOT EXCLUDED as a method** (C2096, PHASE_778).
  - The published configuration's partial fits are excluded: no configuration as Hyde & Rugg describe it reaches B's
    composition, and every one is outside on edge-glyph coupling (z ≥ 139) and line-zone dependence (z ≥ 19.6).
  - One fitted variant each in the extended and steelman families is not excluded under the locked rule: adjacent
    repetition at chance and B's cross-folio trigram excess at z 2.5–2.7 (above all or nearly all 2,000 members, below
    the 3.0 bar), while B is outside the same ensembles on order information and line-zone dependence by 10 to 69
    standard deviations and, where counted, on edge-glyph coupling by 164.
  - No tested configuration reproduces line-zone dependence, or edge-glyph coupling where counted.
- **The minimal device: a sampler of the three measured rules does not reproduce B's other registered
  regularities** (C2097, PHASE_779). Page × line-type stocks, zone tables and two-unit routing, sampled by a
  within-cell Metropolis sampler with B's own tables, are not outside B on edge-glyph coupling and line-zone
  dependence (its inputs), adjacent repetition and cross-folio trigram recurrence, but are INCOMPLETE on order
  information beyond the edge (D5: 0.0145 against B's 0.038). Whether the D5 shortfall belongs to the rules or to
  this sampler is not resolved (a sequential with-replacement variant is not outside on D5 but differs in two ways
  and is outside on line-zone dependence).
  - Five registered regularities lie outside the sampler and outside the within-cell shuffle, with the same status
    on every variant and smoothing setting: line-level glyph-unit homogeneity (C1214's family, z +12.6),
    within-folio paragraph PREFIX composition (C1811/C1812, z +6.9), adjacent e-run persistence (z +7.5, partly
    unblinded), qo / ch-sh alternation (C549, z +9.2, partly unblinded), the e-run medial gradient (C1671/C1566,
    z +16.5). They are not shown to follow from these rules as sampled; the missing structure is not identified,
    and the five are not shown to be independent of one another or of the D5 shortfall.
  - Three show no detectable excess over the within-cell shuffle under the locked rule: hapax dispersion (rank
    996 of 1,000), the C2056 qok→ok lane as defined there (z +1.8), and pair zeros in C2081's form (B 10 at the
    pooled maximum, tie inside; fewer zeros than the shuffle). Nothing is REPRODUCED: no registered row is shown
    to follow from composition, zones and routing. Not being outside the sampler is not evidence of generation.
- **Productions of B's page-level rare-word profile** (PHASE_801, 804–806; exploratory, no rows). On five page
  statistics (private share, private repeats, same-page pairs, same-page look-alikes, their closeness), memoryless
  productions and the Naibbe cipher match B's low repeat but have no page locality; Timm's self-citation as fitted is
  far too page-local; page drift and respelling within B's word list cannot give B's private share; open-vocabulary
  coinage reaches it, but no tested setting reproduces all five, and further fits would cost a parameter each. B's
  look-alikes differ at the front of the word about as often as at the back (Q 1.12, BALANCED), like Currier A's
  herbal pages and gibberish; most real books lean to the back (Q > 1 in 40 of 44, median 1.58; 31 of 44 above
  B's interval), although by the call rule 26 of 44 also read BALANCED.
- **Topical text under a word code with up to four random or page-profile-steered spellings per word:** excluded on
  cross-half page-pair association (PHASE_809, C2114; bounded, unpowered at the B-matched k, 8 of 17 works). At the
  spelling counts matching B's page repeat rate the locked test excludes nothing. Post hoc (descriptive), B lies
  below nearly all coded runs at the top of B's band and within the lower 9–28% at its middle and bottom. Open: more
  spellings, stem codes, spellings steered by registers on unmodelled features, homophone codes, non-topical content.
- **A decipherable verbose homophonic cipher with scribal conventions: tested, NOT REPRODUCED, not excluded**
  (C2119, PHASE_815). On the Naibbe GV1 tables (independent card draws, stream layout, H–F-matched noise), with the
  homophone choice steered by junction, line-zone, line-state and line-start-avoidance conventions with B's own
  tables and strengths fitted to B, without nulls, the cipher reaches its fitted targets by construction; B lies
  outside all five variants on D3 (anticipated), D5 (certified only by a control that builds it in), types and the
  single-occurrence type share (both never certified), and outside the pharmacy variant on D4. NOT REPRODUCED is a
  placement label, not an exclusion. Designs with one or three reserved nulls did not pass fit verification and are
  untested.
- **Position-keyed word tables (Trithemius-style; zone, or slot band with the last slot):** tested, not PRESENT at
  measured, not certified, sensitivity (word units, one spelling per place, aligned tables). The slot-band arm has no
  call. Tables varying only token edges, letter carriers at B's per-place type count and running-index keys remain
  outside the test (PHASE_816, C2120). Not PRESENT; no exclusion claim.
- **Running-word-count keys:** tested at P 5–40 within paragraphs and P 5–120 within pages, not PRESENT, sensitive
  only to keys on every token counted exactly on H's word division (PHASE_817, C2121). Untested: such keys with count
  slips relative to H's word division (the expected case for a key on the scribe's division), keys on part of the
  tokens, P < 5, P > 120 (the literal Polygraphia) and running line-count keys. Not PRESENT; no exclusion claim.
- **Untested:** syllables written with spelling variation (including homophonic syllable codebooks), morpheme-sized
  units, word-level codebooks with more than four spellings per word, verbose ciphers with nulls or other
  modifications, grilles with boundary or line-position rules, position-keyed tables that vary only token edges,
  running-word-count keys with count slips, on part of the tokens, at P < 5 or at P > 120, running line-count keys,
  and improvisation in a practised script at book scale. Excluding a rival is not evidence for the working
  interpretation. Not excluding one is not evidence that it generated B.

## 5. How to annotate a stale citation (for anyone editing living docs)
- **The claim is still presented as structure:** rewrite the passage to state the current status in plain words and
  cite the governing row. Example: "(C475, demoted to Tier 3: the percentage measured sparsity, not prohibition)".
- **The citation is incidental:** add a short bracketed status note next to it. Example: "[C089 superseded by
  C2082]".
- **A whole section rests on a withdrawn construct:** put a one-line banner at its head, "**[Withdrawn v7.24/7.25 —
  historical; see STATUS_BRIEF §3]**", and leave the text for traceability. Do not delete history.
- **Never** upgrade a claim, add a new claim, or edit the registry (INDEX.md, CONSTRAINT_TABLE.txt) from a living doc.
  Registry anomalies go to the maintainer.
