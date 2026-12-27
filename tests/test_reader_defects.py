"""Synthetic labels in OCR reading order."""
from foodscan.pipeline import analyse_text


REPEATED = "Ingredients: milk, added flavour.\nContains added flavour."
TABLE = "Ingredients: milk, sugar,\nNutrition Facts\nEnergy 120 kcal\nProtein 3 g\n"
SPLIT = "Ingredients: milk, sugar,\n\fsalt, maltodextrin."
PERCENT = "Ingredients: sugar (12%), milk solids (8%)."


def read(label):
    return analyse_text(label, source="ocr")


def test_list_decides_repeated_additive():
    result = read(REPEATED)
    assert result.group == 4
    assert [d.ingredient for d in result.drivers] == ["added flavour"]
    assert result.declared == [{"text": "added flavour", "in_list": True}]


def test_resume_after_nutrition():
    result = read(TABLE + "salt, maltodextrin.")
    assert result.ingredients == ["milk", "sugar", "salt", "maltodextrin"]
    assert result.group == 4
    assert result.completeness["status"] == "complete"
    assert result.completeness["words"]["unaccounted"] == 0


def test_missing_continuation_is_uncertain():
    result = read(TABLE)
    assert result.completeness["status"] == "uncertain"
    assert result.group is None


def test_page_order():
    assert read(SPLIT).ingredients == ["milk", "sugar", "salt", "maltodextrin"]


def test_attached_percentages():
    assert read(PERCENT).ingredients == ["sugar (12%)", "milk solids (8%)"]


def test_short_list_rules():
    assert analyse_text("Ingredients: milk.", source="text").group == 1
    assert analyse_text("Ingredients: milk, sugar.", source="text").group == 3
    # Give OCR enough label context to pass its minimum-text check.
    assert read("Ingredients: milk.\nContains milk.").group == 1
    assert read("Ingredients: milk, sugar.\nContains milk.").group == 3
