"""dangling-targets: the unplaced recognition-only rows "oil" and "emulsifier & stabiliser" are the targets of six synonyms
(o11, 0il -> oil; four "emulsifying ... stabilizing/stabilising agent" phrases -> emulsifier & stabiliser), and "leavening agents" /
"dietary fibre" are the NALT 237 / NALT 19248 rows. These tests pin that the rows exist and what each label does, so none can silently
disappear. "oil" is deliberately NOT mapped to vegetable oil or edible vegetable oil (the label states neither plant nor form)."""
import pytest

from foodscan.pipeline import analyse_text
from foodscan.tables import load_table

LEX = {r["term"]: r for r in load_table("lexicon.csv")}
SYN = {r["from"]: r["to"] for r in load_table("synonyms.csv")}


def run(text):
    return analyse_text(text, source="text")


def test_edible_oil_pin_is_unchanged():
    a = run("Ingredients: Edible oil, salt.")
    assert not a.answered and a.group is None
    assert "recognised ingredients, but the combination does not match a group 1, 2 or 3 pattern" in a.reason


def test_bare_oil_is_recognised_with_no_group():
    a = run("Ingredients: Oil, salt.")
    assert not a.answered and a.group is None
    assert "recognised by name only" in a.reason and "Oil" in a.reason
    assert "not in the local vocabulary" not in a.reason


def test_bare_oil_is_not_placed_as_a_vegetable_oil():
    assert LEX["oil"]["kind"] == "unplaced" and SYN["o11"] == "oil" and SYN["0il"] == "oil"
    # a placed oil is read as a recognised ingredient; bare oil is recognised by name only (not placed, not mapped to a plant)
    assert "recognised by name only" in run("Ingredients: Oil, salt.").reason
    assert "recognised by name only" not in run("Ingredients: Vegetable oil, salt.").reason


@pytest.mark.parametrize("misread", ["o11", "0il"])
def test_ocr_misreads_of_oil_resolve_to_the_oil_row(misread):
    a = run(f"Ingredients: Wheat flour, {misread}, salt.")
    assert not a.answered and a.group is None
    assert "recognised by name only" in a.reason and "not in the local vocabulary" not in a.reason


def test_role_phrase_row_exists_and_all_four_synonyms_resolve_to_it():
    assert LEX["emulsifier & stabiliser"]["kind"] == "unplaced"
    four = [k for k, v in SYN.items() if v == "emulsifier & stabiliser"]
    assert len(four) == 4
    assert all(t in LEX for t in set(SYN[k] for k in four))


def test_emulsifying_and_stabilising_agent_still_reaches_group_4_through_the_emulsifier_marker():
    # The owner expected "no group", but the engine reads the rewritten phrase through the existing strong marker "emulsifier"
    # (research/02 marker class 2). The new row adds recognition only; it does not remove that marker. Pinned as observed.
    a = run("Ingredients: Emulsifying and stabilising agent, sugar.")
    assert a.answered and a.group == 4
    assert any("emulsifier" in d.detail for d in a.drivers)
    assert "not in the local vocabulary" not in (a.reason or "")


def test_leavening_agents_is_recognised_through_the_synonym_and_has_no_group():
    assert SYN["leavening agents"] == "baking powder" and LEX["baking powder"]["kind"] == "unplaced"
    a = run("Ingredients: Leavening agents, wheat flour, salt.")
    assert not a.answered and a.group is None
    assert "recognised by name only" in a.reason and "not in the local vocabulary" not in a.reason


def test_dietary_fibre_is_recognised_with_no_group():
    assert LEX["dietary fibre"]["kind"] == "unplaced" and LEX["dietary fiber"]["kind"] == "unplaced"
    a = run("Ingredients: Dietary fibre, water.")
    assert not a.answered and a.group is None
    assert "recognised by name only" in a.reason and "not in the local vocabulary" not in a.reason
