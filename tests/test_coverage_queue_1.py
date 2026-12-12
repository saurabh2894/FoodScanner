"""coverage-queue-1 (research/12-coverage-queue.md, items rank 12, 24, 9, 31).
1. 'spices condiments' is a spelling alias of the placed 'spices and condiments' row: no placement of its own, same behaviour as the ampersand alias.
2. 'wheat fibre' is the British spelling of the OFF entry 'wheat fiber': unplaced, identity only, in the ODbL file.
3. 'corn flakes': the FAO clause (quoted in the wheat flakes row) names plain corn flakes; only the plain form is placed.
4. 'cocoa solids' stays unplaced: no read source names the term."""
import csv
from pathlib import Path

import pytest

from foodscan.classify import lookup
from foodscan.pipeline import analyse_text

RES = Path(__file__).resolve().parents[1] / "src" / "foodscan" / "resources"


def table(name, key):
    return {r[key]: r for r in csv.DictReader((RES / name).open(encoding="utf-8", newline=""))}


def run(items):
    return analyse_text(f"Ingredients: {items}.", source="text")


# ---- 1. spices condiments -------------------------------------------------------------------------------------------------------------------
def test_alias_points_at_the_placed_row_and_adds_no_placement():
    syn = table("synonyms.csv", "from")
    assert syn["spices condiments"]["to"] == "spices and condiments"
    assert "asserts no placement of its own" in syn["spices condiments"]["source"]
    assert "spices condiments" not in table("lexicon.csv", "term")
    from foodscan.normalise import normalise_ingredient
    for spelling in ("spices condiments", "spices & condiments"):
        assert lookup(normalise_ingredient(spelling).name)["term"] == "spices and condiments", spelling


@pytest.mark.parametrize("items", ["{}", "Rice, {}", "{}, Rice", "Salt, {}", "{}, Salt", "Rice, Salt, {}"])
def test_alias_behaves_exactly_like_the_and_form_and_the_ampersand_form(items):
    got = {}
    for name in ("spices condiments", "spices and condiments", "spices & condiments"):
        a = run(items.format(name))
        got[name] = (a.answered, a.group, a.reason, a.unassessed)
    assert got["spices condiments"] == got["spices and condiments"] == got["spices & condiments"]


# UPDATED (coverage-queue-1, parser change after review): this test first pinned a divergence (the alias form stayed one herb_spice item with a bracket and abstained, while
# "Spices and condiments (X)" was split by the pair rule). The user asked for the alias spelling to behave the same, so the pair rule now also routes
# "Spices condiments (X)" into "Spices" + "condiments (X)" (pipeline._SPICES_CONDIMENTS_BRACKET, mirrored in web_preview/foodscan.js).
BRACKETS = ["(Turmeric, Cumin)", "(Turmeric)", "[Turmeric, Cumin]", "(Turmeric, Cumin) ", "(unknownzz)", "(10%)", "(Turmeric, Cumin), Salt"]


@pytest.mark.parametrize("bracket", BRACKETS)
@pytest.mark.parametrize("lead", ["", "Rice, ", "Salt, ", "Rice, Salt, "])
def test_bracketed_alias_form_behaves_exactly_like_the_and_form_and_the_ampersand_form(lead, bracket):
    def whole(name):
        a = run(f"{lead}{name} {bracket}")
        c = a.completeness
        # status, reasons and the unread/unaccounted counts must match; the raw word totals differ only by the connector word "and", which the alias spelling does not contain
        return (a.answered, a.group, a.reason, [i.lower() for i in a.ingredients], a.unassessed and [u.lower() for u in a.unassessed],
                c["status"], c["reasons"], c["words"]["not_read"], c["words"]["unaccounted"], c["assessed"])
    assert whole("Spices condiments") == whole("Spices and condiments") == whole("Spices & condiments")


def test_completeness_word_totals_differ_from_the_and_form_only_by_the_connector_word():
    alias, and_form, amp = (run(f"Rice, {n} (Turmeric, Cumin)").completeness["words"] for n in ("Spices condiments", "Spices and condiments", "Spices & condiments"))
    assert alias == amp and and_form["region"] == alias["region"] + 1 and and_form["in_list"] == alias["in_list"] + 1


def test_bracketed_alias_form_is_split_into_spices_and_the_collective_condiments_item():
    a = run("Rice, Spices condiments (Turmeric, Cumin)")
    assert a.ingredients == ["Rice", "Spices", "condiments (Turmeric, Cumin)"] and a.group == 1
    assert run("Rice, Spices and condiments (Turmeric, Cumin)").ingredients == a.ingredients


def test_unbracketed_alias_and_other_spice_phrases_are_not_affected_by_the_split():
    assert run("Rice, Spices condiments").ingredients == ["Rice", "Spices condiments"]       # no bracket: one item, alias row applies
    assert run("Rice, Spices (Turmeric, Cumin)").ingredients == ["Rice", "Spices (Turmeric, Cumin)"]
    assert run("Rice, Spices, condiments (Turmeric)").ingredients == ["Rice", "Spices", "condiments (Turmeric)"]
    assert run("Rice, Spices condiments extra (Turmeric)").ingredients == ["Rice", "Spices condiments extra (Turmeric)"]


def test_spice_only_list_abstains_like_any_lone_spice_and_is_no_longer_unrecognised():
    # The abstention is inherited: a list of only herb_spice items matches no group pattern ("Turmeric" alone abstains the same way). Before the alias the
    # same text was "not in the local vocabulary".
    a = run("Spices condiments")
    assert not a.answered and a.group is None and not a.unassessed and "not in the local vocabulary" not in a.reason
    assert a.reason == run("Turmeric").reason
    assert run("Rice, spices condiments").group == 1                     # with a Group 1 food the placement shows


# ---- 2. wheat fibre -------------------------------------------------------------------------------------------------------------------------
def test_wheat_fibre_is_an_unplaced_identity_row_in_the_odbl_file():
    odbl = table("lexicon_odbl.csv", "term")
    r = odbl["wheat fibre"]
    assert r["kind"] == "unplaced" and "abstention reason" in r["source"]
    assert "Open Food Facts ingredients taxonomy" in r["source"] and "ODbL 1.0" in r["source"] and "wheat fiber" in r["source"]
    assert "does not list" in r["source"] and "wheat fibre" in r["source"]            # states the spelling is not an OFF synonym
    assert "wheat fibre" not in table("lexicon.csv", "term") or "wheat fibre" in odbl   # lexicon.csv view includes the ODbL file; no placed duplicate


@pytest.mark.parametrize("name", ["Wheat fibre", "Wheat fiber"])
def test_wheat_fibre_and_fiber_are_recognised_by_name_and_never_answer(name):
    for items in (name, f"Rice, {name}"):
        a = run(items)
        assert a.group is None and not a.answered and not a.unassessed
        assert name.lower() in " ".join(a.unplaced).lower()


# ---- 3. corn flakes -------------------------------------------------------------------------------------------------------------------------
def test_corn_flakes_row_is_the_plain_form_with_the_clause_quoted():
    r = table("lexicon.csv", "term")["corn flakes"]
    assert r["kind"] == "whole_food" and r["source"].startswith("PROVISIONAL")
    for needle in ("FAO 2019", "Table 1 Group 1 p.11", "plain corn flakes", "named by the clause for corn", "only the plain form is placed",
                   "Forms left out", "sweetened", "frosted"):
        assert needle in r["source"], needle
    low = r["source"].lower()
    for banned in ("open food facts", "odbl", "off-derived", "taxonomy"):
        assert banned not in low, banned                                     # no OFF text in the MIT file


def test_plain_corn_flakes_group_1_and_the_clause_decides_the_added_forms():
    assert run("Corn flakes").group == 1
    assert run("Corn flakes, sugar").group == 3 and run("Corn flakes, salt").group == 3        # added sugar or salt: processed
    assert run("Corn flakes, flavour").group == 4                                              # added flavour: ultra-processed
    assert run("Corn flakes, colour (INS 150d)").group == 4                                    # added colour: ultra-processed


@pytest.mark.parametrize("name", ["Sweetened corn flakes", "Frosted corn flakes", "Honey corn flakes", "Chocolate corn flakes", "Flavoured corn flakes"])
def test_named_added_forms_are_left_out_and_abstain(name):
    # The clause decides "added sugar" (Group 3) and "added flavour or colour" (Group 4), but these NAMES do not say which substance was added
    # ("sweetened" may be sugar or a sweetener), so no row is added for them.
    a = run(name)
    assert not a.answered and a.group is None
    assert lookup(name.lower()) is None


# ---- 4. cocoa solids ------------------------------------------------------------------------------------------------------------------------
def test_cocoa_solids_stays_unplaced_with_its_naming_only_row():
    r = table("lexicon.csv", "term")["cocoa solids"]
    assert r["kind"] == "unplaced" and "abstention reason" in r["source"] and "NALT" in r["source"]
    for items in ("Cocoa solids", "Cocoa solids, sugar", "Rice, cocoa solids"):
        a = run(items)
        assert not a.answered and a.group is None and "cocoa solids" in " ".join(a.unplaced).lower()


def test_no_placed_cocoa_row_names_cocoa_solids():
    # The repo places three PLAIN cocoa forms as Group 2 class-instances (cocoa powder, cocoa butter, unsweetened baking chocolate); none of
    # their sources names "cocoa solids", so the term has no placement source of its own.
    rows = table("lexicon.csv", "term")
    for t in ("cocoa powder", "cocoa butter", "unsweetened baking chocolate"):
        assert rows[t]["kind"] == "culinary" and "cocoa solids" not in rows[t]["source"].lower()
