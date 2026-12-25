"""herb-only-reason-1: a list of only herbs and spices says so in its reason. No group is set, by the owner's decision."""
import pytest

from foodscan.pipeline import analyse_text

HERB = "recognised ingredients, but the list holds only herbs or spices, with or without water, salt, sugar or oil, and that tells us nothing about how the food was made, so the group cannot be set"
GENERIC = "recognised ingredients, but the combination does not match a group 1, 2 or 3 pattern"


def a(t):
    return analyse_text("Ingredients: " + t + ".", source="text")


@pytest.mark.parametrize("t", ["Turmeric", "Dill, turmeric", "Coriander, Salt", "Oregano, salt, sugar"])
def test_herb_only_lists_say_what_the_list_is(t):
    r = a(t)
    assert r.group is None and not r.answered
    assert r.reason == HERB


def test_the_reason_starts_with_recognised_so_the_display_bucket_is_unchanged():
    assert a("Turmeric").reason.startswith("recognised ")


def test_a_spice_blend_keeps_its_own_reason():
    r = a("Curry powder")
    assert r.group is None and "is a spice blend" in r.reason


@pytest.mark.parametrize("t", ["Sugar, salt", "Turmeric (Rice)", "Water, salt"])
def test_lists_that_are_not_herb_only_keep_the_general_sentence(t):
    assert a(t).reason == GENERIC


@pytest.mark.parametrize("t,group", [("Rice, coriander", 1), ("Turmeric, water", 1), ("Milk, spices", None)])
def test_lists_that_already_answer_are_untouched(t, group):
    r = a(t)
    assert r.group == group
    if group == 1:
        assert r.reason is None
