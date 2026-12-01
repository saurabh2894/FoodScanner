"""spices-29a: the class noun "spices" is a recognised herb_spice item.

FAO 2019 Table 1 Group 1 names "herbs and spices used in culinary preparations ... whole or
powdered, fresh or dried". A bare "spices" in a list no longer blocks an otherwise resolved list.
"""
import pytest
from foodscan.classify import classify_items
from foodscan.pipeline import analyse_text


def grp(t):
    return analyse_text(t).group


def test_plain_spices_complete_a_group3_list():
    assert grp("Ingredients: Tomatoes, onion, salt, sugar, vinegar, spices, garlic. Refrigerate after opening.") == 3


def test_spices_alone_is_not_a_group():
    assert classify_items(["spices"]).group is None


@pytest.mark.parametrize("t", ["mixed spices", "spice extract", "spice blend", "masala"])
def test_blend_forms_still_abstain(t):
    assert classify_items([t]).group is None


def test_markers_still_win():
    assert grp("Ingredients: Wheat flour, palm oil, salt, spices, flavour enhancer (621), maltodextrin.") == 4
