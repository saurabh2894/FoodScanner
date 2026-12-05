# Foodscan

Foodscan reads an ingredient list and says how processed the food is, on the NOVA scale. It runs on a local vocabulary and never guesses: when a term has no source, it says so and abstains.

## Licences

- Code and project-written vocabulary rows: MIT (see LICENSE).
- Vocabulary rows taken from USDA FoodData Central and Wikidata: CC0 1.0.
- Vocabulary rows taken from the USDA NAL Agricultural Thesaurus: CC BY 4.0.
- `src/foodscan/resources/lexicon_odbl.csv`: derived from the Open Food Facts ingredients taxonomy. It is under ODbL 1.0 and is kept in its own file. It holds names only, with no NOVA placement.

NOTICE lists each source, its licence and the changes made. If you share a database built from `lexicon_odbl.csv`, credit Open Food Facts and offer it under ODbL 1.0.
