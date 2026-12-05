# PHASE_802 — Human-track / dark-pipeline frequency audit; provenance of the 480-type grammar and its 49 classes

**Status:** IN PROGRESS, phase record only. No registry change. C121 and C124 are Tier 0; any change to them needs
human sign-off. Bookkeeping not done.

**Why.** The human track (HT) and the dark pipeline were described as layers or channels. Before auditing their rows
against frequency-matched baselines, this phase checks how the HT population is defined. HT is defined by exclusion
from the 480-type grammar vocabulary (C740, C566), so it first reproduces how those 480 types and their 49 classes
were chosen.

## A0. Reproduction of Phase 20A (`scripts/a0_reproduce_phase20a.py`; `results/a0_phase20a_reproduction.json`)
Source: `phases/01-09_early_hypothesis/phase20_operational_normalization.py`, function
`phase20a_operator_equivalence`, output `results/phase20a_operator_equivalence.json`. The class map used today,
`phases/CLASS_COSURVIVAL_TEST/results/class_token_map.json` (read by `scripts/voynich.py`), is built from that output.

**The 480 grammar types are the 480 most frequent words of the whole manuscript.**
- Rule: `token_freq.most_common(480)`. The counts are over the H track, all languages and all placements
  (labels included), with words containing '*' or '?' left out. There is no Currier B filter.
- The rebuilt list equals the class map's 480 types exactly.
- Rank 480 and rank 481 both have frequency 11. The cut falls inside a tie, settled by the order of first
  appearance in the file.
- So HT/UN (C740: 4,421 types, 7,042 tokens in B) is by definition "every B word outside the manuscript's 480 most
  frequent words". C566's account ("too rare for cosurvival-based class assignment") names the right population,
  but the selection rule is a frequency cut, not a cosurvival test.

**The 49 classes are a Ward clustering of hand-coded features, and 49 is the end of the search range.**
- Features per token:
  - a constant 0.03 (the Phase 19A file it would have read is absent, and its loader falls back silently);
  - membership in hand lists: kernel {k, h, e}; hub {k, h, e, t, daiin, ch, ol}; bridge {chedy, shedy, o, aiin,
    ar, chol, or, al};
  - an "operator type" from the first two letters: qo 1.0; ch/sh 0.8; da/al/ar 0.6; ot/ok 0.4; ct/ol 0.2; else 0;
  - frequency rank;
  - word length (capped at 8 letters).
- Rebuilding these features and the Ward linkage reproduces the stored partition exactly: adjusted Rand index 1.0
  against the Phase 20A output and against the class map in use.
- The class count was chosen by maximizing between-cluster / within-cluster sum of squares over k in
  `range(5, 50)`.
  - Along a hierarchical tree the within sum of squares can only fall as k grows, so this ratio can only rise.
    It rises at every step from k = 5 to 479 (2.25 at 5, 29.08 at 49, 91 at 100, 4.5 million at 479).
  - The maximum is therefore always the last k tried. **49 is the upper bound of the loop, not a property of the
    text.** The stored score 29.08 matches.
- Transition behaviour is not among the features. C121's evidence lines "merge to 49 classes preserving transition
  structure" and "asymptotic: further merging loses structural information" do not describe this computation.
- The registry already holds two signs of this:
  - C331: "silhouette near zero for all k", i.e. no natural class count;
  - C411: 49 classes reduce to 29 at ≤ 1% transition-entropy cost per merge.

**What this does and does not touch.**
- C124 (100% coverage) holds by construction: the 49 classes partition the 480 types. The 69.5% figure is the share
  of B tokens whose word is among the manuscript's 480 most frequent words.
- Results that use the class map as a defined partition remain measurements on that partition. Examples: C2082
  (ending routing to the next token's class) and C2094 (class-pair dependence reduces to the boundary rules).
  - Because the classes are largely first-two-letter groups crossed with frequency and length, class-level
    statements are close to prefix-family statements.
  - That C2094 found class-pair dependence reducing to word-edge rules is consistent with this.
- The Tier-0 legs measured without the classes are not affected by this finding: line regularity and zones (C357;
  C956 is token-level), glyph-level boundary coupling (C1212, C1563), folio units (C531, C1790) and the rival
  exclusions (C2077, C2080). Whether each rival exclusion used any class-level statistic is not checked here.
- 391 of 1,909 live rows mention classes or class roles.

## Consequence for the HT / dark-pipeline audit
- Every "HT differs from the grammar in X" row is, by construction, a contrast between B words outside the
  manuscript's 480 most frequent and B words inside them.
- The dark pipeline (C1135, C1137) is a set of MIDDLEs shared with A that are rare in B. "100% HT/UN" (C1137)
  follows from the definition.
- The open question for each such row is whether its contrast exceeds what the same frequency cut produces in
  other texts and in generators. Not yet run.

## Files
- `scripts/a0_reproduce_phase20a.py`: the reproduction above.
- `results/a0_phase20a_reproduction.json`: its output.
