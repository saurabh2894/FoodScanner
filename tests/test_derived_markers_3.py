"""derived-markers-3: "cereal extract" as a research/02 class 1 (derived substance) marker.

Left out, with the reason in the PR body: "fractionated vegetable fat" and "fractionated fat". Fractionation is a physical
separation; research/02 class 1 names chemically modified fats (hydrogenated, interesterified); the repo already places
palmolein (a fractionated palm oil) in Group 2; FAO 2019 names fractionating among Group 1/2 processes.
"""
import pytest
from foodscan.classify import classify_items
from foodscan.pipeline import analyse_text
from foodscan.tables import load_table


def _rows(t):
    return [r for r in load_table("markers.csv") if r["term"] == t]


def test_row_shape_and_honest_note():
    (r,) = _rows("cereal extract")
    assert r["marker_class"] == "derived_substance"
    assert r["strength"] == {x["strength"] for x in load_table("markers.csv") if x["marker_class"] == "derived_substance"}.pop()
    n = r["source"]
    assert "research/02 marker class 1" in n and "PROVISIONAL" in n and '"cereal extract" is NOT named by that clause' in n and "inference" in n


def test_lone_marker_answers_group_4_like_the_existing_strong_markers():
    assert classify_items(["maltodextrin"]).group == 4 and classify_items(["malt extract"]).group == 4
    assert classify_items(["cereal extract"]).group == 4
    assert analyse_text("Ingredients: Cereal Extract").group == 4


def test_marker_in_a_list_forces_group_4():
    assert analyse_text("Ingredients: Wheat flour, salt, cereal extract.").group == 4


def test_ordinary_additive_cancel_is_unchanged():
    # weak_specific pectin (INS 440) still cancels the class word "thickener" in the same ingredient: no marker, no answer
    assert analyse_text("Ingredients: Fruit, Sugar, Thickener (INS 440).").group is None
    # ...and it does not hide a named derived substance elsewhere in the list
    assert analyse_text("Ingredients: Fruit, Sugar, Thickener (INS 440), Cereal Extract.").group == 4


@pytest.mark.parametrize("t", ["fractionated vegetable fat", "fractionated vegetable fats", "fractionated fat"])
def test_fractionated_fat_terms_are_not_markers(t):
    assert not _rows(t)
    assert classify_items([t]).group is None
