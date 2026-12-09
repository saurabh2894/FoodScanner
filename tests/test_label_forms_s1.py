"""label-forms-s1 (2026-12-09).

One plain physical form of an already-placed food is now the same food for placement:
  'rice grits' -> rice (coarsely ground rice; the grain, no added substance)
'Rice grits' was among the most frequent unassessed food terms in the 7,544-label India corpus
(27 labels) and those labels abstained on that single term alone. The synonym points at the row
that already carries its source, so no new placement is asserted.

'Mango pulp' was measured in the same pass (21 labels) and is NOT aliased here: a per-fruit alias
would make one fruit's pulp answer while the other plain-fruit rows stay unresolved, which
tests/test_tamarind_24.py guards against. A general '<fruit> pulp' rule is the correct fix and is
left for its own batch.
"""
from __future__ import annotations

import csv
from pathlib import Path

from foodscan.normalise import normalise_ingredient
from foodscan.pipeline import analyse_text

ROOT = Path(__file__).resolve().parent.parent


def run(t):
    return analyse_text(f"Ingredients: {t}.", source="text")


def test_synthetic_the_form_normalises_to_its_food_and_is_idempotent():
    assert normalise_ingredient("rice grits").name == "rice"
    assert normalise_ingredient("rice").name == "rice"


def test_synthetic_the_synonym_row_carries_its_reason():
    rows = {r["from"]: r for r in csv.DictReader((ROOT / "src" / "foodscan" / "resources" / "synonyms.csv").open(encoding="utf-8-sig", newline=""))}
    assert "rice grits" in rows and "label-forms-s1" in rows["rice grits"]["source"]


def test_synthetic_the_form_answers_as_the_food_it_is():
    assert run("Rice grits").group == 1                      # plain grain, nothing added
    assert run("Rice grits, salt").group == 3                 # Group 1 food with salt added
    a = run("Rice grits")
    assert a.answered and "not in the local vocabulary" not in (a.reason or "")


def test_synthetic_the_mango_pulp_case_is_still_open():
    # documented boundary of this batch: no per-fruit pulp alias
    assert not normalise_ingredient("mango pulp").name == "mango"
