"""fssai-names-26f: poppy seed is a spice-class head (FAO Group 1 herbs and spices, FSSAI 2.9.16 identity) that follows the allspice template; mineral water recognises as plain water (Martinez Steele 2023 Table 1 Group 1, FSSAI 2.10.7); asafoetida and iodised salt got real sources with placement unchanged."""
import pytest
from foodscan.pipeline import analyse_text


def g(t):
    a = analyse_text("Ingredients: " + t + ".", source="text")
    return a.group if a.answered else None


FORMS = ["{}", "Potato, {}, Salt", "Potato, {}, Flavour", "{}, colour (150d)", "Dried {}", "{} powder", "Smoked {}", "Canned {}", "Wheat flour, {}, Salt", "{} (Salt)"]


@pytest.mark.parametrize("t,ref", [("Poppy seed", "Allspice"), ("Poppy seeds", "Allspice"), ("Khas khas", "Allspice")])  # UPDATED (2026-12-22, stale pin): the two water pairs moved to their own test, see below
def test_follows_template(t, ref):
    for f in FORMS:
        assert g(f.format(t)) == g(f.format(ref)), f


@pytest.mark.parametrize("t", ["Carbonated mineral water", "Flavoured mineral water", "Mineral water, sugar, flavour"])
def test_mineral_water_forms_never_exceed_water_forms(t):
    # abstaining is allowed (the alias does not rewrite inside "carbonated mineral water"); a different group is not
    assert g(t) in (None, g(t.replace("mineral water", "water").replace("Mineral water", "Water")))


def test_poppy_alone_abstains_and_oil_unchanged():
    assert g("Poppy seed") is None and g("Poppy seed oil") == 2


def test_compounded_asafoetida_stays_unrecognised_and_salt_unchanged():
    assert g("Compounded asafoetida") is None and g("Iodised salt") == 2 and g("Rice, asafoetida, salt") == 3


ALIASES_G = [("Gur", "Jaggery"), ("Jau", "Barley"), ("Mixed millet flour", "Millet flour"), ("Durum wheat semolina", "Semolina"), ("Durum semolina", "Semolina"), ("Whole durum wheat semolina", "Semolina")]


@pytest.mark.parametrize("t,ref", ALIASES_G)
def test_26g_aliases_follow_their_target(t, ref):
    for f in FORMS + ["Wheat flour, {}", "Sugar, {}", "Rice, {}"]:
        assert g(f.format(t)) == g(f.format(ref)), f


def test_golden_syrup_stays_held():
    # FSSAI 2.8.6 defines it as syrup obtained by inversion of sugar and allows additives; FAO Table 1 lists invert sugar among Group 4 markers, so no placement clause is established
    assert g("Golden syrup") is None


@pytest.mark.parametrize("t", ["Mineral water", "Natural mineral water"])
def test_named_mineral_waters_are_group_1_and_plain_water_abstains(t):
    # UPDATED (2026-12-22, stale pin): named-water-23 places the named mineral waters in Group 1; plain "water" is a neutral row and abstains, so it is not their template
    assert g(t) == 1 and g("Water") is None
