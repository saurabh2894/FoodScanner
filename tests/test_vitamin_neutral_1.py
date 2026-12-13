"""vitamin-neutral-1 (owner decision 2026-12-13, relayed by main): the 2026-12-07 neutral rule for the collective
"vitamins" is extended to the lettered vitamins A, B and D.

Each row is a neutral recognition row: no group placement and no inference beyond the rule, the same terms as the
collective rows (vitamins, minerals). A list holding one is judged on its other items, exactly as with water.
Vitamin C and vitamin E are NOT part of this decision and stay unplaced recognition rows.
"""
import csv
from pathlib import Path

import pytest

from foodscan.pipeline import analyse_text

RES = Path(__file__).resolve().parents[1] / "src" / "foodscan" / "resources"


def row(term):
    return {r["term"]: r for r in csv.DictReader((RES / "lexicon.csv").open(encoding="utf-8", newline=""))}[term]


def run(items):
    return analyse_text(f"Ingredients: {items}.", source="text")


@pytest.mark.parametrize("term,qid", [("vitamin a", "Q18225"), ("vitamin b", "Q183206"), ("vitamin d", "Q175621")])
def test_each_lettered_vitamin_is_a_neutral_recognition_row_with_its_identity(term, qid):
    r = row(term)
    assert r["kind"] == "neutral"
    assert "NEUTRAL, like water" in r["source"]
    assert "2026-12-13" in r["source"] and "2026-12-07" in r["source"]      # the decision it extends, and its own date
    assert f"Wikidata {qid}" in r["source"] and "CC0" in r["source"]
    assert "no group placement" in r["source"]


@pytest.mark.parametrize("term", ["vitamin a", "vitamin b", "vitamin d"])
def test_a_lettered_vitamin_alone_is_recognised_and_carries_no_group(term):
    a = run(term.capitalize())
    assert a.group is None and a.unassessed == [] and a.answered is False
    # judged on its other items, exactly like water: no other item means nothing to judge
    assert a.reason == run("Water").reason


@pytest.mark.parametrize("term", ["Vitamin A", "Vitamin B", "Vitamin D"])
@pytest.mark.parametrize("items,group", [("Rice, {}", 1), ("{}, Rice", 1), ("Rice, {}, Sugar", 3), ("Milk, {}", 1)])
def test_a_lettered_vitamin_leaves_the_list_to_its_other_items(term, items, group):
    assert run(items.format(term)).group == group
    assert run(items.format(term)).group == run(items.format("Water")).group


def test_the_neutral_rule_is_not_read_as_a_group_for_a_list_of_vitamins_only():
    a = run("Vitamin A, Vitamin B, Vitamin D")
    assert a.group is None and a.answered is False and a.unassessed == []


@pytest.mark.parametrize("term", ["vitamin c", "vitamin e"])
def test_the_other_lettered_vitamins_stay_unplaced(term):
    r = row(term)
    assert r["kind"] == "unplaced" and "abstention reason" in r["source"]
