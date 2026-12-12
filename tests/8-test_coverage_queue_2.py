"""coverage-queue-2 (research/12-coverage-queue.md rank 22, plus two real-label gaps from the demand inventory).

1. 'quinoa flakes' is a Group 1 flake: the FAO clause names flakes from cereals (corn, wheat, oats, cassava) and quinoa is
   a class-instance, the same inference the rice flakes row carries; identity FDC (CC0) sr_legacy id 168874
   "Quinoa, uncooked".
2. The fruit-pulp rule reads the head with and without descriptor words, so 'raw mango pulp' is the same crushed food as
   'mango pulp' (real label b2/M15). A word that is not a descriptor ('natural') and a tail that is not ' pulp'
   (juice, paste, puree) are unchanged.
"""
import csv
from pathlib import Path

import pytest

from foodscan.pipeline import analyse_text

RES = Path(__file__).resolve().parents[1] / "src" / "foodscan" / "resources"


def rows(name):
    return list(csv.DictReader((RES / name).open(encoding="utf-8", newline="")))


def row(name, term):
    return {r["term"]: r for r in rows(name)}[term]


def run(items):
    return analyse_text(f"Ingredients: {items}.", source="text")


def shape(items):
    a = run(items)
    return (a.answered, a.group, a.reason, a.unassessed)


# ---- 2. quinoa flakes ------------------------------------------------------------------------------------------------------------------------
def test_quinoa_flakes_row_cites_the_flakes_clause_and_an_open_identity():
    r = row("lexicon.csv", "quinoa flakes")
    assert r["kind"] == "whole_food"
    assert "FAO 2019" in r["source"] and "Table 1" in r["source"] and "Group 1" in r["source"]
    assert "FDC id 168874" in r["source"] and "CC0" in r["source"]
    assert "class-instance of flakes" in r["source"]


@pytest.mark.parametrize("items,group", [("Quinoa flakes", 1), ("Quinoa flake", 1), ("Quinoa flakes, Rice", 1),
                                         ("Quinoa flakes, Sugar", 3), ("Quinoa flakes, Salt", 3),
                                         ("Quinoa flakes, Flavour", 4), ("Quinoa flakes, Colour (INS 150d)", 4)])
def test_quinoa_flakes_placement_and_the_plain_form_conditions(items, group):
    a = run(items)
    assert a.answered and a.group == group and not a.unassessed


def test_the_quinoa_row_keeps_its_own_placement():
    assert run("Quinoa").group == 1 and run("Quinoa, Sugar").group == 3


# ---- 3. descriptor-prefixed pulp ------------------------------------------------------------------------------------------------------------
HEADS = ["mango", "tomato"]


@pytest.mark.parametrize("head", HEADS)
@pytest.mark.parametrize("lead", ["", "Rice, ", "Salt, ", "Rice, Salt, "])
@pytest.mark.parametrize("tail", ["", ", Sugar", ", Salt", ", Water", ", Colour (INS 150d)"])
def test_raw_pulp_behaves_exactly_like_the_bare_pulp(head, lead, tail):
    bare = f"{lead}{head} pulp{tail}"
    assert shape(f"{lead}raw {head} pulp{tail}") == shape(bare)


@pytest.mark.parametrize("head", HEADS)
def test_the_descriptor_word_changes_only_the_word_counts(head):
    a, b = run(f"Raw {head} pulp").completeness["words"], run(f"{head} pulp").completeness["words"]
    assert a["region"] == b["region"] + 1 and a["in_list"] == b["in_list"] + 1
    assert (a["not_read"], a["unaccounted"]) == (b["not_read"], b["unaccounted"]) == (0, 0)


def test_the_pulp_rule_is_not_widened_to_other_tails_or_to_a_non_descriptor_word():
    for items in ("Natural mango pulp", "Raw mango juice", "Raw mango paste", "Raw mango puree"):
        a = run(items)
        assert not a.answered and a.group is None and a.unassessed == [items], items
    # a powder keeps its own pre-existing route: recognised, then abstained on composition
    powder = run("Raw mango powder")
    assert not powder.answered and powder.group is None and "powder" in powder.reason


def test_a_head_that_is_not_a_fruit_or_vegetable_stays_unrecognised():
    # soya has its own unplaced row, so the pulp rule must not lift it into a group
    a = run("Raw soya pulp")
    assert not a.answered and a.group is None and a.unassessed == ["Raw soya pulp"]
