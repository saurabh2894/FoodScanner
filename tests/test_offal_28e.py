"""offal-28e: offal names  scoped to the animals whose USDA FDC raw entries name them (FAO Group 1 definition names offal)."""
import pytest
from foodscan.pipeline import analyse_text


def res(t):
    a = analyse_text("Ingredients: %s. Store in a cool dry place." % t)
    return a.group if a.answered else None


@pytest.mark.parametrize("t", ["chicken liver", "beef livers", "pork liver", "lamb liver", "turkey liver", "duck liver", "beef kidney", "lamb kidney", "chicken hearts", "beef heart", "pork heart", "lamb heart", "turkey heart", "beef tongue", "pork tongue", "lamb tongue", "chicken gizzard", "turkey gizzard"])
def test_attested_pairs_group1(t):
    assert res(t) == 1


@pytest.mark.parametrize("t", ["liver", "fish liver", "cod liver", "cod liver oil", "pork kidney", "chicken kidney", "duck gizzard", "artichoke heart", "chicken liver pate", "breaded chicken liver", "dried beef liver", "pork belly"])
def test_unattested_or_conditioned_abstain(t):
    assert res(t) is None


def test_other_markers_still_win():
    assert res("chicken liver, salt") == 3


def test_silver_belly_fish_unchanged():
    assert res("smoked silver belly") == 3
    assert res("silver belly") == 1
