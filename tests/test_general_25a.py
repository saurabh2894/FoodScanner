"""general-25a: plain single-grain flake heads (wheat, ragi, jowar, rice) and poha / sorghum flakes aliases. Plain form group 1; salted or sugared group 3; corn flakes stay held; processed or dish forms abstain."""
import pytest
from foodscan.pipeline import analyse_text


def g(t):
    a = analyse_text("Ingredients: " + t + ".", source="text")
    return a.group if a.answered else None


NAMES = ["Wheat flakes", "Ragi flakes", "Jowar flakes", "Rice flakes", "Poha", "Sorghum flakes"]


@pytest.mark.parametrize("name", NAMES)
def test_plain_group_1(name):
    assert g(name) == 1


@pytest.mark.parametrize("name", NAMES)
@pytest.mark.parametrize("form", ["{}, Salt", "Sugar, {}"])
def test_salt_sugar_group_3(name, form):
    assert g(form.format(name)) == 3


def test_alias_equals_head():
    assert g("Poha") == g("Rice flakes") and g("Sorghum flakes") == g("Jowar flakes")


# UPDATED (coverage-queue-1): "Corn flakes" left this list: the FAO clause names plain corn flakes, so the plain form is Group 1 (tests/test_coverage_queue_1.py).
# UPDATED (coverage-queue-2, 2026-12-12): "Quinoa flakes" left this list: it is a plain single-grain flake, the same class-instance the rice flakes row
# carries (FAO 2019 Table 1 Group 1 p.11 flakes clause; identity FDC CC0 sr_legacy 168874 "Quinoa, uncooked"), pinned in tests/test_coverage_queue_2.py.
@pytest.mark.parametrize("t", ["Fried rice flakes", "Poha mix", "Rice flakes, Sugar, Flavour"])
def test_held_or_other_forms_not_group_1(t):
    assert g(t) != 1
