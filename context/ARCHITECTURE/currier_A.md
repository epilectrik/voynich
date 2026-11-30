# Currier A: Non-Sequential Categorical Registry

**Status:** CHARACTERIZATION COMPLETE | **Tier:** 2 | **Scope:** 30.5% of tokens, 114 folios

> **For full characterization:** See [currier_A_summary.md](currier_A_summary.md) for complete human-factors model and cognitive interface analysis.
>
> **Status note (v7.25, 2026-09-28):** `SYSTEM/STATUS_BRIEF.md` and the generated `CONSTRAINT_TABLE.txt` win on
> conflict. The "kernel dichotomy" and LINK figures below rest on constructs withdrawn in the September 2026 review
> (kernel: C089 superseded by C2082; LINK: C609, C1174) and are annotated where they occur. "Characterization
> complete" is retired closure language (Strategic review §5), not a status.

---

## Overview

Currier A is **DISJOINT** from B in grammar but **UNIFIED** in type system. It functions as a **human-facing complexity-frontier registry**—a structured collection of material discriminators organized for expert navigation without semantic content.

| Metric | Value (H-only) |
|--------|----------------|
| Token coverage | 30.5% (~11,400 tokens) |
| Folios | 114 |
| TTR | 0.137 (low = high repetition) |
| Tokens/line (median) | 7 |
| LINK density | 3.0% |
| Bigram reuse | 9.1% (clean, not 70.7% inflated) |

---

## Key Properties (Tier 2)

| Property | Evidence | Constraint |
|----------|----------|------------|
| LINE_ATOMIC | Median 3 tokens/line, MI=0 across lines | C233 [retracted v7.46] |
| POSITION_FREE | Zero JS divergence between positions | C234 [retracted v7.46] |
| CATEGORICAL TAGGING | 8+ mutually exclusive marker prefixes | C235 [retracted v7.46] |
| FLAT (not hierarchical) | Zero vocabulary overlap between markers | C236 [retracted v7.46] |
| DATABASE_LIKE | TTR=0.137, 70.7% bigram reuse (all-transcriber figure; H-only 9.1%, see metrics above) | C237 [retracted v7.46] |
| DESIGNED SEPARATION | 25/112,733 cross-transitions (0.0%) | C239 |
| SHARED TYPE SYSTEM | Same kernel dichotomy as B (C383 Tier 2; "kernel" reading superseded, C089 → C2082 — kernel contact counts EVA letters k/h/e) | C383 |

---

## 8 Marker Prefix Families

| Prefix | Function | Section Preference |
|--------|----------|-------------------|
| **ch** | Primary classifier | Balanced |
| **sh** | Sister to ch (equivalence class) | Section-conditioned |
| **ok** | Primary classifier | Balanced |
| **ot** | Sister to ok (equivalence class) | Section-conditioned |
| **da** | Infrastructure (record articulation) | Universal |
| **qo** | Bridging family | Moderate |
| **ol** | Bridging family | B-enriched |
| **ct** | Section H specialist (85.9%) | H-concentrated |

### Sister Pair Architecture (C407-410)

- **ch/sh**: Equivalence class (J=0.23), mutually exclusive, section-conditioned
- **ok/ot**: Equivalence class (J=0.24), mutually exclusive, section-conditioned
- Sister pairs AVOID direct sequence (0.6x suppression)
- Sister pairs SHARE predecessor contexts (336 shared)
- Choice is section-conditioned (quire level, not folio level)

---

## Compositional Morphology (Tier 2)

Marker tokens are **compositional, not atomic**:

```
marker_token = [ARTICULATOR] + PREFIX + [MIDDLE] + SUFFIX
```

| Component | Count | Role | Required? |
|-----------|-------|------|-----------|
| ARTICULATOR | ~9 forms | Optional refinement (yk-, yt-, kch-) | No |
| PREFIX | 8 | Primary classifier family | Yes |
| MIDDLE | 42 common | Modifier subcode | No |
| SUFFIX | 7 universal | Terminal variant code | Yes |

### Key Findings

- **897 observed combinations** of PREFIX × MIDDLE × SUFFIX (C268)
- **7 universal suffixes** across 6+ prefixes (C269)
- **28 middles are PREFIX-EXCLUSIVE** (C276)
- **Suffix is universal**, Middle is type-specific (C277-278)

This explains:
- Low TTR (0.137) — component reuse
- High bigram reuse (70.7%) — predictable combinations [70.7% is the inflated all-transcriber figure; H-only 9.1%]
- Learnability — small codebook, compositional rules

---

## Multiplicity Encoding - INVALIDATED

**Status:** INVALIDATED (2026-01-15)

The "64.1% block repetition" finding (C250-C262, C266) was an artifact of loading all transcribers instead of H (primary) only. With H-only data: **0% block repetition**.

The apparent `[BLOCK] × N` patterns were caused by interleaved readings from different transcribers being misinterpreted as intentional repetition.

| Constraint | Original Claim | Corrected Status |
|------------|----------------|------------------|
| C250 | 64.1% show repeating blocks | **INVALIDATED** (0% with H-only) |
| C251-C262 | Block properties | **INVALIDATED** (depend on C250) |
| C266 | Block vs non-block types | **INVALIDATED** (depend on C250) |

---

## Optional Articulator Layer (Tier 2)

~20% of Currier A tokens have **extended articulator forms** (yk-, yt-, kch-, ks-, ko-, yd-, ysh-, ych-).

| Test | Result |
|------|--------|
| Section exclusivity | PASS — MORE concentrated than core prefixes |
| Mutual exclusivity | FAIL — Co-occur with core prefixes (24.6%) |
| Identity necessity | FAIL — 100% removable without identity loss |
| Identity contribution | ZERO unique distinctions (C292) |

**Conclusion:** Articulators are an **optional refinement layer**—systematic but not discriminative.

---

## Structural Primitives

Two tokens serve as structural infrastructure across both A and B:

| Token | B Role | A Role | Enrichment |
|-------|--------|--------|------------|
| **daiin** | CORE_CONTROL (execution boundary) | Record articulation | A-enriched 1.55x |
| **ol** | CORE_CONTROL (pairs with daiin) | Marginal presence | B-enriched 0.21x |

- `daiin` = "portable articulator" (adapts to ANY context)
- `ol` = "execution anchor" (functional only in sequential grammar)

*[Role labels ("execution boundary", "execution anchor") are control-reading glosses (Tier 3). "ol" is the LINK marker, now read as a morphological component rather than a functional layer (C1174).]*

---

## Folio Organization (Tier 2)

| Property | Finding | Constraint |
|----------|---------|------------|
| Thematic coherence | NONE (within=between, p=0.997) | C345 |
| Sequential coherence | YES (adjacent 1.31x more similar) | C346 |

Folios are **physical containers**, not organizational units. Local clustering exists without folio-level structure.

---

## Section Distribution

| Section | % of A | Characteristics |
|---------|--------|-----------------|
| H | ~45% | Dense, mixed-marker, highest articulator use |
| P | ~25% | Balanced, moderate articulator |
| T | ~15% | Uniform, sparse, highest mean repetition |
| Other | ~15% | Various |

Sections have **distinct configurations** (C295):
- H = dense mixed entries
- P = balanced exclusive/mixed
- T = uniform sparse with high repetition

---

## A vs B: Key Differences

| Aspect | Currier A | Currier B |
|--------|-----------|-----------|
| Structure | Non-sequential | Sequential |
| Function | Registry/catalog | Executable programs (Tier-3 reading; measured: one grammar in folio units) |
| Grammar | No sequential grammar | 49-class grammar |
| LINK density | 3.0% | 6.6% (38% overall) — legacy figures, not reproducible; true B density 13.2% (C609) |
| TTR | 0.137 | 0.096 |
| Folio sharing | 114 folios | 83 folios |
| **Overlap** | **0 shared folios** | **0 shared folios** |

---

## Key Constraints

| # | Constraint |
|---|------------|
| 229 | A is DISJOINT |
| 233 | A = LINE_ATOMIC |
| 234 | A = POSITION_FREE |
| 240 | A = NON_SEQUENTIAL_CATEGORICAL_REGISTRY |
| 250 | ~~64.1% show repeating blocks~~ INVALIDATED |
| 267 | Tokens are COMPOSITIONAL |
| 383 | GLOBAL TYPE SYSTEM across A/B/AZC |

---

## Behavioral Classification (Tier 3)

The 8 PREFIX families map to **operational domains** based on B-grammar evidence:

| Domain | Prefixes | % of Classified | Structural Basis |
|--------|----------|-----------------|------------------|
| ENERGY_OPERATOR | ch, sh, qo | 59.4% | Dominates energy/escape roles in B ("escape" belongs to the withdrawn hazard/recovery framing, STATUS_BRIEF §3) |
| CORE_CONTROL | da, ol | 19.1% | Structural anchors |
| FREQUENT_OPERATOR | ok, ot | 15.1% | FREQUENT role in canonical grammar |
| REGISTRY_REFERENCE | ct | 6.4% | 0% B terminals; 7x A-enriched |

**Key finding:** Discrimination gradient—ENERGY domain has 8.7x more unique MIDDLEs than REGISTRY domain (564 vs 65).

See [CURRIER_A_BRIEFING.md](CURRIER_A_BRIEFING.md) for consolidated summary.
See [../SPECULATIVE/a_behavioral_classification.md](../SPECULATIVE/a_behavioral_classification.md) for detailed Tier-3 analysis.

---

## Navigation

← [currier_B.md](currier_B.md) | [currier_AZC.md](currier_AZC.md) →
