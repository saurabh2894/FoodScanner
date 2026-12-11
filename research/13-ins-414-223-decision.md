# INS 414 and 223: kept out of ins_map.csv

Status: decision record. No table row is added or changed. Written against `main` at 705b79f.

## Standard
A code is mapped only when (a) FAO 2019 names a class for the code, or (b) the label corpus gives a clear majority for one declared class. Otherwise it stays out. Neither code meets either test.

## (a) FAO 2019
The FAO 2019 text the repo quotes (Table 1 and section 3, `lexicon.csv` and `markers.csv` notes, `declared_roles.csv`) names additive **classes** (colours, flavours, flavour enhancers, sweeteners, emulsifiers, thickeners, gelling, glazing and others) and does not name INS codes. `declared_roles.csv` row 27 records that "dough conditioner" is not named by the report (pp. 9-11). No repo source names a class for INS 414 or INS 223. (The full FAO PDF is not in the repo; this reading covers only what the repo quotes.)

## (b) Label corpus
Open Food Facts export read 2026-12-11, same method as #87 and #90: class = the class the label declares for the entry holding the code, over single-class entries. Counts are entries, not labels.

| Code | Market | Labels with code | Single-class entries | Declared classes | Modal share |
|---|---|---|---|---|---|
| 414 | India | 120 | 60 | stabiliser 28, thickener 18, emulsifier 13, flavour 1 | 47% |
| 414 | other English markets | 26 | 17 | stabiliser 9, thickener 5, gelling agent 2, glazing agent 1 | 53% |
| 223 | India | 119 | 92 | flour treatment agent 42, dough conditioner 32, emulsifier 5, preservative 5, raising agent 3 | 46% |
| 223 | other English markets | 87 | 24 | preservative 21, antioxidant 2, colour 1 | 88% |

- **414 (gum arabic):** no class reaches a majority in India; the other markets are 9 of 17 on a tiny base. Stabiliser (unlisted) and thickener or emulsifier (both strong class words in `markers.csv`) all occur in numbers that matter, so the strength would depend on which reading is chosen.
- **223 (sodium metabisulphite):** the two markets disagree. India labels declare flour treatment agent or dough conditioner (no class reaches 50%, and dough conditioner is a class FAO 2019 does not name); other-market labels declare preservative (88% of a small base). A single class label would be wrong for one market.

## Cost of leaving them out
Measured on the India pool (6,732 labels) with the tables on `main`: 120 labels carry 414 and 119 carry 223. Of those, **109 and 115 already answer Group 4** through other markers; the rest abstain (11 and 4), and in 6 of the 414 abstentions the unmapped code 414 is named in the reason. Mapping them would change at most those few labels, and not necessarily to an answer.

## Behaviour today
A bare unmapped code abstains with "not in local mapping" (pinned by `tests/test_ins_414_223_left_out.py`). The display-only `ins_names.csv` has no row for either code.

## Reopen when
A named source gives a class for the code (an INS table the repo is allowed to use; the Codex table stays parked, `research/05`), or an owner decision picks one class and accepts the strength it implies.
