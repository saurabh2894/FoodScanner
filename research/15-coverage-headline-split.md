# Coverage headline: named clauses against labelled class inference

Owner rule (2026-12-25): a placed row can rest on a named placement clause or on a
labelled class inference, but the headline coverage figure must count them apart.
The headline never leans on inference. Coverage reads "X% from named clauses, plus
Y rows from labelled class inference".

## How the split is computed

`scripts/count_heads.py` marks a placed row as class-instance when its source states
`inference level: class-instance`. A canonical head (spelling, singular/plural and
canned/tinned variants of one food collapsed) is class-instance only when every row in
its cluster is. Recognition-only rows are placed but are not heads; they are counted
apart and excluded from the head figure.

The three parts add up: clause-backed rows plus class-instance rows plus
recognition-only rows equal the strict placed row count. A test in
`tests/test_count_heads.py` checks that.

## Figures at main `3e9c4ed9`

- 1,119 lexicon rows.
- 882 strict placed rows: 408 clause-backed (46.3%), 444 labelled class-instance
  (50.3%), 30 recognition-only (3.4%).
- 844 canonical placed heads: 401 clause-backed (47.5%), 443 labelled class-instance
  (52.5%).

Headline for the coverage report: **47.5% of canonical placed heads rest on a named
placement clause, plus 443 heads placed by labelled class inference.**

## What a class-instance row must carry

Three conditions, applied to every new row:

1. The term's identity comes from an openly licensed source that names that term
   exactly. Wikidata (CC0) and USDA FoodData Central (CC0) and NALT (CC BY 4.0) qualify.
2. The placement comes from the source's own class clause, not from judgement. The row
   says which clause and that the exact term is not named by it.
3. The row states the inference level, in the row, where a reader sees it.

FAO 2019 and the Brazilian Dietary Guidelines are cite-only: they may be cited for a
class clause in the project's own words and never copied, and they never supply
identity. FSSAI, Codex, IFCT and Martinez Steele stay excluded.

## Reproduce

```
python3 scripts/count_heads.py
```

The script prints the total, the placed rows, the canonical heads, and both inference
level splits. It reads `src/foodscan/resources/lexicon.csv` and nothing else.
