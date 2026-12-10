"""pct-expansion-1: "Name (number%): contents" is one expansion. The name carries the quantity, the text after the colon lists what it contains, and this holds
even when the name is a recognised lexicon term ("seasoning" is an unplaced recognition row). Before the parser change a recognised name was not read as a section
label, so its contents sat after a full stop as unread text and turned Group 4 labels into abstentions. A plain "Name (contents)" expansion is unchanged, and
genuinely unread text after a full stop (no name, no expansion) is still flagged."""
from foodscan.parser import parse_ingredient_list
from foodscan.pipeline import analyse_text
from foodscan.tables import load_table


def run(text):
    return analyse_text("Ingredients: " + text, source="text")


def test_seasoning_row_is_unplaced_with_abstention_reason():
    r = {x["term"]: x for x in load_table("lexicon.csv")}["seasoning"]
    assert r["kind"] == "unplaced" and "abstention reason" in r["source"] and "PROVISIONAL" in r["source"]


def test_percentage_form_is_one_expansion_after_a_full_stop():
    p = parse_ingredient_list("Ingredients: Noodles (88.5%): Wheat flour, Palm oil. Seasoning (11.5%): Sugar, Salt, Maltodextrin.")
    assert p.items == ["Wheat flour", "Palm oil", "Sugar", "Salt", "Maltodextrin"]
    assert [s.label for s in p.sections] == ["Noodles 88.5%", "Seasoning 11.5%"]
    assert p.ignored == []                                   # nothing left behind as unread text


def test_nested_form_keeps_inner_brackets_together():
    p = parse_ingredient_list("Ingredients: Noodles (88.5%): Wheat flour. Seasoning (11.5%): Mixed spices (coriander, cumin), salt.")
    assert p.items == ["Wheat flour", "Mixed spices (coriander, cumin)", "salt"]
    assert p.ignored == [] and not p.unbalanced_brackets


def test_percentage_form_keeps_group_4_from_a_marker_inside_the_expansion():
    a = run("Noodles (88.5%): Wheat flour, Palm oil. Seasoning (11.5%): Mixed spices (coriander, cumin), salt, flavour enhancer (INS 627).")
    assert a.answered and a.group == 4


def test_plain_bracket_expansion_is_unchanged():
    p = parse_ingredient_list("Ingredients: Wheat flour, Seasoning (Sugar, Salt, Maltodextrin).")
    assert p.items == ["Wheat flour", "Seasoning (Sugar, Salt, Maltodextrin)"]
    assert [s.label for s in p.sections] == [None]


def test_recognised_name_without_a_quantity_is_still_not_a_label():
    p = parse_ingredient_list("Ingredients: Rice. Sugar: Salt.")
    assert p.items == ["Rice"] and p.ignored == ["Sugar: Salt."]   # unchanged: no quantity, so not opened as a section; the text stays flagged as unread


def test_trailing_fragment_with_no_name_and_no_expansion_still_abstains():
    a = run("Wheat flour, Salt. Fresh herbs and sweet spices (coriander).")
    p = parse_ingredient_list("Ingredients: Wheat flour, Salt. Fresh herbs and sweet spices (coriander).")
    assert p.ignored                                          # kept as unread text, not dropped
    assert not a.answered


def test_plain_seasoning_bracket_is_still_judged_by_its_contents_and_bare_seasoning_abstains():
    a = run("Wheat flour, Seasoning (Sugar, Salt, Maltodextrin, flavour enhancer (INS 627)).")
    assert a.answered and a.group == 4 and any("altodextrin" in str(d) for d in a.drivers)
    b = run("Wheat flour, Seasoning.")
    assert not b.answered                                     # unplaced row: recognised, never placed
