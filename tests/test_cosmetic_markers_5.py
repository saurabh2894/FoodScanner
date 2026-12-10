"""cosmetic-markers-5: five named substances read as research/02 class 2 (cosmetic additive classes) markers.

None of the five terms is named in research/02; class membership is the stated inference.
Strength is "strong", as for every existing cosmetic_additive row, so a strong marker answers Group 4
(exactly as the class words "thickener" and "humectant" already do, alone or in a list).
"""
import pytest
from foodscan.classify import classify_items
from foodscan.pipeline import analyse_text
from foodscan.tables import load_table

TERMS = {"maltitol": "non-sugar sweeteners", "glycerin": "humectant", "propylene glycol": "humectant",
         "titanium dioxide": "colourings", "xanthan gum": "gelling"}


def _row(t):
    (r,) = [r for r in load_table("markers.csv") if r["term"] == t]
    return r


@pytest.mark.parametrize("t,sub", TERMS.items())
def test_row_shape_and_note(t, sub):
    r = _row(t)
    assert r["marker_class"] == "cosmetic_additive" and r["strength"] == "strong"
    n = r["source"]
    assert "research/02 marker class 2" in n and sub in n and "PROVISIONAL" in n
    assert f'"{t}" is NOT named in research/02' in n and "inference" in n


@pytest.mark.parametrize("t", TERMS)
def test_same_strength_as_the_existing_class(t):
    existing = {r["strength"] for r in load_table("markers.csv") if r["marker_class"] == "cosmetic_additive" and r["term"] not in TERMS}
    assert existing == {"strong"} and _row(t)["strength"] in existing


@pytest.mark.parametrize("t", TERMS)
def test_lone_marker_follows_the_existing_class_rule(t):
    # a sole strong cosmetic marker answers Group 4, as the class words "thickener" and "humectant" do
    assert classify_items(["thickener"]).group == 4
    assert classify_items([t]).group == 4
    assert analyse_text(f"Ingredients: {t.title()}").group == 4


@pytest.mark.parametrize("t", TERMS)
def test_marker_in_a_list_forces_group_4(t):
    assert analyse_text(f"Ingredients: Wheat flour, salt, {t}.").group == 4


@pytest.mark.parametrize("t", TERMS)
def test_list_without_the_marker_is_unchanged(t):
    assert analyse_text("Ingredients: Tomatoes, onion, salt, sugar, vinegar, garlic.").group == 3


def test_pectin_cancel_is_unchanged():
    # weak_specific pectin cancels class WORDS inside the same ingredient only; a named substance elsewhere still counts
    assert analyse_text("Ingredients: Fruit, Sugar, Thickener (INS 440).").group is None
    assert analyse_text("Ingredients: Water, Sugar, Pectin, Xanthan Gum.").group == 4


@pytest.mark.parametrize("t", ["sodium benzoate", "citric acid", "potassium chloride"])
def test_preservatives_and_acidity_regulators_are_not_added(t):
    assert not [r for r in load_table("markers.csv") if r["term"] == t]
