"""curry-blend-reason-1: a spice blend that gets no group says so in its own reason. No group changes."""
import pytest
from foodscan.pipeline import analyse_text

BLEND = "recognised by name only: "


def a(t):
    return analyse_text("Ingredients: " + t + ".", source="text")


@pytest.mark.parametrize("t,name", [("Curry powder", "Curry powder"), ("curry powder, salt", "curry powder")])
def test_blend_gets_its_own_reason_and_no_group(t, name):
    r = a(t)
    assert r.group is None and not r.answered
    assert r.reason == BLEND + name + " is a spice blend. No source read gives its recipe, so the group cannot be set from the name alone"


def test_rice_with_curry_powder_keeps_group_1():
    # UPDATED (curry-blend-reason-1): the blend sits beside a Group 1 food, so the FAO Table 1 Group 1 rule answers before the blend reason.
    r = a("Rice, curry powder")
    assert r.group == 1 and r.reason is None


def test_rajgira_flour_is_unchanged():
    r = a("Rajgira flour")
    assert r.group is None
    assert r.reason.startswith("ingredients not in the local vocabulary") and "Rajgira flour" in r.reason


def test_tapioca_flour_is_unchanged():
    r = a("Tapioca flour")
    assert r.group is None
    assert r.reason.startswith("recognised by name only, and no source read places Tapioca flour")


@pytest.mark.parametrize("t", ["Turmeric", "Turmeric, salt", "Chilli powder"])
def test_a_plain_spice_is_never_called_a_blend(t):
    # The bare word "blend" is not the flag: only a row whose own entry says "spice blend" (curry powder) gets the blend reason.
    # UPDATED (herb-only-reason-1, 2026-12-25): the expected reason changed. A list of only herbs and spices, with or without salt,
    # now says what the list is instead of the general sentence. The group is still None, which is what this test is about.
    r = a(t)
    assert r.group is None and r.reason == "recognised ingredients, but the list holds only herbs or spices, with or without water, salt, sugar or oil, and that tells us nothing about how the food was made, so the group cannot be set"


def test_only_curry_powder_is_flagged_as_a_spice_blend():
    # The flag is the entry's own words, not a list of names: one herb and spice row says "spice blend" today.
    import csv
    from pathlib import Path
    rows = list(csv.DictReader(open(Path(__file__).resolve().parents[1] / "src" / "foodscan" / "resources" / "lexicon.csv")))
    flagged = [r["term"] for r in rows if r["kind"] == "herb_spice" and "spice blend" in r["source"].lower()]
    assert flagged == ["curry powder"]
