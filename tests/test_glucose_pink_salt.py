"""group2-glucose-salt: 'himalayan pink salt' is placed Group 2 as a class-instance of the salt rows (FAO 2019 Table 1 Group 2 p.11;
research/02 group 2 lists salt). 'glucose' is NOT placed: research/02 line 47 and FAO 2019 p.9 list dextrose (the commercial name of
glucose) and fructose among Group 4 markers, so a plain-sugar Group 2 reading of glucose contradicts the repo's own sources; it stays unplaced."""
import csv
from pathlib import Path

import pytest

from foodscan.pipeline import analyse_text

RES = Path(__file__).resolve().parents[1] / "src" / "foodscan" / "resources"


def run(items):
    return analyse_text(f"Ingredients: {items}.", source="text")


def rows(name):
    return [r for r in csv.DictReader((RES / name).open(encoding="utf-8", newline="")) if r["term"] == "himalayan pink salt"]


def test_row_is_single_culinary_entry_with_inference_stated():
    # UPDATED (pink-salt-provenance, follow-up): the OFF naming record is back in lexicon_odbl.csv as a same-kind row; lexicon.csv holds the placement only
    (o,) = rows("lexicon_odbl.csv")
    assert o["kind"] == "culinary"
    (r,) = rows("lexicon.csv")
    assert r["kind"] == "culinary" and r["source"].startswith("PROVISIONAL")
    for needle in ("FAO 2019", "Group 2 p.11", "research/02", "class-instance of salt", "trade or regional name", "no source read names the phrase"):
        assert needle in r["source"], needle


@pytest.mark.parametrize("name", ["Himalayan pink salt", "himalayan pink salt", "HIMALAYAN PINK SALT"])
def test_single_item_answers_group_2(name):
    a = run(name)
    assert a.answered and a.group == 2


def test_with_a_group_1_food_is_group_3_like_salt():
    assert run("Rice, Himalayan pink salt").group == run("Rice, salt").group == 3


@pytest.mark.parametrize("other", ["salt", "sugar", "rock salt"])
def test_two_culinary_items_still_abstain(other):
    a = run(f"Himalayan pink salt, {other}")
    assert not a.answered and a.group is None


FAMILY = ["himalayan pink salt", "himalayan salt", "pink himalayan salt"]


def family_rows():
    out = {}
    for name in ("lexicon.csv", "lexicon_odbl.csv"):
        for r in csv.DictReader((RES / name).open(encoding="utf-8", newline="")):
            if r["term"] in FAMILY:
                out.setdefault(r["term"], []).append((name, r))
    return out


# pink-salt-provenance: the whole himalayan-salt family is one placement with one evidence base. The MIT file lexicon.csv holds the placement and
# carries NO Open Food Facts text; the OFF naming record lives only in lexicon_odbl.csv, in a same-kind row (the ODbL file is read after
# lexicon.csv and a row of another kind would override the placement).
def test_family_placement_in_lexicon_csv_has_no_off_text():
    fr = family_rows()
    assert sorted(fr) == sorted(FAMILY)
    for t, entries in fr.items():
        by_file = {n: r for n, r in entries}
        assert set(by_file) == {"lexicon.csv", "lexicon_odbl.csv"}, t
        r = by_file["lexicon.csv"]
        assert r["kind"] == "culinary" and r["source"].startswith("PROVISIONAL")
        for needle in ("FAO 2019", "Group 2 p.11", "research/02", "class-instance of salt", "trade or regional name", f"no source read names the phrase '{t}' itself"):
            assert needle in r["source"], (t, needle)
        for banned in ("open food facts", "odbl", "off-derived", "openfoodfacts", "taxonomy"):
            assert banned not in r["source"].lower(), (t, banned)


def test_family_off_naming_record_lives_only_in_the_odbl_file():
    for t, entries in family_rows().items():
        r = dict(entries)["lexicon_odbl.csv"]
        assert r["kind"] == dict(entries)["lexicon.csv"]["kind"] == "culinary", t   # same kind: no shadowing of the placement
        for needle in ("OFF-derived naming record", "identity only, never placement", "Open Food Facts ingredients taxonomy", "ODbL 1.0",
                       "taxonomies/ingredients.txt", "read live 2026-12-05", "see NOTICE"):
            assert needle in r["source"], (t, needle)


@pytest.mark.parametrize("name", ["Himalayan salt", "Pink himalayan salt", "Pink Himalayan Salt"])
def test_sibling_names_answer_group_2(name):
    a = run(name)
    assert a.answered and a.group == 2


@pytest.mark.parametrize("name", ["Himalayan salt", "Pink himalayan salt"])
def test_sibling_names_behave_like_the_other_culinary_rows(name):
    assert run(f"Rice, {name}").group == 3
    for other in ("salt", "sugar", "himalayan pink salt"):
        a = run(f"{name}, {other}")
        assert not a.answered and a.group is None


def test_pink_salt_alone_stays_unrecognised():
    # "pink salt" can be a curing salt; it is not part of the family and has no row
    assert run("Pink salt").group is None


@pytest.mark.parametrize("items", ["Glucose", "Rice, glucose", "Glucose, salt"])
def test_glucose_stays_unplaced_and_abstains(items):
    a = run(items)
    assert not a.answered and a.group is None


def test_glucose_row_unchanged_unplaced():
    (r,) = [x for x in csv.DictReader((RES / "lexicon.csv").open(encoding="utf-8", newline="")) if x["term"] == "glucose"]
    assert r["kind"] == "unplaced" and "abstention reason" in r["source"]
