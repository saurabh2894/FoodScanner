"""Addendum (research/04): dairy additions that have no explicit NOVA-method basis stay abstaining. FSSAI identity is not a NOVA group basis.
These tests pin the abstentions so a later rule cannot widen them silently."""
import pytest
from foodscan.pipeline import analyse_text


@pytest.mark.parametrize("text", [
    "Ingredients: Milk & Milk Solids",
    "Ingredients: Toned milk, milk solids.",
    "Ingredients: Milk, milk solids, Vitamin A.",
    "Ingredients: Milk solids, Vitamin A palmitate & Vitamin D (ergocalciferol)",
])
def test_no_method_basis_means_abstain(text):
    r = analyse_text(text, source="text")
    assert not r.answered and r.group is None, text


def test_single_milk_solids_and_culture_rule_unchanged():
    # UPDATED (milk-24e): generic milk solids abstains outside a fermented milk (milk plus culture rule still gives 1); FSSAI 2.1 uses the words only as a composition measure, 2.7 defines them for chocolate only, and the term can name a fraction or concentrate.
    # UPDATED (2026-12-22, stale pin): the owner decision of 2026-12-07 (WhatsApp 10:51 AM, "yes for all 4") placed milk solids in Group 1 as a milk food
    assert analyse_text("Ingredients: Milk solids", source="text").group == 1
    # whole-food-guard-1: a milk named in the bracket of 'milk solids' is a different recognised food and no clause establishes equivalence (a frozen expectation is not evidence), so this abstains (was Group 1).
    assert analyse_text("Ingredients: Milk solids (Toned Milk) & Active Culture", source="text").group is None
    assert analyse_text("Ingredients: Milk solids, Active Culture", source="text").group == 1


def test_species_qualified_milk_is_group_1_since_per_form_2b():
    # UPDATED (per-form-2b, owner decision 2026-11-21: species-head milk recognition): 'Pasteurized Cow Milk' left the abstention list. FAO Group 1 places animal milk without a species restriction and the
    # the FAO Group 1 definition places milk without species restriction; 'cow milk' and 'goat milk' are recognised milk rows. The other abstentions above (milk solids and vitamin additions) are unchanged.
    assert analyse_text("Ingredients: Pasteurized Cow Milk", source="text").group == 1
