"""pulses-legumes round 3: sourced vocab breadth for Bambara groundnut and tepary bean."""

from foodscan.pipeline import analyse_text


def group(text):
    result = analyse_text("Ingredients: " + text + ".", source="text")
    return result.group if result.answered else None


def test_bambara_groundnut_plain_food_family():
    assert group("Bambara groundnut") == 1
    assert group("Bambara groundnut, Salt") == 3
    assert group("Bambara groundnut flour") is None


def test_tepary_bean_plain_food_family():
    assert group("Tepary bean") == 1
    assert group("Tepary bean, Sugar") == 3
    assert group("Tepary bean flour") is None
