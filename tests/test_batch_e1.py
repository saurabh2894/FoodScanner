"""batch-e1: six plain-food rows from FDC SR Legacy (CC0), each with its FDC id in the row source."""
import csv
from pathlib import Path

import pytest
from foodscan.pipeline import analyse_text

ROOT = Path(__file__).resolve().parent.parent
ROWS = {"lemon peel": "167749", "orange peel": "169103", "nori": "168458", "squab": "171079", "wasabi root": "168583"}


def test_synthetic_rows_cite_their_fdc_id():
    lex = {r["term"]: r for r in csv.DictReader((ROOT / "src/foodscan/resources/lexicon.csv").open(encoding="utf-8-sig", newline=""))}
    for t, i in ROWS.items():
        assert i in lex[t]["source"] and "CC0" in lex[t]["source"], t
    assert "169398" in lex["epazote"]["source"]


@pytest.mark.parametrize("t", list(ROWS))
def test_synthetic_plain_item_is_group_1_and_with_salt_group_3(t):
    assert analyse_text(f"Ingredients: {t}.", source="text").group == 1
    assert analyse_text(f"Ingredients: {t}, salt.", source="text").group == 3


def test_synthetic_epazote_is_recognised_but_a_single_spice_has_no_group_and_cranberries_stay_out():
    assert analyse_text("Ingredients: epazote.", source="text").group is None
    # standing exclusion (lexicon-1 senior review): bare cranberries are not added
    assert analyse_text("Ingredients: cranberries.", source="text").group is None
