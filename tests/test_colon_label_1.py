"""colon-label-1: the text before a colon is a food name when lookup() recognises it, so it is not turned into a section label."""
import pytest

from foodscan.pipeline import analyse_text
from foodscan.parser import parse_ingredient_list


def a(t):
    return analyse_text("Ingredients: " + t + ".", source="text")


def items(t):
    p = parse_ingredient_list("Ingredients: " + t + ".", assume_list=False)
    return p.items if p else []


@pytest.mark.parametrize("t,head", [
    ("Dried Moong Dal: Salt", "Dried Moong Dal: Salt"),
    ("Dried Moong Dal: Roasted, Salt", "Dried Moong Dal: Roasted"),
])
def test_a_recognised_food_name_before_a_colon_is_not_a_section_label(t, head):
    # Before this rule the dal was dropped and "Salt" answered Group 2 on its own.
    assert items(t)[0] == head


def test_a_salt_only_group_is_not_given_when_the_food_was_dropped():
    r = a("Dried Moong Dal: Salt")
    assert r.group != 2


def test_a_group_4_food_before_a_colon_still_gives_group_4():
    assert a("Dried Corn Syrup: Salt").group == 4


def test_a_real_section_label_still_opens_a_section():
    # "Seasoning:" is a product-form word, so it stays a section header.
    assert items("Seasoning: Mixed spices, salt") == ["Mixed spices", "salt"]
