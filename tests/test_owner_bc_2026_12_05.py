"""Owner yes 2026-12-05 10:46 PM for groups B and C of the 31 pinned terms."""
import pytest
from foodscan.normalise import normalise_ingredient
from foodscan.pipeline import analyse_text


def test_cows_milk_is_cow_milk():
    assert normalise_ingredient("cow's milk").name == "cow milk"
    assert analyse_text("Ingredients: Cow's Milk.", source="text").group == 1


def test_cashew_nut_is_cashew_nuts():
    assert normalise_ingredient("cashew nut").name == "cashew nuts"


@pytest.mark.parametrize("t", ["carom seeds", "almond butter", "chicken meat", "coconut milk", "peanut flour", "soy protein", "isolated soy protein", "soy protein concentrate", "rennet", "microbial rennet", "chili powder", "spices extract", "partly skimmed milk", "wheat protein", "brown rice protein"])
def test_recognised_by_name_and_abstain(t):
    a = analyse_text(f"Ingredients: rice, {t}.", source="text")
    assert a.group is None and t in " ".join(a.unplaced).lower() and not a.unassessed
