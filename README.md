# Foodscan

Foodscan reads an ingredient list and says how processed the food is, on the NOVA scale. It runs on a local vocabulary and never guesses: when a term has no source, it says so and abstains.

## Licences

- Code and project-written vocabulary rows: MIT (see LICENSE).
- Vocabulary rows taken from USDA FoodData Central and Wikidata: CC0 1.0.
- Vocabulary rows taken from the USDA NAL Agricultural Thesaurus: CC BY 4.0.
- `src/foodscan/resources/lexicon_odbl.csv`: derived from the Open Food Facts ingredients taxonomy. It is under ODbL 1.0 and is kept in its own file. It holds names only, with no NOVA placement.
- `src/foodscan/resources/ins_map.csv` and ten rows of `markers.csv`: the INS frequency counts, the class majorities behind those INS rows and the NOVA 4 cross-check notes come from the Open Food Facts India-market label export (database ODbL 1.0, contents DbCL 1.0).
- Data derived from Open Food Facts is offered under the same terms: ODbL 1.0 for the database, DbCL 1.0 for the contents.

NOTICE lists each source, its licence and the changes made. If you share a database built from `lexicon_odbl.csv`, credit Open Food Facts and offer it under ODbL 1.0.

Deploy check: 2026-12-26 06:12 IST.
