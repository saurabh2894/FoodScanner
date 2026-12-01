"""multi-g1-29b: a list made only of Group 1 foods is Group 1.

FAO 2019 Table 1 Group 1: "Also includes foods made up from two or more items in this group,
such as dried mixed fruits, granola made from cereals, nuts and dried fruit with no added sugar,
honey or oil". Nothing added, no brackets, no additive codes.
"""
import pytest
from foodscan.pipeline import analyse_text


def grp(t):
    return analyse_text(t).group


@pytest.mark.parametrize("t", [
    "Ingredients: Chana dal, urad dal, moong dal, masoor dal. Store in a cool dry place.",
    "Ingredients: Peanuts, almonds, cashew nuts. Store in a cool dry place.",
    "Ingredients: Dried mango, dried apricots, raisins. Store in a cool dry place.",
    "Ingredients: Rice, wheat. Store in a cool dry place please.",
])
def test_all_group1_lists_are_group1(t):
    assert grp(t) == 1


@pytest.mark.parametrize("t,g", [
    ("Ingredients: Peanuts, almonds, salt. Store in a cool dry place.", 3),
    ("Ingredients: Chana dal, moong dal, preservative (INS 211).", None),
    ("Ingredients: Rice, cashews, sodium benzoate.", None),
    ("Ingredients: Rice, cashews, maltodextrin, flavour enhancer (621).", 4),
    ("Ingredients: Mixed Spices (Clove, Cinnamon, Chilli) Preservative (INS 211).", None),
    ("Ingredients: Rice flour, wheat flour. Store in a cool dry place.", None),
])
def test_anything_added_or_unclear_is_not_group1(t, g):
    assert grp(t) == g
