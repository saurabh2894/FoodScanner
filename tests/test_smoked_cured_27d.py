"""smoked-cured-27d: "smoked" and "cured" on a meat, poultry or finfish row (the rows that carry DRIED-G3-SCOPE meat or finfish) is Group 3,
following FAO Table 1 Group 3 example "meats and fish that are salted, dried, cured or smoked" (https://www.fao.org/3/ca5644en/ca5644en.pdf p.7).
On any other food the words stay unrecognised and the item abstains."""
from __future__ import annotations

import pytest

from foodscan.pipeline import analyse_text

MEAT = ["beef", "lamb", "pork", "chicken", "turkey", "duck", "cod", "haddock"]


def g(t):
    a = analyse_text(f"Ingredients: {t}.", source="text")
    return a.group if a.answered else None


@pytest.mark.parametrize("t", MEAT)
def test_smoked_and_cured_scoped_animal_rows_are_group_3(t):
    assert g(f"smoked {t}") == 3 and g(f"cured {t}") == 3 and g(t) == 1


@pytest.mark.parametrize("t", ["smoked crab", "smoked rice", "smoked egg", "smoked milk", "smoked cheese", "smoked paprika", "cured egg", "smoked pork powder", "smoked and cured beef"])
def test_unscoped_or_unlisted_forms_abstain(t):
    assert g(t) is None


def test_existing_smoked_fish_rows_and_bracket_forms_unchanged():
    assert g("smoked salmon") == 3 and g("smoked haddock") == 3
    assert g("smoked pork (brine)") is None


def detail(t):
    a = analyse_text(f"Ingredients: {t}.", source="text")
    return a.drivers[0].detail


@pytest.mark.parametrize("t", ["smoked pork", "cured cod", "smoked chicken"])
def test_driver_text_names_the_stated_process_not_dried_or_salted(t):
    d = detail(t)
    assert d.startswith("smoked or cured meat, poultry or fish (FAO Table 1 Group 3 example") and "dried or salted" not in d


@pytest.mark.parametrize("t", ["dried pork", "salted chicken", "dried cod"])
def test_dried_and_salted_driver_text_is_unchanged(t):
    assert detail(t).startswith("dried or salted meat, poultry or fish (FAO Table 1 Group 3 example")
