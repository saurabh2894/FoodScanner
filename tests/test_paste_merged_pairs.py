"""Merged pairs on the paste path, from evaluation/fresh_batch_3 (Q07, Q12). Pasted text only; no group changes."""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

import pytest

from foodscan.pipeline import analyse_text

INPUTS = Path(__file__).resolve().parent.parent / "evaluation" / "fresh_batch_3" / "inputs"


def _paste(q: str):
    return analyse_text((INPUTS / f"{q}.txt").read_text(encoding="utf-8"), source="text")


def test_q07_milk_and_milk_solids_are_two_items_and_the_stray_word_is_kept():
    a = _paste("Q07")
    assert a.ingredients == ["Milk", "Milk Solids Milk"]
    assert not a.answered and a.group is None and a.unassessed == ["Milk Solids Milk"]


def test_q12_entries_after_an_unclosed_code_bracket_are_separate_items():
    a = _paste("Q12")
    assert a.ingredients[-4:] == ["Acidity Regulator [INS 339 (ii)", "Edible Common Salt", "Vitamin A", "Vitamin D"]
    assert len(a.ingredients) == 11
    assert a.answered and a.group == 4                    # unchanged: strong marker, list still reported as possibly incomplete
    assert a.completeness["status"] == "uncertain" and any("unclosed bracket" in w for w in a.warnings)
    assert not any("kept together as one item" in w for w in a.warnings)


def test_an_unclosed_bracket_still_blocks_a_list_without_a_strong_marker():
    a = analyse_text("Ingredients: Milk, Acidity Regulator [INS 339 (ii), Salt.", source="text")
    assert a.ingredients == ["Milk", "Acidity Regulator [INS 339 (ii)", "Salt"]
    assert not a.answered and a.group is None and "unclosed bracket" in a.reason


@pytest.mark.parametrize("item", [
    "Emulsifier [INS 471, INS 407",                       # only codes inside the bracket
    "Seasoning [Salt, Sugar",                             # words inside the bracket: where it closes is unknown
    "Spices (339, Salt",                                  # first number carries no INS/E prefix
    "Regulator [INS 339, Salt, INS 500",                  # a code after the words
    "Regulator [INS 339; Salt",
    "Blend [Mix (INS 339, Salt",                          # two unclosed openers
])
def test_other_unclosed_shapes_stay_whole(item):
    from foodscan.parser import split_unclosed_code_bracket

    assert split_unclosed_code_bracket(item) == [item]


def test_the_photo_path_is_unchanged():
    a = analyse_text("Ingredients: Sugar, Acidity Regulator [INS 339 (ii), Salt, Milk & Milk Solids Milk.", source="ocr")
    assert a.ingredients == ["Sugar", "Acidity Regulator [INS 339 (ii), Salt, Milk & Milk Solids Milk"]


@pytest.mark.parametrize("item", [
    "Milk & Milk Solids Sugar",           # trailing word is not a repeat of the left side
    "Milk & Milk Solids Zzz",             # unrecognised right side with no repeat
    "Milk & Zzz Milk",                    # repeat, but what precedes it is not recognised
    "Zzz & Milk Solids Zzz",              # repeat, but the left side is not recognised
    "Milk & Milk Zzz Solids",             # the repeat is not at the end
    "Milk & Buttermilk",                  # ends in the same letters, not the same word
    "Salt & Black Salt",                  # right side is itself recognised: left to the ordinary pair rule
    "Milk & Sugar & Milk Solids Milk",    # more than two sides
    "Milk & Milk Solids (Cow) Milk",      # brackets
    "Milk, Milk Solids Milk",             # no joiner
])
def test_the_echo_rule_stays_narrow(item):
    from foodscan.pipeline import _split_echoed_pair

    assert _split_echoed_pair(item) == ([item], 0)


def test_across_the_pasted_corpus_the_echo_rule_fires_only_on_q07():
    """A widened rule would start firing on other known texts. Items are the ones the parser hands to the rule."""
    from foodscan.parser import parse_ingredient_list
    from foodscan.pipeline import _split_echoed_pair

    sys.path.insert(0, str(INPUTS.parents[2] / "scripts"))
    from parity_check import PAIRS

    texts = [t for t, source in PAIRS if source == "text"]
    texts += [f.read_text(encoding="utf-8") for f in sorted(INPUTS.parents[1].glob("**/inputs/*.txt"))]
    fired = set()
    for text in texts:
        parsed = parse_ingredient_list(text, assume_list=True)
        fired.update(item for item in (parsed.items if parsed.found else []) if len(_split_echoed_pair(item)[0]) > 1)
    assert fired == {"Milk & Milk Solids Milk"}


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
def test_browser_engine_matches_python_on_these_shapes():
    """The parity corpus holds neither shape, so the JS mirror is checked here."""
    sys.path.insert(0, str(INPUTS.parents[2] / "scripts"))
    from parity_check import py_result, run_js

    texts = [(INPUTS / f"{q}.txt").read_text(encoding="utf-8") for q in ("Q07", "Q12")]
    texts += ["Milk & Milk Solids Milk", "Ingredients: Milk, Acidity Regulator [INS 339 (ii), Salt.", "Ingredients: Sugar, Seasoning [Salt, Onion"]
    texts += ["Ingredients: Milk, Stabilizer (INS 102, maltodextrin.", "Ingredients: Salt, Acidity Regulator [INS 330, Curry leaves (Colour)."]
    pairs = [(t, s) for t in texts for s in ("text", "ocr")]
    assert run_js(pairs) == [py_result(t, s) for t, s in pairs]


@pytest.mark.parametrize("text", [
    "Ingredients: Milk, Stabilizer (INS 102, maltodextrin.",                      # the merged entry's class conflict mutes it: splitting would add Group 4
    "Ingredients: Salt, Acidity Regulator [INS 330, Curry leaves (Colour).",      # splitting would drop a Group 4 the merged entry had
])
def test_no_split_when_it_would_change_the_classification(text):
    a = analyse_text(text, source="text")
    assert len([i for i in a.ingredients if "INS" in i and "," in i]) == 1         # the bracket entry stays merged
