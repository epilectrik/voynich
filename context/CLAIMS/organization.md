# Organizational Constraints (C153-C165, C323-C340, C353-C403)

**Scope:** Organizational structure, quire-level, line-level, program structure
**Status:** CLOSED

---

## Organizational Structure (C153-C165)

### C153 - Prefix/Suffix Axes Independent
**Tier:** 2 | **Status:** CLOSED
MI=0.075. Partial independence of morphological axes.
**Source:** Phase 20

### C154 - Extreme Local Continuity
**Tier:** 2 | **Status:** CLOSED
d=17.5 local continuity (vs random).
**Source:** Phase 20

### C155 - Piecewise-Sequential Geometry
**Tier:** 2 | **Status:** CLOSED
PC1 rho=-0.624. Manuscript follows piecewise order.
**Source:** Phase 20

### C156 - Sections Match Codicology
**Tier:** 2 | **Status:** CLOSED
Detected sections match physical quires (4.3x alignment).
**Source:** QLA

### C157 - Circulatory Reflux Compatible
**Tier:** 2 | **Status:** CLOSED
100% compatibility with circulatory reflux systems.
**Source:** Phase 16

### C161 - Folio Ordering = Risk Gradient
**Tier:** 2 | **Status:** CLOSED
rho=0.39 correlation between folio order and risk.
**Source:** OPS-6

### C164 - 86.7% Perfumery-Aligned Plants
**Tier:** 2 | **Status:** CLOSED
p<0.001 significance.
**Source:** PIAA

### C165 - No Program-Morphology Correlation
**Tier:** 2 | **Status:** CLOSED
Plant illustrations don't predict program type.
**Source:** PPC

---

## Terminal State Distribution (C323-C327)

### C323 - Terminal Distribution
**Tier:** 2 | **Status:** CLOSED
57.8% STATE-C, 38.6% transitional, 3.6% initial/reset.
**Source:** SEL-F

### C324 - Section-Dependent Terminals
**Tier:** 2 | **Status:** CLOSED
H/S ~50% STATE-C; B/C 70-100% STATE-C.
**Source:** SEL-F

### C325 - **[Registry cascade 2026-09-28 (v7.26): Tier 2 → 3. C1401: the folio-position rise collapses to zero within every section (section confound); 'completion' is the withdrawn convergence reading (C1402, C1403).]** Completion Gradient
**Tier:** 3 | **Status:** DEMOTED 2026-09-28 (registry cascade v7.26)
STATE-C increases with position (rho=+0.24). Later folios = higher completion.
**Source:** SEL-F

---

## Grammar Robustness (C328-C331)

### C328 - Noise Robustness
**Tier:** 2 | **Status:** CLOSED
10% token corruption = only 3.3% entropy increase. Graceful degradation.
**Source:** ROBUST

### C329 - Ablation Robustness
**Tier:** 2 | **Status:** CLOSED
Top 10 tokens (15% corpus) removal = 0.8% entropy change.
**Source:** ROBUST

### C330 - Cross-Validation Stable
**Tier:** 2 | **Status:** CLOSED
Leave-one-folio-out: max 0.25% entropy change.
**Source:** ROBUST

### C331 - 49-Class Minimality
**Tier:** 2 | **Status:** CLOSED
**[PHASE_802 (2026-12-07, v7.49): "confirmed" dropped; no natural class count, and 49 is the upper bound of the Phase 20A search loop (C121 as restated).]** Silhouette near zero for all k.
**Source:** ROBUST

---

## Kernel and LINK (C332-C334)

### C332 - Kernel Bigram Ordering
**Tier:** 2 | **Status:** CLOSED
h→k suppressed (0 observed). k→k, h→h enriched.
**Source:** KERNEL

### C333 - Kernel Trigram Dominance
**Tier:** 2 | **Status:** CLOSED
e→e→e = 97.2% of kernel trigrams. System dominated by 'e' state.
**Source:** KERNEL

### C334 - LINK Section Conditioning
**Tier:** 2 | **Status:** CLOSED
LINK varies by section (B=19.6%). NOT kernel-conditioned (z=0.05).
**Source:** LINK

---

## Cross-System Integration (C335-C340)

### C335 - 69.8% Vocabulary Integration
**Tier:** 2 | **Status:** CLOSED
69.8% of B tokens appear in A vocabulary.
**Source:** AB_INTEGRATION

### C336 - Hybrid A-Access Pattern
**Tier:** 2 | **Status:** CLOSED
Adjacent B folios share more A-vocab (0.548 vs 0.404). Sequential + semantic.
**Source:** AB_INTEGRATION

### C337 - Mixed-Marker Dominance
**Tier:** 2 | **Status:** CLOSED
89.2% of A lines contain 2+ marker classes.
**Source:** MIXED

### C338 - Marker Independence
**Tier:** 2 | **Status:** CLOSED
All marker pair ratios 0.9-1.0. Markers mix freely.
**Source:** MIXED

### C339 - E-Class Dominance
**Tier:** 2 | **Status:** CLOSED
36% of B tokens are e-class. Stability-dominated grammar.
**Source:** PHYS

### C340 - LINK-Escalation Complementarity
**Tier:** 2 | **Status:** CLOSED
LINK density 0.605x near escalation. Waiting and intervention segregated.
**Source:** PHYS

---

## Folio Gap Analysis (C353-C356)

### C353 - State Continuity Better Than Random
**Tier:** 2 | **Status:** CLOSED
d=-0.20 between adjacent folios. No extreme discontinuities.
**Source:** FG

### C354 - HT Orientation Intact
**Tier:** 2 | **Status:** CLOSED
EARLY-phase HT prefixes 2.69x enriched at folio starts.
**Source:** FG

### C355 - 75.9% Known Prefixes at Folio Start
**Tier:** 2 | **Status:** CLOSED
No structurally anomalous folio starts.
**Source:** FG

### C356 - Section Symmetry Preserved
**Tier:** 2 | **Status:** CLOSED
Max variance asymmetry 0.0027. No truncation signal.
**Source:** FG

---

## Line-Level Architecture (C357-C360)

### C357 - Lines Deliberately Chunked
→ See [C357_lines_chunked.md](C357_lines_chunked.md)

### C358 - Boundary Tokens Identified
**Tier:** 2 | **Status:** CLOSED
daiin, saiin, sain line-initial (3-11x). am, oly, dy line-final (4-31x).
**Source:** LINE

### C359 - **[Registry cascade 2026-09-28 (v7.26): Tier 2 → 3. conflict with C805: both measure LINK at line boundaries with opposite signs; C359 (LINE phase) has no surviving script, an undocumented LINK set (9.3% mid-line rate, not the canonical 'ol' 13.2%, C609) and its own phase found LINK uniform by thirds (LINE-3), while C805 uses the canonical definition with a surviving script (first 17.2%, middle 12.4%).]** LINK Suppressed at Boundaries
**Tier:** 3 | **Status:** DEMOTED 2026-09-28 (registry cascade v7.26)
0.60x vs mid-line. Lines ≠ pause points.
**Source:** LINE

### C360 - Grammar Line-Invariant
**Tier:** 2 | **Status:** CLOSED
0 forbidden violations in 2,338 cross-line bigrams.
**Source:** LINE

---

## Quire-Level Organization (C367-C370)

### C367 - Section-Quire Alignment
**Tier:** 2 | **Status:** CLOSED
12/18 quires single-section. Mean homogeneity 0.923 (4.3x random).
**Source:** QLA

### C368 - Regime Clustering in Quires
**Tier:** 2 | **Status:** CLOSED
Within-quire same-regime 2.20x between-quire rate.
**Source:** QLA

### C369 - Quire Vocabulary Continuity
**Tier:** 2 | **Status:** CLOSED
Within-quire Jaccard 1.69x between-quire.
**Source:** QLA

### C370 - Quire Boundaries = Discontinuities
**Tier:** 2 | **Status:** CLOSED
1.67x vocabulary drop at boundaries. 41% section changes.
**Source:** QLA

---

## Program Archetypes (C403)

### C403 - Program Continuum
**Tier:** 2 | **Status:** CLOSED
83 programs form continuum (silhouette 0.14-0.19) with 5 archetypes: Conservative Waiting, Aggressive Intervention, Balanced Standard, FREQUENT_OPERATOR-Dominated, Energy-Intensive.
**Source:** PAS

---

---

## Imported Constraints

### C158 - Extended runs necessary (12.6% envelope gap)
**Tier:** 2 | **Status:** CLOSED
Extended runs necessary (12.6% envelope gap)
**Source:** v1.8-import

### C159 - Section boundaries organizational (F-ratio 0.37)
**Tier:** 2 | **Status:** CLOSED
Section boundaries organizational (F-ratio 0.37)
**Source:** v1.8-import

### C160 - Variants are discrete alternatives (43%)
**Tier:** 2 | **Status:** CLOSED
Variants are discrete alternatives (43%)
**Source:** v1.8-import

### C162 - Aggressive programs buffered (88% vs 49% null)
**Tier:** 2 | **Status:** CLOSED
Aggressive programs buffered (88% vs 49% null)
**Source:** v1.8-import

### C163 - 7 domains ruled incompatible
**Tier:** 2 | **Status:** CLOSED
7 domains ruled incompatible
**Source:** v1.8-import

### C173 - **[PHASE_778 (2026-10-02, C2096): table-and-grille generation tested: published configuration's partial fits excluded, extended and steelman families not excluded under the locked rule; untested: grilles with boundary or line-position rules.]** **[Scope 2026-09-28 (v7.26): 'EXHAUSTED' is retired closure language (strategic review §5). Natural language written one token per word: excluded by measurement only in the cases of C2091 and C2114 (C132, the general claim, Tier 3 since v7.52, PHASE_821; C2015 and C2022 Tier 3). Tested and excluded: token ≈ word codes, atom-level polyalphabetic ciphers and three published decipherments (C1976, C2017); the Naibbe verbose homophonic cipher as published (C2080). Plain syllable writing with one spelling per syllable excluded on unit inventory (C2085). Untested: syllables written with spelling variation, word-level codebooks, modified verbose ciphers, the Rugg grille (STATUS_BRIEF §4).]** ~~Linguistic hypothesis EXHAUSTED~~ Linguistic and cipher rivals: the tested classes (see the scope notes)
**Tier:** 2 | **Status:** CLOSED
Linguistic hypothesis EXHAUSTED
**[Scope 2026-09-28 (PHASE_757): verbose homophonic substitution — the Naibbe cipher as published (Greshko 2025; both code versions; Latin recipe, Latin pharmacy, Italian and Latin prose plaintexts; two layouts; two spacing and two noise settings) — tested and EXCLUDED as a generator of Currier B (C2080). This is a tested-and-excluded rival, not evidence for this constraint's positive reading; other verbose/homophonic designs remain untested]**
**Source:** v1.8-import

### C174 - Intra-role outcome divergence (CF-1=0.62, CF-2=0.34)
**Tier:** 2 | **Status:** CLOSED
Intra-role outcome divergence (CF-1=0.62, CF-2=0.34)
**Source:** v1.8-import

### C175 - 3 process classes survive (reflux, extraction, conditioning)
**Tier:** 2 | **Status:** CLOSED
3 process classes survive (reflux, extraction, conditioning)
**Source:** v1.8-import

### C176 - 5 product families survive
**Tier:** 2 | **Status:** CLOSED
5 product families survive
**Source:** v1.8-import

### C177 - Both extraction/conditioning survive; extraction favored
**Tier:** 2 | **Status:** CLOSED
Both extraction/conditioning survive; extraction favored
**Source:** v1.8-import

### C343 - A-AZC persistence independence: A-vocabulary tokens appear in 2.2x more AZC placements than AZC-only tokens (p < 0.0001); high-multiplicity A-tokens have 43% broader coverage (p = 0.001); A-registry assets persist independently of AZC legality windows; supports managed stewardship model (AAZ, Tier 2)
**Tier:** 2 | **Status:** CLOSED
A-AZC persistence independence: A-vocabulary tokens appear in 2.2x more AZC placements than AZC-only tokens (p < 0.0001); high-multiplicity A-tokens have 43% broader coverage (p = 0.001); A-registry assets persist independently of AZC legality windows; supports managed stewardship model (AAZ, Tier 2)
**Source:** v1.8-import


## Navigation

← [INDEX.md](INDEX.md) | ↑ [../CLAUDE_INDEX.md](../CLAUDE_INDEX.md)
