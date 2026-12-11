# Coverage queue: top 60 unassessed and unplaced terms

Status: report only. No lexicon or markers row is changed by this page. Written against `main` at d5bd3ee.

## How this list was produced
- **Counts are not reproduced by this repo.** They come from the owner's full Open Food Facts export scan (about 4.95 million rows, a mix of food and cosmetic products), run outside the repo and supplied by the owner on 2026-12-11. They are **not** from the 7,544-label India file, and `scripts/coverage_report.py` was not run to produce them (that file is not in the repo; the script's 70.81% and 72.97% figures are a different run). Counts are label counts per term as supplied; the 60 terms are the owner's list, the first 30 from the "unassessed" bucket and the last 30 from the "unplaced" bucket, each in the owner's order.
- **Status column** was checked against this repo only, at the commit above: the FAO 2019 Table 1 clauses quoted in `lexicon.csv`, `research/02`, `research/04`, `research/07`, `research/11`, `CLAUDE.md`, and the existing lexicon, ODbL lexicon, markers, synonyms and declared-roles rows. No source outside the repo was fetched.
- Status values: **HANDLED** (a merged row now covers the term; the row is cited), **NAMED** (a repo source names the term; the qualifier says what limits it), **NOT NAMED** (no repo source names it), **EXCLUDE** (cosmetic, non-food, or a scan artefact).
- Line numbers refer to the files at the commit above and move as rows are added.

## What this list does not cover
- It is the owner's top 60, not the full tail: terms below rank 60 are not assessed here.
- It does not say how a term should be placed. NAMED means a source can be cited for naming it, not that a placement or marker is decided; each needs an owner decision and a cited clause under the standing rules.
- Cosmetic and mixed-product terms are excluded by judgement from the term alone; a food label can still carry a few (for example `disodium edta`, `niacinamide` and `limonene` appear in both worlds).
- Counts include cosmetic products, so the raw numbers overstate the food-label demand for any term that also appears in cosmetics.
- The status reflects the engine and tables as of the commit above, not the scan's run (some terms were handled after the scan).

## Summary
HANDLED 19, NAMED 3, NOT NAMED 26, EXCLUDE 12 (of 60).

## Queue
| # | Term | Labels | Scan bucket | Status | Evidence |
|---|---|---|---|---|---|
| 1 | seasoning | 178 | unassessed | HANDLED | `lexicon.csv:1104` (unplaced row with abstention reason) |
| 2 | cereal extract | 80 | unassessed | HANDLED | `markers.csv:96` (derived_substance, research/02 class 1, inference stated) |
| 3 | aqua | 78 | unassessed | EXCLUDE | cosmetic label name for water (INCI); not a food term |
| 4 | protein blend | 64 | unassessed | NOT NAMED | research/02:48 names protein isolates only; no source names a blend |
| 5 | dough conditioner | 64 | unassessed | NOT NAMED | `declared_roles.csv:27` records that FAO 2019 does not name the class (pp. 9-11) |
| 6 | disodium edta | 64 | unassessed | NOT NAMED | no repo source names it; also a cosmetic ingredient, so treat a food hit with care |
| 7 | phenoxyethanol | 63 | unassessed | EXCLUDE | cosmetic preservative |
| 8 | fragrance | 62 | unassessed | EXCLUDE | cosmetic |
| 9 | corn flakes | 57 | unassessed | NAMED (plain form only) | FAO 2019 text quoted in `lexicon.csv:806` (`wheat flakes` row): plain corn flakes count as minimally processed; with added sugar processed; with added flavours or colours ultra-processed. No `corn flakes` row yet |
| 10 | fractionated fat | 55 | unassessed | NOT NAMED | held on purpose: fractionation is a physical process and research/02 class 1 names only chemical modification (hydrogenated, interesterified); `lexicon.csv:64` places palmolein, a fractionated palm oil, in Group 2; `research/11` line 9 (fractionated vegetable fats, owner decision open) |
| 11 | improver | 54 | unassessed | NOT NAMED | only the compound forms `bread improver` / `flour improver` have rows (`lexicon.csv:1039-1040`, unplaced); the bare word names no function |
| 12 | spices condiments | 49 | unassessed | NAMED (spelling variant) | same name as `lexicon.csv:77` `spices and condiments` (placed, owner decision 2026-12-07; alias at `synonyms.csv:574` for the ampersand form); this spelling has no row or alias |
| 13 | spices and condiments | 48 | unassessed | HANDLED | `lexicon.csv:77` |
| 14 | linalool | 48 | unassessed | EXCLUDE | fragrance allergen; cosmetic |
| 15 | vitamin b | 47 | unassessed | NOT NAMED | `lexicon.csv:145` covers only the collective `vitamins` (neutral); lettered vitamins have separate unplaced rows (a, c, d, e) |
| 16 | limonene | 42 | unassessed | EXCLUDE | fragrance allergen; cosmetic-dominant |
| 17 | cocamidopropyl betaine | 41 | unassessed | EXCLUDE | cosmetic surfactant |
| 18 | milk products | 40 | unassessed | HANDLED | `lexicon.csv:1105` |
| 19 | condiments | 40 | unassessed | HANDLED | `lexicon.csv:1106` |
| 20 | perfume | 39 | unassessed | EXCLUDE | cosmetic |
| 21 | fractionated vegetable fat | 38 | unassessed | NOT NAMED | same as fractionated fat; `research/11` line 9, `data/ingest/demand_decisions_1.json` line 403 (PARK, owner_decision) |
| 22 | cranberries | 37 | unassessed | NOT NAMED | only `cranberry beans` (`lexicon.csv:166`, a pulse) exists; the FAO fruit clause names the class, not this term |
| 23 | double toned milk | 35 | unassessed | NOT NAMED (held) | research/04 lines 61 and 67 name it from the FSSAI standard, but the row was removed for want of an open source (see `research/11` line 10, `tests/test_milk_24.py` line 54); owner decision open |
| 24 | wheat fibre | 34 | unassessed | NOT NAMED | only the spelling `wheat fiber` is recognised (`lexicon_odbl.csv:51`, unplaced, identity only) |
| 25 | whole grains | 34 | unassessed | HANDLED | `lexicon.csv:1108` |
| 26 | improvers | 33 | unassessed | NOT NAMED | plural of `improver` |
| 27 | tocopheryl acetate | 32 | unassessed | EXCLUDE | cosmetic-dominant vitamin E ester in a mixed export |
| 28 | carbomer | 32 | unassessed | EXCLUDE | cosmetic thickener |
| 29 | seeds | 31 | unassessed | HANDLED | `lexicon.csv:1107` |
| 30 | compounded asafoetida | 31 | unassessed | HANDLED | `lexicon.csv:1103` |
| 31 | cocoa solids | 685 | unplaced | NOT NAMED | `lexicon.csv:988` (unplaced; NALT gives identity only); no repo source places chocolate or cocoa products |
| 32 | carbonated water | 207 | unplaced | HANDLED | `lexicon.csv:560` (named_water, Khandpur et al. 2021 Table 3) |
| 33 | citric acid | 145 | unplaced | NOT NAMED | `lexicon.csv:881` (unplaced); research/04:81 lists its INS 330 function only; research/02 does not put acidity regulators in class 2 |
| 34 | glycerin | 106 | unplaced | HANDLED | `markers.csv:92` (cosmetic_additive, humectant, inference stated) |
| 35 | yeast extract | 106 | unplaced | NOT NAMED | `lexicon.csv:888` (unplaced); `CLAUDE.md` line 41: not a marker, in no research/ file |
| 36 | corn flour | 100 | unplaced | HANDLED | `lexicon.csv:994` (flour row, FAO Table 1 Group 1 p.11) |
| 37 | baking powder | 79 | unplaced | NOT NAMED | `lexicon.csv:926` (unplaced); an earlier row was removed for want of an open source (pr3, 2026-12-03) |
| 38 | mixed spices | 68 | unplaced | HANDLED | `synonyms.csv:586` (naming form of `spices`) |
| 39 | milk fat | 57 | unplaced | HANDLED | `lexicon.csv:933` (culinary) |
| 40 | vitamin a | 57 | unplaced | NOT NAMED | `lexicon.csv:1010` (unplaced) |
| 41 | edible vegetable fat | 56 | unplaced | HANDLED | `lexicon.csv:1109` (own unplaced row) |
| 42 | vitamin d | 54 | unplaced | NOT NAMED | `lexicon.csv:1012` (unplaced) |
| 43 | whey powder | 52 | unplaced | HANDLED | `markers.csv:39` (derived_substance) |
| 44 | yeast extract powder | 52 | unplaced | NOT NAMED | resolves to `yeast extract` (unplaced) by descriptor |
| 45 | glucose | 50 | unplaced | NOT NAMED | `lexicon.csv:911` (unplaced); research/02:47 names dextrose and glucose-fructose syrup, not plain glucose; their equivalence is not read from a source |
| 46 | himalayan pink salt | 46 | culinary (group2-glucose-salt) | CLASS-INSTANCE | `lexicon_odbl.csv:4` (unplaced, identity only); that it is a salt variety is not read from a source |
| 47 | caffeine mg g | 44 | unplaced | EXCLUDE | composition fragment (caffeine mg/g), not an ingredient; plain `caffeine` is `lexicon.csv:1022` (unplaced) |
| 48 | potassium chloride | 44 | unplaced | NOT NAMED | `lexicon.csv:951` (unplaced); research/04:82 gives its INS 508 function only, not a class 2 membership |
| 49 | sodium benzoate | 43 | unplaced | NOT NAMED | `lexicon.csv:952` (unplaced); a preservative, outside class 2 |
| 50 | vanilla | 43 | unplaced | NAMED (ambiguous) | research/02:82 uses "added flavour (vanilla)" in a synthetic example (flavour class, Group 4); that cannot place plain vanilla bean or extract. `lexicon.csv:919` (unplaced) |
| 51 | maltitol | 41 | unplaced | HANDLED | `markers.csv:91` (cosmetic_additive) |
| 52 | sodium hydroxide | 41 | unplaced | NOT NAMED | `lexicon.csv:957` (unplaced) |
| 53 | titanium dioxide | 39 | unplaced | HANDLED | `markers.csv:94`; code row `ins_map.csv:6` |
| 54 | citric acid inside acidity regulator citric acid | 37 | unplaced | EXCLUDE | scan artefact (nested-bracket string, not a label term); parent term is `citric acid` (`lexicon.csv:881`) |
| 55 | niacinamide | 37 | unplaced | NOT NAMED | `lexicon.csv:905` (unplaced); also common in cosmetics, so part of this count may be non-food |
| 56 | chicory | 36 | unplaced | NOT NAMED | `lexicon_odbl.csv:87` (unplaced, identity only); `chicory roots` / `chicory greens` are vegetable rows (`lexicon.csv:208-209`) and do not name the bare word |
| 57 | vanilla inside artificial flavouring substances vanilla | 36 | unplaced | EXCLUDE | scan artefact (nested-bracket string); parent `vanilla` (`lexicon.csv:919`); the bracket sits under a flavour class word |
| 58 | xanthan gum | 35 | unplaced | HANDLED | `markers.csv:95` (cosmetic_additive) |
| 59 | rice meal | 35 | unplaced | NOT NAMED | `lexicon_odbl.csv:30` (unplaced, identity only) |
| 60 | propylene glycol | 35 | unplaced | HANDLED | `markers.csv:93` (cosmetic_additive) |

Parked decisions (fractionated fats, double toned milk, Vanaspati, edible oil) stay recorded in `research/11-parked-vocabulary-decisions.md`.
