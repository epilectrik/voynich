# PHASE_821 corpus scouting manifest

**Date:** 2026-12-13. **Status:** scouting only, for the feasibility gate in `../SCOPING.md` §4. No pre-registration is
locked.

**What was computed.** No statistic on line position (G_edge, edge shares, coupling, avoidance) was computed on any
corpus, and no Voynich data was touched. Inventory counts only: texts, tokens, lines, tokens per line, and line-end
split counts (the split rate is a property §3 says must be recorded per text before computation). Whether those counts
are acceptable under the blindness rule is open question Q10.

**Where things are.**
- Samples: `data_scout/<source>/`, git-ignored; about 0.55 GB in total.
- Parsing scripts, all run with `python -I`: `../scripts/scout/{german,romance_latin,english_dutch_celtic,nonlatin}/`.
- German inventories, one row per text: `rem/rem_survey_v2.tsv` (ReM), `ref/ref_survey_v2.tsv` (ReF), `ren/ren_survey.tsv`
  (ReN). Produced by `../scripts/scout/german/survey_coraxml.py`.
- ReM verse lineation check: `rem/rem_tei_lineation.tsv`.

**Evidence tags.**
- [S]: verified on a downloaded sample.
- [D]: read in the documentation.
- [I]: inference.

**Split rate.** Lines ending inside a word, divided by lines. Counted structurally where the encoding allows it: in CorA-XML,
a token whose first diplomatic part ends a layout line. Elsewhere, from the corpus's own split marker.

---

## (a) Sources

Verdicts:
- **USABLE**: meets the requirement as distributed.
- **USABLE WITH WORK**: meets it after stated processing, or one property is unverified.
- **NOT USABLE**: fails a hard requirement (original lines, recoverable splits, recoverable unexpanded abbreviations) or
  cannot be accessed.

### German, Norse (scouted directly)

| Source | 1 Access / licence | 2 Line breaks | 3 Line-end word breaks | 4 Abbreviations | 5 Layout | 6 Language, date, size | 7 Known problems | Verdict |
|---|---|---|---|---|---|---|---|---|
| **ReF** Referenzkorpus Frühneuhochdeutsch v1.0.2 | Zenodo 10.5281/zenodo.5793616, `ReF-v1.0.2.tar.gz` 143 MB (1.5 GB unpacked); CorA-XML (+ TIGER-XML for ReF.UP); no registration. Licence: README / LICENSE / project page CC BY-SA 4.0; the Zenodo record field says CC BY 4.0 (**conflict**; follow SA) [S] | Manuscript (or print) lines. "Alle Texte wurden nach der Originalzählung des Textes eingegeben. Jede Textzeile beginnt mit dem Ordnungsteil" [D]. Header `reference: Hs.: Blatt (r/v), Kolumne (a/b), Zeile` for all 97 manuscripts [S]. CorA `<layoutinfo>` page / column / line ranges over diplomatic tokens [S] | Complete. Pre-editing codes: `(=)` "nicht sichtbar realisierte Trennung am Zeilenende", `=` "sichtbar realisierte Trennung", `=|` superfluous scribal hyphen [D]. Structural and marker counts agree in 184 of 190 texts [S] | Kept unexpanded in the diplomatic layer: superscripts, Nasalstrich, r-Kürzung, text-specific signs `\&1..n` defined per header [D, S] | Header `genre` P / V / T (T used for 16th c.), `text-type` [S]. Verse texts are written one verse per line (split 0.000–0.004) [S] | Early New High German, 1350–1650. 190 texts, 3.1M tokens. 97 manuscripts (14th c. 26, 15th c. 47, 16th c. 24); median 17k tokens per manuscript (excerpts of up to 20,000 word forms) [S] | Excerpts, not whole texts. ReF.UP (TIGER) duplicates ReF.MLU texts. Prose manuscripts split 10–30% of lines; 19 of the 14th–15th c. manuscripts are below 0.03 (14 verse, 5 prose) [S] | **USABLE**. Best single source for the 14th–15th c. German rival |
| **ReM** Referenzkorpus Mittelhochdeutsch v2.1 | Zenodo record 13982324: CorA-XML 111 MB, TEI 28 MB, JSON 158 MB, GraphML 408 MB. CC BY-SA 4.0 (README, Zenodo, project page agree). No registration. The direct `?download=1` links returned 403 to a script; the API `/content` links worked [S] | Per text. "Layoutebenen … beziehen sich in der Regel auf Zeile, Spalte, Blattseite und Folioseite der Handschriften. Ausnahmen sind Texte, in denen die Editionszählung die Primärzählung ist" [D]. Header `reference`: manuscript primary 192 texts; edition primary with manuscript secondary 126; edition only 42; other edition-based schemes (verse or strophe numbers) about 46 [S]. Edition-primary texts carry manuscript lines only as secondary breaks: TEI `lb ed="2"`, not in the CorA layout [S] | Complete in the annotation: token types UL (line end, no hyphen, trans `(=)`) and ML / `=` (scribal hyphen). Every split is a token with two diplomatic parts [D, S]. Encoding quirk: the second part is often outside every line range (M322: 649 parts); the TEI export moves a manuscript break that falls inside a word to after the word [S] | Kept: vn̄, d͛, nomē, MUFI signs (ꝯ ꝑ ꝫ); simplification table in `documentation/simple.html` [D, S]. Rare editorial `<expan>` is marked [S] | `genre` P / V / U (charter) / PV [S]. Of 73 Edition-primary verse texts with ≥2k tokens: 29 have manuscript lines equal to verse lines, 37 are written run-on (`rem_tei_lineation.tsv`) [S] | Middle High German, 1050–1350. 406 texts, 2.24M tokens. 82 manuscript-lined texts with ≥2k tokens (68 prose, 9 charters), dated 12th–14th c. (14th c.: 31) [S] | Mostly before the target period. Manuscript-lined prose splits about 0.2 of lines. Some texts transcribed from 19th-c. prints (`notes-transcription`). `Y`-suffixed files are alternative versions of the same text (dedupe by shelfmark) [S] | **USABLE** for manuscript-lined texts. **WITH WORK** for Edition-primary verse (needs JSON or GraphML for exact secondary breaks; not downloaded) |
| **ReN** Referenzkorpus Mittelniederdeutsch / Niederrheinisch v1.1 | Hamburg FDR, doi 10.25592/uhhfdm.9195. `CorAXML_1.1.zip` 68 MB (585 MB unpacked); also TEI, relANNIS, HTML, PDF. CC BY 4.0 (FDR record) [S]. No registration | Manuscript lines: "Es wird zeilengetreu transkribiert, d.h. ein Zeilenumbruch in der Handschrift entspricht einem Zeilenumbruch in der Transkription" (Transkriptionshandbuch §9) [D]. CorA layout with line ranges [S] | Complete: scribal `-` / `=` transcribed (double comma becomes `=`); unmarked breaks joined with `#` in pre-editing, "Dies gilt auch am Ende einer Zeile" (§18, §20.1) [D]. `#` also marks in-line joins, so use the structural count, not `#` [S] | Expanded **with marking**: `{R_de}`, `{L_..}` (direction of the sign), `{A_..}` (full replacement), `{E_..}` (supplied), `{X_..}`. Base letters stay outside the braces, so the written letters and the presence of a sign are recoverable; the sign's shape is not [D] | `genre` P / V / U; `text-type`. Line fillers marked `$Zeilenfüllmaterial$` (mechanism 3) [D] | Middle Low German / Low Rhenish, 1200–1650. 235 texts, 2.29M tokens. 113 manuscripts of the 14th–15th c. with ≥2k tokens (48 prose, 46 charter groups, 19 verse); 25 of them split below 0.03 (15 verse, 6 prose, 4 charter groups) [S] | Charter "texts" pool several charters and hands. 8 texts have no usable line information (more than 60 tokens per "line"). Header field `hands` sometimes notes several hands [S] | **USABLE** |
| **DTA** Deutsches Textarchiv | Per-text TEI: `https://www.deutschestextarchiv.de/book/download_xml/<id>` (simple cookie check, `verified=1`). Bundles: Kernkorpus 361 MB, complete 579 MB. Licence **per text**: core texts CC BY-SA 4.0; sampled 15th-c. supplementary texts CC BY-NC 3.0 DE; one CC BY-SA 2.0 DE [S] | Print lines, `<lb/>` [S]. `fw` running heads and catchwords are tagged [S] | Hyphen always transcribed as "-" "ungeachtet des Erscheinungsbildes" (OCR texts may have ¬) [D]. Missing hyphens are not addressed in the guidelines; unmarked splits are presumably unmarked [I]. Hohberg 1682: 26% of lines end in "-"; Faust 1808 (verse): 18 of 5,984 [S] | Kept; some texts give `<choice><abbr><expan>` (Kuchemaistrey 1490: 2,618 pairs, recoverable) [S] | Prose / verse / lists visible in TEI (`<l>`, `<list>`, `<item>`) [S] | German prints, mostly 1600–1900 (5,481 texts). 17 items dated 1472–1500, mostly prints (`nn_meerwunder_1472` is a manuscript via a modern edition; `rechnungsbuch01_1500` is a 302-token fragment): Kuchemaistrey 1490 (cookbook, 20.7k tokens, 1 hyphen line in 2,032; justification by abbreviation, e.g. vn̄, eine̅); Promptuarium Medicinae 1483 (Low German, 116k tokens, 7.8% hyphen lines) [S] | Prints, not hands (breadth only, per §8). Licences vary per text [S] | **USABLE** (breadth). Kuchemaistrey 1490 is the notable item: near-zero split plus justification by abbreviation |
| **Menota** Medieval Nordic Text Archive | Texts only through the Corpuscle web app (`clarino.uib.no/menota/catalogue`, JavaScript). Per-document download exists in the app (`download-document` command, session-based); the app also has an `accept-license` command, so some corpora may need a click-through licence [S, from app code]. Licence varies per text: handbook template CC BY-SA 4.0; one INESS record CC BY-NC-SA 4.0; one harvest record CC BY 4.0 [D]. **No sample obtained** | Manuscript lines: `<lb ed="ms" n=…/>`; the facsimile level encodes "Line beginnings, Column beginnings, Page beginnings" (Handbook 3 ch. 4.2) [D] | Complete by construction: every word is a `<w>`, and a split word holds an `<lb/>` inside its `<w>`; scribal hyphens are `<pc>` (Handbook 3 §5.5) [D] | `<me:facs>` keeps abbreviations "as in the manuscript"; `<me:dipl>` expands them with marking (`<ex>`), so they are recoverable [D]. Most texts are dipl only, some facs, some norm [D] | Per-text metadata; skaldic verse and prose must be separated [D] | Old Icelandic, Old Norwegian; some Old Swedish and Old Danish; 12th–16th c. [D]. Counts not obtained | Access is the problem. Which texts have a facs level is not visible without the app [D] | **USABLE WITH WORK**: access needs a human-mediated download (and possibly a licence acceptance, which a person should make); encoding is ideal |
| **Local: Aberdeen Bestiary** (`sources/aberdeen_bestiary`) | Site transcription, no licence ("treat as © University of Aberdeen, research use") [D] | Manuscript lines marked `\` [D] | Ambiguous on 49 pages (`sur\ git` vs `fractis\ cervicibus`); repo line-break model [D] | Not documented as kept; transcription is a reading text [D, I] | Run-on prose | Latin, c. 1200, about 43.8k words, change of hand | Date, licence, word breaks, abbreviations | **NOT USABLE** for the decisive panel (descriptive only, as §8 says) |
| **Local: Brunschwig 1500** | — | — | Repair recall 0.42; null fails (PHASE_820) | — | — | — | — | **NOT USABLE** (§8) |

### Romance and Latin (scout report; samples under the named folders)

| Source | Access / licence | Lines | Line-end splits | Abbreviations | Layout | Language, date, size | Problems | Verdict |
|---|---|---|---|---|---|---|---|---|
| **HSMS / OSTA** (`hsms_osta/`) | GitHub `hispanicseminary/OSTA` (677 plain-text files + `codices.tsv`, `obras.tsv`); Zenodo 10.5281/zenodo.18931375 (83 MB). CC BY-NC-SA 4.0 (LICENSE.md, Zenodo; GitHub API shows "Other") [S] | Manuscript lines: "transcribed line by line, respecting the layout of the text on the page" [D, S]. Folio, column, rubric `{RUB.`, running head `{HD.`, catchword `{CW.`, initial `{IN…}` tagged [S] | Line-final "-" is the **transcriber's** split marker, not the scribe's ("Hyphen at line end indicates word divided over line boundary"), so scribal hyphens cannot be told apart. A heuristic check on 3 texts found no unmarked splits [S, D] | Expanded but every expansion marked: `q<ue>`, superscripts `<< >>`; written letters recoverable, sign shape lost [D, S]. Scribal joins kept (enel, dela) [S] | Verse / prose per work in `tabla-obras.xlsx` [D]. Verse often one per line (RIM, ALX); BAS two per line [S] | Old Spanish (Castilian, plus Aragonese), 13th–16th c.; about 180 manuscripts dated 1300–1500. Split lines: verse 0–0.3%; prose 22–39% [S] | Editorial `[ ]`, `( )`, `{LAT.}` need strip rules; some files transcribe prints; most copyists unknown; shared-hand clusters (Escorial Z-I-2; Heredia scriptorium; BNE MSS/6376; Escorial K-III-4) [S] | **USABLE** for verse and line-unit texts; prose descriptive or split-class |
| **CATMuS Medieval** (`catmus_medieval/`) | HuggingFace `CATMuS/medieval`, 26.5 GB with images; CC BY 4.0 [S] | Manuscript lines | Hyphen only if written ("MUST NOT be added"); no rule for unmarked splits [D] | Unexpanded ("MUST NOT be expanded") [D] | Fields: verse, genre | 8th–16th c., many languages | No page id or line index; lines shuffled within a shelfmark, so continuous text cannot be rebuilt [S] | **NOT USABLE** directly (use the source repositories) |
| **HTRomance** Latin / French / Italian / Spain (`htromance/`) | GitHub, ALTO per page; CC BY 4.0 [S] | Manuscript lines, with zone / line types [S] | Scribal hyphens only; unmarked splits frequent (p̾sẽ\|ti, nul\|la) [S] | Unexpanded, MUFI [S] | Prose / verse / mixed per manuscript in README [S] | Latin 27 mss / 9,008 lines; French 33 / 10,769; Italian 11 / 2,956; Spain 15 / 4,504. About 300–3,500 tokens per manuscript [S, I] | Page samples, not whole texts; duplicated pages in BnF lat. 6337 [S] | **USABLE WITH WORK** (word-break model; mostly below 2k tokens) |
| **CREMMA** Medii Aevi (Latin), cremma-medieval (Old French) (`cremma/`) | GitHub ALTO; CC BY 4.0 | as HTRomance | as HTRomance | Unexpanded | per manuscript | About 5 pages per manuscript; Latin 22 mss, 7,274 lines | Small | **USABLE WITH WORK**, below 2k per text |
| **CIHAM "Liber"** (Bersuire, French Livy; Trevet, Latin) (`ciham_liber/`) | GitHub ALTO; CC BY 4.0 | Manuscript lines | Scribal hyphens plus unmarked splits (hasdru\|bal) [S] | Unexpanded | Prose | 3 mss, 3,789 lines, about 22k tokens; BnF NAF 27401 (14th c.) | Unmarked splits | **USABLE WITH WORK** |
| **Gallicorpora HTR-MSS-15e-Siècle** (`gallicorpora/`) | GitHub; CC BY 4.0 | Manuscript lines; assembled TEI per manuscript | No splits on the sampled page | Unexpanded | per manuscript | 11 BnF mss, 5–20 images each, 5,937 lines | Mixes in a 16th-c. manuscript | **USABLE WITH WORK** |
| **Castilian HTR** (Levenson; Zenodo 8406222) (`castilian_htr/`) | 2.1 GB zip (one page extracted by range request). Licence conflict: Zenodo CC BY-NC-SA, HTR-United CC BY-SA, CATMuS CC BY [S] | Manuscript lines; by witness and hand | Unmarked, frequent; line-end filler "z" transcribed (mechanism 3) [S] | Unexpanded [S] | Prose (gloss on the Regimiento de príncipes) | 15th c. Mad_A/Hand_A 75 pages (about 35–40k tokens) [I]; Sal_L 54; Val_S hands C and D 42 / 44; Sev_Z 62 | One text across all witnesses; licence | **USABLE WITH WORK** |
| **DocLing** (`docling/`) | Per-charter XML (`xml.php?t=ID`); "free non-commercial querying; no reproduction on other public sites" [D] | Manuscript lines: `<zw/>` between tokens, `<zwt/>` inside a token [S] | Complete by construction [S] | Expansions marked `<abr>` [S] | Charters | Old French 1204–1331; Occitan (Brunel) 12th c.; 200–400 tokens per charter [D, S] | Short; editorial tokenisation splits elisions; restrictive terms | **USABLE WITH WORK**, descriptive class only |
| **CHARTA / CODEA** (`charta_codea/`) | No bulk download; CHARTA "Todos los derechos reservados"; CODEA CC BY-NC-ND, "podrán ser citados, pero no reutilizados" [D] | Paleographic layer numbers every line "even in the middle of word" [D] | — | Expansions in italics [D] | Charters | Spanish documents | Terms | **NOT USABLE** |
| **Charrette Project** (`charrette/`) | Cloudflare challenge; "personal use only … reproduction and/or distribution … forbidden without the express written permission" [D] | `<l n>` verses plus `<lb>` [D] | — | Entities for signs [D] | Verse | Old French, 8 mss, mostly 13th c. | Access, terms | **NOT USABLE** as is |
| **BFM, Queste del saint Graal** (Lyon BM P.A. 77) (`bfm/`) | `graal_src.zip` 3.7 MB; text public domain / Etalab; TEI "sur demande par mail"; apparatus CC BY-NC-SA [D, S] | `<lb n>` manuscript lines [S] | `<lb>` inside `<w>` marks a split, so complete [S] | Kept as entities [S]; scribal joins `rend="aggl"` [S] | Prose | Old French, first half of the 13th c.; 1 text | High split; 13th c. | **USABLE** (1 text; split class) |
| **Post Scriptum** (`post_scriptum/`) | TEI per century; ELRA licences, "Free download" [S] | Every line marked; `lb break="no"` [S] | Complete [S] | `abbr` / `expan` [S] | Letters | Portuguese, Spanish, 16th–19th c., about 2M tokens | "word boundaries are standardized", i/j/u/v normalised [D]: fails "diplomatic written form" | **USABLE WITH WORK**, out of period, word form normalised |
| **iForal** (`iforal/`) | GitHub PAGE; CC BY 4.0 | Manuscript lines (segmented by a non-specialist) [S] | Unmarked | Inconsistent marks [S] | Forais | Latin / Portuguese 1217–1491, 67 forais, 8,009 lines | Quality | **USABLE WITH WORK**, low priority |
| **Petrarchive** (Vat. lat. 3195) (`petrarchive/`) | One TEI per page; CC BY 4.0 (site footer) [S]; a GitHub repository is mentioned but its URL was not found | Manuscript lines via `<l corresp>` or `<lg type="dblvrs">` (two verses per line) [S] | Verse; near zero [I] | `abbr` / `expan` + entities; scribal word separation kept [S] | Line-unit verse | Italian, 1366–74; two hands (Petrarch, Malpaghini) [I]; about 50k tokens [I] | Per-page files; two-verses-per-line layout to classify | **USABLE** |
| **Expanded-abbreviation sets**: e-NDP, Medieval Anglicana, AMSMB, DISTINGUO, HOME-Alcar | — | Manuscript lines | — | "The abbreviations have been resolved" (e-NDP); expanded or normalised (others) [D, I] | — | Latin / French / Catalan registers and charters | — | **NOT USABLE** (fail item 4) |
| Not checked: Himanis, OVI, Anglo-Norman textbase, monasterium.net CEI, CBMA, Diplomata Belgica, TELMA, Romanian, TranscriboQuest 2025 | | | | | | | | open |

### Non-Latin scripts, Greek, Slavic (scout report)

| Source | Access / licence | Lines | Splits / word spaces | Abbreviations | Layout | Language, date, size | Problems | Verdict |
|---|---|---|---|---|---|---|---|---|
| **Digital Mishnah** (`digital_mishnah/`) | GitHub `umd-mith/mishnah-data`, TEI per witness; no repository licence. Per file: Kaufmann CC BY 4.0 under `availability status="restricted"`; Parma 3173 text says BY 4.0, link says BY-NC 3.0; Paris text says BY 3.0, link says BY 4.0; Leiden BY-NC 3.0; Munich none found [S] | Manuscript `<lb n>`, `<cb>`, `<pb>` [S] | Word spaces yes. Kaufmann: 1 in-word break in 33,151 lines; 2,241 lines end in a filler `<surplus reason="fill">` [S]. Paris BnF hébr. 328–329 does split (154 marked in 1,908 lines) [S] | "Abbreviations have not been expanded" (Kaufmann header, verified) [S] | Run-on prose in units; unit labels inline (drop) [S] | Hebrew. Kaufmann A 50: 11th–13th c., 33,009 lines, 190,851 tokens, median 6 tokens per line [S] | Later pointing hand `add rend="pointing"` to exclude; one text (Mishnah) across witnesses; licence conflicts | **USABLE** |
| **Sofer Mahir** (`sofer_mahir/`) | GitHub `dstoekl/sofer_mahir`, ALTO zips 1–24 MB; CC BY-NC-SA 4.0; "version 0.9", eScriptorium / kraken [D] | Manuscript lines; regions Main / Commentary / Margin [S] | Bracketed fillers at line end [S] | Kept (apostrophes) [S] | Run-on | Hebrew; 16 whole manuscripts of Tannaitic texts. London BL Add. 27296: 3,856 lines, 57,768 tokens [S] | HTR-assisted, correction level unverified; no hand metadata | **USABLE** (check correction) |
| **Princeton Geniza Project** (`princeton_geniza/`) | GitHub `princetongenizalab/pgp-text`; CC BY-NC 4.0 [D] | Manuscript lines [S] | Some splits (article at line end) [S] | Marks normalised away [S] | Documents | Judaeo-Arabic, Aramaic, Hebrew; 300–600 words each | Short; no hand metadata | **USABLE WITH WORK** (pool by scribe) |
| **BiblIA**, Tikkoun Sofrim, Friedberg | BiblIA Zenodo 546 MB with images, licence conflict; Tikkoun no open data; Friedberg needs registration [D] | — | — | — | — | BiblIA 202 pages across many mss | Under 2k tokens per text; access | **NOT USABLE** |
| **RASAM 1** (`rasam/`) | GitHub `calfa-co/rasam-dataset`, PAGE XML. Licence conflict: Apache-2.0 (LICENSE), MIT (HF card), CC BY (BnF slides) [S, D] | Manuscript lines; regions text / marginalia / catchword [S] | No splits (lexical estimate 0.000–0.003). Word spaces are the **transcribers'** segmentation of Maghribi script [S, D] | Vocalisation not transcribed [S] | Run-on | Arabic, 18th–19th c. MS.ARA.1977 59,660 tokens; MS.ARA.609 30,003; MS.ARA.417 6,634 [S] | Out of period; word-space provenance | **USABLE** |
| **OpenITI MAKHZAN** (`openiti_makhzan/`) | Zenodo 16410106, 4.05 GB; inner zips of 74–877 MB bundle images; CC BY-NC-SA 4.0 [S] | Not checked | — | — | — | Ottoman Turkish (Uppsala O Bj. 57, 1,546 lines); Persian (LoC PK6470 .S29 1790z, 987 lines) | Access weight; some layers are HTR model output | **USABLE WITH WORK** |
| Muharaf, TariMa, OpenITI corpus / KITAB | Muharaf 1.3–4.6 GB zips; TariMa many mss, 120 images; OpenITI line markers are editor artefacts from prints [D] | — | — | — | — | — | — | **NOT USABLE** |
| **Syriac HTR Winter School** (`syriac_htr_winterschool/`) | Zenodo 14714089, 18157525; PAGE XML 1.1 / 2.5 MB; CC BY 4.0 | Manuscript lines | Split estimate 0 [S] | U+070F kept [S] | Run-on | ÖNB Cod. Syr. 1 (Gospels, Serto, 1545, Moses of Mardin): 2,539 lines, 22,353 tokens [S]. Jerusalem St Mark's 36 (Estrangelo, 12th–14th c.): 59,416 tokens but median 3 per line [S] | Short lines in St Mark's 36 | **USABLE** (Cod. Syr. 1); St Mark's **WITH WORK** |
| **papyri.info DDbDP** (`papyri_ddbdp/`) | GitHub `papyri/idp.data`, EpiDoc; CC BY 3.0 [D, S] | Papyrus lines [S] | No word spaces on the papyrus; editorial division; every split marked `break="no"`. Split 0.07–0.32 in prose; 0 in lists [S] | `<expan><abbr><ex>` recoverable; symbol abbreviations only as `<ex>` [S] | Lists vs letters by type [I] | Greek; ≥2k-token documents are registers (P.Mich. IV 224: 7,167 lines, about 41k tokens, split 0.000) [S] | Scriptio continua; names and numerals; no hand metadata | **USABLE WITH WORK**, poor analogue |
| DCLP, Coptic SCRIPTORIUM, Greek medieval HTR sets (Pal. gr. 23, EPARCHOS, Stavronikita, HPGTR) | CC BY 3.0 / CC BY 4.0 | Manuscript lines | Scriptio continua (DCLP 0.33–0.37 split; Coptic bound groups moved onto one line); EPARCHOS 39% hyphen lines [S] | Pal. gr. 23: "All abbreviations have been transcribed in expanded form" [D] | — | — | — | **NOT USABLE** (Pal. gr. 23 descriptive line-unit only) |
| **CCMH Codex Suprasliensis** (`ccmh/`) | Kielipankki raw text, 860 KB; public version, licence text not found [S] | Folio and line codes, but from Severyanov's edition [D] | 51.1% of lines end in an editorial hyphen [S] | Titlo words marked "!" [S] | Run-on | OCS, 11th c., about 127.6k tokens | Third-hand base text | **USABLE WITH WORK**, high-split comparator |
| **Padeřov Bible GT** (`paderov_bible/`) | Zenodo 7467034, 76 MB, PAGE / ALTO; CC BY 4.0 [S] | Manuscript lines | 44% of lines end in "¬"; completeness unknown [S] | Abbreviated form plus expansion tag [S] | Run-on | Old Czech, ÖNB Cod. 1175, 1432–35, 63 pages (about 42k tokens) [I] | High split | **USABLE WITH WORK**, high-split comparator |
| TOROT / PROIEL, birchbark letters, manuscripts.ru, Staročeská textová banka, IJP PAN (Polish to 1500), KorBa, Armenian (Dulaurier), Georgian, Beta maṣāḥǝft | — | No lines (TOROT, KorBa, IJP PAN, Staročeská) or no export / partial (others) [S, D] | — | — | — | — | — | **NOT USABLE** (manuscripts.ru unverified) |
| Old Hungarian (HGDS / Ómagyar Korpusz) | "free, please cite" [D] | Unverified | — | — | — | 50 texts, 2.2M tokens | Appears edition-derived [I] | open |

### English, Dutch, Celtic (scout report)

| Source | Access / licence | Lines | Line-end splits | Abbreviations | Layout | Language, date, size | Problems | Verdict |
|---|---|---|---|---|---|---|---|---|
| **MEG-C** Middle English Grammar Corpus, Stavanger (`meg_c/`: manual and catalogue only) | uis.no; zips in four versions, "Base" is the one to use. A search snippet quotes CC BY-NC-SA 3.0 [D]. A bot challenge blocks automated download; the Internet Archive does not hold the Base zip | "The text is transcribed line for line, with manuscript line division marked by the Return key" (manual 2011.1 §3.3.3) [D] | Complete: "word division at the end of lines is marked by adding # to the end of the first half… If the scribe has marked the division with a hyphen… = before the hash" [D]. Scribal spacing recoverable ("-" joins, "+" splits) [D] | Lower-case codes per type of abbreviation mark (Hector's classes) [D] | Catalogue genres: religious verse and prose, documents, Medica, Herbal, Alchemica, cookery, Prose Brut [D] | Middle English c. 1325–1500; 410 samples, about 664.5k words; each sample one scribe's text of at most about 3,000 words [D] | Short samples (about 3k); access | **USABLE**, pending a manual browser download |
| **MELD** Middle English Local Documents (`meg_c/MELD_Manual_2017_1.*`) | as MEG-C | as MEG-C | as MEG-C | as MEG-C | Documents | 2,017 documents, 1399–1525 | Short; pooling needed; access | **USABLE WITH WORK** |
| **LAEME** Linguistic Atlas of Early Middle English (`laeme/`) | Per-text TEI at `amc.ppls.ed.ac.uk/laeme/lib/datafiles/xmlFiles/<id>.xml`; no licence stated, citation requested [S] | `<lb/>` manuscript lines; folio and column in `<locus>` [S] | Complete: `<w>…<lb/>…</w>`; scribal joins as `join` [S] | `<abbr><am/><ex/></abbr>`: recoverable [S] | Per manuscript (Ayenbite run-on; Havelok one verse per line) [S] | Early ME 1150–1325; 167 texts, 60 with ≥2k words, 22 from 1275 on. Ayenbite 30,193 words, 24% split lines; Havelok 17,091 words, 0 splits [S] | Mostly before the target period; some texts tagged in samples only | **USABLE** |
| **LAOS** Linguistic Atlas of Older Scots (`laos/`) | as LAEME [S] | as LAEME | as LAEME (12% split lines in one sample) | 16% of words abbreviated [S] | Documents | Older Scots 1380–1500; 1,242 documents, 349k words; only 2 have ≥2k words | Pooling (e.g. Parliament registers PA 2/2, PA 2/3) | **USABLE WITH WORK** |
| **PPEA** Piers Plowman Electronic Archive (`piers_plowman_ppea/`) | XML per manuscript at `piers.chass.ncsu.edu/xml/<sigil>/text`; "©1994–2026 SEENET, All Rights Reserved" [S]: permission needed for computational use | `<l>` = verse line = manuscript line in W [S] | Verse; manuscript separations marked by "shadow hyphen" [D] | `<expan>`: recoverable [S] | Line-unit verse | W (Trinity College Cambridge B.15.17): 7,363 lines, about 69.6k words [S]; about 30 other manuscripts at various stages [D] | Licence | **USABLE WITH WORK** (permission) |
| Canterbury Tales Project (Hengwrt, Ellesmere) | Commercial CD-ROMs; OTA and Michigan copies behind bot protection [D] | — | — | — | Verse | — | Access | **NOT ACCESSIBLE** |
| **Caxton Canterbury Tales** 1476, 1483 (`caxton_ct_dmu/`) | caxton.dmu.ac.uk, HTML per folio; CC BY-SA 2.0 UK [S] | Print lines [S] | Printer's hyphens only; unmarked splits unknown | Italic expansions: recoverable [S] | Verse plus prose | English prints | Editorial line numbers mixed into prose; one press | **USABLE WITH WORK** (print, breadth) |
| AEME (Laud Misc 108) | GitHub, provisional, no licence [S] | `<l>` | — | `<choice>` | Verse | — | Overlaps LAEME | low priority |
| Auchinleck (NLS), Helsinki Corpus, CMEPV, Paston, Early English Laws, Old English (DOE corpus, OEPF, Electronic Beowulf) | — | — | — | Auchinleck: "Scribal abbreviations are silently expanded"; OEPF silently expanded; Helsinki "keyed in from printed editions" [D, S] | — | — | — | **NOT USABLE** |
| **Herne Carthusian manuscripts** (Zenodo 10005366) (`herne_middle_dutch/`) | 18 zips of PAGE XML, 166 MB; CC BY 4.0; scribe column per page [S] | Manuscript lines [S] | Scribal hyphens only (KBR 3093-95: 16.8% of lines end in "-"); unmarked splits not flagged [S] | Unexpanded ("without brevigraph expansion"); 24% of words carry a sign [S] | Mostly run-on prose, some verse | Middle Dutch, 14th c. second half. KBR 3093-95 (ground truth): 40,444 words, scribes α and β. Hand-corrected pages: KBR 2485 (116 pages), KBR 2877-78 (122), Gent UB 1374 (264) [S] | Most other pages are uncorrected HTR; scribe labels may be per codex | **USABLE WITH WORK** (corrected pages only; word-break model) |
| **MVN** Medieval Miscellanies from the Low Countries (`mvn_huygens/`) | `github.com/HuygensING/mvn-xml`, TEI, no licence file; Zenodo deposits reported CC BY-SA 4.0 (unverified) [S, D] | `<lb n xml:id="….lb.n"/>` manuscript lines [S] | Scribal hyphen `<c type="shy">`. Unmarked split = no whitespace at `<lb/>` per the guidelines; none found by scan (verify) [D, S] | `<choice><abbr>…<g/></abbr><expan>` / `<ex>`: recoverable [S] | Per manuscript | Middle Dutch miscellanies. Gent UB 1374 (one scribe, verse written run-on, about 77.6k words, 37% of words abbreviated); KB 75 H 57 Blauwe Schuit (two hands, one verse per line, about 16.2k); KBR II 144 Serrure (verse, prose and Latin, about 56.8k); KBR II 116 (about 5.3k) [S] | Licence file missing; unmarked-split convention unverified | **USABLE** (compilations) |
| **Corpus Middelnederlands** (INT) (`corpus_middelnederlands/`) | Full XML through BlackLab [S] | Mostly edition lineation or none [S] | — | — | — | 371 texts | Editions | **NOT USABLE**, except **Hattem C 5** (22 texts, WEMAL diplomatic edition, about 143k words, 2nd half 15th c., recipes; manuscript lines kept, expansions marked, splits "-" of unknown origin): **USABLE WITH WORK**. Also *Van den proprieteyten der dingen* (print 1485, about 509k words, print lines) |
| **Corpus Gysseling** (INT) | — | Edition page:line (`lb n="20:28"`); 402 edition lines vs about 900 manuscript lines in charter 0003 [S] | — | Expansions marked | Charters; 21 verse texts in edition lines | Middle Dutch, 13th c. | Editorial lineation | **NOT USABLE** |
| **C14NL** (KANTL; Flemish part of the Van Reenen-Mulder corpus) (`c14nl_kantl/`) | bouwstoffen.kantl.be/C14NL/, CC BY-SA 3.0 [S] | Source lines `<lb/>` [S] | Inside `<w>` in 157 tagged texts; unmarked in 440 untagged [S] | `<abbr expan>` [S] | Charters | 14th c., 597 charters, 194k words, median 302 words; none ≥2k; no hand information | Short | **USABLE WITH WORK** (pooled, descriptive) |
| **Welsh Prose 1300–1425** (Cardiff) (`welsh_prose_1300_1425/`, about 10 pages) | HTML per page; XML not downloadable; duplication allowed only "for non-commercial research and education in print form; other uses need permission". **robots.txt disallows AI agents (incl. Claude-User)**; the scout stopped after about ten pages [S, D] | Manuscript lines (ids like p93rc0l1) [S] | Complete: editorial "+" on every split ("Words that begin on one line and end on another are indicated by a blue or olive +"); 17–44% of lines split in samples [S] | Expanded, marked `<span class="expan">`: recoverable [S]. Manuscript word division kept; fillers marked [S] | Prose; genre labels (Medical, Law, History, Romance, Religious, Wisdom) [S] | Middle Welsh; 54 manuscripts, 2.8M words; hand per page with Huws's scribe designations [S] | Permission; high split | **USABLE WITH WORK** (written permission required; do not scrape) |
| Cyfraith Hywel (Glasgow), Aberystwyth Welsh prose, CELT Irish, Breton, Cornish | Glasgow CC BY 4.0, no lines; Aberystwyth unreachable; CELT restricted, editorial word division [S] | — | — | — | — | — | — | **NOT USABLE** / not found |

---

## (b) Draft candidate panel

The draft rule for this list:
- the manuscript's own lines;
- splits recoverable;
- abbreviations unexpanded or expansion-marked;
- at least 2,000 tokens;
- a split rate near zero unless flagged (Q1);
- at most 3 texts per language.

Token counts are diplomatic tokens excluding punctuation (German, from the inventories) or whitespace tokens (others).

| # | Text (shelfmark) | Language | Date | Hand / ms | Genre | Layout | Tokens | Split / line | Source | Basis |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Heinrich Wittenwiler, *Der Ring* (BSB cgm 9300) | German (ENHG) | c. 1410–20 | 1 ms | verse narrative / satire | line-unit (verse per line) | 16,506 | 0.000 | ReF F069 | [S] |
| 2 | *Runtingerbuch* (Regensburg, StadtA, Histor. II,1) | German (ENHG) | 1383–1407 | only Matthäus Runtinger's entries transcribed (other hands skipped) | account / trade book | entries start lines ("It̄ …"), run-on inside an entry | 13,571 | 0.019 | ReF F002 | [S] |
| 3 | *Iatromathematisches Hausbuch* (Philadelphia, UPenn LJS 463) | German (ENHG) | 1443 | main scribe; header names Heinrich Stegmüller von Wiesensteig; two other scribes (ff. 73r–74r) excluded from the excerpt | illustrated medical-astrological compilation | run-on prose; text wraps around pictures (short lines) | 23,229 | **0.147** | ReF F116 | [S] |
| 4 | *Hartebok* (Hamburg, SUB, Cod. in scrin. 102c) | Middle Low German | 1476 | "vermutl. verschiedene Hände" | verse compilation | line-unit, **two verses per line** (often split by "/"; Q5) | 29,266 | 0.001 | ReN | [S] |
| 5 | *Spieghel der leyen* (Münster, Diözesanbibl., Ms. G4 57) | Middle Low German | 1444 | 1 ms | religious instruction | run-on prose | 22,473 | 0.020 | ReN | [S] |
| 6 | Letters of Hildebrand Veckinchusen (Tallinn, StadtA, Bh 81 i–ii) | Middle Low German | 1413–23 | autographs, one writer (27 letters, "Autographe") | letters | run-on prose | 17,166 | 0.009 | ReN | [S] |
| 7 | Pero López de Ayala, *Rimado de palacio* (BNE MSS/4055) | Castilian | c. 1426–50 | unknown copyist | verse | line-unit | ~49k | 1 / 6,738 | HSMS RIM | [S] |
| 8 | *Libro de Alexandre* (BNE VITR/5/10) | Castilian | 14th c. | Juan Lorenzo de Astorga | verse narrative | line-unit | ~72k | 29 / 10,164 | HSMS ALX | [S] |
| 9 | *Cancionero de Baena* (BnF esp. 37) | Castilian | c. 1445–50 | 1 ms | verse anthology (compilation) | line-unit, prose rubrics | ~148k | 2% of lines | HSMS BAE | [S] |
| 10 | Petrarch, *Rerum vulgarium fragmenta* (Vat. lat. 3195) | Italian | 1366–74 | Petrarch + Malpaghini | lyric | line-unit (1 or 2 verses per line) | ~50k [I] | ~0 [I] | Petrarchive | [S] layout, [I] size |
| 11 | Mishnah, Kaufmann A 50 (Budapest) | Hebrew | 11th–13th c. | 1 main scribe | legal compilation | run-on prose, fillers | 190,851 | ~0 (1 / 33,151) | Digital Mishnah | [S] |
| 12 | Tosefta(?), London BL Add. 27296 | Hebrew | unverified | unverified | legal compilation | run-on, fillers | 57,768 | ~0 | Sofer Mahir | [S] (HTR v0.9) |
| 13 | Mishnah, Cambridge UL Add. 470.1 (or Parma 3173) | Hebrew | 15th c. | — | legal compilation | run-on | ~5 MB TEI [I] | ~0 [I] | Digital Mishnah | [I] |
| 14 | BULAC MS.ARA.1977 | Arabic | 18th–19th c. | 1 | chronicle / cosmogony | run-on | 59,660 | ~0 | RASAM | [S] |
| 15 | BULAC MS.ARA.609 | Arabic | 18th–19th c. | 1 | inheritance law | run-on | 30,003 | ~0 | RASAM | [S] |
| 16 | BULAC MS.ARA.417 | Arabic | 19th c. | 1 | history | run-on | 6,634 | ~0 | RASAM | [S] |
| 17 | Gospels, ÖNB Cod. Syr. 1 | Syriac | 1545 | Moses of Mardin | scripture | run-on | 22,353 | 0 | Syriac HTR WS | [S] |
| 18 | *Havelok* (Bodl. Laud Misc 108) | Middle English | c. 1300–25 | one hand | verse romance | line-unit (verse per line) | 17,091 | 0 | LAEME | [S] |
| 19 | *Piers Plowman* B (Trinity College Cambridge B.15.17, "W") | Middle English | c. 1400 | "Scribe B" (literature; also attributed Hengwrt / Ellesmere) | verse | line-unit | ~69.6k | ~0 (verse) | PPEA (permission needed) | [S] |
| 20 | Dan Michel, *Ayenbite of Inwyt* (BL Arundel 57) | Middle English (Kentish) | 1340 | author's autograph | religious prose | run-on | 30,193 | **0.24** | LAEME | [S] |
| 21 | *Blauwe Schuit* manuscript (The Hague, KB 75 H 57) | Middle Dutch | 15th c. [I] | two hands | verse miscellany | line-unit (verse per line) | ~16.2k | ~0 [I] | MVN | [S] |
| 22 | Heber-Serrure codex (Gent UB 1374, Herne) | Middle Dutch | 14th c. 2nd half | one scribe | verse compilation written run-on | run-on | ~77.6k | scribal hyphens 1,427; unmarked splits unverified | MVN (also Herne ground truth) | [S] |
| 23 | Hattem C 5 | Middle Dutch | 15th c. 2nd half | hands unknown | medical and technical recipes (compilation) | mixed: entries start lines | ~143k | "-" marks, origin unknown | Corpus Middelnederlands (WEMAL) | [S] |

Welsh is the strongest remaining language with complete split marking (Llyfr Ancr, Jesus College 119, 1346, 62.8k;
BL Add. 14912, medical, 19.5k; Red Book of Hergest). It needs written permission from Cardiff, and its robots.txt
disallows AI agents. MEG-C (15th c. Medica, Herbal, Cookery samples of about 3k words, complete `#` split marking) needs a
manual browser download.

**Alternates (verified in the inventories [S]).**
- German:
  - Märterbuch Klosterneuburg Cod. 713 (V, 23.5k, 0.001);
  - Erfurter Moralität, Coburg Ms. Cas. 43 (V, 1450, 26k, 0.004);
  - Mondwahrsagetext / Mondbuch, Heidelberg Cpg 3 (verse prognostic text, 1400–20, 8.8k, 0.000);
  - Landregister Sorau 1381 (register, 25k, 0.017);
  - Chronik Erhards von Appenwiler, Basel E VI 26 (0.022);
  - Ältestes Stadtbuch Dresden (8.9k, 0.004);
  - Buch aller verbotenen Künste, Heidelberg cpg 478 (1465, 21k, 0.109);
  - Ulmer Wundarznei, Schaffhausen Gen. 26 (0.122);
  - ReM *Buch von guter Speise* (cookbook, 14th c., 7.9k, about 0.14);
  - DTA *Kuchemaistrey* 1490 (print, cookbook, 20.7k, about 0).
- Middle Low German:
  - Arzneibuch Abdinghof, Paderborn V V a 3 (medical / recipe, 16.7k, 0.166);
  - Valentin vnde Namelos, Stockholm Vu 73 (V; the same codex as three other ReN texts, one hand cluster);
  - Livländische Sammlung 1431 (V);
  - Gandersheimer Reimchronik (V);
  - Meister Stephan, Schachbuch, Gdańsk Ms. 2416 (V, 14th c.).
- Castilian:
  - BAS / BAG / BAT (Libro de buen amor, three hands);
  - BER (Berceo compilation, RAE 4);
  - CID;
  - APO;
  - TES *Tesoro de los remedios* (prose recipe, high split).

**Reachability against the §4 minimums, as of this draft.**

| Minimum | Status |
|---|---|
| ≥ 20 texts | **Reachable**: 23 listed, of which 22 are downloadable now (text 19 needs permission). 12 needs a correction-level check, 13 is only inferred, and 22–23 need an unmarked-split check. Near-zero split and usable now: 1, 2, 4–9, 11, 14–18 (14 texts, split verified), plus 10 and 21 (split inferred) |
| ≥ 6 languages | **Reachable**: German, Castilian, Italian, Middle English, Middle Dutch, Hebrew, Arabic, Syriac (8), or 9 with Middle Low German counted separately (Q2). In-period Latin-script vernaculars alone: German, MLG, Castilian, Italian, English, Dutch |
| ≥ 12 independent hands | **Reached**: 23 different manuscripts. Possible shared scribe: text 19 ("Scribe B") with Hengwrt / Ellesmere, which are not in the list |
| ≤ 3 per language or hand cluster | Respected in the draft; the Hebrew witnesses are one text (the Mishnah), so they may count as one cluster for content (Q2) |
| ≥ 3 genre classes | **Reached**: verse narrative / lyric, administrative / commercial, medical / recipe, legal / religious compilation, religious prose, letters, chronicle, scripture |
| Compilations / miscellanies | **Reached**: Hartebok, Cancionero de Baena, Kaufmann Mishnah, Iatromathematisches Hausbuch, Blauwe Schuit, Heber-Serrure codex, Hattem C 5 |
| Layout classified | **Reached** for the draft. Line-unit: 1, 4, 7–10, 18, 19, 21. Entry-structured: 2, 23. Run-on: the rest. Two-verses-per-line cases (4, 10) need Q5 |
| Near-zero split, unexpanded abbreviations | **Reached**: 14 texts verified, 2 inferred (10, 21). Flagged high-split: 3 (0.147) and 20 (0.24). Unverified: 22, 23 |
| 14th–15th c. hands, Latin or European vernacular | German, MLG, Castilian, Italian, English, Dutch. **No Latin text meets the requirement** |

**What is missing.**
1. **Latin.** No 14th–15th c. Latin manuscript with its own lines, recoverable splits, unexpanded abbreviations and ≥2k
   tokens was found. The HTR sets have about 5 pages per manuscript; the large Latin sets are expanded (e-NDP and others).
2. **Low-split run-on prose in Latin script is rare.** Verse and registers dominate the near-zero-split class. Most 14th–15th c.
   prose splits 10–35% of lines, while non-Latin-script prose (Hebrew, Arabic, Syriac) splits almost none. So the
   near-zero-split run-on prose class is mostly non-Latin-script and out of period.
3. **Old Norse (Menota) is not verified**: no sample could be obtained without the web app.
4. **Access-blocked sources with complete split marking** would add the most:
   - Middle Welsh (Cardiff, permission needed);
   - MEG-C 15th-c. English Medica / Herbal / Cookery samples (manual download; samples of about 3k words);
   - Hengwrt / Ellesmere (commercial).

---

## (c) Open questions needing a decision

- **Q1. Split policy.**
  - B splits no words (PHASE_820). Latin-script prose manuscripts of the period split 10–35% of lines, with every split
    recoverable in ReM / ReF / ReN / Menota / BFM / DocLing / papyri.
  - Options:
    - (a) restrict the decisive panel to texts below a split threshold (for example 0.03), set from metadata;
    - (b) admit high-split texts as a separate class with a declared rule for split words (assign to the start line, the
      end line, or drop the two lines);
    - (c) both, with (a) decisive.
  - The threshold and the rule must be frozen before any NL statistic.
- **Q2. Language and cluster units for the "≤ 3" cap.**
  - Is Middle Low German a separate language from High German?
  - Are MHG and ENHG one language?
  - Are Castilian and Aragonese separate?
  - Do several witnesses of one text (Mishnah; Libro de buen amor) count as one cluster even when the hands differ?
  - Do ReN charter groups, which pool several writers, count as one hand?
- **Q3. "Written form" where the corpus marks expansions but drops the sign's shape** (HSMS `< >`, ReN `{R_..}`), and where
  word spaces are the transcriber's (RASAM Maghribi Arabic; papyri).
  - Proposal: written form = base letters plus one generic abbreviation mark per expansion. Needs a ruling.
- **Q4. Line fillers** (Digital Mishnah `<surplus reason="fill">`, Sofer Mahir brackets, ReN `$Zeilenfüllmaterial$`,
  Castilian "z"): keep them as tokens (mechanism 3 belongs to the rival) or drop them?
- **Q5. Verse layouts with two verses per manuscript line** (Libro de buen amor S; Petrarch's sonnets via
  `lg type="dblvrs"`; the MLG *Hartebok*, verses split by "/"): line-unit or run-on?
- **Q6. Licences.**
  - Non-commercial or restricted: HSMS CC BY-NC-SA; Sofer Mahir CC BY-NC-SA; Digital Mishnah mixed / "restricted"; early
    DTA texts CC BY-NC 3.0 DE; Post Scriptum ELRA; DocLing no reproduction.
  - Conflicts or gaps: ReF Zenodo CC BY vs project CC BY-SA; RASAM Apache / MIT / CC BY; Castilian HTR; LAEME and MVN
    state no licence (MVN's Zenodo deposits reportedly CC BY-SA 4.0); MEG-C reportedly CC BY-NC-SA 3.0.
  - Research use is fine, but the repository is mirrored to public GitHub. Keep corpora out of git (`data_scout/` is
    ignored) and commit only code, per-text hashes and derived statistics? Needs a ruling.
- **Q7. Human-mediated access.** Should the user be asked to obtain these?
  - Menota texts, through the Corpuscle app, possibly with a licence acceptance.
  - The MEG-C / MELD Base zips, by browser download past a bot challenge.
  - Written permission from Cardiff (Welsh Prose 1300–1425; its robots.txt disallows AI agents, so no scraping).
  - Permission from SEENET (PPEA, "All Rights Reserved").
- **Q8. Latin gap.**
  - Options:
    - (a) proceed without 14th–15th c. Latin and name Latin as open in the scope sentence;
    - (b) pursue the leads not checked: Himanis, monasterium.net CEI, Charrette-style permissions, Carmina Burana or Latin
      glossaries / herbals in diplomatic line-by-line editions;
    - (c) use Aberdeen (c. 1200) descriptively only.
- **Q9. ReM Edition-primary verse.**
  - 37 of the 73 verse texts with ≥2k tokens are written run-on in the manuscript; their manuscript lines are secondary
    breaks.
  - The TEI moves a break inside a word to after the word.
  - Options: verify with the ReM JSON (158 MB, not downloaded), or use only the 29 texts whose manuscript lines equal
    verse lines.
- **Q10. Blindness.** Is it acceptable that the scouting computed per-text tokens, lines, tokens per line and line-end
  split counts? These are not line-position statistics, but they were seen before the lock.
- **Q11. Period.** Hebrew Kaufmann (11th–13th c.), Arabic (18th–19th c.) and Syriac (1545) are outside the 14th–15th c.
  They give breadth of script and language. Should they enter the decisive panel or stay descriptive?
- **Q12. HTR-assisted transcriptions** (Sofer Mahir v0.9; MAKHZAN layers named after a model; Herne pages not corrected
  by hand): what correction-level evidence is required? Proposal: hand-corrected ground truth only.
- **Q13. Deduplication.** ReM `Y` files (alternative transcriptions of the same manuscript), ReF.UP (duplicates of
  ReF.MLU), ReN texts sharing a codex (Stockholm Vu 73; Helmstedt Cod. Guelf. 1203), Gent UB 1374 (in both MVN and
  Herne), and Laud Misc 108 (LAEME and AEME): dedupe by shelfmark before freezing.
