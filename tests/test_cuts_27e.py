"""cuts-27e: steak/fillet/cut on scoped meat, poultry and finfish rows (FAO Group 1 example, Table 1)."""
import pytest
from foodscan.pipeline import analyse_text


def group(t):
    a = analyse_text("Ingredients: %s." % t)
    return getattr(a, "group", None) if not isinstance(a, dict) else a.get("group")


@pytest.mark.parametrize("t,g", [("cod fillet", 1), ("beef steak", 1), ("pork cuts", 1), ("chicken fillet", 1), ("smoked cod fillet", 3)])
def test_supported(t, g):
    assert group(t) == g


@pytest.mark.parametrize("t", ["breaded chicken fillet", "crab steak", "lobster cuts", "fillet", "steak", "tofu steak", "cauliflower steak", "cut mango", "potato cut", "cod fillet powder", "fillet of cod"])
def test_abstains(t):
    assert group(t) is None


@pytest.mark.parametrize("t", ["smoked haddock fillets", "smoked whitefish fillets", "smoked sturgeon fillets"])
def test_smoked_fillets_are_group3(t):
    assert group(t) == 3
