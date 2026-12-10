# 11 Parked vocabulary decisions (record only; no row, synonym or rule is proposed or changed here)

Purpose: so the next person does not re-open these. Each line says the state and where it is pinned. Nothing below is a new decision; "owner decision open" means nobody has decided yet.

| Term | State | Pinned by |
|---|---|---|
| Vanaspati | Held: stays unrecognised (no row). | `tests/test_fssai_fats_26d.py` line 33 (`test_held_names_stay_unrecognised`, which also holds Beef fat, Suet, Mutton fat, Margarine, Fat spread, Tallow) |
| Fractionated coconut fat | Unrecognised: not read as plain coconut fat (hydrogenated coconut fat is a strong marker and decides Group 4; the fractionated form has no row). | `tests/test_pmc_reresearch_2.py` lines 29 to 32 |
| Fractionated vegetable fats | Parked, disposition PARK, code `owner_decision`; awaiting an owner decision. | `data/ingest/demand_decisions_1.json` (term at line 403, rank 49) |
| Double toned milk (as a synonym) | Synonym rejected because it flips `tests/test_milk_24.py`; owner decision open. No such synonym row exists in `synonyms.csv` today. | `tests/test_milk_24.py` line 54 (the list "Pasteurised double toned milk, Milk solids, Active lactic cultures" must stay unanswered); the rejection itself is the owner's note, not recorded elsewhere in the repo |
| Edible oil to edible vegetable oil | PROVISIONAL synonym, source missing: no source names "edible oil" as a vegetable oil; the plant is not stated by either term. | `src/foodscan/resources/synonyms.csv` line 576 |

Reopen only with a cited source (research/ file or an external reference) and an owner decision; see the standing rules in `CLAUDE.md`.
