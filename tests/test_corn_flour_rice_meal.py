"""corn-flour-1: "corn flour" is placed as kind flour (FAO 2019 Table 1 Group 1 p.11, flour from corn; class-instance) like wheat flour and maize flour:
a single-item list answers, every multi-item list abstains. "cornflour" (one word, UK starch leaning) stays unplaced. "rice meal" is NOT a lexicon.csv row:
it already exists as an unplaced recognition row in lexicon_odbl.csv (Open Food Facts), and its placement was left alone, so these tests pin that
unplaced state and that no second row can shadow it (the lexicon is built as a dict, later rows win, and the ODbL file is read after lexicon.csv)."""
import pytest

from foodscan.pipeline import analyse_text
from foodscan.tables import load_table

LEX = {}
for _r in load_table("lexicon.csv"):
    LEX[_r["term"]] = _r


def run(text):
    return analyse_text("Ingredients: " + text + ".", source="text")


def g(text):
    a = run(text)
    return a.group if a.answered else None


def test_corn_flour_is_a_flour_row_with_the_fao_clause_and_the_stated_ambiguity():
    r = LEX["corn flour"]
    assert r["kind"] == "flour" and "Table 1 Group 1 p.11" in r["source"] and "class-instance" in r["source"]
    assert "UK usage" in r["source"] and "cornflour" in r["source"]                 # the starch ambiguity is stated, not hidden


def test_corn_flour_single_item_list_answers_like_other_flour_rows():
    assert g("Corn flour") == g("Wheat flour") == g("Rice flour") == g("Maize flour") == 1


@pytest.mark.parametrize("text", ["Corn flour, salt", "Corn flour, Rice flour", "Wheat flour, corn flour", "Corn flour, sugar, cocoa"])
def test_corn_flour_in_a_mixed_list_abstains(text):
    a = run(text)
    assert not a.answered and a.group is None


def test_corn_flour_does_not_change_its_neighbours():
    assert g("Corn starch") == 2 and g("Cornmeal") == 1 and g("Maize flour") == 1
    assert LEX["cornflour"]["kind"] == "unplaced"                                   # one-word spelling deliberately left unplaced
    a = run("Cornflour")
    assert not a.answered and "recognised by name only" in a.reason


def test_rice_meal_is_one_unplaced_recognition_row_and_nothing_shadows_it():
    rows = [r for r in load_table("lexicon.csv") if r["term"] == "rice meal"]
    assert len(rows) == 1 and rows[0]["kind"] == "unplaced" and "Open Food Facts" in rows[0]["source"]


def test_rice_meal_is_recognised_with_no_group_alone_and_in_a_mixed_list():
    for text in ("Rice meal", "Rice meal, salt", "Wheat flour, rice meal"):
        a = run(text)
        assert not a.answered and a.group is None
        assert "not in the local vocabulary" not in a.reason
    assert "recognised by name only" in run("Rice meal").reason
