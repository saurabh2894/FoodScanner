"""dry-animal-27c: "dry" is a descriptor that keeps a plant food in Group 1 (research/02), but on a meat, poultry or fish row it can mean dried (FAO Table 1 Group 3 example "meats and fish that are salted, dried, cured or smoked",
https://www.fao.org/3/ca5644en/ca5644en.pdf p.7) or dry-aged fresh meat. The label does not say which, so the item abstains. Before this change "dry pork" silently returned Group 1. Dried, dehydrated and salted keep their Group 3 route."""
from __future__ import annotations

import pytest

from foodscan.pipeline import analyse_text

MEAT = ["beef", "lamb", "pork", "chicken", "veal", "turkey", "duck", "goose", "cod", "haddock"]


def g(t):
    a = analyse_text(f"Ingredients: {t}.", source="text")
    return (a.group if a.answered else None), a


@pytest.mark.parametrize("t", MEAT)
def test_dry_animal_abstains_with_a_reason_naming_both_readings(t):
    group, a = g(f"dry {t}")
    assert group is None and a.reason.startswith("the word dry is used on an animal food (") and "dry-aged" in a.reason


@pytest.mark.parametrize("t", MEAT)
def test_dried_and_salted_forms_keep_group_3_and_plain_stays_group_1(t):
    assert g(f"dried {t}")[0] == 3 and g(f"salted {t}")[0] == 3 and g(t)[0] == 1


def test_plant_and_dairy_dry_forms_are_unchanged():
    assert g("dry rice")[0] == 1 and g("dry milk")[0] == 1
