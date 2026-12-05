# PHASE_800 corpus inventory: can the comparison texts be cut into entries?

**Date:** 2026-12-04. **Scope:** a feasibility check for the "Genres and comparison texts" section of
`PRE_REGISTRATION.md` (DRAFT v0). No Voynich transcription data was read or analysed. No text was fully segmented:
entry counts are estimates from heading markers, checked by reading samples.

## How the figures were made

- **Tokens** are letters-only words (`[^\W\d_]+`), counted inside entries. Front matter, indexes and registers are
  excluded where they could be cut. Counts include residual noise (OCR garbage, `@@DIV` marker lines of about
  2–4 tokens per entry in EEBO-TCP conversions), so treat them as ±5%.
- **Entries / median tokens per entry** come from `scripts/entry_probe.py` (split at a heading regex) or a short
  purpose script (listed at the end). Where a regex catches only part of the true headings this is said, and the
  likely true count is given.
- **Sub-entries** means paragraphs or rubricated parts inside an entry made by the author or printer. Blank-line
  blocks that are page breaks or OCR line wrapping are not counted as sub-entries.
- **Segs 20/32/95** is the number of disjoint segments a text can give at the entry counts of the Voynich units
  B-Bio (20 folios), B-H (32) and A-H (95). B-S (289 paragraphs as entries) is discussed separately, because almost
  no comparison text has that many entries.
- **Verdicts:**
  - **USABLE**: entries come from the text's own markers, with mechanical cleanup only.
  - **USABLE WITH WORK**: needs real work first, such as OCR normalization, stripping apparatus, curating headings,
    separating parallel-language pages or repairing line order.
  - **NOT USABLE**: too small, no entry structure, unreadable, or terms forbid the use.
- **Downloads** are in `external/phase800_corpora/<short_name>/`, which is git-ignored and never committed. Each
  holds the raw file and, where cleaned, `<short_name>_clean.txt`. Local texts are in `sources/`. The Gaskell &
  Bowern (G&B) texts were read from `external/gaskell-bowern/data/meaningful.zip` without extracting them.

## Summary: which genres reach 3 texts in 2 languages

| Genre | USABLE texts (language) | USABLE WITH WORK (language) | 3 texts in 2 languages? |
|---|---|---|---|
| HERBAL | Brunschwig 1500 Part 2 (de); Puff 1501 (de, small); Hildegard *Physica* I (la); Copland herbal 1552 (en); Turner *New Herball* 1568 (en) | Pseudo-Apuleius (la); *Livre des simples* / *Circa instans* (fro); Pliny NH 20–27 (la); Avicenna *Canon* II (ar); Brunschwig 1512 simples (de) | **YES.** The Latin herbal gap is filled (Hildegard; Pseudo-Apuleius with work). |
| RECIPE | *Treasure of pore men* 1526 (en, medical); *Forme of Cury* (enm, culinary); *Buch von guter Speise* (gmh, culinary, small); *Liber de coquina* (la, culinary) | Antidotarium Nicolai (la, medical, light work); Brunschwig 1512 Book V (de, medical); Henslow MSS (enm, medical); Secreta Alberti (en, mixed) | **YES.** Medical-only also passes (la, en; de and enm with work). |
| TREATISE | *Della pittura* (it) | Rupescissa (la); Theophilus (la); Pseudo-Lull Testamentum (la, three works) | **YES, but fragile.** Every Latin treatise needs OCR or layout work. The only clean text has editorial section numbers. |
| RECORDS | none | *Acta facultatis medicae* (la); Tichtel diary (la); Annals of the Cakchiquels (cak, annal half only) | **BORDERLINE.** Three texts in two languages only if all three survive cleanup. The second language rests on one text whose sections are numbered by the editor. Adding a year-entry annal is recommended. |
| ASTRO / CALENDAR | *Compost of Ptholomeus* 1530 (en); Godfridus 1554 (en); Erra Pater 1545 (en, tiny); Hyginus (la, classical); Repertorio + Lunario 1492/95 (es); Alfonso X *Lapidario* (es, genre flag) | *Kalender of Shepherdes* 1570, astro subset (en); Firmicus *Mathesis* (la, late antique); *Libro de las cruzes*, *Judizios* (es, treatise-like); Boorde *Pryncyples* (en) | **YES** (en + es). Strictly calendrical entries come from Godfridus, Erra Pater, the Kalender subset and the Repertorio/Lunario. **German is a gap.** |
| REGIMEN / BATHS / WOMEN'S MEDICINE | Boorde *Dyetary* 1542, Elyot *Castel* 1539, *Byrth of Mankynde* 1540 (en); *Sevillana medicina* 1545, Carbón 1541, Núñez 1580 (es) | Paynell *Regimen* 1528 (en); Tacuinum canons 1531 (la); Rösslin *Rosengarten* (de); Herr 1533 (de, dependent); Méndez 1553 (es) | **YES** for the combined genre and for regimen alone. **NO for baths:** no clean per-bath treatise was found in any language. **NO for women's medicine alone:** three of its four texts are one Rösslin family. |

Genres that are NOT placement options but were found on the way:
- bestiary (Aberdeen, la);
- book of secrets (Secreta Alberti, en);
- astro-lapidary (Alfonso X *Lapidario*, es; counted above under ASTRO with a flag, but its entry form, one stone per
  degree with properties and virtues, is close to materia medica).

## Findings that bear on the design (for the audit)

1. **B-S cannot be matched at 289 entries per segment.** Only a handful of texts have 289 or more entries: Turner
   453; *Lapidario* 455; Henslow about 425; Avicenna II about 370; *Treasure* 363 as recipes; Brunschwig 1512
   Book V about 700 at recipe level; Pliny in English 817; Tichtel about 450 day entries, with uncertain boundaries. No REGIMEN or RECORDS text qualifies cleanly. B-S needs
   a smaller segment size (for example several 30–60-paragraph windows of the unit), or its placement rests on a few
   texts.
2. **A-H (95 entries) excludes REGIMEN.** Only Paynell (117 sections, editorial) gives a 95-entry segment. Most astro
   texts give 0–1. For A-H the genre set at 95 entries is in practice HERBAL, RECIPE, ASTRO (*Lapidario*, *Judizios*)
   and TREATISE/RECORDS with 1–2 segments each. B-Bio (20 entries) is the size at which every genre has many
   segments.
3. **Text families must be held out together.** A family left partly in the training set would leak the held-out
   text's style:
   - Rösslin *Rosengarten* (de), *Byrth of Mankynde* (en) and Núñez (es);
   - Tacuinum canons (la) and Herr (de);
   - Brunschwig 1500 and Brunschwig 1512;
   - Pliny Latin and Pliny English;
   - *Livre des simples* and any Latin *Circa instans*;
   - the three Pseudo-Lull works (Testamentum, Liber Mercuriorum, Practica de furnis), if they are counted as separate
     texts.
4. **Genre and language are partly confounded.** ASTRO is mostly English plus Castilian, REGIMEN mostly English plus
   Castilian, TREATISE mostly Latin, and RECORDS Latin plus Kaqchikel. The E1–E3 transforms do not remove language.
   A leave-one-language-out check inside Stage 1 would show whether the classifier separates genre or language.
5. **Some entry boundaries are editorial, not the author's.** Examples:
   - Pliny's chapters (Renaissance and Mayhoff divisions);
   - *Della pittura* §§1–63;
   - Brinton's numbering of the Cakchiquel annals;
   - Paynell's verse-plus-commentary sections;
   - the Physica chapter numbers, which are Migne's, although the plant headings are original.
   Features that use the boundary (O1, O2, D2, S1) partly measure the editor in these texts.
6. **Tokenizer caveats:**
   - Kaqchikel (Brinton's orthography) uses the digits 4 and 9 as letters, so a letters-only tokenizer breaks words.
   - EEBO-TCP texts need ſ → s, superscript letters rejoined ("y e" → "ye"), and drop-cap splits rejoined
     ("G Arleke" → "Garleke").
   - In the HSMS and OSTA Castilian texts, Roman numerals become letter tokens and "&" disappears.
   - In 16th-century OCR (Rupescissa, Tichtel), the long s is read as f.
   Hapax-based features (D1, V1) are the most sensitive to all of these.
7. **Sub-entries are uneven.** Strong author-made sub-entries exist in:
   - Brunschwig 1500 (lettered virtues A, B, C);
   - Turner ("The Vertue of …" parts);
   - Pseudo-Apuleius (numbered cures);
   - *Livre des simples* (numbered paragraphs);
   - Avicenna II (rubrics *al-māhiyya*, *al-ikhtiyār*, *al-ṭabʿ*, *al-khawāṣṣ*);
   - G&B Cruydeboeck (Gheslacht, Plaetse, Tijt, Naem, Natuere, Cracht);
   - Brunschwig 1512 Book V (recipes in an ailment chapter);
   - *Treasure of pore men* (recipes in body-region groups);
   - Acta (meetings inside a dean's term);
   - Rösslin (¶ Item).
   Many others have only editorial paragraphs or none. H1 (first sub-entry) can be computed on a subset only.

## HERBAL

| Text | Lang | Date | Source | Entries | Tokens | Median tok/entry | Sub-entries | Segmentation marker | Problems | Segs 20/32/95 | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Brunschwig, *Liber de arte distillandi de simplicibus*, Part 2 (waters, one per plant or simple) | de (ENHG) | 1500 | `sources/brunschwig_1500/brunschwig_1500_corrected.txt` (OCR corrected from the IA/Dibner copy) | ≈205 (211 heading-like lines; 158 followed by a woodcut; PHASE_780 has a curated list of 148 woodcut entries) | ≈81K | ≈280 | **yes**: description paragraph, then lettered virtues A, B, C… (78% of entries have 2 or more) | isolated heading line "Von X wasser" (a few without "Von") between the lines "Von ampfer wasser" and "Hie endet sich das iii. buch" | heading regex also catches body lines ending in "wasser", so the list must be curated; early pages keep OCR line wraps with split words ("kriechisc hen", "latini schen"); "UNCLEAR" markers; `[WOODCUT]` and page lines to drop | 10/6/2 | USABLE WITH WORK |
| Puff von Schrick, *Büchlein von den ausgebrannten Wassern* | de | 1501 (Ulm) | `sources/puff_von_schrick/puff_1501_german.txt` (transcribed from page images by an agent, 2026; colophon present, so complete) | 52 | 3.9K | 64 | partly ("Item" paragraphs) | isolated line "Von X wasser." | small; transcription not checked against a scholarly edition; index pages at the front | 2/1/0 | USABLE (small) |
| Brunschwig, *Liber de arte distillandi de compositis*, commentary on theriac simples (Book I, Cap. XXVI–XXXVI, pp. 334–410) | de | 1512 | `sources/brunschwig_1512/brunschwig_1512_assembled.txt`, lines ≈19,519–22,513 | ≈150–180 | ≈18K | ≈60–100 | no | none: each entry is a paragraph beginning with the simple's name ("Rosa Latinisch…", "Ameos ist…") | entries start at an unmarked paragraph, and some simples run over 2–3 paragraphs, so boundaries need hand curation; a synonymy commentary rather than a herbal; page lines inside paragraphs. The 1512 book has no herbal part proper: Books II–V are therapeutic (see RECIPE) | 8/5/1 | USABLE WITH WORK |
| Hildegard, *Physica* Book I *De plantis* (Book III *De arboribus* as an extra) | la | c.1150–58; Migne PL 197 | `external/phase800_corpora/hildegard_physica/` (Corpus Corporum txt) | I: 230; III: 62 | I: 25.6K (after stripping); III: 11.3K | I: 86.5; III: 120 | no (blank lines are edition artefacts) | "CAP. N.--DE X" | 21% of raw Book I tokens were bracketed variants and 1533 additions (stripped in `_clean`); page markers; a few stub chapters | I: 11/7/2 | USABLE |
| Pseudo-Apuleius, *Herbarius* | la | 4th c.; Howald–Sigerist CML IV 1927 | archive.org `corpusmedicoruml4192unse` → `pseudo_apuleius_cml4/` | 130 (regex catches 103) | ≈36K raw, apparatus included | ≈264 raw | **yes**: numbered cures "1. Ad capitis dolorem." | "CXXX. HERBA BASILISCA"; sub-entries "N. Ad …" | critical apparatus and source notes inside the OCR page by page; running heads; OCR errors | 6/4/1 | USABLE WITH WORK (heavy) |
| *Le livre des simples medecines* (Old French *Circa instans*) | fro | 13th-c. MS; Dorveaux 1913 | archive.org `b31364317` → `circa_instans_fr_dorveaux/` | ≈171 (the MS lacks its first 7 chapters) | ≈58K | ≈293 | **yes**: numbered paragraphs (description, then "Contra …" uses) | all-caps heading line (OCR letter-spaces it: "A LUIS NE") | footnotes use the same "1." numbering as the paragraphs; folio refs; moderate OCR noise; Wellcome tag "possibly in copyright" (PD in US and FR) | 8/5/1 | USABLE WITH WORK |
| *A boke of the propreties of herbes* (Banckes tradition), Copland ed. | en (EModE) | 1552 (text of 1525) | EEBO-TCP A03040 → `copland_herbal_1552/` | 208 | 22.5K | ≈64 | no | TEI `div type="herb"` + `head` | abbreviations and combining macrons break tokens; `_` gaps | 10/6/2 | USABLE |
| Turner, *A New Herball*, parts I–III | en (EModE) | 1551–1568 (1568 ed.) | EEBO-TCP A14059 (CC0) → `turner_herbal_1568/` (found by the regimen search; renamed from `turner_baths`) | 453 | ≈249K | 388 | **yes**: "The Vertue of X" and similar `part` divs, ≈7 blocks per entry | TEI `div type="plant"`, head "Of Follfoote / or Asarabacca." | drop caps split from the word ("A Sarum", "G Arleke"); some line-end word splits ("hea leth"); ſ; the bath book named on the title page is NOT in this file | 22/14/4 | USABLE |
| Pliny, *Naturalis historia* books 20–27 (materia medica from plants) | la | 77 AD | (a) G&B zip; (b) Perseus Mayhoff 1906 TEI (CC BY-SA 4.0) → `pliny_nh_perseus/` | (a) none marked; (b) 155 Mayhoff chapters (10–34 per book), each covering several plants; 1,600 sections | ≈78K (b) | ≈455 per chapter (b) | sections only (editorial) | (b) TEI `div subtype="chapter"` and section milestones | (a) all lower case; no chapter or section numbers; book 18 missing; books 5, 16 and 19 duplicated; book 27's 25 paragraphs are letter groups, not plants. (b) per-plant entries are not marked in the Latin. The old (Hardouin) chapters are per plant ("ELATERIUM; TWENTY-SEVEN REMEDIES") and exist only in the Bostock–Riley English (Perseus eng1, also downloaded: 817 chapters in books 20–27, ≈176K tokens), which would need aligning to the Latin. All chapter divisions are editorial; Pliny's own topic list is Book 1. Ancient | (b) 7/4/1 | USABLE WITH WORK |
| Avicenna, *al-Qānūn* Book II (simple drugs) | ar | 1025 | G&B zip | ≈370 (368 *māhiyya* rubrics; a strict heading-plus-rubric regex finds 158) | ≈111K | ≈240 | **yes**: fixed rubrics (essence, choice, nature, properties, actions) | drug-name line ("كرنب.") followed by "الماهية:" | **line order is scrambled**: consecutive lines appear swapped in pairs (PDF RTL extraction). Reversing each blank-line block may repair it, but this is not verified. Book V (compound drugs) is absent; the file ends with a second "Book I" fragment | 18/11/3 | USABLE WITH WORK (only after the line order is repaired) |
| G&B "German Herbarium" (*Gart der Gesundheit*) | de | 1485 | G&B zip (Koomen transcription, first ≈13K words) | 28 | 11.8K | 400 | **yes**: "(" paragraph marks ("(Die meister…", "(Item …") | separator "_____" + "Wermůt iii Capit" | excerpt only; Koomen's site is gone and no open full text was found; uses τ for r, þ, ÿ | 1/0/0 | NOT USABLE (too few entries) |
| G&B "Cruydeboeck" (Dodoens) | nl | 1554 | G&B zip (Koomen) | 15 | 8.3K | 375 | **yes**: fixed rubrics Gheslacht, Plaetse, Tijt, Naem, Natuere, Cracht | "Van X. Cap. N." between "_____" separators | excerpt only (intro plus 15 chapters); drop caps lost ("Lsene"); DBNL has no full text | 0/0/0 | NOT USABLE (too few entries) |
| Aberdeen Bestiary (bestiary, per creature; not a herbal) | la | c.1200 | `sources/aberdeen_bestiary/aberdeen_pages.json` | ≈100–130 (100 rubrics caught; max 3.5K tokens shows some missed) | ≈44K | ≈200 | partly (sub-rubrics in the dove section) | rubric "\ De castore.\ " inside the page text | no explicit licence: © University of Aberdeen, research use only, **keep local**; line-break ambiguity on 49 pages; bracketed A:/PL: variants | 5/3/1 | USABLE WITH WORK (as an extra or control genre) |
| *Secreta Alberti* (book of secrets: 24 herbs, ≈45 stones, beasts, "marvels") | en | c.1550 | G&B zip (Koomen) | ≈100 separator entries, plus an undivided 6.6K-token "marvels" block | 20.7K | 106 | rare | "_____" separator | the marvels block needs splitting at "If thou wilt…" items; "*" stands for "&"; mixed herbal/lapidary/recipe | 5/3/1 | USABLE WITH WORK (mixed genre) |
| G&B "Coloquios dos simples" (Orta) | pt | 1563 | G&B zip | 2 (Aloes, Calamo) | 5.3K | — | — | "Do X" | excerpt; dialogue form | 0 | NOT USABLE |

Openings (evidence):
- Brunschwig 1500: "Von attich krut wasser / Attich krut wasser von den kriechischen genant meation vnd von den
  arabischen cameactis vnd in latyn ebulus…".
- Brunschwig 1500, a sub-entry: "A Zytlosen krut wasser ist gut getruncken mittags vnd zu nacht…".
- Puff: "Von Pappel wasser. / Pappel wasser ist kalt vñ feycht. vñ mer feücht dan kalt…".
- Puff: "Jn dem ersten von dem Rosen wasser. / Den wasser ist ain wenig kalt vnnd vast trucke.".
- Brunschwig 1512 simples: "Rosa Latinisch / Kriechisch Rodon / Arabisch Hard. Der geschlecht manigfaltig ist…".
- Brunschwig 1512 simples: "Ameos ist ein cleins somlin gar nahe gleich den somen Apii.".
- Hildegard: "CAP. II.--DE SILIGINE. Siligo calida est, sed tamen frigidior est tritico…".
- Pseudo-Apuleius: "I. HERBA PLANTAGO / 1. Ad capitis dolorem. Herbae plantaginis radix in collo suspensa…".
- Turner: "Of Follfoote / or Asarabacca. / A Sarum is called in Greke Asaron / in Englishe Follfote…"; sub-entry heading
  "The Vertue of Follfoote.".
- Pliny (Perseus Latin): "Cucumin silvestrem esse diximus, multo infra magnitudinem sativi…".
- Pliny (Bostock–Riley head): "CHAP. 4. (2.)—THE ANGUINE OR ERRATIC CUCUMBER: FIVE REMEDIES.".
- Avicenna: "كرنب. / الماهية: معروف، وهو نوع من البقول." ("Cabbage. / Essence: well known, a kind of pot-herb.").
- Aberdeen: "De castore. Est animal quod dicitur castor mansuetum nimis…".
- *Secreta Alberti*: "The first herbe is called with the men of Chaldea Elios, wyth the Grekes Matutriol…".

## RECIPE

| Text | Lang | Date | Source | Entries | Tokens | Median tok/entry | Sub-entries | Segmentation marker | Problems | Segs 20/32/95 | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Antidotarium Nicolai (medical) | la | 12th c.; text of the 1471 print in van den Berg 1917 | `sources/antidotarium_nicolai/antidotarium_nicolai_latin_plain.txt` | 139 | 17.6K | ≈102 | no | recipe name printed with a two-capital initial ("DIamoron", "AUrea", "PIlule"); **the § labels are DBNL page or paragraph chunks, not recipes** (one recipe spans §34–36) | from mid-book each recipe is preceded by a mnemonic hexameter, which must go with the following recipe; footnote numerals ("BLanca1"); Dutch running-head residue (≈11 lines); "ALia"/"EOdem" are variant recipes | 6/4/1 | USABLE WITH WORK (light) |
| Mesue, *Grabadin* I–II (medical) | la | 13th c.; Lyon 1602 OCR | `sources/mesue_grabadin/mesue_grabadin_liber_{primus,secundus}.txt` | ≈400 claimed; not recoverable from markers | 249K + 80K | — | — | recipe names in capitals, garbled by OCR | ABBYY OCR about 80% accurate ("Tuuuscil coquae,d<UKC labdcat"); f/s confusion; commentary by later editors (Sylvius, Costa, Bonyn) interleaved; over-split paragraphs. The 1513 Venice OCR is worse and carries ProQuest EEB notices | — | NOT USABLE |
| Brunschwig 1512, Book V *Thesaurus pauperum* (medical, by ailment, head to foot) | de | 1512 | `sources/brunschwig_1512/brunschwig_1512_assembled.txt`, from "Hie so fahet an das funffte Buch" | ≈52–60 chapters (52 caught; one 14K-token chapter shows missed headings), ≈700 recipe paragraphs | ≈73K (the errata register at the end must be cut) | ≈1,000 per chapter | **yes**: recipe paragraphs (median 13 per chapter) | "Das V. Capitel diß buchs dich leren ist / da ein mensch nit schlaffen mag…" | missed or misread chapter headings ("Das Xl. capitel"); page and woodcut lines. Books II–IV of the same volume (compound waters, syrups and electuaries by ailment) are further recipe material; the OCR is rougher in places | as chapters 2/1/0; as recipes many | USABLE WITH WORK |
| *Treasure of pore men* (medical) | en | 1526 | EEBO-TCP A13897 → `treasure_pore_men_1526/` | 363 recipes in 23 body-region groups | 22.1K | 50 | **yes** (group = entry, recipe = sub-entry; or recipe = entry) | TEI divs + head "¶For the Dropsye." | abbreviation artefacts; a long opening aqua vite recipe | recipes 18/11/3 | USABLE |
| Henslow, *Medical Works of the Fourteenth Century* (medical, plus some dye recipes) | enm | 14th–15th-c. MSS; ed. 1899 | archive.org `medicalworksoffo00hens` → `henslow_1899/` | ≈425 | ≈40K (footnotes included) | — | no | inline heading ending ". —" ("For to make man or womman slepe iii dayes. —"), often several per paragraph | þ and ȝ OCR'd inconsistently; footnotes and margin line numbers | 21/13/4 | USABLE WITH WORK (heavy) |
| *The Forme of Cury* (culinary) | enm | c.1390; Pegge 1780 | Project Gutenberg #8102 → `forme_of_cury/` | 196 (plus ≈89 in "Ancient Cookery") | 11.8K (+5.9K) | 54 | no | "FOR TO MAKE DRAWEN BENES. II." | Pegge's footnotes after recipes and inline [n] markers | 9/6/2 | USABLE |
| *Das Buch von guter Speise* (culinary) | gmh | c.1350; Hajek 1958, digitised by Gloning | uni-giessen.de/gloning/tx/bvgs.htm → `buch_guter_speise/` | 96 | 8.0K | 66 | no | "\|n:1\|" (recipe:line) | small; verse prologue to skip; terms: research use | 4/3/1 | USABLE (small) |
| *Liber de coquina* (culinary) | la | early 14th c.; Mulon 1971, digitised by Gloning | uni-giessen.de/gloning/tx/mul2-lib.htm → `liber_de_coquina/` | 171 in 5 parts | 9.1K | 43 | part/recipe (5 parts only) | "N. -- De caulibus" | page markers; edition apparatus absent; terms: scholarly non-profit use only, keep the header | 8/5/1 | USABLE |
| Chirino, *Menor daño de la medicina* (remedies by disease) | es | 15th c. (HSMS) | hispanicseminary.org → `chirino_menor_dano/` | 20 | (not measured) | — | paragraphs | HSMS rubrics | only 20 entries; terms: © HSMS, research use | 1/0/0 | USABLE WITH WORK (small) |
| G&B "Leechbook" (Bald's) | ang | c.850 | G&B zip | ≈15 "Wiþ …" recipes | 988 | — | — | "Wið heafoð ƿærce genim…" | excerpt of about 1K words | 0 | NOT USABLE |
| Cockayne, *Leechdoms* vol. 2 (Bald's Leechbook in full) | ang + en | ed. 1864 | archive.org → `leechdoms_v2_bald/` | — | — | — | — | — | insular-type Old English OCRs to garbage; translation pages interleaved | — | NOT USABLE |

Openings:
- Antidotarium: "DIamoron a moris celsi dictum a moris rubi batinum. valet ad omnem causam palati et gutturis.".
- Antidotarium, with its verse line: "Iustinum multum mingentem reddit vultum. IUstinum dicitur quia a Iustino imperatore…".
- Brunschwig V, chapter: "Das V. Capitel diß buchs dich leren ist / da ein mensch nit schlaffen mag wie man im helffen sol.".
- Brunschwig V, recipe: "Welichem menschen sein gesicht dunckel ist / der nem wegweiss bluomen wasser…".
- *Treasure*: "¶For the Dropsye. ¶Take water Cressettes and put a waye the whyte in the rotes…".
- *Forme of Cury*: "FOR TO MAKE DRAWEN BENES. II. Take benes and seeþ hem…".
- *Liber de coquina*: "2. -- De caulibus : Ad caulles uirides secundum usum imperatoris…".

## TREATISE

| Text | Lang | Date | Source | Entries | Tokens | Median tok/entry | Sub-entries | Segmentation marker | Problems | Segs 20/32/95 | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Rupescissa, *De consideratione quintae essentiae* | la | c.1351; Basel 1561 print, OCR | `sources/rupescissa/rupescissa_latin_1561.txt` | 55 caught (Book I ≈44 chapters plus "Canon" sections; Book II ≈20) | ≈21K | 262 | no (blank lines are OCR artefacts) | "Cap. III." / "Canon primus." | long s read as f ("fecundus", "Effentia"); drop caps garbled (".TjAT ficut"); "¬" hyphenation; running heads "De Qvinta Essen. 27"; some chapter numbers misread ("Cap. irr."); Arnald, Lull and Savonarola appendices to cut (from "EPISTOLA") | 2/1/0 | USABLE WITH WORK |
| Theophilus, *De diversis artibus* | la | 12th c.; Hendrie 1847 (Latin and English on facing pages, IA OCR) | `sources/theophilus/theophilus_hendrie_1847.txt` | ≈165–179 Latin chapters | ≈35K Latin | ≈128 | rare | "CAPUT N." + title line ("DE TEMPERAMENTO COLORUM…") | **Latin and English pages alternate**: the Latin must be pulled out with a page-state pass ("NN THEOPHILI LIBER I." on Latin pages, "TRANSLATION. N" on English pages); a first pass leaked some English (one entry has 1.9K tokens); footnotes ("1 Vel sinopidem, ex C. R."); OCR is good | 8/5/1 | USABLE WITH WORK |
| Pseudo-Lull, *Testamentum* (Theorica 96 + Practica 32 chapters), *Liber Mercuriorum* (52), *Practica de furnis* (27) | la | c.1332; prints of 1566/1567/1600, transcribed by an agent from images | `sources/pseudo_lull_testamentum/testamentum_complete_latin.txt` (to "# APPENDIX") | 197 caught of 207 | ≈101K | 396 | no (blank lines are page breaks) | "CAP. I." / "Caput XXV." | line-end hyphens kept ("primordia-/libus"); page lines and running heads; three works under one pseudonym (hold out together, or treat as three texts); transcription not checked against an edition | 9/6/2 | USABLE WITH WORK |
| Pseudo-Lull, *Codicillus* | la | MS 1470, transcribed by an agent | `sources/codicillus/codicillus_complete_latin.txt` | rubrics inconsistent ({red: De …}) | ≈35K | — | — | {red: …} rubrics | **17% of tokens contain "[?]"**; inline abbreviation expansions; many rubrics lost. A printed edition (e.g. Manget 1702) would be needed | — | NOT USABLE |
| Alberti, *Della pittura* | it | 1436 | G&B zip | 62 (§§1–63 in 3 books) | 16.3K | 263 | no | "N. " numbered sections; "LIBRO PRIMO/SECONDO/TERZO" | section numbers are editorial; prologue to Brunelleschi before §1 | 3/1/0 | USABLE |
| Theophrastus, *De odoribus* | grc | 4th c. BC | G&B zip | 69 paragraphs, no chapters | 5.5K | 79 | — | blank lines (section numbers removed) | tiny; ancient; no entry structure | 0 | NOT USABLE |

Optional additions from the astro search, treatise-like: *Libro de las cruzes* and *Judizios de las estrellas* (es),
Boorde *Pryncyples of astronamye* (en). From the regimen search: Méndez, *Libro del exercicio corporal* (es).

Openings:
- Theophilus: "CAPUT II. DE COLORE PRASINO. QUI prasinus, est confectio quaedam habens similitudinem viridi coloris et nigri…".
- Testamentum: "CAP. I. Entia realia stantia in suis primordialibus & succedentibus principijs dant noticiam…" (line-end
  hyphen joined).
- Rupescissa: "Cap. III. Q Voniam iuftur Deus in poena peccati nobis inflixit infirmitatum…" (OCR as printed).
- *Della pittura*: "1. Scrivendo de pictura in questi brevissimi comentari, acciò che 'l nostro dire sia ben chiaro…".

## RECORDS

| Text | Lang | Date | Source | Entries | Tokens | Median tok/entry | Sub-entries | Segmentation marker | Problems | Segs 20/32/95 | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| *Acta facultatis medicae universitatis Vindobonensis* (dean's minutes) | la (German apparatus) | 1399–1501, with a later part to 1562; Schrauf ed. 1894–1904, Google OCR | `sources/vienna_medical_faculty/acta_facultatis_medicae_1436_1501.txt` | ≈230 dean's terms by year bracket: 65 (1399–1435) + 110 (1436–1501) + 55 (1491–1562 part) | ≈100K+ of acts (225K in the file, including German introductions and registers) | ≈350–470 | **yes**: meetings ("Item 19. die mensis Decembris congregata fuit facultas…"; ≈130–260 caught) | editorial year bracket "[1452 n.]" + dean's name + "Anno Domini … electus est in decanum" | Google OCR with double spacing; margin notes ("Fol. 25^", dates) inline; ≈376 footnotes "*)"; running heads "Acta fac. medicae II. 59"; three REGISTER sections and German introductions to cut; Google usage note (non-commercial) | 11/7/2 | USABLE WITH WORK |
| Tichtel, *Tagebuch* (account-diary of a Vienna physician) | la (German words) | 1477–1495; Karajan 1855, IA OCR | `sources/tichtel/tichtel_diary_1477_1495.txt` (diary lines ≈150–3,383) | ≈17 years; ≈450 dated margin notes (226 at line starts) | ≈21.8K | — | days inside years | margin dates "16. dec.", "1. jau." | **day boundaries uncertain**: the OCR merged margin dates into line starts or line ends; long s read as f; footnotes; very formulaic (fee lists); 17 year entries are too few for a segment | as days ≈22/14/4 if usable | USABLE WITH WORK (marginal) |
| Ebendorfer, *Chronica Austriae* | la | 1450s; MGH SS rer. Germ. N.S. 13 (1967), openMGH CC BY 4.0 | `sources/ebendorfer/` | 5 books; the TEI has only pages and lines; no chapters, no year entries (≈49 "Anno") | 127K | — | — | none | a continuous narrative chronicle, not dated entries | — | NOT USABLE (as records) |
| *Annals of the Cakchiquels* (Xajil chronicle) | cak | 1571 onward; Brinton 1885 (PG #20775) | G&B zip | 163 numbered sections (§1–≈170); roughly the later half is year-dated annals | 15.6K | 68 | partly | "N. " section numbers | numbering is Brinton's (editorial); the first half is legendary narrative; **the digits 4 and 9 are letters** in this orthography (the tokenizer must keep them) | 8/5/1 (all); ≈3/2/0 (annal half) | USABLE WITH WORK |

Recommended addition: one or two year-entry annals in Latin or a vernacular. openMGH (CC BY 4.0, the source of
Ebendorfer) is the first place to look; town chronicles with year entries are another. Not searched here.

Openings:
- Acta, a dean's term: "[1452 n.] Mag. Pangracius Kreutzer. 13. Oct. Anno Domini M°. CCCC**. Iii°., in die sancti
  Colomanni martirisy electus est in decanum facultatis medicine…" (OCR as printed).
- Acta, a meeting: "Item 19. die mensis Decembris congregata fuit facultas ad deliberandum super articulis
  infrascriptis…".
- Tichtel: "1. jau. Anno nativitatis domini 1482, prima Jannuarij, vnum flor. vngariealem, Krapner." (OCR as printed).
- Cakchiquel annals: "109. Chupam voo huna xcam chic Ah Mixcu tzukul richin ahauh Cablahuh Tihax…".

## ASTRO / CALENDAR (web)

| Text | Lang | Date | Source (licence) | Entries | Tokens | Median tok/entry | Sub-entries | Segmentation marker | Problems | Segs 20/32/95 | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| *Kalender of Shepherdes* (Copland ed.) | en | 1570 ed. (French original 1491) | EEBO-TCP A12110 (CC0) → `tcp_A12110/` | 227 divs; astro/calendar subset ≈80 (36 month, 7+7 planet, 12 sign, 12 star, 4 season) | 65K (subset ≈10–14K) | 183 | yes (¶) | TEI `div type=month/planet/sign_of_the_zodiac/chapter` | a miscellany: sins, hell and creed are about half; nested divs; 750 gaps; ſ; tables dropped | subset 4/2/0 | USABLE WITH WORK |
| *Compost of Ptholomeus* | en | 1530 | EEBO-TCP A10201 (CC0) | 85 (45 chapters, 23 signs, 7+7 planets) | 26.6K | 244 | yes | TEI div type | ſ, superscripts | 4/2/0 | USABLE |
| Godfridus, *Boke of knowledge of thynges vnknowen* | en | 1554 ed. | EEBO-TCP A72185 (CC0) | 53 (30 moon-days, 7 weekdays…) | 8.9K | 100 | yes | TEI div day/part | small | 2/1/0 | USABLE |
| Erra Pater, *Pronostycacyon* | en | 1545 | EEBO-TCP A17630 (CC0) | 27 (seasons, months, weekdays) | 2.6K | 85 | yes | TEI div season/part | very small | 1/0/0 | USABLE (small) |
| Boorde, *Pryncyples of astronamye* | en | 1547 | EEBO-TCP A16475 (CC0) | 14 | 8.8K | 533 | yes | TEI div chapter | treatise-like; few entries | 0 | USABLE WITH WORK (marginal) |
| Firmicus Maternus, *Mathesis* II–VIII | la | c.335; Kroll–Skutsch | penelope.uchicago.edu (Thayer; PD) → `firmicus_mathesis/` | 123 (+26 when Book VII is split at its anchors) | 108K | 505 | yes (one section per house, etc.) | `H3` "II. De Saturni stella." | late antique; Book VII has a single heading; partly unproofread | 6/3/1 | USABLE WITH WORK |
| Hyginus, *De astronomia* I–IV | la | 1st c. BC – 2nd c. AD | thelatinlibrary.com (PD text, no stated licence) → `hyginus_astronomica/` | 110 (Book II: 43 constellations) | 21.7K | 120 | partly | "XXII. GEMINI." | classical; two kinds of entry (myths, star lists) | 5/3/1 | USABLE (backup) |
| Andrés de Li, *Repertorio de los tiempos* + Granollachs, *Lunario* | es | 1492 / Zaragoza 1495 | OSTA, Zenodo 18931376 (CC BY-NC-SA 4.0) → `osta_old_spanish/` | 120 (Repertorio 45; Lunario 75, one per year 1495–1550) | 18.9K | 98.5 | yes (% marks) | `{RUB. …}` rubrics | transcription codes cleaned; per-year entries are formulaic; Roman numerals become tokens | 6/3/1 | USABLE |
| Alfonso X, *Lapidario* | es | c.1250 | OSTA (CC BY-NC-SA 4.0) | 455 (one stone per degree of a sign) | 97K | 200 | yes | `{RUB. Dela piedra …}` | genre ambiguous (astro-lapidary, close to materia medica); 2.3K-token prologue | 22/14/4 | USABLE (flag the genre) |
| *Libro de las cruzes* | es | 1259 | OSTA (CC BY-NC-SA 4.0) | 95 chapters | 112K | 443 | yes | rubric containing "capitulo" | treatise-like; rubrics span lines; inner rubrics | 4/2/1 | USABLE WITH WORK |
| *Judizios de las estrellas* | es | 1254 | OSTA (CC BY-NC-SA 4.0) | 215 chapters | 214K | 343 | yes | rubric containing "capitulo" | false headings from rubricated words; chapters up to 11K tokens; treatise-like | 10/6/2 | USABLE WITH WORK |
| Pseudo-Bede, PL 90 (*De signis coeli*, *Pronostica temporum*, *De phlebotomia*, planets) | la | 8th–11th c.; Migne 1850 | la.wikisource (PD / CC BY-SA) → `pseudo_bede_la_wikisource/` | 57 / 9 / 49 / 15 / 14 one-paragraph entries | 4.6K total | 7–40 | no | one paragraph per item | tiny | — | NOT USABLE alone |
| Cockayne, *Leechdoms* vol. 3 (Old English lunaries and prognostics) | ang | ed. 1866 | archive.org (PD) → `cockayne_leechdoms_v3/` | — | — | — | — | — | Old English OCR is garbage; Latin, Old English and English interleaved; lunary entries 2–10 words | — | NOT USABLE |
| *Meinauer Naturlehre* | gmh | 14th c. | PG #29436 → `meinauer_naturlehre/` | 12 zodiac § of ≈30 words | ≈6K | — | — | — | a continuous treatise | — | NOT USABLE |

Not found or rejected:
- *Compost et kalendrier des bergiers* (French): scans only.
- German *Practica*, *Planetenbücher*, *Lasstafeln*: scans only (Deutsche Digitale Bibliothek, Bavarian State
  Library). Bibliotheca Augustana refused automated fetches. German is therefore a gap.
- *Passauer Kalendar*: available only inside a © 2009 study; downloaded, then deleted.
- Modern lunary editions (Taavitsainen, Means, Förster): under copyright.

Openings:
- Compost: "¶ Gemini is hote and moyste / nature of the ayre / and gouerneth the sholdres…".
- Godfridus: "IN the .iij. day of the moone Kayn was borne, of all thynges that shulde be done, it behoueth to abstayne…".
- Erra Pater: "¶ In the monthe of Marche, eate fygges, reysyns, & swete meates…".
- Repertorio: "El tercero fue llamado Março el qual huuiendo romulo instituido el año en diez meses…".
- *Lapidario*: "Del tercero grado del signo de aries; es la piedra aque dizen gagatiz en caldeo…".
- Firmicus: "Saturnus per diem in horoscopo partiliter constitutus…".

## REGIMEN / BATHS / WOMEN'S MEDICINE (web)

| Text (sub-type) | Lang | Date | Source (licence) | Entries | Tokens | Median tok/entry | Sub-entries | Segmentation marker | Problems | Segs 20/32/95 | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Boorde, *Compendyous Regyment or Dyetary of Helth* (regimen) | en | 1542 | EEBO-TCP A16467 (CC0) → `boorde_dyetary_1542/` | 40 chapters | 18.1K | 314 | yes ("Of wyne / Of ale…" parts in 10 chapters) | TEI `div type=chapter`, head "The .x. Chapytre" | ſ; early spelling | 2/1/0 | USABLE |
| Elyot, *Castel of Helth* (regimen) | en | 1539 | EEBO-TCP A21293 (CC0) → `elyot_castel_1539/` | 76 chapters | ≈39.2K | ≈457 | yes (per-food heads, paragraphs) | "Of sleape and watche. Cap. xxx." | alphabetical table at the front to cut; `<gap>` splits | 3/2/0 | USABLE |
| Paynell, *Regimen sanitatis Salerni* (regimen; English prose commentary on the Latin verse) | en (+la) | 1528 | EEBO-TCP A11336 (CC0) → `paynell_regimen_1528/` | 117 sections | ≈54.7K | 327 | paragraphs | each section opens with a quoted Latin verse | Latin verse at every entry start (≈5% of tokens); sections are commentary units, not the author's chapters | 5/3/1 | USABLE WITH WORK |
| *Byrth of Mankynde* (Rösslin, tr. Jonas) (women's) | en | 1540 | EEBO-TCP A10887 (CC0) → `byrth_mankynde_1540/` | 43 | ≈28.1K | ≈221 | paragraphs (median 4) | "… ¶ Cap .ii." | Rösslin family | 2/1/0 | USABLE |
| Ibn Butlān, *Tacuinum sanitatis*, prose canons (regimen; canons 36–37 on the bath) | la | 13th-c. translation; Strasbourg 1531 | arabic-latin-corpus.philosophie.uni-wuerzburg.de (CC BY-SA 4.0) → `tacuinum_1531/` | 41 canons | 12.5K | 310 | paragraphs (2) | "CANON …" | diplomatic line breaks (unhyphenated splits such as "cor pus"); the tables are excluded | 2/1/0 | USABLE WITH WORK |
| Herr, *Regelbuch* in *Schachtafelen der Gesuntheyt* (regimen) | de | 1533 | Gloning, uni-giessen.de (non-profit scholarly) → `herr_schachtafeln_1533/` | 39–41 rules | ≈18.6K | 431 | no | "Die Erst Regel/ von …" | a translation of the Tacuinum canons (dependent); marginal notes inline; page-footer junk | 2/1/0 | USABLE WITH WORK (dependent) |
| Rösslin, *Der Swangern frawen vnd hebammen roszgarten* (women's) | de | [1515] print (first ed. 1513) | de.wikisource (PD text, CC BY-SA) → `roesslin_rosengarten/` | 12 chapters | 24.8K | 1,428 | **yes** (¶ Item paragraphs, median ≈22) | "Das erst Capitel …" | only 12 entries (chapter 12 has 6.6K tokens); Rösslin family | 0 | USABLE WITH WORK (too few chapters; usable only at sub-entry level) |
| Juan de Aviñón, *Sevillana medicina* (regimen; ch. 12 on the bath) | es | c.1380–1419; print 1545 | hispanicseminary.org (© HSMS, research use) → `sevillana_medicina_1545/` | 53 chapters | 76.2K | 1,179 | paragraphs (median 6) | "Capitulo primero del ayre en general" | running heads dropped; one rubric split; site footer | 2/1/0 | USABLE |
| Damián Carbón, *Libro del arte de las comadres* (women's) | es | 1541 | HSMS (© HSMS) → `carbon_comadres_1541/` | 69 chapters | 56.1K | 653 | paragraphs (median 4) | "Capitulo octauo del regimiento…" | Latin quotations (265 words) | 3/2/0 | USABLE |
| Núñez, *Libro del parto humano* (women's) | es | 1580 | HSMS (© HSMS) → `nunez_parto_1580/` | 48 chapters | 35.4K | 200 | paragraphs | "Capitulo segundo, del fluxo de camaras en los niños" | Rösslin family; chapter 2 lacks its label | 2/1/0 | USABLE |
| Méndez, *Libro del exercicio corporal* (regimen, exercise) | es | 1553 | HSMS (© HSMS) → `mendez_exercicio_1553/` | 38 chapters | 36.4K | 940 | paragraphs | "Capitulo onzeno de los prouechos…" | argumentative, borderline TREATISE; book 1 chapters I–II lack rubrics | 1/1/0 | USABLE WITH WORK |
| Deane, *Spadacrene Anglica* (baths, one spring) | en | 1626 | EEBO-TCP A20002 (CC0) → `deane_spadacrene_1626/` | 16 chapters | 9.7K | 499 | paragraphs | "CHAP. n." | 17th c.; a single spring | 0 | USABLE WITH WORK (fallback) |
| Jones, *Bathes of Bathes Ayde* (baths) | en | 1572 | EEBO-TCP A72470 (CC0) → `jones_bathes_1572/` | 4 books, no chapters | 19.2K | — | — | — | no entry structure | 0 | NOT USABLE |
| Baley, *Briefe discours of certain bathes* (baths) | en | 1587 | EEBO-TCP A01774 (CC0) → `baley_bathes_1587/` | 8 sections | 5.1K | 429 | yes | div section | too small | 0 | NOT USABLE |
| Lombardo, *Synopsis … de balneis Puteolanis* (baths, per bath) | la | 1566 | archive.org OCR → `lombardo_balneis_1566/` | — | — | — | — | — | OCR badly corrupted; verse and commentary interleaved | — | NOT USABLE |

Not found or rejected:
- **Latin Trotula** (CELT, Wulff 1934): restricted; needs CELT's consent. Skipped.
- **Aldebrandin de Sienne, *Le régime du corps*** (French, with per-food chapters and a bath chapter): the 1911
  edition on archive.org is marked "In Copyright". Not downloaded; **needs your decision.**
- Savonarola and Ugolino, *De balneis*; the Giunta *De balneis* 1553; Bacci, *De thermis*: scans or poor OCR only.
- Turner's bath book: not in EEBO-TCP. A14059 holds the herbal only (now under HERBAL).
- Fries, *Tractat der Wildbeder*; Paracelsus on Pfäfers; Arnau, *Regiment de sanitat*: no open transcription.
- *Secretum secretorum* (John of Seville version): ≈2K words, too small.
- Knab, *Gichtregimen*: too small and non-profit only.
- Münsinger and Magninus (from Gloning's list): not checked.

Openings:
- Boorde: "¶ Of wyne. ¶ All maner of wynes be made of grapes, excepte respyse the whiche is made of a bery.".
- Tacuinum: "CANON TRICESIMVSsextus, De Balnei iuuamentis et nocumentis. … Nam Balneum aperit poros, educit
  superfluitates…".
- Sevillana: "Capitulo primero del ayre en general.:. SEys cosas son necessarias al ome que sin ellas non puede mucho
  biuir.".
- Núñez: "Capitulo segundo, del fluxo de camaras en los niños. QVando el niño padesce fluxo de vientre…".

## Licences and terms (as found)

| Terms | Texts | Use |
|---|---|---|
| CC0 / public domain | EEBO-TCP (Phase I and II file headers); Project Gutenberg; Migne PL; archive.org PD scans; Perseus (CC BY-SA 4.0); Wikisource (CC BY-SA); Würzburg Arabic-Latin corpus (CC BY-SA 4.0); openMGH (CC BY 4.0) | research and redistribution with attribution / share-alike |
| CC BY-NC-SA 4.0 | OSTA Old Spanish texts | research use; non-commercial |
| research or non-profit only, no open licence | HSMS (© HSMS); Gloning corpus; Aberdeen Bestiary (no licence, © University of Aberdeen); Corpus Corporum (no licence stated; PL text is PD); G&B Koomen transcriptions (no explicit licence); Google Books OCR (usage guidelines) | keep local; do not redistribute; cite |
| restricted or in copyright (skipped) | CELT Trotula; Aldebrandin 1911 ("In Copyright"); *Passauer Kalendar* study | not used |

All downloads stay in the git-ignored `external/phase800_corpora/`. Nothing was committed.

## Files and scripts

Scripts are in `phases/PHASE_800_ENTRY_ORGANIZATION_GENRE/scripts/`. All are regex-based (no XML parser or DTD
processing) and run with `python -I`.
- **Probe:** `entry_probe.py`, a generic heading-regex probe with options `--isolated`, `--sub`, `--skip`,
  `--start` and `--end`.
- **Local texts:** `inv_aberdeen.py`, `inv_gb_zip.py`, `inv_gb_segment.py`, `inv_pliny.py`, `inv_pliny_perseus.py`
  and `inv_avicenna.py`.
- **Web text converters:** `astro_*.py`, `regimen_strip.py`, `regimen_hsms.py` and `extra_*.py`.

Use the real interpreter (`C:\Users\epilectrik\AppData\Local\Programs\Python\Python311\python.exe`). The pyenv
`python` shim re-parses arguments through cmd and breaks regexes that contain `|`.

## What remains before Stage 1

1. Choose the entry unit for texts with two candidate levels:
   - *Treasure*: recipe or group;
   - Brunschwig V: chapter or recipe;
   - Acta: dean's term or meeting;
   - Tichtel: year or day;
   - Kalender of Shepherdes: the astro subset only.
2. Repair the Avicenna II line order, separate the Theophilus Latin, strip the Pseudo-Apuleius and *Livre des
   simples* apparatus, curate the Brunschwig 1500 heading list (start from PHASE_780's 148 entries), and normalize
   long s and drop caps in the TCP and OCR texts.
3. Decide on the B-S segment size and on dropping REGIMEN from A-H placement (findings 1–2). Decide how families are
   held out (finding 3).
4. RECORDS: add a year-entry annal, or accept RECORDS as fragile. ASTRO: a German text is still missing. BATHS: no
   per-bath treatise was found, so any B-Bio statement can only say "regimen/women's medicine", not "baths".
