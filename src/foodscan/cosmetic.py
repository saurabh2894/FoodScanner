"""Cosmetic / personal-care label guard.

THIS IS A ROUTING GUARD, NOT A NOVA CLASSIFICATION RULE. It only decides whether a text is a food label at all. It never
assigns, changes or explains a NOVA group, and nothing here may be moved into classify.py or the marker tables.

Markers and their sources are in resources/cosmetic_markers.csv. Tiers:
  decisive   not expected on a food label: one is enough
  supporting leans cosmetic but is not proof on its own
  shared     also found on food labels (water first, parabens and dimethicone are food additives too): never enough by itself
Rule: 1 decisive, or 2 different supporting, or 1 supporting plus 1 shared. Shared markers never add up to a match.
"""
from __future__ import annotations

import re

from .tables import load_table

MESSAGE = "This looks like a cosmetic or personal-care label, not a food label. No NOVA group is given."

_NEGATED_BEFORE = re.compile(r"(?:\bno|\bfree from|\bfree of|\bwithout)\s+(?:added\s+)?$")
_NEGATED_AFTER = re.compile(r"^s?[\s-]*free\b")
_HEADING_COLON = re.compile(r"\bingredients?\s*[:\-]")
_HEADING_BARE = re.compile(r"\bingredients?\b")
_SEPARATORS = re.compile(r"[,;:.|/()\[\]{}\u2022\u00b7]")
_PERCENT = re.compile(r"\s*\d+(?:\s\d+)?\s*%")
_WATER_QUALIFIER = re.compile(r"^(?:purified|deionised|deionized|demineralised|demineralized|distilled|dm)\s+")


def _items(text: str) -> list[str]:
    # a decimal point is not a separator: "Parfum 0.5%" stays one item
    text = re.sub(r"(?<=\d)\.(?=\d)", " ", text)
    return [i for i in (_PERCENT.sub("", p).strip(" *-") for p in _SEPARATORS.split(text)) if i]


def cosmetic_markers(text: str) -> list[str]:
    """The markers that route this text away from the food pipeline; empty when it is to be read as a food label."""
    flat = " ".join(text.lower().split())
    items = _items(flat)
    heading = _HEADING_COLON.search(flat) or _HEADING_BARE.search(flat)
    listed = _items(flat[heading.end():] if heading else flat)
    first = [_WATER_QUALIFIER.sub("", i) for i in listed[:2]]
    if first[:1] == ["water"] and first[1:] == ["aqua"]:      # "Water (Aqua)"
        first = ["aqua"]
    found: dict[str, tuple[str, str]] = {}                    # key -> (tier, term)
    for row in load_table("cosmetic_markers.csv"):
        term, where = row["term"], row["where"]
        if where == "first":
            hit = first[:1] == [term]
        elif where == "item":
            hit = term in items
        else:
            hit = any(not _NEGATED_BEFORE.search(flat[:m.start()]) and not _NEGATED_AFTER.search(flat[m.end():])
                      for m in re.finditer(rf"(?<![a-z]){re.escape(term)}(?![a-z])", flat))
        if hit:
            found.setdefault(row["key"], (row["tier"], term))
    tiers = [tier for tier, _ in found.values()]
    supporting = tiers.count("supporting")
    if "decisive" in tiers or supporting >= 2 or (supporting and "shared" in tiers):
        return [term for _, term in found.values()]
    return []
