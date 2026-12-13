# Frozen Conclusion (Tier 0)

**Status:** FROZEN (restated 2026-09-28 and 2026-12-07 by human sign-off) | **Tier:** 0 | **Scope:** Currier B only

---

## The Core Finding (Tier 0, measurement)

> **Currier B is organised by line: word forms depend on position in the line, a word's final glyph constrains the next
> word's first glyph, and consecutive lines avoid beginning with the same glyph. Currier B is not reproduced by
> copy-and-modify generation or by the Naibbe cipher as published.**

Basis, all Tier-2 measurements: C357 (line regularity) and C956 with PHASE_757 (word forms by line zone); C1212, C1563
with PHASE_761 (boundary coupling, robust to spacing uncertainty and replicated on the ZL transcription); C2101–C2103
(consecutive lines avoid the same first glyph unit, with line position held fixed; both Currier languages); C2077,
C2080 (generators excluded; neither rests on the 49 classes, PHASE_802 B0, though the 49-class Markov chain serves as a control generator in C2077's copy-specificity argument). No registry row carries Tier 0 since
2026-12-07: the sentence is the Tier-0 statement, and its basis rows are measurements.

## Working interpretation (Tier 3)

> *The grammar is read as procedural notation — a family of programs for a process.*

No current measurement distinguishes this reading from other constrained notations; excluding rival generators
(C2077, C2080) is not evidence for it. Until 2026-09-28 the Tier-0 sentence was "a family of closed-loop,
kernel-centric control programs designed to maintain a system within a narrow viability regime". Its specific supports
were found flawed or withdrawn, not refuted by a discriminating test, and are no longer part of the working reading
(reworded 2026-09-28, human-delegated):
- **"Kernel-centric"** (withdrawn: C089 k, h, e superseded by C2082; C085 primitives and C103–C105 roles demoted to
  Tier 3): the only documented evidence — an adversarial-audit
  surrogate test — is uninformative. Its pass criterion does not depend on the data (the real corpus fails it too: k ranks
  7th), its first-order Markov null reproduces the bigram counts its "centrality" is computed from (centrality ≈
  frequency), and it counts EVA letters, where "h" is half the bench glyph (PHASE_754). The glyph-level re-test (PHASE_763, C2082) came back MIXED. k shows no routing beyond matched control glyphs. The cross-token pass is carried by e and bench (and equally by the non-kernel d), and it disappears once the word's two-glyph ending is known: it is word-ending routing, not a kernel. Within-token centrality was inconclusive. C089 is superseded by C2082.
- **"Closed-loop"** (C171): all four remaining legs are withdrawn — monitoring (the 38% LINK figure does not reproduce;
  LINK is a morphological artifact, C609, C1174), intervention by kernel operators (above), hazard avoidance (C783 demoted, C2060,
  C2063, C2081) and convergence (no sequential convergence at any scale; MONOSTATE is the most common mode; the completion
  gradient is a section confound — C1401–C1403). Three live results cut against a cycling reading: no cyclic eigenmode
  (C2067), no sequential convergence (C1402), complete paragraph resets (C1834, C1785).
- **What remains of the kernel idea as measurement:** qo-prefixed tokens are rich in the gallows k and ok-prefixed tokens in
  e, and qo tokens alternate with ch/sh tokens beyond line composition (C1313, C549, C2056) — a family preference, not a
  control core. PHASE_763 adds that a token's two-glyph ending predicts the next token's class beyond the
  last-glyph → first-glyph coupling (C2082).

### History
- Until 2026-09-27: "…encodes a family of closed-loop, kernel-centric control programs designed to maintain a system within
  a narrow viability regime, governed by a single shared grammar."
- 2026-09-28 (morning): "designed to maintain a system within a narrow viability regime" struck (forbidden transitions and
  hazard classes withdrawn).
- 2026-09-28: restated after the pillar re-check (expert-advisor and lean-expert reviews agreed; human sign-off): "Currier B
  is written in a single, compact token grammar: 49 classes covering 69.5% of its tokens, organised by line with
  positional zones and word-boundary glyph coupling, and applied in folio units that share the grammar while carrying
  their own vocabulary. This structure is not reproduced by copy-and-modify generation or by the Naibbe cipher as
  published."
- 2026-12-07 (v7.49): restated as above (human sign-off), after PHASE_802 and PHASE_803.
  - **Class clause dropped.** The 49 classes are a Ward clustering of the manuscript's 480 most frequent words on
    hand-coded features, k = 49 is the upper bound of the search loop, and 69.5% coverage is what a text's 480 most
    frequent words ordinarily cover (B 0.717 on its own top 480; 25 real works median 0.790). C121 and C124 moved to
    Tier 2 as a defined partition and a coverage measurement.
  - **"Share these rules" dropped.** Routing weights are set by section (C1029, C1721), and zone exclusivity falls to
    30–55% within sections (C1042).
  - **"Carrying their own vocabulary" dropped.** Folio-private vocabulary lies within the range of the tested real
    texts (PHASE_802 B4, exploratory, word level). C531 and C1790 stay Tier-2 measurements; C1790 (no duplicate
    lines or paragraphs) is not compared with real texts.
  - **Added:** consecutive lines avoid beginning with the same glyph (C2101–C2103).
  - **Subject named:** "Currier B is not reproduced", not "this structure".
  - **Left out (human decision):** "and in the paragraph" (p and f on paragraph first lines, C1788). The p/f first-line clustering (C1788) runs through the first line, not only its opening word (PHASE_803 Part B, post hoc); about a quarter of the first-line rare-word excess is UNRESOLVED (PHASE_803 Part D); whether the way paragraphs are delimited (the transcript's par_initial marks; 81.5% gallows-initial, C864) contributes is not tested.

---

## Key Metrics

| Metric | Value | Note |
|--------|-------|------|
| Boundary glyph coupling | 0.228 bits (H), 0.243 (ZL); 0.215 at definite spaces | C1212, C1563; PHASE_761 |
| Positional zone dependence | 0.172 bits beyond shuffle | C956; PHASE_757 |
| Same first glyph on consecutive lines | 0.65 of chance in B (z −6.9); 0.39 in A (z −9.3) | C2101; 0.67 / 0.39 with line position held fixed (C2103) |
| Folios | 83 | |
| Class map (not Tier 0) | 49 classes over the manuscript's 480 most frequent words | a defined partition, k = loop bound (C121, Tier 2 since v7.49) |
| Coverage by those 480 words (not Tier 0) | 69.5% of B tokens | ordinary for a text of this size; HT/UN is the rest by definition (C124, C566, C740) |
| Forbidden transitions | none beyond known effects (layer withdrawn) | C783 (demoted), C2060, C2063, C2081 |
| LINK density | 13.2% | `ol` morphology; a morphological artifact, not a functional layer (C609, C1174) |

---

## Scope Limitation

**This conclusion applies to Currier B only.**

- Currier B = 61.9% of tokens, 83 folios
- Currier A (30.5%) is a different system (categorical registry)
- AZC (7.7%) is a hybrid (diagram annotation)

See [model_boundary.md](model_boundary.md) for complete scope.

---

## What It Rests On

1. **Line organisation:** line regularity (C357); word forms depend on line zone (C956; PHASE_757).
2. **Word-boundary coupling:** a word's last glyph predicts the next word's first glyph (C1212/C1563; PHASE_761).
3. **Line-start avoidance:** consecutive lines of a paragraph begin with the same glyph unit less often than chance,
   with line position held fixed (C2101–C2103).
4. **External generators excluded:** copy-and-modify (C2077); the Naibbe cipher as published (C2080).
Withdrawn from this list on 2026-12-07: grammar closure and coverage (C121, C124: a defined partition with k at the
loop bound, and coverage by construction of a frequency cut; PHASE_802) and folio units with their own vocabulary
(C531: folio-private vocabulary within the range of the tested real texts, PHASE_802 B4, exploratory; C1790: no duplicate lines or paragraphs, not compared with real texts; both stay Tier 2). Withdrawn on 2026-09-28: forbidden topology (C783, C2081), kernel dominance (C089, flawed test),
convergence as dynamics (C1401–C1403 — the 57.8% STATE-C figure stays as a measurement, C074 at Tier 2).

---

## What This Is NOT

- **NOT a translation** — no token has a demonstrated equivalent in any language. (C171, demoted to Tier 3: nothing has
  been recovered from internal structure alone; recovery needs an external channel — see `SYSTEM/RESEARCH_AGENDA.md`.)
- **NOT natural language written one token per word** (C132; the old "0.19% reference rate" is tainted and not relied
  on). C2015 (demoted to Tier 3 in v7.50) was removed from this basis: unequal fit of the comparison estimators
  (PHASE_810). C2022 (demoted to Tier 3 in v7.51) was removed: its ByT5 evidence is void and its replacement test made no call
  (PHASE_819). C132 now carries the exclusion alone and is under an open review flag: no independent measurement is
  stated for it (STATUS_BRIEF §4).
- **NOT a cipher of the classes tested** (token ≈ word codes; atom-level polyalphabetic C1976; three published decipherments
  C2017; the Naibbe verbose homophonic cipher as published, C2080). Other sub-lexical designs remain untested. Excluding a
  rival is not evidence for the working interpretation.
- **NOT illustration-dependent at the grammar level** — swap invariance p = 1.0 (C138/C140, grammar scope).

See [falsifications.md](falsifications.md) for the rejection list.

---

## Purpose Class (Tier 3)

"Continuous closed-loop process control" was once the best-supported purpose class among those tested (C171, demoted
to Tier 3). Only 2 of its 12 eliminations were discriminating tests (NEGATIVE_AUDIT), and its four structural legs are
withdrawn (above). The purpose of the text is an open question; see `SYSTEM/RESEARCH_AGENDA.md`.

---

## Navigation

↑ [../CLAUDE_INDEX.md](../CLAUDE_INDEX.md) | [model_boundary.md](model_boundary.md) →
