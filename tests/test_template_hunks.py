"""template-hunk-guard-1: the photo pane's behaviour hunks must survive every later template edit.

A template edit made from a stale copy silently reverted two of them on 2026-12-24 (review-ui-9 removed
photo-keeps-paste-1 and photo-total-cap-1 without anyone noticing). Each marker below names the behaviour it
protects, so a removal fails here by name instead of disappearing into a merge.
"""
from __future__ import annotations

from pathlib import Path

import pytest

TEMPLATE = (Path(__file__).resolve().parent.parent / "web_preview" / "template.html").read_text(encoding="utf-8")

# (marker, the behaviour that breaks if the marker is gone)
HUNKS = [
    ("photo-keeps-paste-1", "a photo read keeps pasted text and offers 'Use the text we read'"),
    ("keptPaste = retake === null", "the decision to keep the paste field as it was"),
    ("Use the text we read", "the button that lets a person accept the read text"),
    ("photo-total-cap-1", "a read that never finishes ends instead of ticking forever"),
    ("var READ_CAP_MS = 150000", "the ceiling value itself"),
    ("Date.now() - t0 > READ_CAP_MS", "the check that ends a hung read"),
]


@pytest.mark.parametrize("marker,behaviour", HUNKS)
def test_photo_pane_hunk_is_still_present(marker, behaviour):
    assert marker in TEMPLATE, f"'{marker}' is gone from web_preview/template.html: {behaviour}"
