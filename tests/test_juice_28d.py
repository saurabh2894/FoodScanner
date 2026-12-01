"""juice-28d: lemon juice and grapefruit juice follow the existing named-juice rule (fruit-forms-23): only a sole explicit 100% fresh or pasteurized juice takes Group 1."""
import pytest
from foodscan.pipeline import analyse_text


def res(t):
    a = analyse_text("Ingredients: %s. Store in a cool dry place." % t)
    return a.group if a.answered else None


@pytest.mark.parametrize("t", ["100% pasteurised lemon juice", "100% pasteurized grapefruit juice", "100% pasteurised orange juice"])
def test_explicit_pasteurised_juice_is_group1(t):
    assert res(t) == 1


@pytest.mark.parametrize("t", ["lemon juice", "grapefruit juice", "100% lemon juice", "pasteurised lemon juice, sugar", "grapefruit juice concentrate", "lemon juice powder", "lemon juice from concentrate", "lemon juice (water, citric acid)", "lime juice", "tomato puree"])
def test_bare_or_conditioned_forms_abstain(t):
    assert res(t) is None
