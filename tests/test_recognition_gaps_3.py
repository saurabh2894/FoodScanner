"""recognition-gaps-3: three label forms from the coverage scan.

"mixed spices" is a naming form of the placed row "spices" (it follows that row, adds no placement).
"compounded asafoetida" is a recognition-only (unplaced) row: named in the result, never answers a group.
"seasoning" is deliberately NOT added here: see the PR body (it changes the full-stop guard on frozen labels).
"""
import pytest
from foodscan.classify import classify_items
from foodscan.pipeline import analyse_text
from foodscan.tables import load_table


def _rows(name, key):
    return [r for r in load_table(name) if r["term" if name.startswith("lex") else "from"] == key]


def test_mixed_spices_is_a_synonym_of_spices():
    (r,) = _rows("synonyms.csv", "mixed spices")
    assert r["to"] == "spices"
    assert "naming form" in r["source"] and "asserts no placement of its own" in r["source"]
    assert not [r for r in load_table("lexicon.csv") if r["kind"] != "unplaced" and r["term"] == "mixed spices"]   # no placed row of its own: the target carries the placement


def test_mixed_spices_follows_spices_on_a_single_item_list():
    assert classify_items(["mixed spices"]).group is None
    assert classify_items(["spices"]).group is None


def test_mixed_spices_is_recognised_and_follows_spices_in_a_group3_list():
    base = "Ingredients: Tomatoes, onion, salt, sugar, vinegar, {}, garlic."
    a, b = analyse_text(base.format("spices")), analyse_text(base.format("mixed spices"))
    assert (a.group, b.group) == (3, 3)
    assert b.completeness["assessed"]["not_assessed"] == 0


def test_mixed_spices_does_not_hide_a_marker():
    t = "Ingredients: Wheat flour, palm oil, salt, mixed spices, flavour enhancer (621), maltodextrin."
    assert analyse_text(t).group == 4


@pytest.mark.parametrize("term", ["compounded asafoetida"])
def test_unplaced_rows_carry_an_abstention_reason(term):
    (r,) = _rows("lexicon.csv", term)
    assert r["kind"] == "unplaced" and "abstention reason" in r["source"]


@pytest.mark.parametrize("term", ["compounded asafoetida"])
def test_unplaced_rows_never_answer_a_group_alone(term):
    assert classify_items([term]).group is None
    a = analyse_text(f"Ingredients: {term.title()}")
    assert a.group is None
    assert a.completeness["assessed"]["not_assessed"] == 0 or a.unplaced


@pytest.mark.parametrize("term", ["compounded asafoetida"])
def test_unplaced_rows_force_abstention_in_a_list(term):
    t = f"Ingredients: Tomatoes, onion, salt, sugar, vinegar, {term}, garlic."
    assert analyse_text(t).group is None


# UPDATED (pct-expansion-1): this pinned "seasoning" as NOT a row, because adding it earlier broke 35 frozen tests (the full-stop guard read "Seasoning (11.5%): ..." as unread
# text). The parser now keeps a recognised name as a section label when it carries a percentage or is a product-form word (tests/test_pct_expansion_seasoning.py), so the row is
# added as UNPLACED (recognition only, abstention reason) and never takes the spices row. The pin now asserts that state instead of absence.
def test_seasoning_is_an_unplaced_row_and_not_the_spices_row():
    rows = _rows("lexicon.csv", "seasoning")
    assert len(rows) == 1 and rows[0]["kind"] == "unplaced" and "abstention reason" in rows[0]["source"]


def test_plain_asafoetida_still_follows_the_spice_class():
    base = "Ingredients: Tomatoes, onion, salt, sugar, vinegar, {}, garlic."
    assert analyse_text(base.format("asafoetida")).group == 3
