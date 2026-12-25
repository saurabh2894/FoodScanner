"""The page shows unplaced items in their own section, apart from "Not assessed", and assigns no level (skipped without node, playwright or a built web_preview/dist)."""
from __future__ import annotations

import json
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "web_preview" / "dist"


@pytest.mark.skipif(shutil.which("node") is None or not (DIST / "index.html").exists(), reason="needs node and a built web_preview/dist")
def test_unplaced_items_render_distinctly_and_no_level_is_assigned():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    srv = subprocess.Popen([sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1"], cwd=DIST, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        time.sleep(1.0)
        r = subprocess.run(["node", str(ROOT / "tests" / "js" / "unplaced_render_smoke.js"), f"http://127.0.0.1:{port}"], capture_output=True, text=True, timeout=90)
        if r.returncode and "Cannot find module 'playwright'" in r.stderr:
            pytest.skip("playwright is not installed")
        assert r.returncode == 0, r.stderr
        out = json.loads(r.stdout)
        secs = out["secs"]
        # UPDATED (ux): section headings renamed to plain words.
        # UPDATED (vitamin-neutral): "vitamins" and "minerals" are neutral rows by owner decision, so only the unplaced name is left in this section;
        # the two must still be shown as extracted ingredients, and must not appear as unknown words.
        assert [x.lower() for x in secs["Names we know but could not place"]] == ["sprouted ragi"]
        assert [x.lower() for x in secs["Extracted ingredients"]] == ["rice", "salt", "vitamins", "minerals", "sprouted ragi", "zorbium"]
        # UPDATED (review-ui-3): an item the explanation list already covers is not listed a second time, so the unknown word is told apart there
        unknown = [x for x in secs["Why no group is assigned"] if x.startswith("Zorbium")]
        assert len(unknown) == 1 and "We do not know this word yet" in unknown[0]                  # unknown word, with its own reason
        assert [x for x in secs["Why no group is assigned"] if x.startswith("Sprouted Ragi") and "We know the name" in x]
        assert "Items we could not judge" not in secs
        assert "No level assigned" in (out["scale"] or "")                              # never presented as a classification
    finally:
        srv.terminate()
