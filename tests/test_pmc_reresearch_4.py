"""pmc-reresearch-4 (owner-approved 2026-11-21, merged): approved rows/synonyms/markers are shipped; PARK (cocoa powder lifted 2026-11-24 by cocoa-powder-24 once its parked condition mechanism shipped; dry fruits stay parked) and CONFLICT terms are not. SYNTHETIC checks."""
from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEC = json.loads((ROOT / "data" / "ingest" / "pmc_decisions_4.json").read_text(encoding="utf-8"))["decisions"]
RES = ROOT / "src" / "foodscan" / "resources"


KIND = {r["term"]: r["kind"] for r in csv.DictReader((RES / "lexicon.csv").open(encoding="utf-8-sig", newline=""))}  # UPDATED (2026-12-22): kind lets a parked term be recognised by name only


def _col(name, col="term"):
    return {r[col] for r in csv.DictReader((RES / name).open(encoding="utf-8-sig", newline=""))}


def test_synthetic_every_decision_has_a_known_disposition_and_a_reason_when_not_staged():
    for d in DEC:
        assert d["disposition"] in {"ACCEPT_ROW", "ACCEPT_SYNONYM", "HELD", "CONFLICT", "PARK"}
        if d["disposition"] in {"PARK", "CONFLICT", "HELD"}:
            assert d.get("reason")


def test_synthetic_approved_terms_are_shipped_and_parked_or_conflicted_terms_are_not():
    lex, mk, syn = _col("lexicon.csv"), _col("markers.csv"), _col("synonyms.csv", "from")
    for d in DEC:
        t, k = d["term"], d["disposition"]
        if t == "yeast":
            # UPDATED (Dec 3 engine/c1, main's relayed instruction): yeast re-added as a culture row from the open FDC SR 175043 name; the earlier PMC-only support stays absent.
            assert t in lex
            continue
        if t in ("natural vinegar", "baking powder", "baking soda"):
            assert t not in lex      # UPDATED (pr3, user decision 2026-12-03): removed, no open source
            continue
        if t == "carbonated water":
            # named-water-23 exact primary support supersedes no-source finding only.
            from foodscan.pipeline import analyse_text
            assert t in lex and t not in syn and t not in mk
            assert analyse_text("Ingredients: Carbonated Water.", source="text").group == 1
            assert not analyse_text("Ingredients: Carbonated Water (Sugar).", source="text").answered
            continue
        if t == "cocoa powder":
            # cocoa-powder-24 (2026-11-24): footnote 5 verified live on the rendered PMC page and the park record's
            # item-level bracket condition implemented (cocoa_powder_residual in classify.py), so the row shipped.
            from foodscan.pipeline import analyse_text
            assert t in lex and t not in syn and t not in mk
            assert analyse_text("Ingredients: Cocoa Powder.", source="text").group == 2
            assert not analyse_text("Ingredients: Cocoa Powder (Sugar).", source="text").answered
            continue
        if k == "ACCEPT_ROW":
            assert t in lex, t
        elif k == "ACCEPT_SYNONYM":
            assert t in syn, t
        elif t in ("glucose syrup", "liquid glucose", "malt extract", "cereal extract"):  # UPDATED (2026-12-22): cereal extract shipped in derived-markers-3
            assert t in mk and t not in lex and t not in syn, t  # fardet-markers-24: shipped as markers on a second admissible source
        else:
            # UPDATED (2026-12-22, stale pin): a PARK term may later be added as a recognition-only ('unplaced') entry by name (PR #49 named cocoa solids); no group effect, so the decision stays parked
            assert (t not in lex or KIND.get(t) == "unplaced") and t not in syn and t not in mk, t


def test_synthetic_the_three_withdrawn_marker_proposals_are_held_with_the_exact_gap_and_are_not_markers():
    held = {d["term"]: d for d in DEC if d["disposition"] == "HELD"}
    assert set(held) == {"glucose syrup", "liquid glucose", "texturized soy protein"}
    assert "product-level coding alone insufficient" in held["glucose syrup"]["reason"] and "product-level coding alone insufficient" in held["liquid glucose"]["reason"]
    assert "class membership not established for the texturized form" in held["texturized soy protein"]["reason"]
    mk = _col("markers.csv")
    # fardet-markers-24: glucose syrup and liquid glucose now ship as markers on a second admissible source (Fardet and Rock 2020, CC BY 4.0); the historical record stays as written.
    assert not (set(held) & mk - {"glucose syrup", "liquid glucose"})
    assert {"glucose syrup", "liquid glucose"} <= mk


def test_synthetic_the_conflict_is_flagged_not_parked():
    c = [d for d in DEC if d["disposition"] == "CONFLICT"]
    assert [d["term"] for d in c] == ["defatted soya"] and "PMC10127522" in c[0]["reason"]
