"""A broken code bracket leaves a stray "<digits>)" behind. It names no food, so it is not an item to judge and it must not
be reported as an unrecognised ingredient. A closing bracket that belongs to its own "(...)" is never touched: "(INS 508)"
keeps its code. Synthetic texts; no network."""
from __future__ import annotations

from foodscan.pipeline import analyse_text


def test_a_stray_digit_bracket_is_stripped_from_the_name_before_lookup():
    a = analyse_text("Ingredients: Sugar, salt 631), maltodextrin.", source="text")
    assert a.ingredients == ["Sugar", "salt", "maltodextrin"]
    assert a.unassessed == []


def test_a_fragment_that_is_only_a_digit_bracket_is_not_an_item():
    a = analyse_text("Ingredients: Sugar, Flavour Enhancers INS 627,631), salt.", source="text")
    assert "631)" not in a.ingredients
    assert a.unassessed == []


def test_a_closed_code_bracket_is_kept():
    a = analyse_text("Ingredients: Potassium Chloride - Salt Substitute (INS 508), water.", source="text")
    assert a.ingredients == ["Potassium Chloride - Salt Substitute (INS 508)", "water"]
    assert a.unassessed == []
