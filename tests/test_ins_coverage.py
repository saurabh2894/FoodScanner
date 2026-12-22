"""ins-coverage-1: 13 INS codes from the Open Food Facts corpus scan (India-market labels, ranked by label count, none already in ins_map.csv) are mapped.
Name: from the label text. Class: the class the labels declare for the code (not research/02, not an INS reference table). Strength by the existing rule: a class 2 cosmetic class
(emulsifier here) is strong; preservative, acidity regulator, antioxidant, anticaking agent and stabiliser are unlisted (never decide a group), as the existing 211 and 452(i) rows.
INS 415 and 412 are left out on purpose: the labels declare them as stabiliser (unlisted), thickener (strong) and emulsifier-and-stabiliser in comparable numbers, so the class is not clear (see the PR body)."""
import pytest

from foodscan.normalise import normalise_ingredient
from foodscan.pipeline import analyse_text
from foodscan.tables import load_table

MAP = {r["ins"].lower(): r for r in load_table("ins_map.csv")}
STRONG = {"476": "emulsifier", "472e": "emulsifier", "322(i)": "emulsifier"}
UNLISTED = {"330": "acidity regulator", "551": "anticaking agent", "260": "acidity regulator", "202": "preservative", "300": "antioxidant", "296": "acidity regulator",
            "407": "stabiliser", "466": "stabiliser", "282": "preservative", "319": "antioxidant"}


def run(t):
    return analyse_text("Ingredients: " + t + ".", source="text")


def test_the_original_fourteen_rows_are_unchanged_in_strength():
    expect = {"440": "weak_specific", "471": "strong", "500(ii)": "weak", "503(ii)": "weak", "171": "strong", "211": "unlisted", "627": "strong", "631": "strong",
              "102": "strong", "110": "strong", "150d": "strong", "950": "strong", "322": "strong", "452(i)": "unlisted"}
    assert {k: MAP[k]["strength"] for k in expect} == expect


@pytest.mark.parametrize("code", sorted(STRONG) + sorted(UNLISTED))
def test_row_shape_name_from_labels_class_named_by_labels(code):
    r = MAP[code]
    s = r["source"]
    assert r["name"] and r["functional_class"].split(";")[0].strip() == {**STRONG, **UNLISTED}[code]
    assert r["strength"] == ("strong" if code in STRONG else "unlisted")
    assert "ins-coverage-1" in s and "Name: taken from the label text" in s and "NAMED BY THE LABELS" in s
    assert "No Codex or other INS reference table is used" in s


@pytest.mark.parametrize("code", ["415", "412"])
def test_unclear_class_codes_are_left_out(code):
    assert code not in MAP


@pytest.mark.parametrize("code", sorted(STRONG))
def test_mapped_strong_code_answers_group_4_the_way_471_does(code):
    assert run("Rice, INS 471").group == 4
    a = run(f"Rice, INS {code}")
    assert a.answered and a.group == 4
    assert any(code in d.detail for d in a.drivers)


@pytest.mark.parametrize("code", sorted(UNLISTED))
def test_mapped_unlisted_code_does_not_decide_a_group(code):
    a = run(f"Rice, INS {code}")
    assert not a.answered and a.group is None and f"INS {code} ({MAP[code]['name']})" in a.reason


def test_unmapped_code_still_parses_without_crashing():
    # UPDATED (2026-12-22, ins-name-display-1): a code that ins_names.csv recognises is named in the reason, so 415 and 412 read
    # as their substance instead of "not in local mapping". The group is unchanged: both still abstain, and their strength stays unlisted.
    for t in ("Rice, INS 9999", "Rice, E999"):
        a = run(t)
        assert not a.answered and "not in local mapping" in a.reason
    for code, name in (("415", "Xanthan Gum"), ("412", "Guar Gum")):
        a = run(f"Rice, INS {code}")
        assert not a.answered and f"INS {code} ({name})" in a.reason and "not in local mapping" not in a.reason
    assert [u.code for u in normalise_ingredient("Emulsifier (INS 9999)").ins] == ["9999"]


def test_declared_class_that_the_labels_also_use_is_not_a_mismatch():
    (u,) = normalise_ingredient("Thickener (INS 466)").ins
    assert not u.class_conflict and run("Rice, Thickener (INS 466)").group == 4          # the class word is a strong marker and the code lists thickener
    (u,) = normalise_ingredient("Colour (INS 330)").ins
    assert u.class_conflict                                                                # a declared class the labels never use for this code is still flagged
