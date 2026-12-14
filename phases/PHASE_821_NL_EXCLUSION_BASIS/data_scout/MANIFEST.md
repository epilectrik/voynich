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

---

## (d) Follow-up scouting

**Date:** 2026-12-13, after SCOPING v2.1 §9. **Scope:** the Latin gap (Q8), the split rates of texts 10, 21, 22 and 23,
and other languages where cheap.

**What was computed.** The same inventory counts as before: tokens, lines, and line-end split counts. Two things are new.
- A *lexical screen* for unmarked splits. At each line boundary not already flagged as a split, it tests whether the last
  word plus the next line's first word occurs at least twice as a whole word inside lines, while one of the two parts
  never does. It counts splits; it computes no line-position statistic. It finds only splits whose whole word recurs, so
  it is a lower bound on unmarked splits.
- A *fragment-start screen*: a short, lower-case line-initial word that never occurs inside a line. Hits were read by eye.

No Voynich data was touched.

**Where things are.**
- Scripts, all run with `python -I`: `../scripts/scout/followup/`.
  - `mvn_split_verify.py`, `mvn_lang_lines.py`: MVN TEI.
  - `mnl_blacklab_splits.py`: Corpus Middelnederlands.
  - `petrarchive_lines.py`: Petrarchive.
  - `alto_split_profile.py`, `sourcedoc_split_profile.py`: ALTO, and TEI with a `sourceDoc`.
  - `catmus_meta_columns.py`, `catmus_meta_summary.py`: CATMuS. These read only the text and metadata columns, by HTTP
    range requests; no line images were downloaded.
  - `faithful_tei_profile.py`: Faithful Transcriptions.
- New samples, about 50 MB in all:
  - `petrarchive/content/` (104 charta files);
  - `corpus_middelnederlands/followup/` (Hattem parts 02, 12, 21);
  - `catmus_medieval/followup*/` (column extracts);
  - `cremma/{latin6395, bodmer_168-otinel, vaticane_reg_lat_1616-otinel, pennsylvania_codex_909-eneide,
    bnf_fr_22549-septSages, kbr_9232-examensMoraux}/`;
  - `htromance/{arsenal1046, lat8001, bnf-it-79, bnf-it-583}/`;
  - `gallicorpora/full_*.xml`;
  - `faithful_transcriptions/`.
- `data_scout/` now holds about 0.59 GB.

**Split rate.** Split boundaries divided by line boundaries (lines − 1) within a text.
- "Marked" counts the scribe's hyphens, hyphens the editor supplied, and no-whitespace joins at `<lb/>`.
- Lexical candidates are reported separately. Marked plus lexical gives the upper figure.

**Access note, for the user's judgement.** The `robots.txt` of `corpusmiddelnederlands.ivdnt.org` (Cloudflare-managed)
allows `User-agent: *`, but:
- it carries `Content-Signal: search=yes, ai-train=no, use=reference`;
- it disallows named AI crawlers (ClaudeBot, anthropic-ai, Claude-Web).

This pass fetched three Hattem documents through the BlackLab API (6.8 MB), on top of the earlier pass's samples, for
counts only, as reference use with no training. Nothing more will be fetched there without the user's decision.

**Resolution (2026-12-13, at the main session):** because the site's robots.txt disallows ClaudeBot by name, every file fetched
from corpusmiddelnederlands.ivdnt.org (both passes) was deleted from `data_scout/`, and the source is excluded from
PHASE_821. Hattem C 5 (text 23) was descriptive-only anyway (split rate 0.127–0.138); its counts above stay as recorded. Every other source
fetched here was GitHub, Zenodo, Hugging Face, or a Huygens or DBNL information page. No registration was needed, and no
personal data was sent.

### (d1) Verified split rates: texts 10, 21, 22, 23

| # | Text | Lines | Tokens | Splits, marked | Lexical screen | Split / line | Verdict |
|---|---|---|---|---|---|---|---|
| 10 | Petrarch, *RVF* (Vat. lat. 3195) | 4,090 | 48,766 word tokens (55,414 with punctuation) | 1 line ending in a hyphen; 0 verses encoded across two line units | n/a (whole verses per line) | **0.0002** | **decisive, USABLE** |
| 21 | *Blauwe Schuit* manuscript (KB 75 H 57) | 2,738 | 16,166 | 0 | 0 | **0.000** | **decisive, USABLE** |
| 22 | Heber-Serrure codex (Gent UB 1374) | 7,034 | 77,622 | 1,411 = 666 scribal `<c type="shy">` + 3 plain "-" + 742 editor-supplied | 22 (0.003) | **0.201** (≤ 0.204) | split class (descriptive) |
| 23 | Hattem C 5, parts 02, 06, 12, 21 (of 22) | 9,183 | 53,125 | 1,166 `<pc>-</pc>` before `<lb/>` | 103 (0.011) | **0.127** (≤ 0.138) | split class (descriptive, with work) |

**Text 10, Petrarchive (Vat. lat. 3195).**
1. *Access / licence.* GitHub `Petrarchive/The-Petrarchive`, `content/c*.xml`: 104 charta files, 4.0 MB. The repository
   `LICENSE` is TEI Boilerplate's (CC BY 3.0); the edition's site footer says CC BY 4.0. Two test files were skipped
   (`c026r_donna`, `c026r_test`). [S]
2. *Line source.* Petrarch's 31-line ruled canvas.
   - Each `<lg type="dblvrs|trplvrs|single">` is one manuscript line holding 2, 3 or 1 verses.
   - Each `<l>` outside such a group is one line (sestine in columns).
   - `@corresp="#canvasline"` is missing on some groups, so the group structure defines lines, not the attribute.
   - Units: 3,522 two-verse, 127 three-verse, 129 one-verse, 394 lone `<l>`, 2 prose lines. [S]
3. *Split marking.* No element lets a word straddle two lines: 0 `@part`, 0 `<lb/>` inside `<l>`. One line ends in "-".
   The edition places whole verses on canvas lines. [S]
4. *Abbreviations.* `<choice><abbr>/<expan>` through DOCTYPE entities (the parser expands them); kept. `<orig>/<reg>`
   keeps the manuscript word division (`chel`, `laspetta`). `<supplied>` punctuation is to be dropped. [S]
5. *Layout.* Line-unit (paired) under Q5: two verses per line in sonnets, two or three in canzoni, one in sestine.
   13.5 tokens per line. [S]
6. *Language, date, hand, tokens.* Italian, 1366–74.
   - Hands: Giovanni Malpaghini (ff. 1r–38v, 53r–62r) and Petrarch (ff. 38v–49r, 62r–72v). [D, from catalogue and
     facsimile descriptions found by search; not checked in the edition]
   - One codex, so one hand cluster (Q2).
   - 4,090 lines, 48.8k word tokens. [S]
7. *Problems.* None for the decisive rule. The diplomatic layer is abbr plus orig, with expan, reg and supplied
   dropped.

**Text 21, Blauwe Schuit manuscript (KB 75 H 57).**
1. *Access / licence.* `HuygensING/mvn-xml`, `bs/bs.xml`. CC BY-SA 4.0 in the file header and on the web edition;
   Zenodo 10.5281/zenodo.8396664. [S]
2. *Line source.* `<lb n xml:id>` marks manuscript lines: 2,709 `<l>`, 0 `<p>`, 60 heads. [S]
3. *Split marking.* 0 scribal hyphens, 0 hyphens supplied by the editor, 0 no-whitespace joins, 0 lexical candidates. [S]
4. *Abbreviations.* `<choice><abbr>…<g/></abbr><expan>…<ex/></expan>`. 10.7% of tokens carry a sign. [S]
5. *Layout.* Line-unit, one verse per line.
6. *Language, date, hand, tokens.* Middle Dutch with German colouring. c. 1442 (watermarks), probably Holland.
   - Two collaborating hands in littera cursiva: A wrote ff. 1r1–27r1, B wrote ff. 27r2–67v20. [D, edition summary]
   - Edited by Brinkman, diplomatic with a "strenge benadering" (strict approach). [D]
   - 16,166 tokens. [S]
7. *Problems.* No collation statement; readers are referred to the photographs. [D]

**Text 22, Heber-Serrure codex (Gent UB 1374).**
1. *Access / licence.* `HuygensING/mvn-xml`, `hbsr/hbsr.xml`; CC BY-SA 4.0. [S]
2. *Line source.* Manuscript `<lb>`; verse is written run-on, 11.0 tokens per line. [S]
3. *Split marking.* Complete. The scribe's own hyphens are `<c type="shy">` (666, plus 3 plain "-"). Where the scribe
   wrote none, the editor adds `<supplied><c type="shy">-</c></supplied>` (742).
   - Unmarked splits are therefore present in the manuscript: 53% of all splits.
   - They are recoverable from the edition.
   - The earlier entry ("scribal hyphens 1,427") counted both kinds as scribal. [S]
4. *Abbreviations.* abbr kept; 36.6% of tokens carry a sign. [S]
5. *Layout.* Run-on verse.
6. *Language, date, hand, tokens.* Middle Dutch, second half of the 14th c. One copyist, the "Tweede Partie-kopiist"
   (the Speculum scribe), per the `handNote`.
   - **Hand-made:** transcribed from photographs, then collated in situ with the original (`sourceDesc`). [S]
   - 77,622 tokens.
7. *Problems.* The split rate, 0.20, fails the 0.03 cap.

**Text 23, Hattem C 5.**
1. *Access / licence.* Corpus Middelnederlands (INT) BlackLab `docs/<pid>/contents`. DBNL `_hat001hatt03_01` (WEMAL
   edition, 2017; colofon: "redactionele ingrepen: geen"). See the access note above. [S, D]
2. *Line source.* `<lb n>` manuscript lines; `<w>` tokens; editor notes as `<note resp="editor">`. [S]
3. *Split marking.* A split word becomes two `<w>`, with `<pc>-</pc>` before `<lb/>`.
   - Parts 02, 06, 12 and 21: 1,166 hyphen splits in 9,183 lines, 0.127. By part: 0.129 / 0.132 / 0.129 / 0.120.
   - The screen finds 103 more boundaries with no "-" (e.g. `brin|ghet`, `licha|me`, `Ga|lien`). So unmarked splits
     exist and are **not** flagged.
   - The origin of the "-" is not stated in the DBNL colofon. [S, D] The unflagged splits suggest the hyphens reproduce
     the scribe's. [I]
4. *Abbreviations.* Expansions as `<expan>` inside `<seg>` (marked); 18–32% of tokens. [S]
5. *Layout.* Entries (recipes) start lines; text is run-on inside an entry.
6. *Language, date, hand, tokens.* Middle Dutch, 15th c. (DBNL). Hands not documented in the material scouted.
   - Hand-made scholarly edition, not HTR. [D]
   - 53,125 tokens in the four parts, about 143k in the whole codex.
7. *Problems.* Fails the cap. The split class would need a word-break model for the unflagged splits.

### (d2) Latin (Q8)

| Source | 1 Access / licence | 2 Lines | 3 Splits | 4 Abbreviations | 5 Layout | 6 Language, date, hand, tokens | 7 Problems | Verdict |
|---|---|---|---|---|---|---|---|---|
| **Paris, BnF, lat. 6395**: Seneca, *Medea* (from v. 284) | CREMMA Medii Aevi, `HTR-United/CREMMA-Medieval-LAT/data/Latin6395`, 3 double-page ALTO; CC BY 4.0 [S] | ALTO lines in SegmOnto zones: main zone 622 lines; margin 49 (speaker names); running titles 7 [S] | 0 hyphen-final; 0 lexical candidates in 610 boundaries; all 20 fragment-start hits are verse-initial words. Split **0.000** [S]. CATMuS rule: a hyphen only if written [D] | Graphemic, unexpanded (ũ, ꝑ, q̃, ꝯ) [S, D] | Line-unit verse (drama; a change of speaker gives half-lines) | Latin, **14th c.**, Semitextualis libraria, one hand [D, README]; **3,171** main-zone tokens [S] | Short (6 pages). Transcription credited to the SCTA project, with corrections for abbreviations [D]. Margin speaker labels to drop. A copy of an ancient text | **USABLE (decisive)** |
| **Paris, BnF, Arsenal 1046**: Ovid, *Metamorphoses* I (ff. 1r–5v) | HTRomance `medieval-latin/data/bnf-arsenal-ms-1046`, 10 ALTO pages; CC BY 4.0 [S] | 387 main-zone lines (2 interlinear) [S] | 0 hyphen-final; 1 lexical candidate (a numeral). By eye, 1–2 overflowing verses continue on the next line (`muta \| stis`; perhaps `mina…\|tia`). Split **0.003–0.005** [S] | Unexpanded (tñ, ẽ, ꝗ, &) [S] | Line-unit verse (hexameters) | Latin, **15th c.**, Humanistica [D]; **2,464** tokens [S] | Short; interlinear lines to drop | **USABLE (decisive)** |
| **Paris, BnF, lat. 8001**: Ovid, *Metamorphoses* XI | HTRomance, 5 ALTO pages; CC BY 4.0 | 491 main-zone lines | 0 / 0. Split 0.000 [S] | Unexpanded | Line-unit verse | Latin, 13th c.; 3,163 tokens [S] | The same work as Arsenal 1046 (one witness per work, Q2); out of period | **Alternate** |
| **CATMuS Latin prose, 14th–15th c., ≥ 2,000 tokens**. 14th c.: BnF lat. 15168 (6,196 tok), Sorbonne 193 (8,127), Mazarine 915 (5,742), Leipzig UB 758 (4,367), BnF lat. 14354 (4,076; 13th c. per HTRomance), NAL 775 (3,104), lat. 7720 (2,869), Arras 315 (2,416), NAL 730 (2,429), AN LL 108A / 108B (3,257 / 2,474), NLS Adv. 34.5.3 (2,165). 15th c.: BL Nero E VI (11,651), Lisbon BN il. 135 / 134 (Trevet; 7,932 / 4,766), AN LL 125 (3,197), Laur. Plut. 53.08 (2,983), Pal. lat. 373 (2,358), BIU Santé 5119 (2,061) | HF `CATMuS/medieval`, CC BY 4.0; column-only reads [S] | Manuscript lines, but shuffled within a shelfmark. The source repositories keep page order: CREMMA, HTRomance, HTRogène, DEEDS, ANR LIBER [S, D] | Hyphen only if written: hyphen-final share 0.00–0.14. Samples show unmarked splits (lat. 15168 lines begin "bant." and end "co", "no") [S] | Unexpanded [S] | Run-on prose (treatises, registers, narratives) | Latin, 14th–15th c.; 2–12k tokens per shelfmark [S] | High or unknown split. Rebuild order from the source repository; word-break model needed | **Split class** (with work); not decisive |
| **Faithful Transcriptions** (Zenodo 5582483): UBL Ms 758 (Latin with German), SBB Hdschr. 25 (Latin book of hours) | Zenodo, CC0; 1.4 MB TEI [S] | `sourceDoc`, `<line>`, `<w>` [S] | No split marking. Lexical screen ≥ 0.11 (Ms 758) and ≥ 0.038 (Hdschr. 25) [S] | `<choice><abbr>/<expan>` [S] | Run-on prose; hours | 14th–15th c.; Ms 758: 1,094 lines, 10,321 tokens; Hdschr. 25: 1,926 tokens [S] | Crowd transcription (Transkribathon 2021); correction level not documented | Split class / below 2k |
| TranscriboQuest 2025 Medieval Latin (Zenodo 17062009) | CC BY-NC-SA | — | — | — | Glosses | 735 transcribed lines across 12 manuscripts [D] | Too small | **NOT USABLE** |
| Himanis Guérin (Zenodo 5535306; HF `Teklia/Himanis-line`) | CC BY 4.0 / MIT | Edition text aligned to manuscript lines [D] | — | Base text is Guérin's 1881–1919 edition; sample lines are normalised and expanded (accents, apostrophes, punctuation) [S]. Mostly French [S] | Registers | 14th–15th c.; about 30k lines | Edition text; fails item 4 | **NOT USABLE** |
| monasterium.net (CEI) | Per-charter CEI XML; depth of encoding varies [D] | Variable | — | — | Charters | — | Not sampled. Charters are short (hundreds of tokens), pooling merges writers into one hand cluster (Q2), and prose charters split often | Not pursued |
| Other HTR-United Latin: Paris Bible Project, DISTINGUO, Königsfelden, Gwalther (1540–80), Caroline Minuscule | CC BY 4.0 [D] | Manuscript lines | — | — | Prose | — | Small per hand (PBP: 1,700 lines, >10 hands; Caroline: 457 lines), or prose (split class at best). Guidelines for DISTINGUO and Königsfelden not checked | Not checked further |

**Latin result.** Two decisive texts, both verse and both short: BnF lat. 6395 (Seneca, 14th c., 3,171 tokens) and BnF
Arsenal 1046 (Ovid, 15th c., 2,464 tokens). No low-split Latin prose was found. Latin therefore enters the decisive
panel in the line-unit class only, and the scope sentence should say so.

### (d3) Other languages, and Middle Dutch additions

| Source | 1 Access / licence | 2 Lines | 3 Splits | 4 Abbreviations | 5 Layout | 6 Language, date, hand, tokens | 7 Problems | Verdict |
|---|---|---|---|---|---|---|---|---|
| **Philadelphia, UPenn, Ms. Codex 909**: Octavien de Saint-Gelais, *Eneydes* | CREMMA medieval, `HTR-United/cremma-medieval/data/pennsylvania_codex_909-eneide`, 32 ALTO pages; CC BY 4.0 [S] | Two columns (MainZone#1 / #2); 2,507 lines [S] | 0 hyphen-final, 0 lexical, 0 fragment starts. Split **0.000** [S] | Graphemic, unexpanded (CREMMA) [D] | Line-unit verse (decasyllabic couplets) | **Middle French**; c. 1505–10 (Penn exhibit; catalogue range 1450–1510; CATMuS tags it 15th c.), lettre bâtarde [D]; **16,833** tokens [S] | Out of period (early 16th c.); allowed by Q11 | **USABLE (decisive)** |
| **Paris, BnF, fr. 1376**: Aimon de Varennes, *Florimont*; Chrétien, *Erec et Enide* | Gallicorpora `HTR-MSS-15e-Siecle`, assembled TEI with `sourceDoc`; CC0 [S] | 709 main-zone lines [S] | 0 hyphen-final. The 7 lexical hits are drop capitals encoded as their own line (`L \| I uilains`). Split **0.000** once `DropCapitalLine` is merged [S] | Unexpanded (sõ, mľt, Q̾) [S] | Line-unit verse (octosyllables; some verses written as two half-lines beside a miniature) | **Old French**; 1285–1315 (Gallica record) [S]; **3,910** tokens | Drop-capital lines to merge. Edge of the period | **USABLE (decisive)** |
| **Cologny, Bodmer 168**: *Chanson d'Otinel* | CREMMA medieval, 23 ALTO pages; CC BY 4.0 [S] | 1,962 lines [S] | 0 hyphen-final. The 7 lexical hits are detached initials. Split **0.000** [S] | Unexpanded | Line-unit verse (laisses). The verse-initial letter stands apart in a column and is transcribed as a separate token (about 529 line starts) | Old French, 13th c.; **14,607** tokens [S] | Out of period. The initial-letter column needs a declared tokenisation rule (merge, or keep as a line-initial form) | **USABLE WITH WORK** (decisive candidate) |
| Vatican, Reg. lat. 1616: *Otinel* | CREMMA medieval, 52 pages | 1,761 lines | 0.000 [S] | Unexpanded | Verse | Old French; 12,938 tokens | The same work as Bodmer 168 | Descriptive |
| French prose: BnF fr. 22549 (*Sept Sages*, 14th c., 13.4k tokens), KBR 9232 (*Examens moraux*, 15th c., 8.9k), BnF fr. 185 (15th c., 8.9k) | CREMMA / Gallicorpora | Manuscript lines | Lexical screen 0.09 / 0.03 / 0.08; fragment starts 0.13 / 0.08 / 0.11 [S] | Unexpanded | Run-on prose | — | Unmarked splits frequent | Split class |
| **Paris, BnF, ita. 79**: Dante, *Commedia* (*Paradiso* I–, ff. 54r–56r) | HTRomance `medieval-italian`; CC BY 4.0 [S] | 416 lines [S] | 0 / 0. Split **0.000** [S] | Unexpanded (ꝑ, pẽde) [S] | Line-unit (terza rima, a verse per line) | Italian, 14th c.; **2,404** tokens | Short | **USABLE (decisive)** |
| **Paris, BnF, ita. 583**: Boccaccio, *Teseida* (ff. 41r–43r) | HTRomance; CC BY 4.0 [S] | 360 lines [S] | 0 / 0. Split **0.000** [S] | Unexpanded | Line-unit (ottava rima) | Italian, 15th c.; **2,135** tokens | Short | **USABLE (decisive)** |
| Milan, Triv. 1080 (*Commedia*, 1337); Vat. Ott. lat. 2373 (*Commedia*) | CATMuS (eDante) | 428 / 447 lines | Hyphen-final 0 [S]; source order not checked | Unexpanded | Verse | Italian, 14th c.; 2,827 / 2,786 tokens | The same work as ita. 79 | Alternates |
| **Brussels, KBR, II 116**: handschrift Vanden Stock | `HuygensING/mvn-xml`, `vds/vds.xml`; CC BY-SA 4.0 [S] | 962 lines; 1,722 `<l>`, 3 `<p>` [S] | 0 marked, 0 lexical. Split **0.000** [S] | `<choice><abbr>/<expan>`; only 72 signs (0.5% of tokens) [S] | Line-unit verse | Middle Dutch, 15th c., **one scribe** (three codicological units) [D, summary]; **5,289** tokens [S] | The summary calls most texts prose, but the XML encodes verse lines: check the layout on the images | **USABLE (decisive)** |
| **Brussels, KBR, II 144**: handschrift Serrure | `HuygensING/mvn-xml`, `serrure/serrure.xml`; CC BY-SA 4.0 [S] | 8,209 lines; per `xml:lang`: Dutch 6,547, German 1,521 [S] | The scribe's hyphen is written as text "-": Dutch 54 (0.008), plus at most 7 lexical candidates. Split **≤ 0.010** [S] | Inline `<ex>` (expansion marked; sign shape lost) [S] | Mixed: 5,906 `<l>`, 497 `<p>` | Dutch of the Dutch–German border (hand A: around Sittard, Maastricht, Aachen); **16th c.** (hand A c. 1555; ff. 1r–113v); hands A–D plus w–z [D]; Dutch 44,430 tokens [S] | Out of period. Hand A must be isolated by folio (hand B's German riddles excluded). "woordscheiding en aaneenschrijving vaak onduidelijk" (word division in the manuscript is often unclear) [D] | **USABLE WITH WORK** (decisive candidate under Q11) |
| Catalan (CATMuS: BnF esp. 98, 15th c., 2,589 tokens; esp. 563, 14th c., 2,504) | HTRomance Spain | Manuscript lines | Hyphen-final 0; unmarked splits not checked | Unexpanded | Prose | — | Prose; the only verse set (esp. 225) is 16th c. with 1,352 tokens | Split class at best; no decisive Catalan |
| Occitan, Venetian, Galician, Navarrese (CATMuS) | — | — | — | — | — | Files of 3–35 MB, under 2,000 tokens each; except Venetian ita. 783 (Dandolo, prose, 6.4k characters). Galician esp. 37 belongs to the *Cancionero de Baena* codex (text 9's hand cluster) | Too small / same codex | NOT USABLE |
| Old Czech, Old Polish, Greek, Coptic, Armenian, Georgian, Ethiopic, Old Irish | — | — | — | — | — | — | No source beyond those in (a) | Not found |

All CATMuS-guideline sources (CREMMA, HTRomance, Gallicorpora) are HTR ground truth transcribed by hand. Gallicorpora
names its transcriber; the CREMMA and HTRomance guidelines are in the cited paper [D]. None of these sources is an
HTR-only layer.

### (d4) Updated decisive count (SCOPING §9 rules)

**Decisive now:** split ≤ 0.03 verified, ≥ 2,000 tokens, hand-made transcription, one witness per work, at most 3 per
language.

| Language | Decisive now | With work | Texts |
|---|---|---|---|
| German (MHG + ENHG) | 2 | +1 alternate (e.g. Märterbuch, Klosterneuburg Cod. 713, 0.001) | 1, 2 |
| Middle Low German | 3 | — | 4, 5, 6 |
| Castilian | 3 | — | 7, 8, 9 |
| Italian | **3** | (Triv. 1080 alternate) | 10 (split verified 0.0002), BnF ita. 79, BnF ita. 583 |
| Middle English | 1 | +1 (19, Piers Plowman W; permission) | 18 |
| Middle Dutch | **2** | +1 (KBR II 144, hand A) | 21 (verified 0.000), KBR II 116 |
| **Latin** | **2** | (BnF lat. 8001 alternate) | BnF lat. 6395, BnF Arsenal 1046 |
| **French** | **2** | +1 (Bodmer 168) | Penn Codex 909, BnF fr. 1376 |
| Hebrew | 1 | — | 11 |
| Arabic | 3 | — | 14, 15, 16 |
| Syriac | 1 | — | 17 |
| **Total** | **23** (11 languages) | **27** | |

- **Moved out of the decisive count:**
  - text 22 (split 0.20) and text 23 (split 0.13), now in the descriptive split class;
  - text 12 (HTR v0.9) and text 13 (the same work as 11) stay out (Q2, Q12).
- **§4 minimums:**
  - 20 texts: met (23);
  - 6 languages: met (11);
  - 12 independent hands: met (23 manuscripts; Petrarch's and the Blauwe Schuit's two hands are one cluster each);
  - at most 3 per language: met;
  - at least 3 genre classes: met;
  - compilations: met (Hartebok, Baena, Kaufmann, Blauwe Schuit, Vanden Stock);
  - layout classified: met.
- **In period (14th–15th c.):** 17 of the 23. Counted in: Havelok (c. 1300–25), and fr. 1376 (1285–1315) at the edge.
  Out of period: Penn Codex 909 (c. 1505–10), Hebrew, Arabic and Syriac.
- **Layout balance (to declare in the pre-registration):**
  - 15 of the 23 are line-unit verse, including every Latin, French, Italian and Middle Dutch text.
  - Run-on or entry-structured texts with near-zero splits: 2, 5, 6, 11, 14–17.
  - Low-split run-on prose in Latin script is still represented only by German and Middle Low German texts (2, 5, 6).
- **Small N.** Several new texts are just above the 2,000-token floor: ita. 583 (2,135), ita. 79 (2,404), Arsenal 1046
  (2,464), lat. 6395 (3,171), fr. 1376 (3,910). The matched-N bootstrap has to be set with them in view.
- **Before the freeze:**
  - hash each text;
  - fix the tokenisation rules for drop-capital lines (fr. 1376) and detached initials (Bodmer 168);
  - check KBR II 116's layout on the images;
  - isolate KBR II 144 hand A by folio.
