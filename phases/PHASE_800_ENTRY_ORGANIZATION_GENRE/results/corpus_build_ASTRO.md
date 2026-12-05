# PHASE_800 corpus build: ASTRO (astrology, calendar, prognostication)

**Date:** 2026-12-04. **Spec:** `CORPUS_SPEC.md` v2. No Voynich data was read. No PHASE_800 feature was computed;
the figures below are the validator's size counts plus structure counts (entries with more than one sub-entry).

Cleaned files are in `external/phase800_corpora/_clean/<work_id>.json` (git-ignored). Four are research-only (CC BY-NC-SA
OSTA texts) and must never enter the repository.

## Summary table

| work_id | family | lang | entries | tokens | median tok/entry | sub-entries | break_basis | attested breaks | validator | quality notes | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| compost_ptholomeus_1530 | kalender_bergiers | en | 75 | 24,073 | 265 | yes (49% of entries >1; ¶ paragraphs, sub-heads) | printer | 75/75 (1.00) | OK, no warnings | clean TCP; medical/physiognomic chapters kept and listed (e0015-e0020, e0074-e0075); ch. 40 is head-only (its words only in `group`) | USABLE |
| godfridus_1554 | godfridus_errapater | en | 51 | 8,177 | 92 | yes (16%) | printer | 51/51 (1.00) | OK, no warnings | damaged print: 306 illegible letters dropped, 36 illegible words; a missing page after part 8; uroscopy inside part 11; onomantic tables and the Sphere of Plato removed; moon days have label only | USABLE WITH CAVEAT |
| erra_pater_1545 | godfridus_errapater | en | 28 | 2,730 | 82.5 | barely (4%) | printer | 28/28 (1.00) | OK, no warnings | very small; formulaic month and weekday entries | USABLE WITH CAVEAT |
| kalender_shepherdes_astro | kalender_bergiers | en | 85 | 24,306 | 216 | yes (45%) | printer | 85/85 (1.00) | OK, no warnings | hand-selected astro/calendar subset (26 of 63 top-level divisions; list in `removed`/`notes`); one verse poem (e0005); Latin computus mnemonics inside e0002-e0004; ~600 illegible letters in the whole TCP file | USABLE WITH CAVEAT |
| firmicus_mathesis | firmicus_mathesis | la | 175 | 112,966 | 382 | yes (89%; web paragraphs + italic sub-rubrics) | editor | 141/175 (0.81) | OK, no warnings | Book VII not proofread on LacusCurtius, IV and VI partly; 88 headings are rubrics the editors bracket as not Firmicus's; editorial apparatus stripped | USABLE WITH CAVEAT |
| hyginus_astronomica | hyginus_astronomica | la | 110 | 21,304 | 119 | partly (26%; web paragraphs) | editor | 0/110 (0.00) | OK; 2 WARN = content words ("caput") | numbering and captions are the modern edition's; 32 run-in captions left in text (heading empty); two entry kinds (myths II, star lists III) | USABLE WITH CAVEAT |
| repertorio_tiempos_1492 | repertorio_lunario | es | 56 | 10,340 | 171.5 | yes (38%; % marks) | author | 56/56 (1.00) | OK, no warnings | follows the OSTA/HSMS item division, so the calendar months (e0043-e0054) and two table-instruction sections are here; saints' tables removed | USABLE |
| lunario_granollachs_1495 | repertorio_lunario | es | 60 | 4,680 | 79 | barely (3%) | author | 60/60 (1.00) | OK, no warnings | 56 formulaic year entries (feasts, eclipses, dominical letter; label only, no heading) + 3 feast sections + 1 note; lunar tables removed | USABLE WITH CAVEAT |
| judizios_estrellas | alfonsine | es | 178 | 210,124 | 437.5 | yes (62%; painted initials) | author | 178/178 (1.00) | OK; WARN = "capitulo" in running text | chapter numbering continuous in all 5 books; 101 inner rubrics kept as sub-entry starts; chapters very uneven (44-10K tokens) | USABLE |
| libro_cruzes | alfonsine | es | 90 | 105,922 | 425.5 | yes (100%; median 13, many short diagram descriptions) | author | 90/90 (1.00) | OK; WARN = "caput" (Dragon's Head) | two rubricated levels (59 main chapters as `group`, 31 sub-chapters); 3 lost leaves; 6 main chapters lack a rubric; 654 diagram-intro rubrics as sub-entry starts | USABLE WITH CAVEAT |

Tokens are the validator's letters-only count. **Break check:** every file has "break check (<level>): 20/20 correct,
seed 800" in its notes; all 200 sampled breaks were true breaks in the source.

## What a reader must know

1. **Combining macrons split words under a letters-only tokenizer.** Abbreviations are kept unexpanded as the spec
   requires: TCP abbreviation strokes, and OSTA abbreviations that the transcribers had expanded (`q<ue>`), are written
   as the abbreviated letters plus U+0304 (q̄, cap̄lo). Where no precomposed letter exists, the mark stays a combining
   character, and `[^\W\d_]+` (the validator's tokenizer) splits the word there. Inflation of the token count:
   judizios_estrellas 6.0%, libro_cruzes 2.4%, repertorio 1.2%, lunario 0.6%, others ≤0.1%. **The central tokenizer
   should treat combining marks (U+0300-U+036F) as word characters**; the token figures above are then 198,189
   (Judizios), 103,469 (Cruzes), 10,218 (Repertorio) and 4,651 (Lunario).
2. **Entry counts differ from the feasibility report** for clear reasons:
   - Lunario 60, not 75, and Repertorio 56, not 45: the HSMS item boundary puts the calendar (fol. 27r-42r) in the
     Repertorio item; drop e0043-e0056 of the Repertorio for its chapters only.
   - Judizios 178, not 215: the probe counted rubrics that are not chapter starts.
   - Cruzes 90, not 95: entries are rubricated chapters and sub-chapters; 59 main chapters.
   - Firmicus 175: Book VII split at its 25 anchors (each opens with a transmitted rubric); four labelled proems removed.
   - Kalender 85: the subset is bigger than the inventory's estimate because the astrology chapters 31-44 are kept whole.
3. **Two-level works** (`group` filled): Compost and Kalender (chapter → sign/star/planet/month), Godfridus (part →
   day), Erra Pater (section → month/weekday; only 5 groups), Firmicus and Hyginus (book → chapter; 7 and 4 groups),
   Judizios (book → chapter; 5 groups), Cruzes (main chapter → sub-chapter; 59 groups). In every case the finer level
   passed the 20-break check, so the finer level is the primary entry. Repertorio and Lunario have one level.
4. **Headings** follow v2. `heading_label` holds chapter formulas ("Capitulo .xvi.", "El .xij. capitulo fabla"), bare
   day and year labels ("The .iii. daye.", "Año. Mil. cccc. lxxxxv."; heading then empty), and Firmicus/Hyginus
   numerals. Only one `heading_verse` exists in the set: the Latin psalm opening Kalender ch. 31. The Latin planet
   descriptions in the Kalender are figure captions in the TCP and are removed with the figures.
5. **Gaps.** Following the coordinator's fix, TCP `<gap>` elements put no text in the output. An illegible-letter gap
   gives nothing, so the word joins up without that letter. A gap for a whole word or more, a printed symbol or a
   missing page gives a word break. No "•", "〈◊〉" or "non-Latin" remains in any of the ten files.
6. **Content choices to revisit if a stricter genre is wanted:**
   - Compost: the medical chapters (bones, phlebotomy, signs of health, physiognomy) are kept, because the work is one
     compost.
   - Godfridus: the uroscopy inside part 11 is kept, because it has no head of its own.
   - Kalender: the selection is listed division by division in the file.
   All three are named by entry id in the notes.
7. **Licences.** Repertorio, Lunario, Judizios and Cruzes are CC BY-NC-SA 4.0 and marked `research_only`. Firmicus
   (LacusCurtius, public-domain text) and Hyginus (The Latin Library, no licence stated) are marked `open`. The
   Hyginus page names no edition.

## Further dependence (for the family table)

No dependence across the spec's families was found. Within families the links are confirmed:
- Compost ↔ Kalender: shared text, often word for word (fixed stars, planets, twelve-sign nativities, spheres,
  seasonal regimen, the twelve ages).
- Godfridus ↔ Erra Pater: shared topics, not the same wording.
- Repertorio ↔ Lunario: the Repertorio calls itself additions to the Lunario.

For future additions, these would belong to existing families:
- other versions of Ibn Abi l-Rijal (the Latin *Liber completus*, the Portuguese) → alfonsine;
- other Granollachs lunari → repertorio_lunario;
- the French *Compost et kalendrier des bergiers* → kalender_bergiers.

Godfridus and Erra Pater share topics with the Kalender family (complexions, seasons, bloodletting days), but no
verbatim overlap was seen. This was not checked systematically.

## Files and scripts

Build scripts are in `phases/PHASE_800_ENTRY_ORGANIZATION_GENRE/scripts/corpus/`; run each with `python -I`.
- One script per work: `build_<work_id>.py`.
- `astro_common.py`: shared TEI and JSON helpers. TCP files are parsed with xml.etree only after a check that no
  DOCTYPE or entity is declared.
- `osta_common.py`: the HSMS/OSTA transcription-code converter and the section stream.

Each script prints what it removed. The exploration helpers stayed in the session scratchpad.
