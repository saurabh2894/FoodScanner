"""dairy-cultures-1: "dairy cultures" is a label class name with no source definition. Name-only recognition, no group by analogy."""
import csv
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from count_heads import NON_PLACED, counts
from foodscan.pipeline import analyse_text

ROOT = Path(__file__).resolve().parents[1]


def a(t):
    return analyse_text("Ingredients: " + t + ".", source="text")


def test_exact_usda_row_has_no_group_and_is_excluded_from_placed_class_counts():
    with (ROOT / "src" / "foodscan" / "resources" / "lexicon.csv").open(newline="") as f:
        rows = list(csv.DictReader(f))
    matches = [r for r in rows if r["term"] == "dairy cultures"]
    assert len(matches) == 1
    r = matches[0]
    assert r["kind"] in NON_PLACED
    assert r["source"] == (
        'USDA FoodData Central (CC0 1.0), record 392267, label text "dairy cultures". '
        "Naming only: the label term is a class name, but no source read defines the class; "
        "a starter culture carries no processing signal of its own, so no group is assigned."
    )
    assert "group" not in r

    c = counts()
    assert c["rows"] == len(rows)
    assert c["placed_rows"] == sum(row["kind"] not in NON_PLACED for row in rows)
    assert r["kind"] in NON_PLACED
    assert a("DAIRY CULTURES").group is None


def test_culture_beside_milk_and_salt_keeps_the_group_the_salt_decides():
    # The culture row carries no processing signal: milk and salt give Group 3 with or without it.
    assert a("Milk, salt, dairy cultures").group == a("Milk, salt, lactic culture").group == 3


def test_culture_beside_milk_alone_is_group_1_like_the_existing_culture_rows():
    assert a("Pasteurised toned milk, dairy cultures").group == a("Pasteurised toned milk, lactic culture").group == 1


@pytest.mark.parametrize("t", ["Dairy cultures"])
def test_cultures_alone_still_give_no_group(t):
    r = a(t)
    assert r.group is None and not r.answered
