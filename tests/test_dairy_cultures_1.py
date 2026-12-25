"""dairy-cultures-1: "dairy cultures" is a label class name with no source definition. Name-only recognition, no group by analogy."""
import csv
from pathlib import Path

import pytest

from foodscan.pipeline import analyse_text

ROOT = Path(__file__).resolve().parents[1]


def a(t):
    return analyse_text("Ingredients: " + t + ".", source="text")


def test_row_is_culture_kind_and_cites_the_label_record():
    rows = {r["term"]: r for r in csv.DictReader(open(ROOT / "src" / "foodscan" / "resources" / "lexicon.csv"))}
    r = rows["dairy cultures"]
    assert r["kind"] == "culture"
    assert "USDA FoodData Central 392267" in r["source"] and "CC0 1.0" in r["source"]
    assert "no class definition" in r["source"]


def test_culture_beside_milk_and_salt_keeps_the_group_the_salt_decides():
    # The culture row carries no processing signal: milk and salt give Group 3 with or without it.
    assert a("Milk, salt, dairy cultures").group == a("Milk, salt, lactic culture").group == 3


def test_culture_beside_milk_alone_is_group_1_like_the_existing_culture_rows():
    assert a("Pasteurised toned milk, dairy cultures").group == a("Pasteurised toned milk, lactic culture").group == 1


@pytest.mark.parametrize("t", ["Dairy cultures"])
def test_cultures_alone_still_give_no_group(t):
    r = a(t)
    assert r.group is None and not r.answered
