"""Owner yes 2026-12-05 11:50 PM: named fruit juice concentrates and modified tapioca starch are Group 4 markers."""
import pytest
from foodscan.pipeline import analyse_text


@pytest.mark.parametrize("t", ["orange juice concentrate", "pineapple juice concentrate", "grape juice concentrate", "lime juice concentrate", "strawberry juice concentrate", "white grape juice concentrate", "modified tapioca starch"])
def test_marker_alone_gives_group_4(t):
    a = analyse_text(f"Ingredients: {t}.", source="text")
    assert a.answered and a.group == 4 and t not in a.unassessed


def test_real_label_changes():
    a = analyse_text("Water, orange juice concentrate (12.40%), sugar, acidity regulator (INS 330), iodized salt and antioxidant (INS 300).", source="text")
    assert a.group == 4
    b = analyse_text("water, coconut milk, sugar, soybean oil, peanut, white sesame seed, tamarind paste (tamarind, water), spices (including chili pepper), salt, modified tapioca starch, shallot, garlic, lemongrass, citric acid, kaffir lime,", source="text")
    assert b.group == 4


def test_plain_juice_and_plain_starch_are_not_markers():
    assert analyse_text("Ingredients: orange juice.", source="text").group != 4
    assert analyse_text("Ingredients: tapioca starch.", source="text").group == 2


@pytest.mark.parametrize("t", ["modified potato starch", "modified rice starch", "modified wheat starch"])
def test_owner_2026_12_06_modified_starches_are_group_4(t):
    # owner yes 2026-12-06 11:01 AM: same basis as modified tapioca starch
    a = analyse_text(f"Ingredients: {t}.", source="text")
    assert a.answered and a.group == 4 and t not in a.unassessed
    assert analyse_text(f"Ingredients: {t.replace('modified ', '')}.", source="text").group == 2
