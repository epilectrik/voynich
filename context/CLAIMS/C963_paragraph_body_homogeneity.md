# C963: Paragraph Body Homogeneity

**Tier:** 3 (was 2; demoted 2026-12-07, v7.49 — see INDEX.md row; human sign-off 2026-12-09, recorded v7.50: stays at Tier 3) | **Scope:** B | **Phase:** LINE_CONTROL_BLOCK_GRAMMAR, PARAGRAPH_STATE_COLLAPSE

> **Note (v7.49).** PHASE_797–799 (2026-12-07, v7.49): Tier 2 → 3, support not established (a named flaw). The registered scripts built paragraphs from lines sorted as text (40 of 174 real paragraphs in real order; PHASE_797), which biases toward the null. Re-run unchanged in numeric order (PHASE_798), script 08's verdict moves FAIL → PASS (3 of 7 features), led by the qo-prefix share (partial ρ −0.076 → −0.159, analytic p 6×10⁻⁹), but every flipped test is SEED-UNCERTAIN under the locked rule (α 0.00143, 1,000 shuffles); scripts 01 and 03 keep FAIL; scripts 02 and 04–07 were not re-run. Line length −0.333 (registered −0.229); line shortening stands. Separately, C2112 (a different statistic, which by its pre-registration bears on this row only as such) finds the terminal-suffix and qo shares falling with body position beyond length; its interior-only results are marginal.

## Statement

Body lines within paragraphs (lines 2+) are compositionally homogeneous. The only progression is line shortening (rho = -0.23). After controlling for line length, no role-composition features show significant progression. This extends to ALL diversity metrics: Shannon entropy (vocabulary, role, suffix, kernel), distinct counts (roles, classes, MIDDLEs, suffixes), and rate-normalized versions are all flat after line-length control.

## Evidence (Original — LINE_CONTROL_BLOCK_GRAMMAR)

- 174 paragraphs with 5+ lines, 1,324 body lines analyzed
- Line length vs position: rho = -0.229, shuffle p = 0.001 (significant, Bonferroni-corrected)
- EN fraction: raw rho = -0.023 (p = 0.350); length-controlled rho ~ 0 (collapsed)
- FL fraction: raw rho = -0.050 (p = 0.068); length-controlled ~ 0
- CC fraction: raw rho = -0.049 (p = 0.076); length-controlled ~ 0
- qo_prefix fraction: raw rho = -0.051 (p = 0.046); length-controlled rho = -0.076 (p = 0.004, fails Bonferroni)
- Only 1/7 features survived Bonferroni correction (needed 3+ for PASS)

## Evidence (Extended — PARAGRAPH_STATE_COLLAPSE)

7 independent tests, all FAIL for diversity collapse:

| Test | Raw rho | Partial rho (length-controlled) | Shuffle p (partial) |
|------|---------|--------------------------------|---------------------|
| Vocabulary entropy | -0.181 | -0.020 | 0.449 |
| Role entropy | -0.156 | +0.009 | 0.611 |
| Suffix entropy | -0.047 | -0.011 | 0.685 |
| n_unique_roles | -0.183 | +0.024 | 0.783 |
| n_unique_classes | -0.275 | -0.010 | 0.348 |
| n_unique_MIDDLEs | -0.281 | +0.027 | 0.833 |
| n_unique_suffixes | -0.181 | -0.026 | 0.210 |

Critical confound: line length correlates with MIDDLE entropy at rho = +0.75. All raw diversity declines are mechanical artifacts of C677 line shortening.

Rate-normalized versions (metric/n_tokens) also show no significant trends.

AX subgroup fractions (INIT/MEDIAL/FINAL) are flat. HT rate is flat (confirming C842 within body).

## Interpretation

Paragraphs shrink toward their ends (C677) but do not change compositional character. Each body line is a structurally equivalent control block — the practitioner writes shorter instructions as the paragraph progresses, but uses the same operational vocabulary throughout. This reinforces C845 (paragraph self-containment).

The "quiet and rigid" appearance of late paragraphs is an optical illusion of line shortening: fewer tokens per line means fewer distinct types per line, but the *rate* (types/token) is unchanged. The effective instruction set does NOT shrink.

## Provenance

- `phases/LINE_CONTROL_BLOCK_GRAMMAR/scripts/08_paragraph_line_progression.py`
- `phases/PARAGRAPH_STATE_COLLAPSE/scripts/01_vocabulary_entropy_collapse.py`
- `phases/PARAGRAPH_STATE_COLLAPSE/scripts/02_role_entropy_collapse.py`
- `phases/PARAGRAPH_STATE_COLLAPSE/scripts/03_suffix_entropy_collapse.py`
- `phases/PARAGRAPH_STATE_COLLAPSE/scripts/04_effective_instruction_set.py`
- `phases/PARAGRAPH_STATE_COLLAPSE/scripts/05_ax_terminal_scaffold.py`
- `phases/PARAGRAPH_STATE_COLLAPSE/scripts/06_ht_ax_substitution.py`
- `phases/PARAGRAPH_STATE_COLLAPSE/scripts/07_kernel_diversity_collapse.py`
- Related: C677, C840, C842, C845, C932, C965
