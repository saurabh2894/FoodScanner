"""cuts-28c: cut names scoped to the animals whose USDA FDC raw entries name them (FAO Group 1 'other cuts')."""
import pytest
from foodscan.pipeline import analyse_text


def res(t):
    a = analyse_text("Ingredients: %s." % t)
    return a.group if a.answered else None


@pytest.mark.parametrize("t", ["chicken breast", "chicken breasts", "chicken thigh", "chicken wing", "chicken drumsticks", "turkey breast", "turkey thigh", "turkey wing", "turkey drumstick", "duck breast", "pork loin", "pork shoulder", "pork tenderloin", "beef brisket"])
def test_attested_pairs_group1(t):
    assert res(t) == 1


@pytest.mark.parametrize("t", ["beef breast", "pork wing", "duck thigh", "chicken loin", "lamb shoulder", "beef wing", "cauliflower wing", "buffalo wings", "breast", "breaded chicken breast", "chicken breast powder", "dried chicken breast", "turkey breast ham"])
def test_unattested_or_conditioned_abstain(t):
    assert res(t) is None


def test_other_markers_still_win():
    assert res("chicken breast, salt") == 3
    assert res("smoked chicken breast") == 3
