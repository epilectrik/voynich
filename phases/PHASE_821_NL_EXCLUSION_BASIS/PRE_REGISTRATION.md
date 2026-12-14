# PHASE_821 pre-registration (v1, draft for the lean-expert design audit)

**Status:** DRAFT v1 (2026-12-13). Not frozen, not locked. No NL line-position statistic and no Currier B statistic has
been computed. The earlier steps are scoping v1 → lean scoping audit (REVISE SCOPE) → scoping v2/v2.1 → corpus scouting
(`data_scout/MANIFEST.md`). This document turns `SCOPING.md` (v2.1) into a fixed design.

**Two tags.**
- `phase821-freeze`: put after the design audit and a confirmation pass, **before any NL statistic of §4 is computed**.
  It fixes the corpus list, build rules, statistic, decision rule and outcomes.
- `phase821-lock`: put after calibration (§6, NL and controls only), **before B is placed**. B is placed once.

## 0. Non-blind declaration
- **B's values are known on every related axis:**
  - first unit × line zone, excess 0.234 bits (PHASE_782);
  - line-start avoidance, ratio 0.65–0.67 (C2101, C2103);
  - boundary coupling (C2108);
  - D_rot +0.303 (PHASE_819);
  - token-level zone exclusivity (C956: 192 of 334 types);
  - edge carriers (C803, C1417, C1486).
- The axis (line-edge predictability) was chosen knowing that B is extreme on related statistics. The claim is a
  placement on a chosen axis, not a discovery.
- **NL values known before this design:**
  - first-unit statistic: Brunschwig 1500 (0.042–0.048) and Aberdeen (0.007), neither in the decisive panel;
  - line-start avoidance: Aberdeen 1.16, Brunschwig 0.95 (C2101).
  - No word-level line-edge statistic has been computed on any panel text.
- **Counts seen during scouting** (Q10, acceptable): tokens, lines, tokens per line, and line-end split rate per text.
  None conditions on a word's line position.

## 1. Rival, scope and what is covered
- **R_NL.** Currier B is a natural language written one token per word with one fixed spelling per word: any
  one-to-one map from an NL text's written words to tokens, including deterministic letter or verbose substitution that
  keeps word spaces.
- **Word.** The written form in the most diplomatic layer:
  - base letters, plus one generic abbreviation mark per marked expansion, keeping sign shapes where the corpus keeps
    them;
  - case as written;
  - line fillers kept as tokens;
  - punctuation and editorial marks removed.
- **Covered already:**
  - C2091: one-spelling-per-word codes of texts with P5 ≥ 8;
  - C2114: topical text with up to four spellings per word, in its genres and languages, where it had power.
- **Open part:** P5 < 8, and non-topical text or text outside C2114's power.
- **Panel and P5 (a declared departure from the scoping audit's finding 1).** All texts that pass §2 are decisive,
  whatever their P5. Restricting the panel to P5 < 8 would remove comparators without making the comparison easier:
  "outside" requires B to exceed every decisive text, so more texts can only make it harder. P5 is computed for every
  text under C2091's rule (in B's line skeleton) and reported, and the scope sentence states which panel texts belong
  to the open part.

## 2. Corpus (to be frozen at `phase821-freeze`)
**Inclusion rules** (from metadata and counts only; SCOPING §9):
- the manuscript's own lines;
- line-end splits recoverable, at a rate of at most 0.03 per line;
- abbreviations unexpanded or expansion-marked;
- hand-corrected transcription;
- word division not stated as editorial;
- at least 1,500 analysable tokens after the §3 filters;
- one witness per work;
- at most 3 texts per language (MHG and ENHG count as German; Middle Low German is separate) or per hand cluster
  (texts sharing a codex or pooling writers).

**Decisive panel, v1:** 23 texts, 10 languages. Sources and licences are in MANIFEST §(a) and §(d).

| # | Text | Language | Date | Layout class | Source |
|---|---|---|---|---|---|
| 1 | Wittenwiler, *Der Ring* (BSB cgm 9300) | German | c. 1410–20 | L (verse) | ReF F069 |
| 2 | *Runtingerbuch* (Regensburg StadtA Histor. II,1), Matthäus Runtinger's entries | German | 1383–1407 | E (entries) | ReF F002 |
| 3 | *Märterbuch* (Klosterneuburg Cod. 713) | German | 14th–15th c. | L (verse) | ReF (alternate) |
| 4 | *Hartebok* (Hamburg SUB Cod. in scrin. 102c) | Middle Low German | 1476 | L (paired verses) | ReN |
| 5 | *Spieghel der leyen* (Münster Diözesanbibl. G4 57) | Middle Low German | 1444 | R (run-on) | ReN |
| 6 | Letters of Hildebrand Veckinchusen (Tallinn StadtA Bh 81) | Middle Low German | 1413–23 | R | ReN |
| 7 | López de Ayala, *Rimado de palacio* (BNE 4055) | Castilian | c. 1426–50 | L | HSMS RIM |
| 8 | *Libro de Alexandre* (BNE VITR/5/10) | Castilian | 14th c. | L | HSMS ALX |
| 9 | *Cancionero de Baena* (BnF esp. 37) | Castilian | c. 1445–50 | L (rubrics excluded) | HSMS BAE |
| 10 | Petrarch, *RVF* (Vat. lat. 3195) | Italian | 1366–74 | L (1–2 verses per line) | Petrarchive |
| 11 | Dante (BnF ita. 79) | Italian | 14th c. | L | MANIFEST (d) |
| 12 | Boccaccio, *Teseida* (BnF ita. 583) | Italian | 14th–15th c. | L | MANIFEST (d) |
| 13 | *Havelok* (Bodl. Laud Misc 108) | Middle English | c. 1300–25 | L | LAEME |
| 14 | *Blauwe Schuit* manuscript (KB 75 H 57) | Middle Dutch | c. 1442 | L | MVN |
| 15 | Vanden Stock (KBR II 116) | Middle Dutch | 15th c. | per MANIFEST (d) | MVN |
| 16 | Serrure manuscript (KBR II 144), Dutch, main hand only | Middle Dutch | c. 1555 | mixed (L/R per line) | MVN |
| 17 | Seneca, *Medea* (BnF lat. 6395) | Latin | 14th c. | L | CREMMA Medii Aevi |
| 18 | Ovid, *Metamorphoses* I (BnF Arsenal 1046) | Latin | 15th c. | L | HTRomance |
| 19 | Saint-Gelais, *Eneydes* (Penn Codex 909) | French | c. 1505–10 | L | MANIFEST (d) |
| 20 | *Erec et Enide* (BnF fr. 1376) | French | 1285–1315 | L | MANIFEST (d) |
| 21 | *Otinel* (Bodmer 168), verse-initial letter rejoined | French | 13th c. | L | MANIFEST (d) |
| 22 | Mishnah, Kaufmann A 50 | Hebrew | 11th–13th c. | R (fillers) | Digital Mishnah |
| 23 | Gospels, ÖNB Cod. Syr. 1 | Syriac | 1545 | R | Syriac HTR Winter School |

- **Descriptive (never decisive):**
  - RASAM Arabic BULAC ARA.1977, 609 and 417 (word spaces are the transcribers' segmentation; Q3);
  - high-split texts: Iatromathematisches Hausbuch, *Ayenbite*, Heber-Serrure, Hattem counts as recorded;
  - CATMuS Latin prose;
  - extra witnesses;
  - Aberdeen;
  - the Gaskell–Bowern gibberish;
  - Currier A.
- **Replacement rule** (applied before the freeze, from counts only). A text that fails an inclusion rule at build is
  replaced by the next verified alternate in the same language (MANIFEST alternates), or dropped. If fewer than 20 texts
  or fewer than 6 languages remain, the feasibility gate fails and the phase stops: C132 is rescoped (§8).
- **Optional additions before the freeze, if the user obtains them:** Menota (Old Norse) and MEG-C (Middle English
  medical, herbal and cookery samples). Each is admitted under the same rules.
- **Build.**
  - One build script per source writes a common JSON: text id; pages, each with ordered lines; each line with ordered
    tokens; unit boundaries; flags for unit-first, unit-last, interrupted and unreadable-edge lines.
  - `CORPUS_SPEC.md` gives each source's parsing rules: which layer is used; abbreviation, filler, punctuation and
    numeral handling; how units are taken from markup; which lines are excluded (rubrics, headings, marginalia,
    catchwords, running heads, other hands).
  - It is written before the freeze and checked in the confirmation pass.
  - The build reports counts only. SHA-256 hashes of every source file and every built JSON are committed at the freeze.

## 3. Lines and tokens analysed (identical rules for B and NL)
- **Lines are dropped if:**
  - L < 5 tokens;
  - the line is the first or last line of a structural unit: B paragraph; NL paragraph, stanza, poem, letter, entry
    block or chapter as marked;
  - the line is interrupted by a drawing, initial, gap or `<->` (B);
  - its first or last token is unreadable or uncertain (B: unreadable tokens; NL: `<unclear>`/`<gap>`);
  - it is a label, rubric, heading, marginal note, catchword or running head.
- **Analysable tokens** are all tokens of retained lines.
- **B track, decisive:**
  - ZL Currier B paragraph text, P placement, uncertain spaces (`,`) merged;
  - loader `core782.load_b` (PHASE_782), reused unchanged;
  - pages are folio sides in transcript order.
- **B track, descriptive:** H (`scripts/voynich.py`; `line_key`, `line_seq`).

## 4. Statistic: G_edge
For one text, and one sample of it (§4.4):

### 4.1 Targets
For each retained line of length L and each token position k, y_init = 1 if k = 1, and y_fin = 1 if k = L.

### 4.2 Features (unchanged by any one-to-one word map)
- The identity of every type in the identity vocabulary V_X: the most frequent types, in descending whole-text
  frequency, until they cover X = 0.60 of the text's analysable tokens (ties broken by type string).
- Every other type is pooled into a whole-text frequency band: 1, 2–4, or 5 or more.
- Frequencies are counted over the whole text's analysable tokens, ignoring position.

### 4.3 Model and gain
- **Model:** logit P(y = 1 | type, L) = logit(1/L) + β_f(type), where f is the feature (an identity or a band). The
  prior is β ~ N(0, 1) on the logit scale (MAP, ridge). Fitted by Newton's method to a gradient norm below 1e-8, or at
  most 50 iterations, with the iteration count logged.
- **Held-out gain** for the scored tokens:
  g = mean over tokens of [log2 P_model(y) − log2 P_base(y)], with P_base(y = 1) = 1/L.
- **Halves.** Pages in document order are assigned alternately to halves A and B. The model fits on A and scores B,
  then fits on B and scores A, and g is the token-weighted mean of the two. A text with fewer than 10 pages uses
  consecutive 20-line blocks as pages.
- **Null.** Tokens are permuted within every retained line of the same sample (both halves, so words and L are kept),
  and the model is refitted and rescored to give g_null.
- **Excess:** e = g − g_null, computed separately for the initial and the final target.
- **Decisive statistic:** G_edge = e_init + e_fin, in bits per token. e_init and e_fin are reported, descriptive.

### 4.4 Matched size and replicates
- **N** is fixed by rule after the build and before any statistic:
  - N = the largest multiple of 100 not exceeding the smallest analysable-token count among the decisive texts, with
    1,500 ≤ N ≤ 6,000;
  - N is raised under the §6 C3 power rule if needed.
- **One replicate**, for each text and for B:
  1. Choose a random contiguous run of pages holding at least N analysable tokens. A text with fewer tokens than that
     is used whole.
  2. Split its pages into halves (§4.3).
  3. Resample pages with replacement within each half (page-block bootstrap), up to N/2 analysable tokens per half,
     truncating the last page's lines.
  4. Compute G_edge with one null permutation.
- **R = 400 replicates** per text, with fixed seeds (text id, replicate). The text's point is the median of its replicates,
  and its interval is the 2.5–97.5 percentile range.
- **B uses the same procedure.** B's windows span sections; that variation is part of B's interval.

## 5. Decision rule (fixed now)
- **(a) Non-overlap.** B's 2.5th percentile is above the 97.5th percentile of every decisive NL text.
- **(b) Prediction bound.**
  - Model: the NL points y_ij (text j, language i) follow y = μ + a_i + e_ij, with a_i ~ N(0, τ²) and
    e_ij ~ N(0, σ² + s_ij²). Here s_ij² is the plain variance of text ij's 400 replicates.
  - Estimation: REML.
  - Bound: the 99% upper prediction bound for a new text in a new language,
    μ̂ + t(0.99, I − 1) · sqrt(τ̂² + σ̂² + Var(μ̂)), where I is the number of languages.
  - Scale: log y if every NL point is above 0, otherwise y.
  - B's 2.5th percentile must be above this bound.
- **OUTSIDE:** (a) and (b) both hold.
- **OUTSIDE FOR CLASSES:** (a) fails, but holds against every text of one or more layout classes (L line-unit,
  E entry, R run-on, mixed counted with R). The exclusion is re-established for those classes only; the failing
  class is named as open; (b) is reported.
- **INSIDE:** B's 97.5th percentile is below the point of at least one decisive NL text.
- **UNRESOLVED:** any other case.
- **Blocking.** A single decisive NL text that passes its C1 gate blocks OUTSIDE for its class. No text is removed
  after values are seen except by failing C1, a rule computed on its null alone. Every computed text is reported.

## 6. Calibration (after the freeze; NL and controls only; B is not placed)
- **C1, null centring (a code check, per text).** A permuted copy of the text replaces the real one. Its G_edge
  (R = 100) must have a 95% interval covering 0. A failing text is removed from the decisive panel; the removal is
  reported and the feasibility gate is re-checked.
- **C2, invariance (a code check).** On three texts, a random one-to-one word map leaves G_edge identical to 1e-12 for
  every replicate.
- **C3, positional-code sweep (sensitivity, and the N rule).**
  - Plants: on each decisive text, every type w gets one fixed line-initial variant w^I and one fixed line-final variant
    w^F (new types). Each line-initial (or line-final) token is replaced by its variant with probability
    p ∈ {0.05, 0.1, 0.2, 0.4, 1.0}.
  - Detection: the planted text's G_edge exceeds the unplanted text's 97.5th percentile. R = 100 per p.
  - Reported: detection rate against p per text, and p80, the smallest p detected in at least 80% of replicates.
  - Code check: p = 1.0 must be detected in every text.
  - **N rule:** if p = 0.4 is detected in fewer than 80% of decisive texts at N, N is raised in steps of 500 until it
    is. Texts below the new N move to descriptive, and the feasibility gate is re-checked.
  - B-matched strength, for the power statement only: p_B = (0.164 − 0.023)/(1 − 0.023) ≈ 0.14, from C1417's articulated
    starts.
- **C4, floor check (a gate).** The median G_edge of the class-L decisive texts must exceed the median of the class-R/E
  decisive texts. If it does not, the statistic is not measuring line organisation: the phase stops before B and the
  design is revisited.
- **Feasibility gate:** at least 20 decisive texts and 6 languages after C1 and C3.
- **NL results are recorded at calibration.** Once seen, nothing in §4–§5 changes; any change after the freeze is a
  declared deviation, and calibration is re-run.

## 7. Run (after `phase821-lock`)
- B (ZL) is placed once by §4–§5.
- **Descriptive, after the call:**
  - B on H;
  - e_init and e_fin;
  - B per section;
  - Currier A;
  - the descriptive texts;
  - variants on the NL side: fillers dropped, case-folded and merged forms, high-split texts with each split word
    assigned to its starting line, and a greedy no-split re-wrap of high-split prose at fixed width (with and without
    abbreviating line-final words);
  - P5 per text;
  - the PHASE_782 first-unit statistic on the same lines;
  - the in-period-only (14th–15th c.) ordering.
  None of these changes the call.

## 8. Outcomes and registry consequences (pre-written)
- **OUTSIDE:**
  - A new Tier-2 measurement row: "Currier B's word-level line-edge predictability (G_edge) exceeds every one of [n]
    natural-language manuscript texts in [I] languages written without line-end word splits, and a 99% prediction
    bound for a new language."
  - C132 is annotated: R_NL is excluded for NL with a fixed spelling and the line conventions of the panel; layouts,
    languages and periods are named; the flag is closed.
  - The scope states that the exclusion does not reach NL with position-dependent spelling (a code class) or writing
    traditions outside the panel. Latin is represented by verse only.
- **OUTSIDE FOR CLASSES:** as OUTSIDE, for the named classes; the blocking class is named as open.
- **INSIDE or UNRESOLVED, or the feasibility gate fails:**
  - C132 is restated to the union of C2091 and C2114; its unscoped part moves to Tier 3; the open part is named.
  - A measurement row records B's placement (INSIDE or UNRESOLVED).
  - This is not evidence for natural language.
- **In every outcome:** Tier 0 is unchanged, and no reading of what B encodes is licensed.

## 9. Compute and coordination
- Single process, Idle priority, under 4 GB.
- Estimated cost: tens of thousands of small ridge-logistic fits. The calibration C3 sweep is the largest part, about
  30–60 minutes.
- Announced to the coordinator if it runs over 15 minutes. Nothing runs during a coordinator hold.
