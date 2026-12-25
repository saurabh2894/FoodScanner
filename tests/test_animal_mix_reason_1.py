"""animal-mix-reason-1: an animal or dairy food beside other items says so in its reason. No group changes."""
import pytest

from foodscan.pipeline import analyse_text

GENERIC = "recognised ingredients, but the combination does not match a group 1, 2 or 3 pattern"


def a(t):
    return analyse_text("Ingredients: " + t + ".", source="text")


def test_a_dairy_food_beside_other_items_names_itself():
    # evaluation/fresh_batch_3/inputs/Q09.txt is a real label that abstains; the reason now says what blocked it.
    r = a("Milk & Milk Solids")
    assert r.group is None and not r.answered
    assert r.reason == "recognised ingredients, but the list has an animal or dairy food (Milk; Milk Solids) beside other items, and no source read says how that food was processed, so the group cannot be set"


def test_the_reason_still_starts_with_recognised():
    # The display bucket for a class-level hold keys on this prefix.
    assert a("Milk & Milk Solids").reason.startswith("recognised ")


@pytest.mark.parametrize("t,group", [("Milk, Salt", 3), ("Milk, water, vitamins", 1), ("Pasteurised toned milk, dairy cultures", 1)])
def test_lists_that_already_answer_do_not_change(t, group):
    r = a(t)
    assert r.group == group and r.reason is None


def test_a_list_without_an_animal_food_keeps_the_general_sentence():
    # UPDATED (herb-only-reason-1, 2026-12-25): the example changed from "Coriander, Salt", which is a herb list and now carries
    # its own sentence. "Sugar, salt" has no herb or spice and no animal food, so it still reaches the general sentence.
    r = a("Sugar, salt")
    assert r.group is None and r.reason == GENERIC
