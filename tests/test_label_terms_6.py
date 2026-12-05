"""Batch label-terms-m2: 8 Wikidata rows (CC0) and 1 Open Food Facts row (ODbL), all kind unplaced. SYNTHETIC cases."""
from __future__ import annotations

import csv
from pathlib import Path

import pytest

from foodscan.pipeline import analyse_text

RES = Path(__file__).resolve().parents[1] / "src" / "foodscan" / "resources"
WD = ["soya", "peanut protein", "coconut milk powder", "arginine", "choline hydrogen tartrate", "citral", "palmitic acid", "l-carnitine"]
OFF = ["calcium caseinate"]


@pytest.mark.parametrize("term", WD + OFF)
def test_synthetic_a_listed_term_is_recognised_by_name_and_abstains(term):
    a = analyse_text(f"Ingredients: rice, {term}.", source="text")
    assert a.group is None and term in " ".join(a.unplaced).lower() and not a.unassessed


def test_every_m2_row_is_unplaced_and_names_its_open_source():
    main = {r["term"]: r for r in csv.DictReader((RES / "lexicon.csv").open(encoding="utf-8", newline=""))}
    odbl = {r["term"]: r for r in csv.DictReader((RES / "lexicon_odbl.csv").open(encoding="utf-8", newline=""))}
    assert all(main[t]["kind"] == "unplaced" and "Wikidata" in main[t]["source"] and "CC0" in main[t]["source"] for t in WD)
    assert all(odbl[t]["kind"] == "unplaced" and "ODbL 1.0" in odbl[t]["source"] for t in OFF)
    assert len(odbl) == 112
