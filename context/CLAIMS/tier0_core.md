# Tier 0 Core Constraints

**Scope:** Frozen facts proven by internal structural analysis
**Status:** FROZEN - Do not reopen

> **Note (v7.49, 2026-12-07, human sign-off).** No row now carries Tier 0. The Tier-0 sentence (CORE/frozen_conclusion.md) was restated and rests on Tier-2 measurements (C357, C956, C1212, C1563, C2101–C2103, C2077, C2080). C121 and C124 left Tier 0 for Tier 2 (a defined partition and a coverage measurement; PHASE_802). The other entries below were restated or demoted on 2026-09-28.

---

## C074 - Dominant Convergence
→ See [C074_dominant_convergence.md](C074_dominant_convergence.md)

---

## C079 - Only STATE-C Essential
**Tier:** 3 | **Status:** RESTATED 2026-09-28
System can reach completion only through STATE-C pathway.
**Source:** Phase 13-14

---

## C084 - System Targets MONOSTATE
**Tier:** 3 | **Status:** RESTATED 2026-09-28
Grammar architecture targets single stable state (STATE-C). 42.2% non-STATE-C endings are incomplete runs, not alternative endpoints.
**Source:** Phase 13-14, SEL-F revision

---

## C109 - 5 Hazard Failure Classes
→ See [C109_hazard_classes.md](C109_hazard_classes.md)

---

## C115 - 0 Non-Executable Tokens
**Tier:** 3 | **Status:** RESTATED 2026-09-28
Every token in Currier B corpus maps to exactly one instruction class. Zero tokens require special handling or fall outside grammar.
**Source:** Phase 19

---

## C119 - 0 Translation-Eligible Zones
**Tier:** 2 | **Status:** RESTATED 2026-09-28
No region of the manuscript contains natural language or cipher text eligible for translation. PURE_OPERATIONAL throughout.
**[Scope 2026-09-28 (PHASE_757): verbose homophonic substitution — the Naibbe cipher as published (Greshko 2025; both code versions; Latin recipe, Latin pharmacy, Italian and Latin prose plaintexts; two layouts; two spacing and two noise settings) — tested and EXCLUDED as a generator of Currier B (C2080). This is a tested-and-excluded rival, not evidence for this constraint's positive reading; other verbose/homophonic designs remain untested]**
**Source:** Phase 19

---

## C120 - PURE_OPERATIONAL Verdict
**Tier:** 3 | **Status:** RESTATED 2026-09-28
Final classification: The Currier B text is an operational control notation, not language, cipher, or symbolic text.
**[Scope 2026-09-28 (PHASE_757): verbose homophonic substitution — the Naibbe cipher as published (Greshko 2025; both code versions; Latin recipe, Latin pharmacy, Italian and Latin prose plaintexts; two layouts; two spacing and two noise settings) — tested and EXCLUDED as a generator of Currier B (C2080). This is a tested-and-excluded rival, not evidence for this constraint's positive reading; other verbose/homophonic designs remain untested]**
**Source:** Phase 19

---

## C121 - 49 Instruction Classes
→ See [C121_49_instruction_classes.md](C121_49_instruction_classes.md)

---

## C124 - 100% Grammar Coverage
→ See [C124_grammar_coverage.md](C124_grammar_coverage.md)

---

## ~~C131~~ - [RETRACTED 2026-05-19]
**Tier:** 1 (RETRACTED) | **Status:** FALSIFIED via discriminating control
Originally claimed: "Token role consistency is 23.8%, inconsistent with linguistic encoding."
**Audit:** Value does not reproduce on H-only-filtered current data (re-run = 12.2%, pre-v2.42 transcriber filter bug). Observed value sits at within-line shuffle null mean (z=+0.69, effect size +0.3pp). Threshold ">80% = DSL signal" was theoretical, never calibrated. Note: C131 was inconsistently listed here as Tier 0 but was Tier 2 in INDEX.md; the inconsistency is itself an audit finding. Language-hypothesis falsification is independently supported by C130 (reference rate 0.19% vs 5% threshold; since found tainted, not relied on), C132 (pre-registered closure; demoted to Tier 3 in v7.52, PHASE_821), C173, substrate quintet (C2015/C2022/C2032; C2015 demoted to Tier 3 in v7.50, PHASE_810; C2022 restated and demoted to Tier 3 in v7.51, PHASE_819; C2032 rescoped as length-confounded, PHASE_755), and kernel architecture (C089/C503.c/C521; kernel reading withdrawn, C089 → C2082). [v7.52: historical list; none is a current independent basis — C132 is Tier 3 since v7.52.]
**See:** [INDEX.md C131 entry](INDEX.md), `phases/C131_AUDIT/`, memory `feedback_made_up_threshold_audit.md`.

---

## C171 - Closed-Loop Control Only
→ See [C171_closed_loop_only.md](C171_closed_loop_only.md)

---

## Navigation

← [INDEX.md](INDEX.md) | ↑ [../CLAUDE_INDEX.md](../CLAUDE_INDEX.md)
