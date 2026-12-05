# PHASE_800 corpus specification (fixed before any feature is computed)

**Spec v2 (2026-12-04, after the second design audit).** v2 adds `heading_label`, `heading_verse`, `group`, the
two-level rule, edge-residue checks, and family assignments decided from catalogue facts. Files built under v1 must be
brought up to v2.

Each comparison work is cleaned and segmented into one JSON file. Segmentation is blind to feature values: nobody
building a corpus file computes any PHASE_800 feature or looks at any Voynich data.

## Where files go
- **Cleaned corpus files:** `external/phase800_corpora/_clean/<work_id>.json`. This folder is git-ignored. Several
  sources are research-only (HSMS, Gloning, Aberdeen, Corpus Corporum, the Gaskell & Bowern Koomen texts), so cleaned
  text is never put in the repository.
- **Segmenter scripts:** `phases/PHASE_800_ENTRY_ORGANIZATION_GENRE/scripts/corpus/build_<work_id>.py`.
  - Regex and logic only. No long quotations of the source.
  - Run with `python -I` on raw files.
  - Raw downloads are untrusted data. Never execute anything from them.
- **Validate** every file with `python -I phases/PHASE_800_ENTRY_ORGANIZATION_GENRE/scripts/corpus/validate800.py
  <file>`, and fix every error it reports.

## JSON schema
```json
{
  "work_id": "turner_herbal_1568",
  "family_id": "turner_herbal",
  "title": "A New Herball, parts I-III",
  "author": "William Turner",
  "language": "en",
  "date": "1568",
  "genre": "HERBAL",
  "genre_basis": "catalogue subject: herbal (plants and their virtues)",
  "source": "external/phase800_corpora/turner_herbal_1568/<raw file>  (EEBO-TCP A14059)",
  "licence_class": "open",
  "entry_level": "plant",
  "break_basis": "printer",
  "subentry_basis": "printer",
  "entries": [
    {"id": "e0001",
     "heading": "Of Follfoote or Asarabacca",
     "heading_label": "",
     "heading_verse": "",
     "group": "",
     "heading_basis": "original",
     "break_attested": true,
     "subentries": ["Asarum is called in Greke Asaron ...", "The vertue of Follfoote. ..."]}
  ],
  "removed": "front matter to ...; index; tables; footnotes; running heads; page markers; ...",
  "notes": "anything a reader needs: known gaps, doubtful breaks, OCR quality"
}
```

### Field values
- **`licence_class`:** `open` or `research_only`.
- **`entry_level`:** a short noun: plant, recipe, sign, month, day, year, term, chapter, rule.
- **`break_basis`, `subentry_basis`:** `author`, `printer`, `editor` or `none`.
  - `author`: the source's own markers (rubric, heading, paragraph mark, dated item).
  - `printer`: the early print's own divisions.
  - `editor`: a modern editor's numbering or paragraphing.
- **`heading_basis`:** `original`, `editorial` or `none`.

### Per entry
- **`heading`:** the entry's title words only (what the entry is about): "DE SILIGINE", "Of wyne", "For the
  Dropsye", "del ayre en general".
- **`heading_label`:** the label words and ordinals the printer or author uses to number or name the division,
  kept, not deleted. Examples: "CAP. II.", "Capitulo primero", "The .x. Chapytre", "Das V. Capitel diß buchs",
  "Die Erst Regel", "CANON TRICESIMVSsextus", "Item 19." for a meeting. Empty string if none. The primary analysis
  does not use this field; it is kept for sensitivities and checks.
- **`heading_verse`:** a verse or quotation that opens the entry before its own text: Paynell's Latin verse, the
  Antidotarium's mnemonic hexameter. Empty string if none. It is never placed in `heading` or `subentries`.
- **`group`:** for works with two entry levels, the id of the coarser unit this entry belongs to: the ailment
  chapter of a recipe, the dean's term of a meeting, the year of a diary day. Empty string otherwise.
  - Empty string if there is no heading.
  - A purely editorial title (a modern editor's summary) is left out, and `heading_basis` is set to `none`.
  - Heading text is never repeated inside the subentries.
- **`subentries`:** a list of strings, in the source's order. Each string is one author- or printer-made paragraph or
  rubric part. If the entry has no internal division, the list holds one string.
- **`break_attested`:** true if this entry's start is marked in the source (author or printer), false if the break
  is editorial.

## Two entry levels (rule fixed before features)
Where a work has two entry levels (*Treasure*: recipe/group; Brunschwig V: recipe/chapter; Acta: meeting/term;
Tichtel: day/year), store the finer level as entries and the coarser in `group`. Do not choose between them.

The analysis uses the primary level: the finest level whose breaks are reliable and that gives at least 20 entries.
- **Reliable:** draw 20 breaks of that level at random, with a fixed seed, and check each against the source by eye.
  The level is reliable if at least 18 of the 20 are true breaks.
- Record the check in `notes` as "break check (<level>): k/20 correct, seed s".
- If the finer level fails, record that too. The analysis then uses `group` as the entry.

## Edge residue (check before a file is final)
`validate800.py` prints each work's 15 most frequent entry-initial and entry-final tokens. It also flags marker-like
tokens in the first and last 8 positions of entries: TCP `@@DIV`, running-head words, page or signature markers,
catchwords and footnote numerals.
- Read that list for every work.
- Remove every residue item, and re-validate.
- Label words that belong to the source's own heading go in `heading_label`, not in the text.

## Families (decided from catalogue facts, before features)
A family groups works that share text: editions, translations, adaptations and derivatives. All works of a family
are held out together, and translations do not count as a second language for the stocking rule.

| family_id | works |
|---|---|
| brunschwig_thesaurus | Brunschwig 1500 herbal; Brunschwig 1512 book V (*Thesaurus pauperum*); *Treasure of pore men* (*Thesaurus pauperum* tradition) |
| roesslin | *Byrth of Mankynde*; Rösslin *Rosengarten*; Núñez |
| tacuinum | Tacuinum 1531; Herr 1533 |
| kalender_bergiers | *Kalender of Shepherdes*; *Compost of Ptholomeus* (from the *Compost et kalendrier des bergiers*) |
| godfridus_errapater | Godfridus; Erra Pater (printed together; shared prognostic material) |
| repertorio_lunario | Andrés de Li, *Repertorio*; Granollachs, *Lunario* (printed together) |
| alfonsine | *Judizios de las estrellas*; *Libro de las cruzes* (same translation workshop) |
| pseudo_lull | Testamentum; *Liber Mercuriorum*; *Practica de furnis* |

Every other work is its own family (family_id = work_id). Add any further dependence you find, with the reason, in
`notes`. Report it so the table can be updated.

## Sub-types
Each REGIMEN work also gets an optional field `subtype`: `regimen` or `womens`. Each ASTRO work gets `calendar`,
`prognostic` or `astrological_treatise`.

## Cleaning rules
**Remove:**
- front matter: title pages, privileges, dedications, prefaces and prologues, unless the prologue is itself an entry
  of the work;
- tables of contents, indexes, registers and errata;
- tables, charts and diagrams;
- footnotes, critical apparatus, variant readings and source notes;
- marginal line numbers;
- running heads, page, folio and signature markers, catchwords;
- modern editors' bracketed additions and insertions;
- `[WOODCUT]` and figure placeholders;
- translations printed beside the text (keep only the work's own language);
- later commentators' additions, where they are marked.

**Repair:**
- line-end hyphenation: join the word, including words split across a line break without a hyphen when certain;
- long s (ſ) → s;
- superscript letters rejoined ("y e" → "ye");
- split drop caps rejoined ("G Arleke" → "Garleke").

**Keep:**
- original spelling and abbreviations as written; expand nothing;
- numerals as written. The central tokenizer maps Arabic and Roman numerals to one class token.

**Entries stay in the source's order.**

Do not normalize spelling, lemmatize, translate or modernize.

## Entry definitions by genre
- **HERBAL:** one entry per plant or simple. Sub-entries: description vs virtues parts, numbered cures, lettered
  virtues, where the source has them.
- **RECIPE:** one entry per recipe.
  - Where recipes are grouped under ailment chapters (Brunschwig V, *Treasure*), the recipe is the entry, and the
    chapter heading is attached as the heading of the chapter's first recipe. The chapter is recorded in `notes` or
    in an extra optional field `group`.
- **ASTRO:** one entry per sign, planet, month, day, year or chapter, as the source divides it. Only the
  astrological or calendrical part of a miscellany is used.
- **REGIMEN:** one entry per chapter or rule. Sub-entries are the paragraphs or per-food parts.
- **TREATISE:** one entry per chapter.
- **RECORDS:** one entry per dated item: a dean's term or meeting, a diary day, an annal year. Use the finest level
  whose breaks are reliable, and say which in `entry_level` and `notes`.

## Minimums
- At least 20 entries per work after cleaning.
- If a work has fewer, still write the file, and say so in `notes`. It will be dropped by the stocking rule.
