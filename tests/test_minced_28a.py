"""minced-28a: 'minced' is handled exactly like 'chopped' (Merriam-Webster: to cut or chop into very small pieces)."""
import pytest
from foodscan.pipeline import analyse_text


def res(t):
    a = analyse_text("Ingredients: %s." % t)
    return (a.group if a.answered else None)


@pytest.mark.parametrize("w", ["beef", "chicken", "cod", "pork", "turkey"])
def test_minced_matches_chopped(w):
    assert res("minced " + w) == res("chopped " + w) == 1


@pytest.mark.parametrize("t", ["minced onion, salt", "minced pork, flavouring"])
def test_minced_never_hides_other_markers(t):
    assert res(t) == res(t.replace("minced", "chopped"))


@pytest.mark.parametrize("t", ["minced meat", "mincemeat", "breaded minced chicken"])
def test_unlisted_forms_abstain(t):
    assert res(t) is None


@pytest.mark.parametrize("t,g", [("beef mince", 1), ("pork mince", 1), ("chicken mince", 1), ("cod mince", 1), ("smoked cod mince", 3)])
def test_noun_mince_on_scoped_rows(t, g):
    assert res(t) == g


@pytest.mark.parametrize("t", ["mince", "tofu mince", "mushroom mince", "soya mince", "crab mince", "beef mince, flavouring", "breaded beef mince"])
def test_noun_mince_elsewhere_abstains(t):
    r = res(t)
    assert r in (None, 4)
