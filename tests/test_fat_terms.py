"""fat-terms-1: "milk fat" is placed as kind culinary (Group 2): FAO 2019 Table 1 Group 2 p.11 (substances taken from group 1 foods by pressing, centrifuging, refining,
extracting or mining; butter and lard), research/02 Group 2 (oils, ghee) and research/04 (butter is milk fat, with or without salt). Inference level: class-instance, stated in the row.
"edible vegetable fat" is NOT placed: it gets its own unplaced row with a reason that fits a fat (hydrogenated or interesterified fat is Group 4 in the NUPENS-USP paper abstract,
research/04, and the word does not say which process). The vegetable fat row and edible vegetable oil keep their own state."""
import pytest

from foodscan.pipeline import analyse_text
from foodscan.tables import load_table

LEX = {r["term"]: r for r in load_table("lexicon.csv")}


def run(t):
    return analyse_text("Ingredients: " + t + ".", source="text")


def test_milk_fat_row_is_culinary_with_the_clause_the_examples_and_the_inference_level():
    s = LEX["milk fat"]["source"]
    assert LEX["milk fat"]["kind"] == "culinary" and s.startswith("PROVISIONAL")
    assert "Table 1 Group 2 p.11" in s and "pressing, centrifuging, refining, extracting or mining" in s
    assert "research/02 Group 2" in s and "oils, ghee, sugar, salt" in s and "research/04" in s
    assert "class-instance, NOT exact-named" in s


def test_milk_fat_single_item_answers_group_2():
    a = run("milk fat")
    assert a.answered and a.group == 2


@pytest.mark.parametrize("other", ["salt", "sugar", "ghee", "butter"])
def test_milk_fat_with_another_culinary_item_abstains_like_ghee(other):
    assert not run(f"milk fat, {other}").answered
    assert not run(f"ghee, {other}").answered if other != "ghee" else True


def test_milk_fat_with_a_group_1_food_behaves_like_ghee():
    assert run("milk fat, rice").group == run("ghee, rice").group == 3


def test_milk_fat_with_a_strong_marker_is_group_4():
    assert run("milk fat, flavour enhancer (INS 627)").group == 4


def test_edible_vegetable_fat_has_its_own_unplaced_row_with_a_reason_that_fits_a_fat():
    r = LEX["edible vegetable fat"]
    assert r["kind"] == "unplaced" and r["source"].startswith("PROVISIONAL") and "abstention reason: no source places this term" in r["source"]
    assert "hydrogenation or interesterification" in r["source"] and "additive, vitamin or processed ingredient" not in r["source"]


@pytest.mark.parametrize("t", ["edible vegetable fat", "edible vegetable fat, salt", "edible vegetable fat, rice"])
def test_edible_vegetable_fat_never_answers(t):
    assert not run(t).answered


def test_neighbouring_rows_are_unchanged():
    assert LEX["vegetable fat"]["kind"] == "unplaced" and LEX["edible vegetable oil"]["kind"] == "culinary"
    assert run("ghee").group == 2 and run("butter").group == 2 and not run("vegetable fat").answered


# "milk fat" is a fat row, but it must not turn the distinct food "milk" into a source word (as palm is for palm oil): these pinned behaviours are unchanged.
def test_milk_is_not_a_source_word_for_ghee_or_butter_and_milk_and_ghee_still_splits():
    assert not run("Ghee (Milk)").answered and not run("Butter (Milk)").answered
    a = run("Milk and Ghee")
    assert "Milk" in a.ingredients and "Ghee" in a.ingredients and len(a.ingredients) == 2
