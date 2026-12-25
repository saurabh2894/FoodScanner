# Coverage round 2: ten evaluation terms

Reviewed against main `c8b5dc6`. No vocabulary, parser, or classification changes
were made. In particular, a queue decision is not evidence that an ingredient
can be placed, and an existing row is not necessarily an admissible source for
a new row under this round's source rules.

| Term | Outcome | Evidence and exact blocker |
|---|---|---|
| dough conditioner | Held | `declared_roles.csv` already has this role as `not_named`; the evaluation queue parks it for the additive table (`evaluation/demand_bulk_1/decisions_report.csv`, rank 93). FAO 2019 is cited there for the absence of the class in its NOVA discussion, not as identity evidence. No lexicon row added. |
| reconstituted skimmed milk | Held | The existing queue parks it as `extraction_not_vocabulary` (rank 102). The R5 input contains this phrase as a comma-separated entry, so the queue's extraction explanation alone does not establish that it is joined text. The existing PARK still blocks a new row; no exact-term admissible identity and named NOVA placement were verified in this review. |
| skimmed milk powder or concentrate | Held | The queue parks it as `extraction_not_vocabulary` (rank 104). R5 uses an explicit alternative, not a single established ingredient identity; a powder rule cannot automatically place the concentrate alternative. No exact-term admissible identity and named NOVA placement were verified in this review. |
| dried mango black salt | Parser issue / held | The queue parks the phrase as `extraction_not_vocabulary` (rank 32). F10 has `Dried Mango Black Salt` without a separator; `mango` and `black salt` already exist, but the intended boundary cannot safely be inferred from this text alone. No compound row added. |
| active lactic culture | Already present | `lexicon.csv` has a `culture` row. Its source explicitly says the exact phrase is not sourced: [Wikidata Q2098111](https://www.wikidata.org/wiki/Q2098111) names the broader starter concept only, while NUPENS is cited for NOVA method only. No duplicate or upgraded row added. Culture rows do not count as placed heads. |
| probiotic culture | Held | `research/04-nova-colour-and-butter-basis.txt` and `research/09-dairy-pack-composition-and-probiotic-hold.md` hold the term apart from starter cultures; `research/10-abstention-blockers-full-text-2026-11-27.md` records that placement of the separate addition was not established. The N08 input also joins it to active lactic culture. No new row; a `culture` row would not count as a placed head. |
| microbial cultures | Parser issue / held | M07 joins this phrase with microbial rennet; the combined entry is parked as `extraction_not_vocabulary` in the queue (rank 60). No admissible exact-term identity and applicable placement were verified for a separate row. A `culture` row would not count as a placed head. |
| microbial rennet | Already present / parser issue | `lexicon_odbl.csv` already has an `unplaced` recognition-only entry, but its existing identity source does not satisfy this round's permitted-source list for a new row. M07 joins it to microbial cultures, and the combined phrase is parked (rank 60). An unplaced or culture row cannot increase the headline count. |
| pasteurised double toned milk | Held | `research/11-parked-vocabulary-decisions.md` records the double-toned-milk synonym as rejected pending an owner decision; `tests/test_milk_24.py` pins the corresponding label's abstention. The pasteurised form does not lift that hold. |
| coriander cinnamon | Parser issue / held | M11 has `CORIANDER. CINNAMON`; the inventory also records the joined form, and the queue parks it as `extraction_not_vocabulary` (rank 30). Both separate terms already have `herb_spice` rows, with [NALT coriander](https://lod.nal.usda.gov/nalt/en/page/25112) and [NALT cinnamon](https://lod.nal.usda.gov/nalt/en/page/26339) as identity references. No compound row added. |

The queue and label inputs are repository evidence of earlier decisions and
observed text, not external identity or NOVA placement sources. No claim is made
that a source cannot exist: the stated missing evidence is what this review
could not verify. OCR-damaged terms were outside this round.

`scripts/count_heads.py` before and after: 1,117 lexicon rows, 880 strict placed
rows, and **842 canonical placed heads**. `lexicon_odbl.csv` is not counted by
that script. No new row family was introduced, so no new-row regression test
applies.

## Gates

- Full pytest: 20,726 passed, one skipped, and the nine failures documented
  in `BACKLOG.md` (including three in `test_browser_acceptance_18.py`).
- Python/browser parity: 38,435 / 38,435 identical.
- Parity-gated preview build: succeeded; no deployment performed.
