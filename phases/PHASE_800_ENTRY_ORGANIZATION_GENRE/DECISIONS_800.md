# PHASE_800 corpus decisions (made before any feature is computed)

All decisions here were taken from the builders' reports and from catalogue facts. No PHASE_800 feature had been
computed on any work, and no Voynich data had been read for this phase. Each decision is applied in `stage1_800.py`
(`APPLY_DECISIONS`).

| # | Work | Decision | Reason |
|---|---|---|---|
| D1 | pseudo_lull_liber_mercuriorum | keep chapters I–XXVI (entries 1–26) only | chapters XXVII–LII are another version of the *Practica de furnis* text, chapter for chapter, which is already in the family (builder's report) |
| D2 | theophilus_diversis_artibus | drop Book III chapter XCVI onward (the last 18 entries) | Hendrie attributes those chapters to Eraclius: a different author and work |
| D3 | puff_1501 | family brunschwig_thesaurus | Brunschwig copies Puff's virtues word for word (builder's report) |
| D4 | heading labels that are only a preposition or article (von, vom, of, de, del, dela, de la, the) | moved back into the heading | the spec's own examples keep "DE SILIGINE" and "Of wyne" as headings; the German herbal builder put "Von" in the label. This keeps one rule across languages |
| D5 | elyot_castel_1539 book 1 (group "book1", 9 chapters) | kept in the primary analysis | they are the author's chapters; the outline part was already cut |
| D6 | cakchiquel_annals | all 34 year entries kept, including the 10 formula-only years | the author's own year entries |
| D7 | dependence between families | a shared word 6-gram check over all pairs of works (`scripts/dep800.py`), label-free. Any pair in different families sharing more than 1% of either work's 6-gram tokens is merged into one family | the builders flagged *Treasure*/Henslow as unchecked |
| D8 | brunschwig_1512 assembled file | the builder removed 20 duplicated blocks | the assembled transcription joins overlapping page ranges (affects earlier phases that counted words in this file; flagged for a later check) |
| D9 | antidotarium_nicolai | built from the raw pdftotext dump, in the print's order | `_latin_plain.txt` has footnote digits, folio marks and 7 recipes inserted from the 1581 edition (affects earlier Section S matching; flagged for a later check) |
