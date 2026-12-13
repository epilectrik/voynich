# PHASE_817 — Does a Currier B token depend on its running word count? (a running-key carrier test)

**Status:** PRE-REGISTRATION v1 (2026-12-13), draft for the lean-expert design audit. Not locked. Currier B's token
order has not been scored by any statistic of this phase.

## 1. Question, origin and scope
- **Origin.** The user's carrier-wave idea (PHASE_816, 2026-12-11): a rule system with a payload modulated on its free
  choices, after Trithemius's *Polygraphia*. PHASE_816 tested tables keyed by the word's place in the line and found
  them not PRESENT at measured sensitivity. Its own limits named the scheme closest to Trithemius as untested: a table
  chosen by a **running count** that does not restart at every line. In the *Polygraphia* (Book I, the "Ave Maria"
  tables) each message letter is written as a word from the next table in a fixed cycle; the table changes with every
  word, whatever the line. The user asked for this test on 2026-12-13 ("yeah set up 817").
- **Signature.** If table c = (running word count) mod P, two occurrences of one type share a table more often than
  chance, so same-type pairs fall at gaps that are multiples of P more often than chance. The gap between two tokens
  in lines a < b is (L_a − s) + Σ_{a<k<b} L_k + s': it depends on the exact lengths of the lines between them. Nothing
  else in B's known structure (place in the line, C956/C357; boundary coupling, C1212/C1563; line-start dependence,
  PHASE_811; folio vocabulary, C531/C1790; drift, C2112) is known to see those intervening counts.
- **Q (confirmatory).** Are B's same-type pairs concentrated at multiples of a period P, beyond what the
  intervening-length null allows? Two arms: within paragraphs (UP, P 5–40) and within pages (UF, P 5–120).

**Scoped out at design, without a test (no new B measurement):**
- **Disjoint tables** (each type in one table, P ≥ 2) forbid same-type pairs at any gap not a multiple of P within a
  counting unit, gap 1 included. B's identical adjacent repeats are at chance (C2085, log O/E +0.03; C2083's P2), and
  most adjacent pairs lie in one line, so this form would need an error process that makes chance-level adjacent
  repeats. It is not tested; the carriers below let a type sit in many tables.
- **Trithemius's tabula recta** (a progressive shift of each letter by its running index; *Polygraphia* V) works on
  letters inside words. Applied to EVA glyphs it would flatten B's glyph statistics, which are strongly structured
  (C1212, C2082). Not tested.
- **Place keys** (the count restarts at every line) are PHASE_816's test.

## 2. Statistic and null (`scripts/rk817.py`)
- **Units and layout.** B's P-text skeleton as in PHASE_816 (H track, P placement; uncertain words are blockers that
  still hold a count position; lines keyed by line_key in transcript order; 2,321 lines, 21,632 positions, 21,610
  certain). A paragraph opens at a line holding a paragraph-initial token or at a page change. Line classes: F (first
  line of a paragraph), L (last line of a paragraph of two or more lines), I (interior).
- **Pairs.** Same-type pairs of certain tokens (exact string) in the same unit, in lines **at least two apart**. Pairs in
  one line or in adjacent lines have no intervening line: their gap is the same in every null replicate, so they
  cancel from z exactly and are left out.
- **H(g)** = pairs at gap g; **A(P)** = Σ_{m≥1} H(mP); **D(P)** = A(P) − ½(A(P−1) + A(P+1)) (neighbour contrast;
  smooth gap structure, from drift, burstiness or line-length regularity, cancels to first order).
- **Null IL (intervening-length resampling).** Each replicate permutes line lengths within page × line class and
  recomputes every pair's gap with the permuted lengths in place of the intervening lines' own lengths. The pair set,
  each token's line and slot, the pair's line distance and its own line lengths stay fixed. Under a running key the
  exact intervening count decides whether two tokens share a table; without one, nothing in a pair's two tokens sees
  the lines between them.
- **z(P)** = (D_obs(P) − mean_r D_r(P)) / sd_r D_r(P); **T** = max_P z(P) over the arm's range; **p** = (1 + #{r : T_r ≥
  T_obs}) / (R + 1), with each replicate's own maximum T_r scored against the same mean and sd. One-sided.
- **R.** 2,000 in the design calibration, 4,000 in the certification and on B.
- **Code checks already run (synthetic tokens in B's skeleton, before any control or B run).**
  - 600 i.i.d. Zipf draws, R 400: per-P z has mean within ±0.15 and sd 0.98; per-P rates at the 5%, 1% and 0.1% levels
    are 5.1–5.2%, 1.0–1.1% and 0.11–0.12%.
  - The max-T p runs slightly hot: p ≤ 0.05 in 5.3% (UP) and 6.2% (UF); p ≤ 0.2 in 22.8% and 24.2%; p ≤ 0.01 in 1.5%
    and 1.3%. Likely cause: the observed layout is the only consistent one, so the null's cross-P dependence differs
    from the observed's. Hence α below is set at half the family rate, and the size rule S1 is checked on controls.
  - Planted keys are found (P = 24 tables: z 50–150), and a frequency-balanced class carrier is not (§3).

## 3. Controls (`scripts/gen817.py`, `scripts/cal817.py`; Currier B is never scored)
All controls are laid into B's skeleton unless they bring their own (texts, PHASE_779's MIN-D, PHASE_812's skeleton for
PHASE_813's Timm members).

**POS: running-key carriers** (`gen817.running_key`). Hidden units: a plaintext's letters, one per certain slot
(PHASE_816's letter stream). A counter runs over every word position and restarts at each paragraph, at each page, or
never; slot table c = n mod P.
- **class / random** (the carrier wave): each table hashes B's vocabulary into 26 letter classes at random; a slot with
  letter u takes a token from B's list at its exact slot, restricted to the types its table puts in class u, with B's
  place counts as weights. Type frequencies are modulated by the table (by 26·f(u)); place structure is B's own.
- **class / balanced** (declared blind spot): classes filled so each letter class carries B mass in proportion to the
  letter's frequency. Type frequencies do not depend on the table; expected not detected.
- **table** (Polygraphia-like): each table holds 26 letters × h distinct words drawn from B's global list by frequency;
  no place structure. h ∈ {1, 8, 32}.
- **Strength and noise:** free slots (λ = 0.5, 0.75: a token from B's place list, the counter still advances); counter
  slips (ε = 0.02, 0.05, 0.1 per line: ±1 for the rest of the unit, a model of a scribe's slip or of a segmentation
  difference between scribe and transcription).
- **No-message running keys (expected PRESENT):** class/random with an i.i.d. letter stream at the plaintext's letter
  frequencies; a **lag-k copier** (a habit3 stream in which each certain token is, with probability ρ = 0.1, replaced
  by the token k = 24 positions earlier in the running count). They show that PRESENT is a running-count dependence,
  not a message.
- **Periods and restarts.** UP-scope: paragraph restart, P ∈ {5, 8, 12, 24, 40} (design) and {6, 10, 16, 24, 32}
  (certification). UF-scope: page or global restart, P ∈ {24, 60, 96} and {48, 80, 120}.

**CROSS: message present, no running key** (expected not PRESENT): PHASE_816's place-keyed carriers (letters, KI / KB /
KZ, h 1 and 8; words, KI / KB, h 1); PHASE_775's K1 / K2 keyed ciphers and the plain codebook; Naibbe GV1; PHASE_815's
cipher in real order (full and junction-only steering).

**NEG: no message** (expected not PRESENT): PHASE_816's NEG set (habit chains habit3, habit3b, habit3_sec, habit2,
habit; M1; the Timm port; position chains of orders 1 and 2 keyed KI / KB / KBL; line-register plants; MIN-D R2L,
R2L+H, R2Lmemo, R2Lw; MIN-D with the P1 line-memory, P2 paragraph-palette, P10 per-line hapax, P7 and P11 plants at
B-matched and stronger strength; PHASE_815's cipher with shuffled letters; place scrambles at section × line type and
folio level; Aberdeen, Brunschwig 1500, gibberish and Seraphinianus with their own line breaks), plus **Timm &
Schinner's own generator** from PHASE_813's stored members (ts_page, ts_position, ts_align100; five members each:
self-citation, the strongest copying negatives available).

**Roles.** Design (plaintext ranges and seeds as PHASE_816's design role, letters only) and certification (disjoint
ranges, fresh seeds). The run refuses overlapping ranges and records provenance.

## 4. Calls (`scripts/run817.py`)
- **α = 0.0025 per arm** (family 0.005, Bonferroni over UP and UF; half the family rate because of §2's mild max-T
  inflation).
- **PRESENT** on an arm if p ≤ α. Otherwise **not PRESENT**, at the sensitivity of §5.
- An arm whose certification fails S1 is **DESCRIPTIVE** (no call).

## 5. Certification (criteria fixed here, before any control is scored)
- **S1 (size), per arm.** Over the certification's NEG and CROSS runs: at most 2 runs with p ≤ α; at most 10% with p ≤
  0.05; and no family (unit name) with two runs at p ≤ 0.01. If S1 fails in the design role, the null or statistic is
  revised and the design role re-run before the certification; if it fails in the certification, the arm is
  DESCRIPTIVE.
- **S2 (sensitivity), per arm.** In-scope class: class / random letter carriers with λ = 1, ε = 0, P in the arm's range,
  restart matching the arm (UP: paragraph; UF: page or global). Detection rate ≥ 0.8 → sensitivity **certified** for
  that class; otherwise **measured** (the rate is stated). The power map (table form, λ, ε, h, balanced) is reported for
  each arm.
- **S3 (specificity of the no-message running keys).** Not a gate; recorded as the expected PRESENT that makes the
  reading's non-message clause necessary.

## 6. Pre-written readings
- **PRESENT (arm X, P̂ descriptive).** "Token identity in Currier B depends on the exact running word count across line
  breaks within paragraphs (UP) / pages (UF): same-type pairs fall at gaps that are multiples of P̂ more often than the
  intervening-length null allows (z, p). A running-key carrier makes this signal; so does a running-count habit
  without a message (fixed-lag copying in running text, a cycle that does not reset at line breaks), so PRESENT is not
  a message, not a decipherment and not a cipher." Follow-ups (harmonics, folio halves, sections) are descriptive; any
  mechanism reading is echo-class and needs the user's sign-off.
- **not PRESENT (arm X).** "At the sensitivity of §5 (certified or measured), same-type pairs in B are not concentrated
  at multiples of any P in the arm's range beyond the null." Never "B is not a carrier", "no payload" or "no message".
  Outside the test: frequency-balanced homophonic tables; counters that slip often (power by ε); P outside 5–40
  (paragraph restart) or 5–120 (page restart); counts restarting at every line (PHASE_816); keys on glyph counts;
  nulls that do not advance the counter; word-level running keys; disjoint tables (§1, scoped out).

## 7. Locked descriptives on B (same run; no call)
- The z(P) profile of each arm, P̂, and the observed / null-mean A at P̂.
- Harmonics: z at 2P̂ and 3P̂ (when in range).
- Folio halves (by order of first appearance, as PHASE_816): T and P̂ per half.
- The pair counts per arm.

## 8. Exposure and blindness
- B's skeleton (positions, line lengths, paragraph and line classes) was used for the code checks of §2 and for the
  carriers (§3), as in PHASE_816. B's per-place and global token counts feed the carriers (a position marginal, the
  exposure class of PHASES 775 and 816).
- No pair, gap or periodicity statistic has been computed on B's tokens. Known B facts used at design: C2085's
  adjacent-repeat rate (registered), B's skeleton sizes (paragraph median 37 positions, 4 lines; page median 290).

## 9. Procedure
1. Lean-expert design audit of this v1 (`results/audit/lean_design_audit_v1.md`); fixes before any control is scored.
2. Design calibration (`cal817.py design`); S1 checked; revise and re-run if it fails.
3. Certification (`cal817.py cert`); S1 and S2 applied mechanically (`certify817.py`).
4. Confirmation pass (lean-expert), smoke, lock (tag `phase817-lock`, input checksums).
5. One run on B (`run817.py`), raw results committed, lean results check, write-up.
