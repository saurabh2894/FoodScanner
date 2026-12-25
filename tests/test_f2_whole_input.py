"""F-2 (account for the whole input): a subset is never called the whole list, and an allergen or factory line is
recognised as a statement about the pack rather than an additive or an ingredient. SYNTHETIC inputs of my own."""
from foodscan.pipeline import analyse_text

MIXED = ("Ingredients: wheat flour, sugar, palm oil, cocoa powder, salt. Contains: milk. "
         "Manufactured in a facility that also processes nuts.")
TAIL_ONLY = MIXED + " Store in a cool dry place."


def words(text):
    return analyse_text(text, source="text").completeness["words"]


def test_allergen_line_is_not_counted_as_an_additive():
    a = analyse_text(MIXED, source="text")
    w = a.completeness["words"]
    assert w["declared"] == 0 and w["allergen"] == 2 and w["facility"] == 8
    assert a.declared == [] and a.allergen == ["Contains milk"]
    assert a.facility == ["Manufactured in a facility that also processes nuts"]


def test_an_additive_contains_line_is_still_an_additive_declaration():
    a = analyse_text("Ingredients: Rice, salt. Contains: INS 322.", source="text")
    assert a.completeness["words"]["declared"] == 3 and a.completeness["words"]["allergen"] == 0   # "Contains INS 322"
    assert a.completeness["words"]["excluded"] == 0 and a.completeness["whole_list"] is True
    assert [d["text"] for d in a.declared] == ["INS 322"]


def test_a_subset_is_never_called_the_whole_list():
    a = analyse_text(TAIL_ONLY, source="text")
    assert a.completeness["whole_list"] is False
    assert a.completeness["words"]["excluded"] == 6          # "Store in a cool dry place", set aside and counted
    assert a.allergen and a.facility


def test_the_whole_list_is_claimed_when_every_word_is_accounted_for():
    a = analyse_text("Ingredients: Cucumber, water, salt, vinegar, dill. Contains: milk.", source="text")
    assert a.completeness["whole_list"] is True and a.completeness["words"]["excluded"] == 0
    assert a.allergen == ["Contains milk"]


def test_a_truncated_list_is_never_the_whole_list():
    a = analyse_text("Ingredients: Sugar, refined wheat flo", source="text")
    assert a.completeness["whole_list"] is False and a.completeness["status"] == "uncertain"


def test_may_contain_is_a_factory_statement_not_an_ingredient():
    a = analyse_text("Ingredients: Sugar, cocoa. May contain nuts.", source="text")
    assert a.ingredients == ["Sugar", "cocoa"]
    assert a.facility == ["May contain nuts"] and a.completeness["words"]["allergen"] == 0


def test_a_mixed_contains_line_stays_split_between_additives_and_allergens():
    a = analyse_text("Ingredients: Rice, salt. Contains wheat and milk, permitted natural colour (160c).", source="text")
    assert [d["text"] for d in a.declared] == ["permitted natural colour (160c)"]
    assert a.allergen and "wheat" in a.allergen[0].lower()
    assert a.ingredients == ["Rice", "salt"]
