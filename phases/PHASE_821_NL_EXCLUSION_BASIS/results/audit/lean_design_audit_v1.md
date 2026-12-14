# PHASE_821 pre-registration v1: lean-expert design audit (2026-12-13)

**Verdict: REVISE.** Not ready to freeze. D1–D4 are BLOCKING and must change in v2. None of them needs a redesign of
the statistic or the panel. D5–D15 (SHOULD) belong in v2 too, because after the freeze any change is a declared
deviation.

**Scope.** I read PRE_REGISTRATION v1, SCOPING v2.1, my scoping audit, MANIFEST (b)–(d) and `core782.load_b`. I also
checked the ZL marker format: paragraph ends are `<$>` on `=` loci. I computed no NL or B statistic and ran no script.

**Carry-over of the scoping audit.**
- Findings 2, 3, 5 and 8 are carried over.
- Finding 1: carried over, with the declared P5 departure (see D7).
- Finding 4: the gate drops the 12-hand, 3-genre and compilation minimums (D12). The class route weakens rule (b)
  (D2).
- Finding 6 is partly carried over:
  - initial and final plants are not separated, and there is no final B-matched strength (D10);
  - the per-corpus null gate (C1) cannot fail (D8);
  - the adversarial map for the unit-level statistics and the Codex Seraphinianus anchor are dropped silently (D20).

---

## BLOCKING

### D1. The C3 N rule removes texts after NL values are seen
- C3 detection is measured against each unplanted text's 97.5th percentile, so the rule runs on real NL G_edge at
  calibration. If p = 0.4 is underpowered, N rises and the texts below it go descriptive.
- Which texts would go is foreseeable now. The five smallest are ita. 583 (2,135), ita. 79 (2,404), Arsenal 1046
  (2,464), lat. 6395 (3,171) and fr. 1376 (3,910).
  - All five are line-unit verse.
  - Between them they hold all of Latin and two of the three Italian texts.
  - Verse with case kept is the class most likely to bind rule (a).
- So a power failure would mechanically remove the comparators most likely to be high. This contradicts §5 ("no text
  is removed … except by failing C1").
- Low power alone cannot produce a false OUTSIDE: it widens the NL intervals and yields UNRESOLVED. Only the removal
  step can bias the call.
- **Change.**
  - Fix N at the freeze from analysable-token counts (the current rule without its "raise" clause).
  - C3 reports power and removes nothing. Delete "N is raised under the §6 C3 power rule" and "Texts below the new N
    move to descriptive".
  - If more power is wanted, declare now, as the alternative, pairwise matched N for rule (a):
    - B is subsampled to each text's own N_j = min(count rounded down to 100, 6,000) and compared with that text;
    - (b) stays at the common N_min.

### D2. The class route and rule (b) are under-specified
- **OUTSIDE FOR CLASSES needs only (a); (b) is merely "reported".**
  - The non-L texts are 2, 5, 6, 16, 22 and 23: 6 texts in 5 languages.
  - A new text of that class beats the class maximum by chance with probability about 1/7. The scoping rule required
    both (a) and (b).
- **The labels overlap.** One L text above B's 97.5th percentile makes INSIDE true, while the non-L class can meet
  OUTSIDE FOR CLASSES at the same time. No precedence is given.
- **The scale switch ("log y if every NL point is above 0") is data-decided and discontinuous.** One prose text at
  −0.001 flips the scale. G_edge is an excess and can be ≤ 0, and on the log scale near-zero texts inflate σ̂².
- **E has a single text** (Runtingerbuch), and once unit edges are dropped it is effectively run-on.
- **Change.**
  1. Use two decision classes: L (line-unit) and N (R ∪ E ∪ mixed).
  2. Fit one REML model on the **linear scale, fixed now**: y = μ_c + a_i + e_ij. The class c is a fixed effect, and
     τ², σ² and s_ij² are shared across classes as now. The per-class 99% new-language bound is
     μ̂_c + t(0.99, I − 2)·√(τ̂² + σ̂² + Var μ̂_c).
  3. Label each class:
     - OUTSIDE_c: B's 2.5th percentile is above every class-c text's 97.5th percentile and above the class-c bound;
     - INSIDE_c: B's 97.5th percentile is below the point of some class-c text;
     - UNRESOLVED_c otherwise.
     - A class needs ≥ 5 texts in ≥ 3 languages to be called OUTSIDE.
  4. Overall label:
     - OUTSIDE if both classes are OUTSIDE;
     - OUTSIDE FOR CLASSES if exactly one is;
     - otherwise INSIDE if any class is INSIDE, else UNRESOLVED.
     - Report every class's label, and key §8 to these labels.

### D3. The unit-edge rule depends on markup, and B has no last-line flag
- **"Paragraph, stanza, poem … as marked" changes what is measured with the source encoding.**
  - The HTR ground-truth sources (texts 11, 12 and 17–21) encode no stanza or paragraph units, so they would drop no
    lines.
  - TEI sources that mark metrical stanzas would drop 50% of lines in cuaderna vía quatrains (texts 7 and 8), 67% in
    terza-rima tercets and 25% in ottava rima.
  - The choice also decides whether the small texts pass the 1,500-token floor.
- **The rationale does not transfer to verse.** B's paragraph-last lines are dropped because they are short and carry
  closure forms (C1237, C1240). Stanza-final verse lines are neither.
- **B has no last-line flag.** `load_b` sets `first` from `<%>` but discards `<$>` and the `=` locus, so "reused
  unchanged" cannot drop B's paragraph-last lines.
- **Change: one visual rule, written in the pre-registration.**
  - A unit starts at a line that opens a visually marked block, as encoded: a drop-capital, decorated or enlarged
    initial, a paraph, or the first line after a heading, rubric or blank.
  - It ends at the line before the next start, or before a heading or the end of the text zone.
  - Metrical stanzas without a visual opening are not units.
  - In B, a unit starts at `<%>` and ends at the `=` locus or `<$>`, read by a new wrapper; `load_b` itself stays
    unchanged. State the rule for mismatches.
  - CORPUS_SPEC maps each source onto this rule.
  - The build reports each text's retained-line fraction (a count), and the 1,500-token test uses it.

### D4. String tie-breaking breaks the map invariance
- "Ties broken by type string" makes V_X depend on spelling at the coverage boundary, where Zipfian ties are common.
  A one-to-one word map can then change G_edge. C2 would fail, and §4.2's claim, which is what lets this statistic
  address R_NL, is false as written.
- **Change.**
  - V_X = all types with frequency ≥ f*, where f* is the largest frequency at which cumulative coverage reaches X.
    All ties go in.
  - Order features by (frequency descending, first-occurrence index). Nothing iterates in string or hash order.
  - Seed from the text's integer index in the frozen list, not from a string hash, and fix PYTHONHASHSEED.
  - C2 then holds bit for bit.

---

## SHOULD

### D5. Build features and the null inside the replicate
- Whole-text frequencies tie feature resolution to text size and heterogeneity. In Baena (148k), Kaufmann (190k) or B
  (section-specific vocabulary, C909 and C941), window-frequent types get pooled into bands while absent types keep
  identities. For a text used whole, the features fit the sample itself. The net direction is not known in advance.
- **Change.**
  - Compute V_X and the bands from the replicate's N-token sample (both halves, position-blind). The null uses the
    same construction, so e stays centred.
  - Permute the window's lines before resampling pages, so duplicated pages carry the same permutation as in the real
    sample.

### D6. Bits per token favour B against long-line texts
- The ceiling of the per-token edge gain is about h(1/L): 0.59 bits at L = 7, 0.47 at 10, 0.38 at 13.5.
  - Short-line verse is favoured, which is conservative.
  - Texts with longer lines than B are penalised, which is anti-conservative. Petrarch has 13.5 tokens per line.
- **Change.** Require OUTSIDE, overall and per class, also on ê = e / H_base, where H_base is the scored tokens' mean
  baseline log-loss. This is a conjunction, so it can only make OUTSIDE harder. Report mean L per text.

### D7. The P5 departure
- "More texts can only make it harder" holds for (a) but not for (b). Added texts move μ̂ and σ̂, and a low,
  homogeneous group can lower the bound.
- C2091's P5 needs the text laid into B's 21,610-token skeleton, so it is undefined for most panel texts.
- **Change.**
  - Require (b) on the full panel and also on the P5 < 8 subset, if that subset holds ≥ 10 texts in 5 languages;
    otherwise report it only.
  - Define P5 for short texts before the freeze, for example repeated 5-windows on the first n_text tokens of B's
    skeleton, with the threshold scaled by n_text / 21,610.

### D8. C1 cannot fail
- A permuted copy has E[e] = 0 by exchangeability, and its percentile interval covers its own centre almost surely.
  Rotation and re-cut controls are equivalent to permutation for a unigram feature model.
- None of these catches what broke GER-BR1500 in PHASE_820: residual split fragments and edition lineation.
- **Change.**
  - Call C1 a code check with no removal role.
  - Make the build-stage split screen (marked + lexical + fragment-start ≤ 0.03) an explicit per-text gate, recorded
    at the freeze.
  - Add a descriptive variant that drops the lines on either side of each flagged boundary.

### D9. C4 compares the wrong groups
- "R/E" pools an entry text (lines begin "It̄") and a filler-justified text (Kaufmann) with run-on prose.
- With case kept, L can win through line-initial capitals alone. So a pass need not show line organisation, and a
  fail can come from the E or filler texts.
- **Change.**
  - Compare L against pure run-on texts only: 5, 6 and 23, plus 16 if kept.
  - Use the case-folded, fillers-dropped variant. Report e_init and e_fin separately.
  - A redesign after a C4 failure is NL-unblind and must be declared as such.

### D10. Specify C3 fully
- Run initial, final and combined arms separately (scoping finding 6), and define "p = 0.4 detected" (rate ≥ 0.8 in
  that text).
- Add a final B-matched strength from C2089: -m at line end 0.205 against about 0.007 mid-line, so p_B,fin ≈ 0.20.
- Add a full-rule power check: plant at p_B and at 0.4 into each class's median-G text, run (a) + (b) against the
  rest, and report how often the planted text reads OUTSIDE.

### D11. Replicates
- At R = 400 the Monte Carlo SE of a 2.5% quantile is about 0.13 replicate SD; at 1,000 it is about 0.085.
- **Change.**
  - Set R = 1,000 for B and every decisive text.
  - Fix the percentile method.
  - Optionally average four null permutations per replicate.
- Multiplicity: (a) is an intersection over texts and needs no correction.

### D12. Panel and token rules
- **Serrure (16).** The edition says the manuscript's word division is often unclear. That is the same reason
  Arabic went descriptive: move Serrure to descriptive, or state the criterion that separates the two cases.
- **Vanden Stock (15).** Its layout is unresolved (the summary says prose, the XML encodes verse), and only 0.5% of
  its tokens carry an abbreviation sign. Verify both before the freeze and assign its class.
- **§6 gate.** Restore the 12-hand, 3-genre and compilation minimums, and re-check them after any removal.
- **Case.** Keep case only where the source documents manuscript case; otherwise fold it, and declare this per source.
- **Punctuation.** Removing it deletes verse-final puncti, whereas the equally non-word fillers are kept. Removal is
  the anti-conservative choice.
  - Add a punctuation-kept variant to §7.
  - Name "punctuation removed" in the scope sentence.
- **Numerals** (for example the account sums at the Runtingerbuch's line ends): declare them as kept written forms.

### D13. B side
- **Interior unreadable tokens** (`None`; NL `<unclear>`): count them in L, give them one "unreadable" feature and do
  not score them. Drop lines with an interior `<gap>` of unknown length. Use the same rule for B and NL.
- `load_b` turns `@nnn;` rare-glyph codes into unreadable tokens, so lines with a rare-glyph edge token are dropped
  (conservative). Declare this.
- **Descriptive B variant:** keep only lines whose edge tokens are read identically in ZL and H, to check for
  edge-local transcription noise.
- Add an exposure guard on B (the PHASE_782 pattern), and hash ZL_official.txt at the freeze.

### D14. Fit robustness (the PHASE_810 lesson)
- One fixed prior can underfit corpora whose positional types are strong but sparse.
- **Change.**
  - Report G at prior SD 0.5, 1 and 2, and at X 0.5, 0.6 and 0.7. If any setting changes the label, register it with
    "(fragile)".
  - Use Newton with backtracking. A replicate that does not converge in 50 iterations is re-run damped and logged.

### D15. Outcome wording (§8)
- **The OUTSIDE row must also state:**
  - the matched N and the ZL track;
  - the line filters, including the D3 unit rule;
  - the written-form rules;
  - the composition: verse share, Latin verse only, Latin-script prose only German and Middle Low German;
  - the period mix;
  - "an axis chosen knowing B's values".
- **Registry wording.**
  - Replace "the flag is closed" with "C132 is restated to [scope], with [row] as its basis".
  - Drop "CLOSED" from C132's title.
- **Add a BELOW label** (B's 97.5th percentile below every text's 2.5th), declared now as descriptive, with no
  exclusion claim.
- **INSIDE** is a union over 23 texts, so false INSIDE is somewhat inflated. It leads to the conservative rescope,
  which is acceptable; state it.

---

## NOTE

### D16. Interval asymmetry
- Texts used whole have no window-location variance in their intervals; B and large texts do.
- B's lower tail is conservative, but small texts' upper tails are understated in (a).
- Report each text's interval width and the number of distinct pages per half. Also check (a) with each NL text's
  upper limit taken as its median plus the larger of its own half-width and the panel's median half-width.

### D17. Type-token ratio
- At matched N, high-TTR texts have sparser identity features. B's high TTR (C2085) works against B.
- Report types per N.

### D18. Windows
- Draw the window start uniformly over feasible starts, with no wrap.
- Apply "< 10 units → 20-line blocks" per window, not per text, for NL and B alike. Windows from texts with large pages
  may hold only 4–6 pages.
- Truncate whole lines only, and state how unequal halves are handled.

### D19. Leaf sharing
- Alternating sides puts the recto and verso of one leaf into different halves. B's leaf-level likeness (C1977,
  C1978) and folio vocabulary (C531) may help its held-out fit.
- Report a variant that splits the halves by leaf.

### D20. Order and logging
- **Commit at the freeze:** CORPUS_SPEC, the build and analysis scripts, and the hashes. Before the freeze, run a smoke
  test on synthetic data only.
- **Commit at the lock:** the calibration outputs (per replicate: window, draws, g, g_null, e_init, e_fin and
  iteration counts).
- **Seeds:** `SeedSequence([text_index, replicate, arm])`.
- **Declare:**
  - that abbreviation-sign granularity varies by source;
  - that the scoping items in D10 and D20 were dropped.
