# Voynich Manuscript Analysis

This project uses a **progressive context system**.

---

## Git Remotes

This project pushes to two remotes:

| Remote | URL | Branch |
|--------|-----|--------|
| `origin` | `https://gitea.opentesla.org/epilectrik/voynich.git` | `master` |
| `github` | `https://github.com/epilectrik/voynich.git` | `main` |

**Push workflow:** Always push to both. Gitea uses `master`, GitHub uses `main`.

```bash
git push origin master && git push github master:main
```

> **Note:** GitHub also has a stale `master` branch from an early accidental push. Do not update it — it preserves original timestamps. All new work goes to `main`.

---

## START HERE

**Primary Entry Point:** [context/CLAUDE_INDEX.md](context/CLAUDE_INDEX.md)

**Current status in one page:** [context/SYSTEM/STATUS_BRIEF.md](context/SYSTEM/STATUS_BRIEF.md) — what stands, what is withdrawn and why, how to annotate stale citations. Read it before relying on any document written before the September 2026 review; where they conflict, the brief and the generated `CONSTRAINT_TABLE.txt` win.

**Open questions and next tests:** [context/SYSTEM/RESEARCH_AGENDA.md](context/SYSTEM/RESEARCH_AGENDA.md)

---

## SCRIPT CONSTRUCTION GUIDELINES

> **All agents writing Python scripts MUST follow these rules.**

### Script Placement Rule

| Directory | What goes here |
|-----------|----------------|
| `scripts/` | **Permanent reusable tools only** — libraries, renderers, annotation tools, dictionary builders |
| `phases/PHASE_NAME/scripts/` | Phase-specific analysis scripts (one-off, tied to a research question) |
| `archive/scripts/` | Retired or obsolete scripts |

**Never put throwaway, test, or phase-specific scripts in `scripts/`.** If a script answers a specific research question or runs once to produce a result, it belongs in its phase directory.

### Results Placement Rule

| Directory | What goes here |
|-----------|----------------|
| `phases/PHASE_NAME/results/` | **All new phase results** — JSON outputs, analysis artifacts, anything produced by a phase script |
| `results/` | **LEGACY ONLY** — ~315 files from early phases. Do NOT add new files here. |

**Every phase script should write its output to `phases/PHASE_NAME/results/`.** The top-level `results/` directory is a legacy artifact from before this convention existed. It is preserved for traceability (early constraints reference these files) but should not receive new content.

### 0. USE THE CANONICAL LIBRARY (PREFERRED)

**Before writing custom data loading code, use `scripts/voynich.py`:**

```python
from scripts.voynich import Transcript, Morphology, RecordAnalyzer, MiddleAnalyzer

# Iterate tokens (H-track, labels excluded, uncertain excluded automatically)
tx = Transcript()
for token in tx.currier_a():
    print(token.word, token.folio)

# Morphological analysis (TOKEN = [ARTICULATOR] + [PREFIX] + MIDDLE + [SUFFIX])
morph = Morphology()
m = morph.extract('chody')
print(m.articulator, m.prefix, m.middle, m.suffix)  # None, 'ch', 'od', 'y'
print(m.has_articulator)  # False (property, not method)

# Articulated token example
m2 = morph.extract('ychody')
print(m2.articulator, m2.prefix, m2.middle)  # 'y', 'ch', 'od'

# Atom-level decomposition (C1394 HEAD+MOD*+TERM model)
# Bypasses MIDDLE/SUFFIX boundary — reads post-prefix chars as flat atom sequence.
# Use extract() for structural constraint analysis.
# NOTE: the gloss words ('heat', 'cool', ...) are Tier-3 role hypotheses, not readings of the text
# (strategic review 2026-09-27 §6; kernel reading withdrawn, C089 -> C2082). Treat them as labels.
a = morph.atomize('qokeedy')
print(a.prefix)    # 'qo'
print(a.atoms)     # [('k','HEAD','heat'), ('e','MOD','cool'), ('e','MOD','cool'),
                    #  ('d','MOD','do'), ('y','TERM','end')]
print(a.e_depth)   # 2 (number of e modifiers; any thermal reading is a Tier-3 gloss)
print(a.gloss)     # 'qo:heat.cool.cool.do.end'
print(a.is_headless)        # False
print(a.terminal_opacity)   # 'OPAQUE'

# Full record analysis with RI/PP/INFRA classification
analyzer = RecordAnalyzer()
record = analyzer.analyze_record('f1r', '1')
for t in record.tokens:
    print(f"{t.word}: {t.token_class}")  # RI, PP, INFRA, UNKNOWN

# MIDDLE compound structure analysis
mid_analyzer = MiddleAnalyzer()
mid_analyzer.build_inventory('B')  # Build from Currier B tokens

# Check if a MIDDLE is compound (contains core MIDDLEs as substrings)
if mid_analyzer.is_compound('opcheodai'):
    atoms = mid_analyzer.get_contained_atoms('opcheodai')
    print(f"Compound MIDDLE, contains: {atoms}")

# Get folio-unique MIDDLEs (identification vocabulary)
unique_middles = mid_analyzer.get_folio_unique_middles()

# Get summary statistics
summary = mid_analyzer.summary()
print(f"Core MIDDLEs: {summary['core_count']}, Folio-unique: {summary['folio_unique_count']}")
```

This library handles all filtering, morphology, and classification automatically.

### 1. Transcriber Filter (MANDATORY)

The transcript has 18 parallel transcriber readings. **Always filter to H track:**

```python
df = df[df['transcriber'] == 'H']  # PRIMARY track only - ALWAYS DO THIS
```

Failure causes ~3.2x token inflation and false patterns.

### 2. Placement Type Awareness

The `placement` column distinguishes token types. Filter appropriately:

| Type | Filter | Use Case |
|------|--------|----------|
| TEXT | `placement.str.startswith('P')` | Standard text analysis |
| LABEL | `placement.str.startswith('L')` | Illustration labels (often exclude) |
| RING/CIRCLE/STAR | `R`, `C`, `S` prefixes | AZC diagram positions |

```python
# Exclude labels from text analysis
df = df[~df['placement'].str.startswith('L')]
```

### 3. O-Complexity (CRITICAL)

**Pre-compute expensive operations BEFORE loops.** If a loop runs 1000+ iterations, all inner operations must be O(1).

```python
# BAD - O(n²): Computing inside loop
for i in range(10000):
    folio_set = set(df[df['folio'] == f]['middle'])  # DataFrame filter each iteration!

# GOOD - O(n): Pre-compute once
folio_sets = {f: set(g['middle']) for f, g in df.groupby('folio')}
for i in range(10000):
    folio_set = folio_sets[f]  # O(1) lookup
```

**Common patterns to pre-compute:**
- Per-folio/per-line token sets (use `groupby`)
- Membership lookup sets (build once, test with `in`)
- MIDDLE extraction (vectorize with `.apply()` once, not per-row)

### 4. Edge Cases

- **Line identity and order:** a line is a (placement, line_number) unit; some folios reuse line numbers across blocks (14 B folios, 9 A). Group lines by `token.line_key`, order them by `token.line_seq` (transcript order), and never sort line ids as text ('10' before '2'); `line_sort_key()` gives numeric order within one block (fixed in the library v7.50; PHASE_797)
- **Empty words:** 17 tokens in H track (all section B) - skip with `word.strip()`
- **Asterisk tokens:** 172 uncertain tokens - filter with `'*' not in word`
- **language=NA:** Not missing data - these are AZC tokens (sections A, Z, C)

### 5. Canonical Counts (H-only)

Use these to verify your filtering is correct:

| Subset | Count |
|--------|-------|
| Total H | 37,957 |
| Currier A | 11,415 |
| Currier B | 23,243 |
| AZC (NA) | 3,299 |

**Full details:** [context/DATA/TRANSCRIPT_ARCHITECTURE.md](context/DATA/TRANSCRIPT_ARCHITECTURE.md)

---

## Quick Reference

| Metric | Value |
|--------|-------|
| Version | 7.53 |
| Constraints | 1919 live in the generated table (T0 0, T1 37, T2 1700, T3 178, T4 4); numbering through C2121. No row carries Tier 0: the Tier-0 sentence rests on Tier-2 measurements |
| Phases | 822 (PHASE_822 (the redesigned NL-contrast test for C132, demoted to Tier 3 in v7.52) stopped at calibration, phase record only, B not placed; PHASE_821 (a pre-registered NL-contrast test for C132) stopped at calibration, phase record only; PHASE_819 (locked fit-gated re-tests: C2016 and C2022 demoted to Tier 3) and PHASE_820 (the GER-BR1500 line-break re-test, stopped at calibration) are phase records without rows; PHASE_818 (is the line-start dependence the qo / ch-sh lanes carried across the break?) stopped at design after its lean-expert audit, phase record only; PHASE_808 (locked re-test of C1400, which stays at Tier 3) and PHASE_810 (re-measurement of C2015, demoted to Tier 3; no lock tag, its pre-registration committed before any figure) are phase records without rows; PHASE_800 stopped at its Stage 1 gates; PHASE_797 (script-fault sweep), PHASE_801–806 (exploratory) and PHASE_798 (re-runs) are phase records without rows; PHASE_752 v2 step 1 done as PHASE_759; steps 2–3 pending; PHASE_768 design stage only; PHASE_773 stopped at design; PHASE_781 stopped at its Stage 1 power gate; PHASE_782 UNRESOLVED, phase record only; PHASE_784 and PHASE_790 exploratory, phase records only — PHASE_790 is the source of the v7.46 retractions) |
| Folios | 83 (Currier B) |
| Core model | Tier 0 restated 2026-09-28 and again 2026-12-07 (human sign-off) to its measured core (line organisation, word-boundary coupling, line-start avoidance, generators excluded); the 49-class map is a defined tool, not a finding (PHASE_802); the control-program reading is Tier 3; the glyph-level kernel re-test is MIXED (C2082: word-ending routing, not a kernel). External tests: Timm (C2077) and Naibbe (C2080) excluded; hazard/forbidden-transition layer withdrawn (C2081); the character-compression contrast C2015 demoted to Tier 3 (PHASE_810, unequal fit); the LM line-position and NL-contrast rows C2016 and C2022 demoted to Tier 3 (PHASE_819), the general natural-language exclusion C132 demoted to Tier 3 (v7.52; PHASE_821 and its redesign PHASE_822 stopped at calibration; measured exclusions C2091 and C2114); Testamentum chapter matching not evidence (PHASE_762) — see `context/SYSTEM/STRATEGIC_REVIEW_2026-09-27.md` |
| Characterization | ACTIVE |

---

## Frozen Conclusion (Tier 0)

> Currier B is organised by line: word forms depend on position in the line, a word's final glyph constrains the next word's first glyph, and consecutive lines avoid beginning with the same glyph. Currier B is not reproduced by copy-and-modify generation or by the Naibbe cipher as published.

**Working interpretation (Tier 3):** the grammar is read as procedural notation — a family of programs for a process. No current measurement distinguishes this reading from other constrained notations. Until 2026-09-28 the Tier-0 sentence read "a family of closed-loop, kernel-centric control programs designed to maintain a system within a narrow viability regime"; each of those supports was withdrawn on re-check (hazard layer C783/C2060/C2081; closed-loop legs C171, C1401–C1403; kernel C089 → C2082, where the glyph-level re-test found word-ending routing, not a kernel). External tests: Timm & Schinner (C2077) and the Naibbe cipher as published (C2080) excluded. Current status: `context/SYSTEM/STATUS_BRIEF.md`; full record: `context/CORE/frozen_conclusion.md`; open questions and next tests: `context/SYSTEM/RESEARCH_AGENDA.md`.

---

## Communication Style

**Internal (files, constraints, contracts):** Be precise, cite constraints, avoid semantic drift.

**External (talking to user):** Be clear and direct. Don't over-qualify casual explanations with structural caveats.

The user can ask for precision when needed. Default to clarity over pedantry in conversation.

**NEVER invoke time, duration, or fatigue.** Do not say "we've been at this a while," "this is a good/natural stopping point," "it's late," "long session," "fresh next session," or any variant. You have no concept of elapsed time or how long anything took — these framings are always invented and they're annoying. The user decides when to stop and will say so explicitly. Present next-step options on their merits (EV, risk, what resolves an open question), never on imagined effort or time spent.

---

## MANDATORY: Context-First Rule

> **"I don't know" is NEVER an acceptable answer about this project.**

The context system contains 2,000+ validated constraints (see `CONSTRAINT_TABLE.txt` for the authoritative generated count). Before answering ANY question about Voynich structure, relationships, or behavior:

1. **STOP** - Do not answer from memory or intuition
2. **SEARCH** - Grep/read `context/` for relevant constraints
3. **CITE** - Reference constraint numbers in your answer
4. **ASK** - If context is insufficient, say "context system doesn't cover this" (not "I don't know")

### Triggers (MUST consult context/)

| Question type | Example | Where to look |
|---------------|---------|---------------|
| Cross-system | "Does A constrain B?" | ARCHITECTURE/cross_system.md |
| Relationships | "What passes through AZC?" | ARCHITECTURE/currier_AZC.md |
| Token behavior | "What does X do?" | CLAIMS/INDEX.md, then grep |
| System membership | "Is this A or B?" | CLAIMS/ by scope tag |
| Any "how" or "why" | "How does A relate to B?" | ARCHITECTURE/ or SPECULATIVE/ |

### Failure Mode (avoid this)

When deep in app development, domain questions appear mid-task. The failure mode is:
- Answering "I don't know" without checking context/
- Treating domain questions as outside current scope
- Assuming current context window has all needed knowledge

**FIX:** Treat `context/` as always-available memory. Consult it for ANY domain question, regardless of current task focus.

### Verdict Gate (run before any verdict on EXISTING findings — NOT on hypothesis generation)

Fires on: promote / demote / "doesn't hold" / "confirms" / "strengthens/weakens" / "X means Y" about an existing finding. Exploration/hypothesis-generation is exempt and stays cheap.

1. **CITE** the governing constraint(s) + tier + exactly what you'd contradict or extend.
2. **SOURCE:** NEW evidence, or in-context reconstruction? A fresh computation does NOT supersede a documented finding unless it tests the *same claim, same layer, valid null*. Converse: a Tier-2 constraint does NOT bar a NEW claim at a *different* layer — confirm same-claim before deferring (precedent: C2061 macro-eigenstructure over C2023 scalar-MI demotion).
3. **LAYER + NULL:** name the layer (atom/PREFIX/MIDDLE/paragraph/folio) and the null, justified for the claim class — token-shuffle for adjacency, **not** char-5-gram (C2066 window-blindness); within-folio for composition; section-perm for confound; N-match for imbalance.

**Echo-class verdicts cannot be self-cleared.** A mechanism/operational claim (*any* structural-feature↔external-referent relation, regardless of verb — "tracks / consistent-with / signature-of" count exactly as much as "encodes"), a Tier-3→2 promotion, or a new-mechanism-token claim requires an **adversarial external test** (corpus/null *outside* the prior, kill-condition pre-registered before running) **or explicit human sign-off**. Same-model review (expert-advisor *or* crazy-expert) clears ONLY rigor / correct-null / denominator / tier / bookkeeping — **never** clean-fit (it shares the prior). Null-driven demotions and retractions are exempt (self-correcting).

**Differential check (where interpretation is load-bearing):** run an echo-class verdict past BOTH `expert-advisor` (full interpretive context) and `lean-expert` (constraints + statistics + discipline priors only, NO interpretive layer). Where they **diverge**, interpretation — not the statistics — is carrying the verdict; that divergence is itself the flag. Agreement means it rests on the numbers. (This still doesn't *clear* clean-fit — both are same-model — but it localizes the risk.)

**Anti-dismissal (symmetric):** contradicting a Tier-2 claim requires NEW evidence OR a named methodological flaw — bare disagreement is not a verdict. Surviving a refutation moves the needle UP; a failed framework-fit moves it DOWN. Never snap to a prior in either direction.

### Always-Loaded Negative Knowledge (anti-echo priors — apply when assessing ANY finding)

- **Bounds:** matcher genericity (**C2052** — match breadth is not evidence; Theophilus metalwork hit the same folios); referent ceiling (**C171**, demoted to Tier 3 with its closed-loop legs — no token referent has been recovered from internal structure alone; recovery needs an external channel: images, sources, prospective anchors); the operational-specificity death zone ("encodes X" interpretations reliably die; structural *measurements* survive).
- **Framework-as-null:** a clean framework-fit is a prior toward NULL. A finding statable entirely in existing operational vocabulary gets MORE scrutiny, not less.
- **Meta-failure:** same-model review (incl. crazy-expert) is a rigor/bookkeeping check, NOT an echo defense — clean-fit needs external grounding or the human. The real catches come from external corpora + the human, never a second constraint-carrying agent.
- **Failure taxonomy** (priors when re-citing or auditing old constraints): invented-threshold · sparsity-denominator · wrong-null (chi² vs permutation) · broken-baseline · post-hoc-claim-substitution · floor-vs-discriminator · bootstrap-ratio-at-noise-floor · window-blindness · asymmetric-update · ungrounded-from-scratch · stale-retraction-row.
- **Retraction status is GENERATED, never hand-listed** (hand-lists drift — see the C1959/C1960/C1970 stale-row case). The generator drops struck (`~~N~~`) and `STATUS:RETRACTED|SUPERSEDED`-tagged rows from `CONSTRAINT_TABLE.txt`; **trust the generated table over any prose "retracted" note.**

---

## Context System Structure

```
context/
├── CLAUDE_INDEX.md      ← START HERE (then SYSTEM/STATUS_BRIEF.md)
├── DATA/                ← TRANSCRIPT ARCHITECTURE (read before writing scripts!)
├── SYSTEM/              ← Methodology, tiers, stop conditions
├── CORE/                ← Frozen facts, falsifications
├── ARCHITECTURE/        ← Currier A/B/AZC, cross-system
├── STRUCTURAL_CONTRACTS/ ← API layer (CASC, AZC-ACT, AZC-B-ACT, BCSC, HTSC)
├── CLAIMS/              ← registry (INDEX.md + files); CONSTRAINT_TABLE.txt is the generated live list
├── OPERATIONS/          ← OPS doctrine, program taxonomy
├── TERMINOLOGY/         ← Definitions
├── METRICS/             ← Quantitative facts
├── SPECULATIVE/         ← Tier 3-4 interpretations
└── MAPS/                ← Cross-references
```

---

## Navigation Rules

1. Read the **smallest file** that answers your question
2. Follow links for depth
3. Check tier before extending any claim
4. Never re-derive proven facts (Tier 0)
5. Never retry falsified hypotheses (Tier 1)

---

## Change History

The authoritative changelog is `context/SYSTEM/CHANGELOG.md` (covers v1.0 through the current version).

## Legacy Documentation

| File | Purpose |
|------|---------|
| `archive/CLAUDE_full_2026-01-06.md` | Full verbose version |
| `archive/REVISION_LOG.md` | Early change history (v1.0-v1.9, 352 constraints) |
| `archive/MODEL_SCOPE.md` | Scope boundaries |
| `archive/RECOVERY_VALIDATION.md` | Damaged token recovery validation (v1.8) |
| `archive/TRANSCRIBER_REVIEW.md` | Transcriber filtering audit |
| `archive/legacy/` | Early translation attempts and semantic analysis (falsified) |

---

## Expert Sync Files

When asked to **"sync reference files for our expert"**, update these 5 files:

| File | Purpose | Generator |
|------|---------|-----------|
| `context/CONSTRAINT_TABLE.txt` | All constraints (Tier 0-2) | `python context/generate_constraint_table.py` |
| `context/MODEL_FITS/FIT_TABLE.txt` | All fits (F0-F4) | `python context/MODEL_FITS/generate_fit_table.py` |
| `context/EXPERT_CONTEXT.md` | Combined expert context (legacy, unfiltered; written only with `--legacy`) | `python context/generate_expert_context.py --compact --legacy` |
| `.claude/agents/expert-advisor.md` | Expert-advisor agent (embedded constraints) | `python context/generate_expert_context.py --compact` (same script) |
| `context/MODEL_CONTEXT.md` | Architectural guide | Manual edit |
| `context/SPECULATIVE/INTERPRETATION_SUMMARY.md` | Tier 3-4 interpretations | Manual edit |

**Workflow:**
1. Run all three generator scripts (`generate_constraint_table.py`, `generate_fit_table.py`, `generate_expert_context.py --compact`), then `python scripts/registry_integrity_check.py` and read its summary (drift between the registry and the documents/agents that consume it)
2. `generate_expert_context.py` produces `EXPERT_CONTEXT.md` AND all THREE agents — `expert-advisor.md` (full context), `crazy-expert.md` (prepends `context/CRAZY_EXPERT_STANCE.md` to the same body), and `lean-expert.md` (constraints + statistics + methodology priors only, NO interpretive layer — the rigor/differential reviewer)
3. **Use the `--compact` flag** — it strips file-path/navigation cruft useless to an embedded agent. Both agents are ~650–700 KB (~165–175K tokens), which is fine for one-shot expert consultations in a 1M-token window — **agent size is NOT a budget constraint.** (The old "~350 KB budget / exceeds context" note was stale and drove unnecessary trimming; do not chase a smaller size target.)
3. Update MODEL_CONTEXT.md if structural understanding changed
4. Update INTERPRETATION_SUMMARY.md if speculative interpretations changed
5. Verify counts match (constraints, fits)

**Internal Expert:** The expert-advisor agent (`.claude/agents/expert-advisor.md`) has the full constraint system embedded. It is invoked via automatic delegation - mention "ask the expert-advisor" or "have the expert validate" in your request.

**Session methodology memories auto-embedded:** `generate_expert_context.py` now pulls feedback-type memory notes from `~/.claude/projects/C--git-voynich/memory/` and embeds them in the expert-advisor agent under a "Session Methodology Notes" section. Project-type and other-type memories are NOT included (those are individual findings the expert can re-derive). Feedback memories document recurring trap patterns and discipline rules — when added, they become part of the expert's permanent context. Both `expert-advisor.md` AND `crazy-expert.md` are now generated by this script (crazy-expert prepends `context/CRAZY_EXPERT_STANCE.md` to the same shared body), so both auto-inherit the methodology section — no manual sync needed.

**Agent reload:** no restart is needed. Claude Code watches `.claude/agents/` and picks up a regenerated agent file within a few seconds; the next delegation uses the new definition (verified 2026-12-13: a lean-expert spawned mid-session carried the v7.52 table regenerated minutes earlier). Wait a few seconds after regenerating before spawning an expert. Exceptions (per the Claude Code subagents docs): agent folders added with `--add-dir`, and sessions started with `--disable-slash-commands`. (The old "restart required" rule predates file watching.)

---

## Phase Bookkeeping

**When the user says "include bookkeeping"** as the final step of a phase, perform ALL of the following:

### 1. Update Phase INDEX.md
- Set status to `COMPLETE`
- Fill in constraint verdicts and script runtimes

### 2. Register Constraints
- Add new constraints to `context/CLAIMS/INDEX.md` (table + findings summary)
- Update the total count and version number at the top of INDEX.md

### 3. Update CLAUDE.md Quick Reference
- Bump version number (e.g., 5.52 -> 5.53)
- Update constraint count and phase count

### 4. Update Changelog
- Add new version section to `context/SYSTEM/CHANGELOG.md`
- Include summary, changes table, and key findings

### 5. Regenerate Expert Sync Files
Run all three generators:
```bash
python context/generate_constraint_table.py
python context/MODEL_FITS/generate_fit_table.py
python context/generate_expert_context.py --compact
python scripts/registry_integrity_check.py   # drift report -> context/SYSTEM/REGISTRY_INTEGRITY_REPORT.md
```

### 6. Crazy-Expert (now AUTO-generated)
The crazy-expert agent (`.claude/agents/crazy-expert.md`) is **now generated by `generate_expert_context.py`** (converted 2026-05-30). It prepends the hand-curated speculation stance in `context/CRAZY_EXPERT_STANCE.md` to the SAME shared body as expert-advisor, so it **auto-inherits** all constraints, fits, Tier 3-4 interpretations, and the (trimmed) methodology section. **No manual constraint or methodology sync is needed** — running the step-5 generator regenerates both agents.
- To change crazy-expert's speculation **persona/stance**, edit `context/CRAZY_EXPERT_STANCE.md` and regenerate.
- The old manual tab-separated constraint-append process is RETIRED.

### 7. Commit and Push
```bash
git add <all changed files>
git commit -m "Phase NNN: Description -- VERDICT (C####-C####)"
git push origin master && git push github master:main
```

**This is a mandatory checklist.** Do not skip steps or consider bookkeeping complete until all 7 steps are done.

---

## Agent Workflow: Expert Validation

When planning changes that affect the constraint system, structural contracts, or architectural documentation, request expert-advisor validation before finalizing.

**Triggers for expert validation:**
- Adding or modifying constraints (CLAIMS/)
- Updating structural contracts (CASC, BCSC, ACT files)
- Proposing new interpretations (SPECULATIVE/)
- Any change that might conflict with Tier 0-2 constraints

**How to invoke:** Simply request validation naturally:
- "Ask the expert-advisor to validate this proposal"
- "Have the expert check if this conflicts with existing constraints"
- "Get expert validation on whether this should be Tier 2 or 3"

Claude will automatically delegate to the expert-advisor agent based on the request.

**Why this matters:** The expert-advisor has all constraints embedded in its system prompt. Delegation runs in isolated context, avoiding context bloat.
---

## App Development

Individual applications have their own structure files:

| App | Structure File |
|-----|----------------|
| Script Explorer | `apps/script_explorer/APP_STRUCTURE.md` |

App structure files define *where* code belongs.
This file defines *how to think* about the code.

### MANDATORY: Context Engagement During App Work

When working on apps, visualizations, or any tangent project in this repository:

1. **Domain questions don't pause** - Structural questions arise mid-implementation
2. **Context system is always available** - Treat it as external memory
3. **Check before guessing** - Never assume you know Voynich structure from memory

**Triggers that MUST engage context system:**
- "How should I represent..." → Check structural contracts first
- "Is this valid..." → Check constraints
- "What are the rules for..." → Check CASC or architecture docs
- "Can A do X..." → Check participation rules
- Any uncertainty about Voynich structure → STOP and check

**Failure modes to avoid:**
- Implementing based on vague recollection
- Hardcoding structural assumptions without verification
- Treating domain questions as "out of scope" for current task
- Saying "I think..." instead of "constraint C### says..."

---

## Structural Contracts (API Layer)

For quick structural validation without reading dozens of constraints, use **Structural Contracts**.

> **Contracts predate the September 2026 review.** They were aligned to `context/SYSTEM/STATUS_BRIEF.md` on 2026-09-28: sections resting on withdrawn constructs carry a `status: WITHDRAWN` / `SUSPENDED` marker and are historical. A contract guarantee is only as good as the live status of the constraints it cites — check `CONSTRAINT_TABLE.txt` before relying on one.

| System | Contract File | Use When |
|--------|---------------|----------|
| Currier A | `context/STRUCTURAL_CONTRACTS/currierA.casc.yaml` | Any A structure question |
| A->AZC | `context/STRUCTURAL_CONTRACTS/azc_activation.act.yaml` | How AZC affects A entries |
| AZC->B | `context/STRUCTURAL_CONTRACTS/azc_b_activation.act.yaml` | How AZC legality propagates to B |
| Currier B | `context/STRUCTURAL_CONTRACTS/currierB.bcsc.yaml` | B internal grammar (classes, zones, coupling); kernel/hazard sections are historical |
| Human Track | `context/STRUCTURAL_CONTRACTS/humanTrack.htsc.yaml` | HT layer: cross-system, 17 guarantees, 10 invariants |
| Paragraph | `context/STRUCTURAL_CONTRACTS/paragraph.psc.yaml` | Paragraph unit: cross-system, 15 guarantees, 10 invariants |

### CASC Priority Rule

For Currier A questions about:
- Record types (1-token vs 2+ token)
- Morphology (PREFIX/MIDDLE/SUFFIX)
- Line structure (batch semantics, repetition)
- Participation rules (AZC, HT, B interaction)
- Positional properties
- What interpretations are DISALLOWED

**Check `currierA.casc.yaml` FIRST.** This is the shallow API. Only drill into constraints if CASC is insufficient.

```
Question about Currier A structure?
  ↓
Read currierA.casc.yaml (single file, ~350 lines)
  ↓
Answer found? → Done
  ↓
Need more detail? → Follow provenance to specific constraints
```

### AZC-ACT Priority Rule

For questions about A->AZC transformation:
- What happens when A entries enter AZC positions
- Positional legality (C, P, R-series, S-series zones)
- Compatibility filtering (MIDDLE incompatibility)
- Escape permission by position
- Constraint inheritance into B

**Check `azc_activation.act.yaml` FIRST.** This is the A-facing interface, not standalone AZC structure.

```
Question about A->AZC transformation?
  ↓
Read azc_activation.act.yaml
  ↓
Answer found? → Done
  ↓
Need AZC->B propagation? → Use AZC-B-ACT
```

### AZC-B-ACT Priority Rule

For questions about AZC->B propagation:
- How AZC legality affects B execution
- What B receives from AZC (legality, intervention permission)
- What B does NOT receive (A entries, AZC structure, reasons)
- Escape rate transfer and restriction inheritance
- Why B is "blind" to upstream mechanics

**Check `azc_b_activation.act.yaml` FIRST.** This is the AZC-output-facing interface, not B internal structure.

```
Question about AZC->B propagation?
  ↓
Read azc_b_activation.act.yaml
  ↓
Answer found? → Done
  ↓
Need B internal grammar? → Use BCSC
```

### HTSC Priority Rule

For questions about HT (Human Track) properties:
- What HT is and isn't (population, morphology, operational status)
- Cross-system manifestation (A, B, AZC anchoring pressures)
- Line-1 and paragraph header enrichment
- Compound specification (C935 revision)
- Disallowed interpretations

**Check `humanTrack.htsc.yaml` FIRST.** This is HT from HT's own perspective.

```
Question about HT properties?
  ↓
Read humanTrack.htsc.yaml
  ↓
Answer found? → Done
  ↓
Need B grammar context? → Use BCSC (ht_un_integration section)
```

### PSC Priority Rule

For questions about paragraph structure:
- What paragraphs are (operational unit, gallows-delimited)
- Independence model (parallel programs, self-containment)
- Header-body architecture (enrichment, compound specification)
- A-B correspondence (pool relationship, structural parallel)
- Folio-paragraph organization (distribution, section effects; "convergence" is occupancy only, C1401–C1403)
- Body homogeneity (the LINK/hazard items are historical: C609/C1174, C2081)

**Check `paragraph.psc.yaml` FIRST.** This is the paragraph from the paragraph's own perspective.

```
Question about paragraph structure?
  ↓
Read paragraph.psc.yaml
  ↓
Answer found? → Done
  ↓
Need B execution details? → Use BCSC (paragraph section)
Need A profiling details? → Use CASC (paragraph_structure section)
```

### BCSC Priority Rule

For questions about Currier B internal grammar:
- 49 instruction classes and role taxonomy (roles are labels; C591)
- Positional zones and line structure (C956, C357)
- Boundary glyph coupling and word-ending routing (C1212, C1563, C2082)
- Zero bigrams (reduce to composition + zones + coupling, C2081)
- Family structure (qo/ok, qo vs ch/sh alternation: C1313, C549, C2056)
- Folio units (shared grammar, own vocabulary: C531, C1790)

Historical sections (withdrawn — read only for provenance): kernel k/h/e operators (C089 → C2082), hazard topology
and the 17 forbidden transitions (C783 demoted, C2060, C2081), convergence targets (C1401–C1403), LINK monitoring
(C609, C1174), recovery architecture / design freedom (C458, demoted).

**Check `currierB.bcsc.yaml` FIRST.** This is the pure internal grammar, independent of A and AZC.

```
Question about B internal grammar?
  ↓
Read currierB.bcsc.yaml
  ↓
Answer found? → Done
  ↓
Need A/AZC context? → Use CASC, AZC-ACT, or AZC-B-ACT
```

---

*This file exists to redirect readers. Full documentation is in `context/`.*
