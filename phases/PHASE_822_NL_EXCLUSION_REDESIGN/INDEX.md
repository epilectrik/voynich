# PHASE_822 — Redesigned NL-contrast test for the natural-language exclusion (C132)

**Status:** STOPPED AT CALIBRATION (2026-12-14). Every code check passed (C1, C2, C5, C6, P1) and so did the floor check
C4, but no class had a rule with full-label power ≥ 0.80, even at plant strength p = 1.0. So no class is callable, and
the feasibility gate (at least one callable class; §6 Feasibility and §11 A4; §2 holds the per-class count minimums,
which all three classes meet) fails. `cal822.json` records `all_gates_pass: false`,
and `run822.py` refuses to run.
- **What did not happen.** There is no lock and no run. **Currier B was not placed**, and no B statistic of §4 was
  computed. B stays unexposed on G_EB, as on PHASE_821's G_edge.
- **Phase record only.** No registry row is proposed. C132 stays at Tier 3 as restated in v7.52. Every outcome §9
  pre-writes follows a placement; a calibration stop is not one of them, so nothing is registered (as in PHASE_821).
- **Results check:** `results/audit/lean_results_check.md` (ACCEPT WITH EDITS; edits E1–E13 applied).
- **Bookkeeping (v7.53, 2026-12-14, on the user's word).** C132 pointer and a findings section in the registry; the stop
  added beside PHASE_821's in the rival-exclusion documents; RESEARCH_AGENDA Tier A 1d parked. No row, no tier change.
  Runtime: calibration 2,652 s.
- **Origin.** PHASE_821 stopped at calibration, and C132 was demoted to Tier 3 (v7.52). The user said "do it" to the
  redesign (2026-12-13).
- **What changed from PHASE_821.**
  - The statistic is G_EB: an empirical-Bayes type-level line-edge gain, with no identity cut-off, a marginal
    likelihood and a paired within-line null.
  - The decision rule is chosen from a menu by measured power on plants before B.
  - A new class S holds run-on text written with marked line-end splits, rejoined (11 texts, 5 languages; 7 with
    P5 < 8). Its rejoin artefact is declared; an S label needs a split-boundary sensitivity panel to agree, and INSIDE_S
    is never registered.
  - Size is checked by leave-one-out (every NL text plays B; own-class false OUTSIDE must be 0) and by 10,000
    model-based new-language draws (a consistency check).
  - The design is declared NL-unblind; it stays B-blind.
- **Design history.**
  1. Pre-registration v1 with synthetic smokes (74bc655c), then the class-S build (76f7017d).
  2. Design audit (REVISE, D1–D16); v2 (f9762f82).
  3. Code implementation; v2.1 with amendments A1–A7 (1bd8470e).
  4. Confirmation pass (FIX FIRST: two blocking items, eight should items); v2.2 (e0bbd744).
  5. Diff check (FREEZE); frozen at tag `phase822-freeze` (a1aebe4c).
- **Calibration.** `results/cal822.json`, `cal822_log.txt`, per-replicate logs in `cal822_reps.jsonl.gz`. NL texts and
  plants only, 4 workers from an Idle-priority parent, 2,652 s, announced to the coordinator.

## What calibration found (NL and plants only)

**1. Gates.**
- **Code checks pass.**
  - C1: permuted copies of Teseida, the Castilian *Secreto de los secretos* (hsms_SEC) and Kaufmann cover 0, with
    medians −0.002, −0.003 and +0.000.
  - C2: the one-to-one map leaves replicates unchanged, bit for bit.
  - C5: the Laplace shortfall is at most 7.6e-10 bits, and g differs by at most 2.0e-4.
  - C6: 20 and 40 AGH nodes agree within 1.9e-4.
  - P1: at p = 1.0 the planted median exceeds the unplanted one in every text.
- **C4, floor check: passes.** On the case-folded, fillers-dropped variant, the median verse text is at +0.200 against
  +0.057 for the three pure run-on texts, a difference of 0.143 against a margin of 0.074.
- **Size: own-class leave-one-out size is 0 for every rule and class.** Cross-class shares are reported, not gating.
  Under R1 one verse text (Havelok), and under R2′ and R3′ five (Erec, Havelok, mvn_bs, mvn_vds and Ring), read
  OUTSIDE_S: a correct statement that they are not run-on text. Model-based own-class sizes are at most 0.0084, a
  consistency check by construction (§6, CP-S1).
- **ŝ boundary:** no replicate of any main text hit the original upper grid boundary (log s = 3).
- **The S split-boundary sensitivity panel** was computed (`texts_s_sens`); it enters no label here.
- **Power: no class reaches 0.80** (full label, pooled over hosts and 3 seeds).

  | Class | p = 0.4, every rule | p = 1.0, R1 / R2′ / R3′ | Main rule only, p = 1.0 |
  |---|---|---|---|
  | L (8 hosts) | 0 | 0 / 0 / 0 | 0 / 0 / 0 |
  | N (3 hosts) | 0 | 0 / 0 / 0 | 0 / 0 / 0 |
  | S (6 hosts) | 0 | 0 / 0.33 / 0.33 | 0.17 / 0.50 / 0.50 |

  At the B-matched strength, power is 0 in every class.
- **Feasibility.** The panel-wide counts pass: 31 texts, 10 languages, 30 hands, 7 genres and 6 compilations. But no
  class is callable, so the gate fails.

**2. The NL panel on G_EB (bits per scored token; medians of R = 1,000).**
- **Range:** 0.007 (Ayenbite) to 0.493 (Hartebok).
- **By class:**
  - verse (L): 0.091–0.493, median 0.292;
  - no-split run-on (N): 0.013–0.384, median 0.063;
  - split-marked run-on (S): 0.007–0.074, median 0.036.
- **The high end is case-kept vernacular verse:** Hartebok 0.49, Havelok 0.45, mvn_bs 0.44, Erec 0.44, mvn_vds 0.43,
  Ring 0.40.
- **The low end of the verse class is Latin and Italian verse:** 0.09–0.15 (HTR ground truth for Ovid, *Medea*, Dante
  and Teseida; the Petrarchive edition for RVF, the minimum at 0.091).
- **Window spread:** Runtinger (replicate SD 0.152) and Hartebok (0.115) vary most across windows, then Spieghel
  (0.056), *Libro de Alexandre* (0.051) and Ayenbite (0.045). The panel's median replicate SD is 0.024.

**3. Why no class is callable (post hoc diagnosis; `scripts/post/diag822_power.py` → `results/diag822_power.json`; NL
only, not pre-registered).**
- **The new-language bounds are wide because of variance between languages.**
  - The REML model (class fixed, language random) gives τ̂² = 0.0116 between languages and σ̂² = 0.0044 within, so the
    new-language predictive SD is 0.134–0.139 bits (L 0.134, N 0.139, S 0.134).
  - With t(0.95, 7) = 1.895, the 95% bound sits about 0.25 above each class's REML mean (L 0.280, N 0.121,
    S −0.015; S's lies below every S text, a sign that the additive class + language model does not fit S): L 0.533, N 0.384 and S 0.239,
    against class maxima of 0.493, 0.384 and 0.074. The 99% bounds are 0.681, 0.538 and 0.387.
  - The variance components are shared across classes (§6, D9), so L's spread between languages also widens the S
    bound, which is about 0.16 above S's highest text.
  - Fitted per class (descriptive, post hoc; not a rescue, size not checked), τ̂² is 0.020 for L, 0.000 for N and
    0.0003 for S, and S's 95% bound would be 0.078. The pooled τ̂² is the verse class's.
  - On the 18 texts with a case-folded, fillers-dropped variant (C4), the same REML gives τ̂² 0.0169 with case kept and
    0.0032 folded. Folding roughly halves the six highest verse texts and Spieghel, and leaves Latin, Italian and
    Castilian verse about unchanged. Most of the spread that sets the bounds is therefore convention-dependent; case and
    fillers are not separated, and it is not shown to be linguistic.
- **A full-strength plant lifts few lower-half hosts past those bounds.** At p = 1.0 (every edge token
  replaced by a position-specific variant of its type), the host medians rise by:

  | Class | Rise | Hosts whose planted median exceeds the full-panel 95% bound (descriptive; the rule uses the planted 2.5th percentile and the bound refitted without the host) |
  |---|---|---|
  | L | +0.013 to +0.296 | 1 of 8 (Märterbuch, 0.587; under the rule it fails both parts: its 2.5th percentile, 0.53, is below the bound refitted without it, 0.544, and its z_min is +0.8, against Hartebok) |
  | N | +0.120 to +0.339 | 0 of 3 |
  | S | +0.167 to +0.490 | 3 of 6 (under the rule, too; ren_nd_apok_tf then fails the P5 subset rule, so full-label power is 2 of 6) |

  For R1 and R2′ in L and N the z part binds first. Against Hartebok, a planted L text needs a median of about 0.72;
  against Runtinger, an N text needs about 0.63 (B's variance at the floor). Both are above the classes' 99% bounds
  (0.681, 0.538). Without those two texts the requirements are 0.53 and 0.50.
- **The plant is weakly visible in some texts even against the text's own baseline.**
  - Self-detection in the both arm at p = 1.0 (planted G above the text's own unplanted 97.5th percentile) is
    below 0.8 in 8 of 31 texts:
    - the Castilian *Libro de Alexandre* (hsms_ALX), 0.09;
    - Ovid, 0.15;
    - Petrarch's RVF, 0.21;
    - Seneca's *Medea*, 0.30;
    - mvn_bs, 0.49;
    - Spieghel, Runtinger and Hartebok (the three widest across windows), 0.64–0.65.
  - At p = 0.4 the split-marked run-on texts detect the plant (≥ 0.80 in 8 of 11; 0.54–1.00 in 10 of 11; Ayenbite
    0.07). Verse stays at 0.00–0.03 in 10 of 15 texts and reaches 0.15–0.26 in five (Baena, Dante, Rimado, Teseida,
    Märterbuch).
  - Self-detection shows no detectable association with the window hapax share (Spearman ρ = −0.16, p = 0.39,
    n = 31). Within verse it shows none with the text's own G_EB either (ρ +0.06, n 15). The three lowest verse texts
    (RVF, *Medea*, Ovid; G_EB 0.09–0.12) are among the least detected (0.15–0.30) and gain least as hosts (+0.01 to
    +0.05). Why the plant adds so little there is not identified. One untested candidate: renaming edge occurrences
    cannot add information where edge tokens are of types that already occur only at that edge.
- **No pre-registered check failed (unlike PHASE_821); the stop is a power failure of the selection rule.** Several
  frozen design features bind together, and this diagnosis does not rank them:
  1. the pooled REML's between-language variance, which is the verse class's and is mostly convention-dependent on the
     C4 texts;
  2. the shared variance components (D9), which set S's bound at three times S's own range;
  3. for R1 and R2′ in L and N, the z part against Hartebok and Runtinger, which is stricter than the 99% bounds;
  4. the P5 subset rule, which costs S one host;
  5. a plant that adds little to some lower-half verse hosts.
- The t multiplier at df 7 is not binding: z instead of t lowers the bounds by about 0.03 and leaves every class
  uncallable. Power on upper-half texts was not measured.

## Why the phase stops
- **The rule.** Selection makes a class callable only with power ≥ 0.80 at p = 0.4, or at p = 1.0 under the flagged
  fallback, with size within the criteria. Feasibility needs a callable class. With none, the calibration fails, and
  `run822` refuses by its guard.
- **The expectation that failed.** The pre-registration expected the opposite (§6: "Power at p = 1.0 is near 1 for
  every rule on the main panel, so the fallback is usually R1"). On real lower-half hosts it was 0–0.33. As in
  PHASE_821, a power expectation not checked on real texts before the freeze did not hold.
- **No post hoc rescue.** Changing the bound model (for example per-class variance components), the panel or the plant
  after seeing these values would make any redesign B-blind only, and NL-unblind on G_EB as well as on G_edge.

## Consequence
- **C132 is unchanged:** Tier 3, restated in v7.52 to the measured cases (C2091, C2114). The open part stays open: NL
  with P5 < 8, and either non-topical or outside C2114's tested codes and power.
- **What the two stops show (scoped; post hoc).** Two line-edge word-identity statistics did not reach a call against
  this cross-language manuscript panel under their pre-registered rules. One is band-pooled (PHASE_821) and one is
  empirical-Bayes (PHASE_822).
  - PHASE_821's instrument lacked sensitivity to codes on rare words, and a code check failed.
  - PHASE_822's instrument passed its checks. Its rule had no power on lower-half hosts, for the design reasons listed
    above.
  - This scopes to the two designs as frozen: case-kept comparators, a pooled class-fixed, language-random bound model,
    z against every class text, and a fixed per-type edge-variant plant on lower-half hosts. It is not a limit on
    line-edge statistics in general. It is not a statement that line position cannot distinguish B from natural
    language, and not a statement about B. Whether a design with other choices could call is untested, and any such
    design is now NL-unblind on G_EB as well as on G_edge.
- **Design facts for any successor (not a rescue):** case-folded comparators, given B's caseless script;
  class-specific or interaction variance components; a treatment of high window-spread texts in the z part; hosts
  beyond the lower half; a power pilot on held-out real texts before the freeze.

## Never
- "B is NL-like", "B is inside the NL range", or "the NL exclusion is refuted". B was not placed.
- "Line position cannot distinguish B from NL." What was measured is that this instrument, on this panel, has no power
  to certify it.
- "NL manuscripts are as line-structured as B." B's G_EB is not known.
- "NL varies more between languages than a positional code adds", or any general claim about natural language from this
  panel. The spread was measured on this panel, with case kept, under this bound model.
- "G_EB (or line-edge statistics) cannot detect positional codes." The plant was detected against the text's own
  baseline in 23 of 31 texts at p = 1.0.
- "Method ceiling" without its scope.
- "PHASE_822 supports (or weakens) C132." No call was made.
- No B value on G_EB, G_edge or their variants outside a new frozen pre-registration.

## Files
- `PRE_REGISTRATION.md` (v2.2, frozen at `phase822-freeze`); `CORPUS_SPEC_S.md` (class S, twelve judgement calls).
- `scripts/`: `g822.py` (engine and labels), `cal822.py` (calibration), `run822.py` (B placement and descriptives; not
  run), `freeze822.py` (freeze hashes), `build/` (class S build), `post/diag822_power.py` (post-stop diagnosis).
- `data/` (git-ignored).
- `results/`:
  - `build822_report.*`, `build822_hashes.json`, `freeze822_hashes.json`;
  - `cal822.json`, `cal822_log.txt`, `cal822_reps.jsonl.gz`, `diag822_power.json`;
  - `audit/` (design audit, confirmation pass with diff check, results check, v7.53 bookkeeping check);
  - `*_smoke*` (synthetic smokes only).
