"""INS 414 and INS 223 stay out of ins_map.csv (research/13-ins-414-223-decision.md): no FAO class names them and the label corpus gives no clear majority for one class.
A bare code therefore abstains as "not in local mapping" and cannot decide a group on its own."""
import pytest

from foodscan.pipeline import analyse_text
from foodscan.tables import load_table


@pytest.mark.parametrize("code", ["414", "223"])
def test_code_is_not_mapped(code):
    assert code not in {r["ins"].lower() for r in load_table("ins_map.csv")}


@pytest.mark.parametrize("code", ["414", "223"])
def test_a_bare_unmapped_code_abstains(code):
    a = analyse_text(f"Ingredients: Rice, INS {code}.", source="text")
    assert a.group is None and f"INS {code} (not in local mapping)" in (a.reason or "")
