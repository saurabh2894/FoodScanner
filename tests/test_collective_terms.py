"""collective-terms-1: four collective label terms from the coverage scan are recognised as UNPLACED rows (recognition only, no group effect, "abstention reason").
- milk products, condiments: they name a family of foods, not one food.
- seeds, whole grains: FAO 2019 Table 1 Group 1 p.11 names 'oil-rich seeds with no salt or sugar added' and 'cereal grains such as brown, parboiled or white rice,
  corn kernels and wheat berries'; neither names the bare collective, so the terms are not placed (a placement would be an inference the clause does not state).
Each row is pinned: it exists, is unplaced, carries the phrase, never answers alone, and a mixed list still abstains. A strong marker still gives Group 4 (Option A is unchanged)."""
import pytest

from foodscan.pipeline import analyse_text
from foodscan.tables import load_table

TERMS = ["milk products", "condiments", "seeds", "whole grains"]
LEX = {r["term"]: r for r in load_table("lexicon.csv")}


def run(t):
    return analyse_text("Ingredients: " + t + ".", source="text")


@pytest.mark.parametrize("term", TERMS)
def test_row_is_unplaced_provisional_with_abstention_reason(term):
    r = LEX[term]
    assert r["kind"] == "unplaced" and r["source"].startswith("PROVISIONAL") and "abstention reason" in r["source"]


@pytest.mark.parametrize("term", ["milk products", "condiments"])
def test_family_rows_say_the_term_names_a_family(term):
    assert "it names a family of foods" in LEX[term]["source"] and "does not show which food or which group" in LEX[term]["source"]


@pytest.mark.parametrize("term", TERMS)
def test_single_item_list_never_answers_and_names_the_term(term):
    a = run(term)
    assert not a.answered and a.group is None and term in " ".join(a.unplaced).lower()


@pytest.mark.parametrize("term", TERMS)
@pytest.mark.parametrize("other", ["rice", "salt", "sugar, palm oil"])
def test_mixed_list_still_abstains(term, other):
    assert not run(f"{other}, {term}").answered


@pytest.mark.parametrize("term", TERMS)
def test_a_strong_marker_still_gives_group_4(term):
    a = run(f"{term}, flavour enhancer (INS 627)")
    assert a.answered and a.group == 4


def test_existing_specific_rows_keep_their_placement():
    assert run("sesame seeds").group == 1 and run("rice").group == 1


# A collective head with a bracketed list is still judged by its contents (as before the rows existed): the row only recognises the bare word.
@pytest.mark.parametrize("term", TERMS)
def test_bracket_list_under_a_collective_head_is_expanded_and_judged_by_its_contents(term):
    a = run(f"Wheat flour, {term} (34%) (Sugar, Maltodextrin)")
    assert a.answered and a.group == 4
    assert [d.ingredient for d in a.drivers][:1] == ["Maltodextrin"]            # the driver names the specific content, not the collective head
    assert any("group name; its contents were assessed separately" in u for u in a.unassessed)


def test_spices_and_condiments_phrase_stays_one_item_and_keeps_its_group_1_row():
    for raw in ("Spices & Condiments", "Spices and Condiments"):
        a = run(f"Rice, {raw}, salt")
        assert raw in a.ingredients and len(a.ingredients) == 3
    assert LEX["spices and condiments"]["kind"] == "herb_spice"           # existing placement untouched
