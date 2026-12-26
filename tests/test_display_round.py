"""Browser coverage for the display-only changes in web_preview/template.html."""
from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "web_preview" / "dist"
RUNNER = ROOT / "tests" / "js" / "display_round.js"


def _browser_test(mode: str) -> None:
    if shutil.which("node") is None or not (DIST / "index.html").exists():
        pytest.skip("needs node and a built web_preview/dist (python scripts/build_web_preview.py)")
    result = subprocess.run(
        ["node", str(RUNNER), mode],
        capture_output=True,
        text=True,
        timeout=45,
        env=os.environ.copy(),
    )
    if result.returncode and "Cannot find module 'playwright'" in result.stderr:
        pytest.skip("playwright is not installed")
    assert result.returncode == 0, result.stderr


def test_footer_credit_and_example_labels_on_input_and_result_screens():
    _browser_test("footer-and-examples")


def test_no_group_recent_scan_shows_analysis_reason():
    _browser_test("recent-reason")


def test_recent_scan_reanalyses_the_whole_label_it_shows_a_group_for():
    _browser_test("recent-long-label")
