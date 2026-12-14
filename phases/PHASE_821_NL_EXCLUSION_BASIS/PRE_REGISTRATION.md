# PHASE_821 pre-registration (v2.3, after the confirmation pass)

**Status:** v2.3 (2026-12-13), for the freeze. The confirmation pass (`results/audit/lean_confirmation_pass.md`, FIX FIRST: B1–B5 blocking, S1–S11, N1–N7) is applied in v2.3, each change marked in place. v2.1 changed rule (a) to a difference test (§5) after a synthetic power check; v2.2 writes in the panel as built, N = 1,800 and the build judgement calls (§2). Not frozen, not locked. No NL line-position statistic and no Currier B statistic has
been computed.
- **History:**
  1. scoping v1, then a lean scoping audit (REVISE SCOPE);
  2. scoping v2 and v2.1;
  3. corpus scouting (`data_scout/MANIFEST.md`);
  4. v1 (5b5bfadf), then a lean design audit (`results/audit/lean_design_audit_v1.md`, REVISE: D1–D4 blocking,
     D5–D15 should, D16–D20 notes);
  5. v2 adopts all of them. Where an audit option was not taken, this text says so.
- **Two tags:**
  - `phase821-freeze`: after a confirmation pass on v2, CORPUS_SPEC and the build, with a smoke test on synthetic data
    only. It goes **before any NL statistic of §4** is computed.
  - `phase821-lock`: after calibration (§6, NL and controls only), **before B is placed**. B is placed once.

## 0. Non-blind declaration
- **B's values are known on related axes:**
  - first unit × line zone, 0.234 bits (PHASE_782);
  - line-start avoidance, 0.65–0.67 (C2101, C2103);
  - boundary coupling (C2108);
  - D_rot +0.303 (PHASE_819);
  - token-level zone exclusivity (C956);
  - edge carriers (C803, C1417, C1486, C2089).
- **The axis was chosen knowing that.** The claim is a placement on a chosen axis.
- **NL values known before this design:** first unit × zone for Brunschwig 1500 and Aberdeen; line-start avoidance for
  Aberdeen and Brunschwig (C2101). Neither text is in the decisive panel. No word-level line-edge statistic has been
  computed on any panel text.
- **Counts seen in scouting** (tokens, lines, tokens per line, line-end split rate) condition on no word's line
  position.
- **Abbreviation-sign granularity varies by source**, and is recorded per source in CORPUS_SPEC.
- **Not carried over from the scoping audit:**
  - the adversarial map for unit-level statistics (they are descriptive here);
  - the Codex Seraphinianus anchor (its transliteration is outside the repository, and its OCR noise is unresolved,
    PHASE_782).

## 1. Rival and scope
- **R_NL.** Currier B is a natural language written one token per word, with one fixed spelling per word: any one-to-one
  map from an NL text's written words to tokens, including deterministic letter or verbose substitution that keeps word
  spaces.
- **Word.** The written form in the most diplomatic layer:
  - base letters, plus one generic abbreviation mark per marked expansion, keeping sign shapes where the corpus keeps
    them;
  - case kept where the source documents manuscript case, otherwise folded (declared per source);
  - numerals and line fillers kept as written forms;
  - punctuation and editorial marks removed. This is the anti-conservative choice and is named in the scope sentence.
    The punctuation-kept variant would need a rebuild and is dropped (v2.3, declared).
- **Covered already:** C2091 (P5 ≥ 8) and C2114 (topical text with up to four spellings per word, within its scope).
- **The open part** is P5 < 8 and non-topical text, or text outside C2114's power.
- **P5 for a text shorter than B's skeleton.** Its tokens are laid into the first n_text tokens of B's line skeleton
  (C2091's procedure), and P5 ≥ 8 · n_text / 21,610 counts as phrase-repeating. P5 is computed at the build (it is not
  a line-position statistic) and frozen.
- **Use of P5.** All texts that pass §2 are decisive for rule (a). Rule (b) is required on the full panel, and also on
  the P5 < 8 subset if that subset holds at least 10 texts in 5 languages; otherwise the subset result is reported only
  (audit D7).

## 2. Corpus (frozen at `phase821-freeze`)
**Inclusion, from metadata and counts only:**
- the manuscript's own lines;
- line-end splits recoverable;
- abbreviations unexpanded or expansion-marked;
- hand-corrected transcription;
- **word division not stated as editorial or unclear in the source documentation** (the criterion that also excludes
  the Arabic texts and Serrure);
  - **Operative reading (v2.3, audit S8):** a stated local fallback for occasional ambiguous spaces passes (CATMuS
    guidelines, HSMS 3.221, Vanden Stock §17); a statement that a whole transcription is lexically or
    transcriber-segmented fails (RASAM, cremma-medieval), as does a statement that word division is generally unclear
    (Serrure); silence passes. **Eleventh judgement call:** the Syriac Gospels pass on silence (spaces from a Kraken
    pre-transcription corrected by participants, in a connected script); without them class N would hold 4 texts and
    could not be called, and C4's run-on group would hold 2.
- at least 1,500 analysable tokens after §3;
- one witness per work;
- at most 3 texts per language (MHG and ENHG count as German; Middle Low German is separate) or per hand cluster.

**Split screen (a build gate per text).** The line-end split residue, after rejoining marked splits, must be at most
0.03 per line. It is counted as marked splits not rejoinable, plus lexically detected unmarked splits (PHASE_820's rule),
plus lines beginning with a fragment. The value is recorded at the freeze.

**Decisive panel, v2 (superseded by "Panel as built" below):** 22 texts in 10 languages. Classes: **L** = line-unit (verse, one or two verses per line);
**N** = everything else (run-on, entry, mixed).

| # | Text | Language | Class | Source |
|---|---|---|---|---|
| 1 | Wittenwiler, *Der Ring* (BSB cgm 9300) | German | L | ReF F069 |
| 2 | *Runtingerbuch* (Regensburg StadtA Histor. II,1), Runtinger's entries | German | N (entry) | ReF F002 |
| 3 | *Märterbuch* (Klosterneuburg Cod. 713) | German | L | ReF |
| 4 | *Hartebok* (Hamburg SUB Cod. in scrin. 102c) | Middle Low German | L (paired verses) | ReN |
| 5 | *Spieghel der leyen* (Münster G4 57) | Middle Low German | N (run-on) | ReN |
| 6 | Hildebrand Veckinchusen, letters (Tallinn Bh 81) | Middle Low German | N (run-on) | ReN |
| 7 | *Rimado de palacio* (BNE 4055) | Castilian | L | HSMS |
| 8 | *Libro de Alexandre* (BNE VITR/5/10) | Castilian | L | HSMS |
| 9 | *Cancionero de Baena* (BnF esp. 37), rubrics excluded | Castilian | L | HSMS |
| 10 | Petrarch, *RVF* (Vat. lat. 3195) | Italian | L | Petrarchive |
| 11 | Dante (BnF ita. 79) | Italian | L | CATMuS/HTR ground truth (MANIFEST d) |
| 12 | Boccaccio, *Teseida* (BnF ita. 583) | Italian | L | as 11 |
| 13 | *Havelok* (Bodl. Laud Misc 108) | Middle English | L | LAEME |
| 14 | *Blauwe Schuit* manuscript (KB 75 H 57) | Middle Dutch | L | MVN |
| 15 | Vanden Stock (KBR II 116) | Middle Dutch | **verified at build** | MVN |
| 16 | Seneca, *Medea* (BnF lat. 6395) | Latin | L | CREMMA |
| 17 | Ovid, *Metamorphoses* I (BnF Arsenal 1046) | Latin | L | HTRomance |
| 18 | Saint-Gelais, *Eneydes* (Penn Codex 909) | French | L | MANIFEST (d) |
| 19 | *Erec et Enide* (BnF fr. 1376) | French | L | MANIFEST (d) |
| 20 | *Otinel* (Bodmer 168), verse-initial letter rejoined | French | L | MANIFEST (d) |
| 21 | Mishnah, Kaufmann A 50 | Hebrew | N (run-on, fillers) | Digital Mishnah |
| 22 | Gospels, ÖNB Cod. Syr. 1 | Syriac | N (run-on) | Syriac HTR Winter School |

**Panel as built (v2.2; supersedes the table above for the freeze).** From `results/build821_report.json` (`decisive_final`, in this order; text_index = position, B = 0). CORPUS_SPEC §4 lists ten judgement calls, all adopted as written there, and the confirmation pass reviews them. They include: the cremma-medieval texts Penn 909 and Bodmer 168 fail the word-division rule, because that dataset states some transcriptions use lexical spacing without saying which, and there is no French alternate; Vanden Stock passes, because its edition imposes word division only where the scribe's spacing is ambiguous, the same local fallback as the CATMuS guidelines, and it is verified as verse one per line (class L).

| # | text_id | Title | Language | Class | Analysable tokens |
|---|---|---|---|---|---|
| 1 | `ref_F069_ring` | Heinrich Wittenwiler, Der Ring (Munich, BSB, cgm 9300) | German | L | 15341 |
| 2 | `ref_F002_runtinger` | Runtingerbuch, Matthaeus Runtinger's entries (Regensburg, Stadtarchiv, Histor. II,1) | German | N | 8205 |
| 3 | `ref_F024_maerterbuch` | Maerterbuch (Klosterneuburg, Stiftsbibliothek, Cod. 713) | German | L | 19113 |
| 4 | `ren_hartebok` | Hartebok (Hamburg, SUB, Cod. in scrin. 102c) | Middle Low German | L | 25494 |
| 5 | `ren_spieghel` | Spieghel der leyen (Muenster, Dioezesanbibliothek, Ms. G4 57) | Middle Low German | N | 17325 |
| 6 | `ren_veckinchusen` | Hildebrand Veckinchusen, letters (Tallinn, Stadtarchiv, Bh 81 i-ii) | Middle Low German | N | 14326 |
| 7 | `hsms_RIM` | Pero López de Ayala, Rimado de palacio (BNE MSS/4055) | Castilian | L | 40499 |
| 8 | `hsms_ALX` | Libro de Alexandre (BNE VITR/5/10) | Castilian | L | 36614 |
| 9 | `hsms_BAE` | Cancionero de Baena (BnF esp. 37) | Castilian | L | 104913 |
| 10 | `petrarchive_rvf` | Petrarch, Rerum vulgarium fragmenta (Vat. lat. 3195) | Italian | L | 37297 |
| 11 | `htr_ita79_dante` | Dante, Commedia (Paradiso I-), BnF ita. 79 | Italian | L | 2190 |
| 12 | `htr_ita583_teseida` | Boccaccio, Teseida, BnF ita. 583 | Italian | L | 1862 |
| 13 | `laeme_havelok` | Havelok the Dane (Oxford, Bodleian Library, Laud Misc 108, fols. 204r-219va) | Middle English | L | 16133 |
| 14 | `mvn_bs` | Het Blauwe Schuit-handschrift (Den Haag, KB 75 H 57) | Middle Dutch | L | 13876 |
| 15 | `mvn_vds` | Het handschrift Vanden Stock (Brussel, KBR, II 116) | Middle Dutch | L | 5412 |
| 16 | `cremma_lat6395_medea` | Seneca, Medea (from v. 284), BnF lat. 6395 | Latin | L | 2164 |
| 17 | `htr_arsenal1046_ovid` | Ovid, Metamorphoses I, BnF Arsenal 1046 | Latin | L | 2418 |
| 18 | `galli_fr1376_erec` | Chretien de Troyes, Erec et Enide, BnF fr. 1376 | French | L | 3400 |
| 19 | `dm_kaufmann` | Mishnah (Kaufmann A 50) | Hebrew | N | 172561 |
| 20 | `syr_onb1_gospels` | Gospels (ÖNB Cod. Syr. 1) | Syriac | N | 22032 |

- **Composition:** 20 texts in 10 languages, 20 hands, 5 genre classes and 6 compilations; the feasibility gate passes with no margin. Class L holds 15 texts in 8 languages; class N holds 5 texts in 4 languages.
- **Pure run-on texts for C4:** `ren_spieghel`, `ren_veckinchusen`, `syr_onb1_gospels`.
- **N = 1,800**: the smallest decisive text, `htr_ita583_teseida`, holds 1,862 analysable tokens.
- **P5:** 14 of the 20 are phrase-repeating. The P5 < 8 subset is 6 texts in 3 languages, all class L, so rule (b) on that subset is report-only (§1).
- **Sensitivity to the judgement calls** (build report): with Penn 909 and Bodmer 168 admitted, the panel would hold 22 texts; on a strict reading of Vanden Stock it would hold 19, and the gate would fail.

- **Vanden Stock (15) (superseded: resolved at build).** Verified as verse written one per line (class L); its 0.5%
  abbreviation-sign rate is the manuscript's (CORPUS_SPEC §2.7).
- **Descriptive (never decisive):**
  - Serrure KBR II 144 (word division unclear per its edition);
  - RASAM Arabic ARA.1977, 609 and 417 (word division by the transcribers);
  - the high-split texts (Iatromathematisches Hausbuch, *Ayenbite*, Heber-Serrure);
  - CATMuS Latin prose;
  - extra witnesses;
  - Aberdeen;
  - Currier A.
- **Replacement before the freeze, from counts only.** A text that fails an inclusion rule or the split screen at build
  is replaced by the next verified alternate in its language (MANIFEST), or dropped.
- **Optional additions before the freeze:** Menota (Old Norse) and MEG-C (Middle English medical, herbal and cookery),
  under the same rules, if the user obtains them.
- **Feasibility gate** (at the freeze, and again after §6):
  - at least 20 decisive texts, 6 languages, 12 independent hands and 3 genre classes;
  - at least one compilation;
  - at least 5 texts in 3 languages in each class that is to be called.
  - If the minimums fail overall, the phase stops and C132 is rescoped (§8).
- **Build.**
  - One build script per source writes a common JSON. Each text has pages; each page has ordered lines; each line has
    ordered tokens and flags: unit-first, unit-last, interrupted, unreadable-edge, interior gap.
  - `CORPUS_SPEC.md` gives, per source: the layer used; abbreviation, case, filler, punctuation and numeral handling;
    the mapping onto the §3 unit rule; the excluded lines (rubrics, headings, marginalia, catchwords, running heads,
    other hands).
  - The build reports counts only: tokens, lines, retained-line fraction, analysable tokens, split residue, P5, mean L,
    and types per N.
  - SHA-256 hashes of every source file, every built JSON and `ZL_official.txt` are committed at the freeze.

## 3. Lines and tokens (one rule for B and NL)
- **Units (one visual rule).**
  - A unit starts at a line that opens a visually marked block as encoded: a drop-capital, decorated or enlarged
    initial, a paraph, or the first line after a heading, rubric or blank. It ends at the line before the next start,
    a heading, or the end of the text zone.
  - Metrical stanzas without such an opening are not units.
  - **B:** a unit starts at `<%>` and ends at the `=` locus or `<$>`. These are read by a new wrapper, `units821.py`;
    `core782.load_b` itself is unchanged. If a `<%>` is not preceded by a unit end, the preceding line still ends a
    unit; mismatches are counted and reported.
- **Lines are dropped if:**
  - L < 5 tokens;
  - the line is the first or last line of a unit;
  - it is interrupted (a drawing, initial or `<->`);
  - its first or last token is unreadable or uncertain;
  - it contains an interior gap of unknown length;
  - it is a label, rubric, heading, marginal note, catchword or running head.
- **Interior unreadable tokens** count toward L, share one "unreadable" feature, and are not scored. `load_b` turns
  rare-glyph codes `@nnn;` into unreadable tokens, so lines with a rare-glyph edge token are dropped (conservative).
- **B alternative readings (v2.3, audit B3).** A B line whose first or last word holds a ZL alternative reading
  `[a:b]` is flagged as an uncertain edge and dropped, as uncertain edges are on the NL side (143 lines flagged; 66
  otherwise-retained lines removed). Interior
  alternative readings are resolved to the first reading, as in PHASE_782. After §3, B keeps 1,235 lines and 11,796
  analysable tokens.
- **B track, decisive:** ZL Currier B paragraph text, P placement, uncertain spaces merged. Pages are folio sides in
  transcript order. **Descriptive:** H; and ZL lines whose edge tokens read identically in ZL and H.
- **Exposure guard.** No B statistic of §4 is computed by any script before `phase821-lock`. `run821.py` refuses to
  load B unless the lock tag and the calibration file exist (the PHASE_782 pattern).

## 4. Statistic
### 4.1 Targets
In each retained line of length L, y_init = 1 at k = 1 and y_fin = 1 at k = L.

### 4.2 Features (built inside each replicate sample; invariant under any one-to-one word map)
- **Identity vocabulary V_X.** Every type with sample frequency ≥ f*, where f* is the largest frequency at which
  cumulative coverage of the sample's analysable tokens reaches X = 0.60. All ties are included.
- **Bands.** Every other type is pooled into a sample-frequency band: 1, 2–4, or 5 or more. One more feature covers
  "unreadable".
- **Ordering and hashing.** Features are ordered by (sample frequency descending, first-occurrence index). No code
  iterates in string or hash order. `PYTHONHASHSEED=0`.

### 4.3 Model and gain
- **Model:** logit P(y = 1) = logit(1/L) + β_f. Each token has exactly one feature, so the MAP fit splits into one
  one-dimensional problem per feature, under the prior β_f ~ N(0, 1). Each is solved by Newton's method with
  backtracking (per-feature step halving), to a gradient below 1e-10 or at most 50 iterations; non-convergence is
  logged (v2.3: the separate damped re-solve is not implemented, declared).
- **Gain:** g = mean over scored tokens of [log2 P_model(y) − log2 P_base(y)], with P_base(y = 1) = 1/L.
- **Normalised gain:** ĝ = g / H_base, where H_base is the scored tokens' mean baseline log-loss −log2 P_base(y).
- **Halves.**
  - The pages of the window go alternately to halves A and B.
  - If the window holds fewer than 10 pages, it is cut into consecutive 20-line blocks used as pages. This applies per
    window, for B and NL alike.
  - The model is fitted on A and scored on B, then fitted on B and scored on A; g is the token-weighted mean.
- **Null.** The readable tokens of each line of the window are permuted among their own slots (unreadable slots stay
  in place; v2.3, audit N1), **before** page resampling, so duplicated pages carry the same permutation. The features are rebuilt and g_null is computed by the same steps.
- **Excess:** e = g − g_null and ê = ĝ − ĝ_null, each for the initial and the final target.
- **Decisive:** G_edge = e_init + e_fin (bits per token), and Ĝ_edge = ê_init + ê_fin (normalised). OUTSIDE needs both.

### 4.4 Matched size and replicates
- **N is fixed at the freeze from counts:** the largest multiple of 100 not exceeding the smallest analysable-token count
  among the decisive texts, with 1,500 ≤ N ≤ 6,000. Calibration never changes N or removes texts on power grounds
  (audit D1).
- **A replicate,** for each text and for B:
  1. Draw a window: a contiguous run of pages starting at a position uniform over feasible starts, with no wrap, ending
     at the first page that brings the analysable tokens to N or more. **Analysable tokens are readable (non-null)
     tokens of retained lines, in the build, the windows and the halves alike** (v2.3, audit B2). A text is used whole
     when only the first page is a feasible start (audit N3).
  2. Permute the null copy's lines.
  3. Form the halves.
  4. Resample pages with replacement within each half until the half holds at least N/2 analysable tokens, keeping
     whole lines only; the last line taken may overshoot. Actual counts are logged.
  5. Build the features, then compute g and g_null for both targets.
- **R = 1,000 replicates** per text and for B. Seeds: `numpy.random.SeedSequence([text_index, replicate, arm])`, with
  text_index the position in the frozen list and B as index 0.
- **Percentiles:** numpy `percentile(method="linear")`. A text's point is the median; its interval runs from the 2.5th
  to the 97.5th percentile.
- **Logged per replicate:** window, pages per half, tokens per half, g, g_null, e, ê and iteration counts.

## 5. Decision rule (fixed now)
For each class c ∈ {L, N}, on G_edge and on Ĝ_edge separately:
- **(a) Difference test (v2.1).**
  - For every decisive text j of class c: z_j = (B median − text j median) / sqrt(var_B + max(var_j, v_floor)), where
    the variances are those of the replicates and v_floor is the panel's median replicate variance. The floor covers
    small texts whose intervals have no window variance (audit D16).
  - (a) holds if min_j z_j > 1.96: a one-sided 2.5% test against each text. It is an intersection-union test (every
    pair must pass), so its size is at most 2.5% with no multiplicity correction.
  - **Why v2.1 changed it (before the freeze, on synthetic data only).** v2's non-overlap rule (B's 2.5th percentile
    above every text's floored 97.5th percentile) needs a gap of about 3.9 replicate SDs. The synthetic smoke showed it
    could not detect a 40% positional-code plant at N = 1,500 (0 of 4; NL maximum +0.004, planted text +0.073, SD
    0.025), while the difference test detects it (4 of 4). At N = 3,000 both detect it. No NL or B statistic was
    involved. The non-overlap rule is kept as a descriptive report.
- **(b) Prediction bound.**
  - One REML model on the linear scale over all decisive texts: y_ij = μ_c + a_i + e_ij, with a_i ~ N(0, τ²) by
    language and e_ij ~ N(0, σ² + s_ij²), where s_ij² is the variance of text ij's replicates.
  - The class-c 99% bound for a new text in a new language is μ̂_c + t(0.99, I − 2) · sqrt(τ̂² + σ̂² + Var(μ̂_c)), where I
    is the number of languages.
  - B's 2.5th percentile must be above it. The same holds on the P5 < 8 subset if that subset is large enough (§1).
- **Class labels.** A class needs at least 5 texts in 3 languages to be called OUTSIDE.
  - **OUTSIDE_c:** (a) and (b) both hold on both statistics.
  - **INSIDE_c:** on G_edge, B's 97.5th percentile is below the median of some class-c text.
  - **UNRESOLVED_c:** otherwise.
- **Overall label:**
  - OUTSIDE if both classes are OUTSIDE;
  - OUTSIDE FOR CLASS c if exactly one is;
  - otherwise INSIDE if any class is INSIDE, else UNRESOLVED.
  - Every class label is reported.
- **BELOW** (descriptive, no exclusion claim): B's 97.5th percentile is below every text's 2.5th percentile.
- **Blocking and removal.** Any decisive text can block its class. No text is removed after values are seen. INSIDE is
  a union over texts, so a false INSIDE is somewhat inflated; it leads to the conservative rescope.

## 6. Calibration (after the freeze; NL and controls only; B is not placed)
- **C1, code check (no removal role).** A permuted copy of three texts gives a G_edge interval covering 0.
- **C2, invariance (code check).** On three texts, a random one-to-one word map leaves every replicate's G_edge and
  Ĝ_edge identical, bit for bit.
- **C3, positional-code sweep (power; reports only, removes nothing).**
  - Plants: on each decisive text, every type w gets a fixed line-initial variant w^I and a fixed line-final variant
    w^F, as new types. Edge tokens are replaced with probability p ∈ {0.05, 0.1, 0.2, 0.4, 1.0}, in three arms: initial
    only, final only, and both.
  - A text detects at p if its planted G_edge exceeds its unplanted 97.5th percentile in at least 80% of R = 200 planted
    replicates. p80 is reported per text and arm.
  - B-matched strengths, for the power statement: initial p_B ≈ 0.14 (C1417: 0.164 against 0.023); final p_B ≈ 0.20
    (C2089: -m 0.205 against about 0.007).
  - **Full-rule power check:** plant at p_B and at p = 0.4 into each class's median text, run §5 against the rest of the
    panel, and report how often the planted text reads OUTSIDE.
  - Code check: at p = 1.0 the **both** arm is detected in every text. Init and fin rates are reported; a single-edge
    arm may miss where the source already marks that edge (line-initial majuscules, line-end fillers) (v2.3, audit B1).
  - **A failed code check (C1, C2, or C3 on the both arm) stops the phase before B**, as C4 does.
- **C4, floor check (gate).**
  - On the case-folded, fillers-dropped variant, the median G_edge of the L texts must exceed the median of the pure
    run-on texts `ren_spieghel`, `ren_veckinchusen` and `syr_onb1_gospels`. e_init and e_fin are reported.
  - If C4 fails, the phase stops before B. Any redesign is NL-unblind and declared as such.
- **Feasibility gate** re-counted (§2). Nothing in §6 removes a text, so this is a re-count only (audit S11).
- **Committed at the lock:** calibration outputs, including per-replicate logs (window first and last page, units per
  half, tokens per half, g, g_null, e, ê, iterations).
- **Integrity (v2.3, audit S2).** `cal821.py` refuses unless `phase821-freeze` exists, no calibration output exists, and
  every built JSON matches `build821_hashes.json`. `run821.py` refuses unless `phase821-lock` exists, the calibration
  is non-smoke with every gate passed, no run output exists, ZL_official.txt and every built JSON match their hashes,
  and the scripts and `cal821.json` are unchanged since the lock; `cal821.py` also refuses if the scripts or this file
  changed since the freeze. Both refuse unless launched with PYTHONHASHSEED=0.

## 7. Run (after `phase821-lock`): B placed once, then descriptives that cannot change the call
- **B variants:** H; the ZL–H agreeing-edge lines; per section; Currier A.
- **Components:** e_init and e_fin.
- **Robustness:** prior SD 0.5, 1 and 2; X 0.5, 0.6 and 0.7, every cell at R = 200 with the decisive seed arms. If any
  cell's label, the default cell's (SD 1, X 0.6) included, differs from the decisive label, the decisive label is
  registered with "(fragile)" (v2.3, audit B4 and diff check D1).
- **Two invocations (v2.3, audit S3).** The decisive placement writes `run821_decisive.json` (guarded, run once); the
  descriptives are a second invocation that reads it and never recomputes B's decisive summary.
- **Labels, descriptive (audit S7):** on the case-folded, fillers-dropped panel; with Penn 909 and Bodmer 168
  admitted; with Vanden Stock removed.
- **Split-boundary variant:** lines carrying the build's `split_end` flag and the next text line dropped (marked splits
  only; lexically detected splits carry no per-line flag).
- **Split variants:**
  - halves split by leaf instead of by side (C1977, C531);
  - pairwise matched N, with B at each text's own size (the audit's D1 alternative, not taken as decisive).
- **NL variants:** fillers dropped; case-folded; lines beside flagged split boundaries dropped (punctuation kept: dropped, v2.3). The HSMS prose-line counts item is dropped (audit N7; not produced by the build).
- **Descriptive texts:** high-split texts with each split word assigned to its starting line; a greedy no-split re-wrap
  of high-split prose at fixed width, with and without abbreviating line-final words.
- **Other reports:** P5 per text; types per N; interval widths and distinct pages per half; the PHASE_782 first-unit
  statistic on the same lines; the in-period-only (14th–15th c.) ordering.

## 8. Outcomes and registry consequences (pre-written)
- **OUTSIDE:**
  - A new Tier-2 measurement row: "Currier B's word-level line-edge predictability (G_edge and its normalised form, at
    matched N = [N] tokens, ZL track) exceeds every one of [n] natural-language manuscript texts in [I] languages
    written without line-end word splits, and a 99% prediction bound for a new text in a new language, in both layout
    classes."
  - The row states:
    - the line filters (including the visual unit rule) and the written-form rules (case per source, fillers kept,
      punctuation removed);
    - the composition: class L is all verse (15 texts, 8 languages); Latin and French as verse only; Latin-script
      prose only in German and Middle Low German; class N (5 texts, 4 languages) at the callability minimum, with two
      unvowelled abjads without case, Kaufmann's line-end fillers kept, and 2 of its 5 texts out of period;
    - **P5 (v2.3, audit B5):** [k] of [n] texts are phrase-repeating, including all of class N; the P5 < 8 texts are 6
      verse texts in 3 languages; (b) was not required on them (§1); the panel holds no P5 < 8 prose;
    - the feasibility gate's zero margin and its dependence on the Vanden Stock and Syriac word-division calls, and the
      documentation-based word-division criterion;
    - the period mix (18 of 20 flagged in period, Erec and Havelok at the edge);
    - "an axis chosen knowing B's values".
  - **C132 is restated** to "R_NL excluded for NL with a fixed spelling and the panel's line conventions [scope]", with
    the new row as its basis, and "CLOSED" is dropped from its title. The scope excludes position-dependent spelling (a
    code class) and writing traditions outside the panel, and states: **for text with P5 < 8, the basis is verse
    only.**
- **OUTSIDE FOR CLASS c:** as above, for class c only, giving that class's n and I; the other class is named with its
  label (INSIDE or UNRESOLVED) as open.
- **INSIDE or UNRESOLVED, or the feasibility gate fails:**
  - C132 is restated to the union of C2091 and C2114; the unscoped remainder moves to Tier 3; the open part is named.
  - A measurement row records B's placement and labels.
  - This is not evidence for natural language.
- **BELOW** (judged on G_edge): reported as a measurement. No exclusion claim.
- **In every outcome:** Tier 0 is unchanged, and no reading of what B encodes is licensed.

## 9. Compute and coordination
- Each fit splits into one-dimensional problems per feature, so a fit is cheap.
- Expected: calibration (C3 at R = 200, 5 p values × 3 arms × 20 texts) and the run (R = 1,000 per text, plus
  robustness) take minutes to tens of minutes in a single process at Idle priority, under 4 GB.
- A job over 15 minutes is announced to the coordinator. Nothing runs during a hold.
- Before the freeze: CORPUS_SPEC, build scripts, analysis scripts (`g821.py`, `units821.py`, `cal821.py`, `run821.py`),
  a smoke test on synthetic data only, then the confirmation pass.
