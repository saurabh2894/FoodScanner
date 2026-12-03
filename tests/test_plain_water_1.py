import pytest
from foodscan.pipeline import analyse_text


def an(t):
    return analyse_text(t, source="text")


@pytest.mark.parametrize("t", ["Ingredients: Drinking water", "Plain mineral water; no other ingredients", "Natural mineral water", "Ingredients: Spring water", "Ingredients: Packaged drinking water", "Ingredients: Plain water"])
def test_synthetic_sole_plain_water_names_are_group_1(t):
    assert an(t).group == 1


@pytest.mark.parametrize("t", ["Ingredients: Mineral water, sugar", "Ingredients: Spring water, salt", "Ingredients: Water"])
def test_synthetic_water_with_other_items_or_bare_water_is_held(t):
    assert an(t).group is None


def test_synthetic_open_ended_list_is_held_with_send_the_rest_reason():
    for t in ["Ingredients: desiccated coconut, ...", "Ingredients: sugar, salt, etc."]:
        a = an(t)
        assert a.group is None and "send the rest of the ingredient panel" in a.reason


def test_synthetic_no_other_ingredients_tail_is_dropped():
    assert an("Ingredients: desiccated coconut; no other ingredients").group == 1
