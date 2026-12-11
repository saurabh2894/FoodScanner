"""ins-coverage-2: the next 13 INS codes from the Open Food Facts corpus scan (India-market labels, ranked by label count, none already in ins_map.csv).

The scan took the next 15 unmapped codes after ins-coverage-1 (415 and 412 stay out as before): 500, 122, 635, 133, 422, 500(i), 508, 955, 331, 414, 223, 200, 331(iii), 442, 450(i).
414 and 223 are left out on purpose: the labels split their declared class across strong and unlisted classes with no clear mode (see the PR body).
Name: from the label text where it appears, else the declared class word. Class: the class the labels declare (not research/02, not an INS reference table). Strength by the class rule.
The engine check the PR asks for: a lone unlisted code abstains; a lone strong code (an emulsifier) answers Group 4.
"""
import pytest

from foodscan.pipeline import analyse_text
from foodscan.tables import load_table

MAP = {r["ins"].lower(): r for r in load_table("ins_map.csv")}
STRONG = {"122": "colour", "635": "flavour enhancer", "133": "colour", "422": "humectant", "508": "thickener", "955": "sweetener", "442": "emulsifier"}
UNLISTED = {"500(i)": "acidity regulator", "331": "acidity regulator", "200": "preservative", "331(iii)": "acidity regulator"}
WEAK = {"500": "raising agent", "450(i)": "raising agent"}
NEW = {**STRONG, **UNLISTED, **WEAK}


def run(t):
    return analyse_text("Ingredients: " + t + ".", source="text")


def test_existing_rows_keep_their_strength():
    first = {"476": "strong", "472e": "strong", "322(i)": "strong", "330": "unlisted", "551": "unlisted", "260": "unlisted", "202": "unlisted", "300": "unlisted", "296": "unlisted",
             "407": "unlisted", "466": "unlisted", "282": "unlisted", "319": "unlisted", "440": "weak_specific", "471": "strong", "500(ii)": "weak", "503(ii)": "weak", "211": "unlisted"}
    assert {k: MAP[k]["strength"] for k in first} == first


@pytest.mark.parametrize("code", sorted(NEW))
def test_row_shape_and_provenance(code):
    r = MAP[code]
    s = r["source"]
    assert r["name"] and r["functional_class"].split(";")[0].strip() == NEW[code]
    assert r["strength"] == ("strong" if code in STRONG else "unlisted" if code in UNLISTED else "weak")
    assert "ins-coverage-2" in s and "NAMED BY THE LABELS" in s and "the class label is project-defined" in s
    assert "not by research/02 and not by an INS reference table" in s and "No Codex or other INS reference table is used" in s
    assert "Name: " in s


@pytest.mark.parametrize("code", ["414", "223", "415", "412"])
def test_unclear_class_codes_are_left_out(code):
    assert code not in MAP


# ---- the engine check: strength rule versus behaviour ----------------------------------------------------------------------------------------

@pytest.mark.parametrize("code", sorted(UNLISTED))
def test_a_lone_unlisted_code_abstains(code):
    a = run(f"Rice, INS {code}")
    assert a.group is None and "only weak or unlisted markers present" in (a.reason or "")


@pytest.mark.parametrize("code", sorted(WEAK))
def test_a_lone_weak_code_abstains(code):
    assert run(f"Rice, INS {code}").group is None


@pytest.mark.parametrize("code", sorted(STRONG))
def test_a_lone_strong_code_answers_group_4(code):
    # the same behaviour as the existing emulsifier row 471
    assert run("Rice, INS 471").group == 4
    assert run(f"Rice, INS {code}").group == 4


def test_the_lone_emulsifier_code_442_answers_group_4_and_the_lone_unlisted_331_abstains():
    assert run("Rice, INS 442").group == 4
    assert run("Rice, INS 331").group is None


def test_the_label_class_word_still_decides_beside_an_unlisted_code():
    # 331 lists emulsifying salt and emulsifier among its declared classes, so the class word is not a mismatch and still decides
    assert run("Rice, Emulsifying salt (INS 331)").group == 4
    assert run("Rice, Raising agent (INS 450(i))").group is None
