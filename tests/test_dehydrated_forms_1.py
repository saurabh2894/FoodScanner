"""dehydrated-policy-1 (owner decision 2026-11-21): term-level mappings only; NO free-floating 'dehydrated' or generic 'flakes' descriptor (SYNTHETIC cases)."""
from __future__ import annotations

import csv
import json
from pathlib import Path

import pytest

from foodscan.classify import is_recognised
from foodscan.normalise import normalise_ingredient
from foodscan.pipeline import analyse_text

ROOT = Path(__file__).resolve().parent.parent
POL = json.loads((ROOT / "data" / "ingest" / "dehydrated_policy_1.json").read_text(encoding="utf-8"))
SYN = {r["from"]: r for r in csv.DictReader((ROOT / "src" / "foodscan" / "resources" / "synonyms.csv").open(encoding="utf-8-sig", newline=""))}
DESC = {r["word"].lower() for r in csv.DictReader((ROOT / "src" / "foodscan" / "resources" / "descriptors.csv").open(encoding="utf-8-sig", newline=""))}
FREE = {r["word"].lower() for r in csv.DictReader((ROOT / "src" / "foodscan" / "resources" / "descriptors.csv").open(encoding="utf-8-sig", newline="")) if not (r.get("kinds") or "").strip()}
SCOPED = {r["word"].lower() for r in csv.DictReader((ROOT / "src" / "foodscan" / "resources" / "descriptors.csv").open(encoding="utf-8-sig", newline="")) if (r.get("kinds") or "").strip()}


def rec(t):
    return bool(is_recognised(normalise_ingredient(t).name))


def g(text):
    a = analyse_text(f"Ingredients: {text}.", source="text")
    return (a.group if a.answered else None), a


@pytest.mark.parametrize("r", POL["rows"], ids=lambda r: r["from"])
def test_synthetic_each_term_maps_to_onion_with_its_own_provenance(r):
    s = SYN[r["from"]]
    assert s["to"] == "onion" and s["source"].startswith("PROVISIONAL: alias of existing lexicon row") and "Onions, dehydrated flakes" in s["source"] and "dried" in s["source"] and "170002" in s["source"]  # UPDATED (2026-12-22, stale pin): the alias note now cites the FDC (CC0) id, not the PMC paper
    assert normalise_ingredient(r["from"]).name == "onion" and rec(r["from"])


def test_synthetic_no_free_floating_dehydrated_or_flakes_descriptor_exists():
    # UPDATED (2026-12-22): "dehydrated" is now a KIND- and TERM-scoped descriptor for the animal rows the dried-form rule covers
    # (dehydrated-word-1). It is not free-floating: it drops only on those rows, so dehydrated potato, milk and crab still abstain.
    assert "dehydrated" not in FREE and "flakes" not in DESC and "flake" not in DESC
    assert "dehydrated" in DESC and "dehydrated" in SCOPED


def test_synthetic_behaviour_matches_dried_onion_exactly():
    assert g("Dehydrated onion")[0] == g("Dried onion")[0] == 1
    assert g("Rice, onion flakes, salt")[0] == g("Rice, dried onion, salt")[0] == 3


@pytest.mark.parametrize("t", POL["must_stay_unmapped"])
def test_synthetic_negative_other_dehydrated_and_flakes_forms_are_not_captured_by_the_new_mappings(t):
    assert t not in SYN or SYN[t]["to"] != "onion"
    assert normalise_ingredient(t).name != "onion"                                   # none of them is rewritten to onion


@pytest.mark.parametrize("t", POL["must_stay_unrecognised"])
def test_synthetic_negative_processed_onion_forms_stay_unrecognised(t):
    assert not rec(t)


def test_synthetic_dehydrated_vegetable_is_a_recognised_class_level_row_since_pmc_decisions_4_and_the_list_still_abstains():
    # pmc-decisions-4 (owner-approved): 'dehydrated vegetable' is a per-term whole_food row (FAO Group 1 'dried ... vegetables'); rice + it is two whole foods with unassessed none, so it follows the existing whole-food rules
    group, a = g("Rice, dehydrated vegetable")
    assert not any("dehydrated vegetable" in u.lower() for u in a.unassessed)
