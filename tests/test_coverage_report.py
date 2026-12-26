"""scripts/coverage_report.py: the coverage numbers are reproducible from a labels file inside the repo. SYNTHETIC sample (tests/fixtures/coverage_sample_labels.json).
Hand-checked: rice+salt (2 items, Group 3), beans (1, Group 1), water+fructose+unknown gum (3 items, strong marker, Group 4), rice+unknown gum+unknown paste
(3 items, abstains), and a text with no list (0 items). The script uses no network and edits nothing."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "coverage_report.py"
SAMPLE = ROOT / "tests" / "fixtures" / "coverage_sample_labels.json"


def run(path):
    return subprocess.run([sys.executable, str(SCRIPT), str(path)], capture_output=True, text=True)


def test_synthetic_the_script_prints_the_coverage_shape_and_numbers_for_the_sample():
    r = run(SAMPLE)
    assert r.returncode == 0 and r.stderr == ""
    lines = r.stdout.splitlines()
    assert lines[:6] == ["labels: 5", "items: 9", "not_assessed: 3", "recognition_pct: 66.7", "labels_with_group: 3", "top_unrecognised (20):"]
    assert lines[6:] == ["2\tzzqx gum", "1\tqwv paste"]                      # distinct labels per string, most frequent first


def test_synthetic_a_file_that_is_not_a_list_of_label_rows_exits_one(tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps({"code": "x"}), encoding="utf-8")
    r = run(bad)
    assert r.returncode == 1 and r.stdout == "" and "error:" in r.stderr


def test_the_engine_group_name_note_is_not_listed_as_an_unrecognised_ingredient(tmp_path):
    # "Filling (...)" is a group head: the engine expands it and notes it in Analysis.unassessed in its own words. That note is
    # not label text, so the report must not name it as a word the vocabulary is missing (the contents are counted as items).
    labels = tmp_path / "labels.json"
    labels.write_text(json.dumps([{"code": "G1", "name": "Group head", "text": "Ingredients: Filling (sugar, wheat flour, palm oil), salt."}]), encoding="utf-8")
    r = run(labels)
    assert r.returncode == 0
    assert "group name; its contents were assessed separately" not in r.stdout
