"""Python and the JS port must agree on whether the text before a colon opens a section (parser._label_info / foodscan.js labelInfo).
These are parity checks only: they do not assert which group or which items are right. Skipped without node."""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import parity_check  # noqa: E402

REPORTED = "Ingredients: Dried Moong Dal: Roasted, Salt."


def test_reported_input_is_in_the_parity_corpus():
    assert (REPORTED, "text") in parity_check.PAIRS


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
@pytest.mark.parametrize("source", ["text", "ocr"])
@pytest.mark.parametrize("text", [
    REPORTED,
    "Ingredients: Moong Dals: Roasted, Salt.",          # plural of an exact term
    "Ingredients: Dried Corn Syrup: Salt.",             # descriptor before a marker term
    "Ingredients: Rice. Dried Moong Dal: Roasted, Salt.",
])
def test_colon_label_decision_matches_python(text, source):
    assert parity_check.run_js([(text, source)])[0] == parity_check.py_result(text, source)
