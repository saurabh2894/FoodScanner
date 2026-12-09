"""tamarind-24: plain tamarind (FAO Group 1 fruit class, FSSAI 2.3.49 seedless tamarind, FDC SR Legacy 167763). Pulp/puree/paste/concentrate, juice, powder, seed, kernel, gum, nectar, candy, chutney and sauce forms are different products (FSSAI 2.3.18 defines pulp as boiled and sieved) and must abstain."""
import pytest
from foodscan.pipeline import analyse_text


def grp(t):
    a = analyse_text("Ingredients: " + t + ".", source="text")
    return a.group if a.answered else None


@pytest.mark.parametrize("t", ["Tamarind", "Tamarinds", "Dried tamarind", "Seedless tamarind"])
def test_plain_forms_group_1(t):
    assert grp(t) == 1


@pytest.mark.parametrize("t", ["Tamarind, Salt", "Tamarind, Sugar", "Tamarind and Jaggery"])
def test_added_ingredient_group_3(t):
    assert grp(t) == 3


# UPDATED (fruit-pulp-rule, owner decision relayed by main 2026-12-09): plain fruit or vegetable pulp answers Group 1,
# PROVISIONAL. "<fruit> pulp" is the crushed fruit with nothing added, so it reads as the head food; the added-sugar and
# additive rules still decide the group when the label lists them. "Tamarind pulp" therefore leaves this abstain list;
# paste, puree, concentrate, juice, powder, extract, seed and the compound products below still abstain.
@pytest.mark.parametrize("t", ["Tamarind paste", "Tamarind puree", "Tamarind concentrate", "Tamarind concentrate (65%)", "Tamarind (pulp)", "Tamarind juice", "Tamarind powder", "Tamarind extract", "Tamarind seed", "Tamarind seed powder", "Tamarind kernel powder", "Tamarind gum", "Tamarind nectar", "Tamarind candy", "Tamarind chutney", "Tamarind sauce", "Sweetened tamarind", "Tamarind in brine", "Tamarind (E412)", "Tamarind flakes"])
def test_other_forms_abstain(t):
    assert grp(t) is None


NESTED = ["Chutney ({t}, Sugar, Salt)", "Sauce [{t} Paste, Water]", "{t} Paste ({t})", "{t} Concentrate ({t} 50%)", "Syrup ({t})", "Spice Mix ({t}, Chilli)", "{t} 100%", "Beverage ({t}, Water)", "{t} (Pulp 65%)", "{t} Pulp ({t})", "{t} (Seedless)", "Wheat flour, {t}", "{t}, Water", "Sugar, {t}", "Mix ({t})", "Candy ({t}, Sugar)", "{t} (Preservative (E202))", "{t} (Salt)", "{t} (Sugar)", "Dried {t} (Salt)", "{t} Chutney ({t}, Jaggery)", "Rice, {t}, Salt", "Sauce ({t})", "Paste ({t})", "Pulp ({t})", "Concentrate ({t})", "Juice ({t})", "Powder ({t})", "Blend ({t}, Cumin)", "Soup mix ({t})"]


@pytest.mark.parametrize("p", NESTED)
def test_nested_and_inherited_context_matches_other_plain_fruit_rows(p):
    # Release review after the cranberry regression: parent-name and bracket context for tamarind must behave exactly like mango and java-plum.
    assert grp(p.format(t="Tamarind")) == grp(p.format(t="Mango")) == grp(p.format(t="Java-plum"))
    # UPDATED (fruit-pulp-rule, owner decision relayed by main 2026-12-09): the "<fruit> Pulp (<fruit>)" pattern now answers
    # Group 1 for every plain fruit (the nested bracket names the same food); the other pulp shapes below still abstain.
    if "Paste" in p or "Concentrate" in p or p in ("{t} (Pulp 65%)", "Pulp ({t})"):
        assert grp(p.format(t="Tamarind")) is None
    if p == "{t} Pulp ({t})":
        assert grp(p.format(t="Tamarind")) == 1
