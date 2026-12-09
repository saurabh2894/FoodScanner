"""Loaders for the small CSV tables in resources/. Every row must carry a source."""
from __future__ import annotations

import csv
import io
from functools import lru_cache
from importlib import resources


@lru_cache(maxsize=None)
def load_table(name: str) -> tuple[dict[str, str], ...]:
    text = resources.files("foodscan.resources").joinpath(name).read_text(encoding="utf-8")
    rows = list(csv.DictReader(io.StringIO(text)))
    if name == "lexicon.csv":
        # lexicon_odbl.csv holds the Open Food Facts derived rows (ODbL 1.0, share-alike); kept in its own file, read as part of the lexicon.
        rows += list(csv.DictReader(io.StringIO(resources.files("foodscan.resources").joinpath("lexicon_odbl.csv").read_text(encoding="utf-8"))))
    for r in rows:
        source_field = "source_url" if name == "ins_family_pairs.csv" else "source"
        if not (r.get(source_field) or "").strip():
            raise ValueError(f"{name}: row without a source: {r}")
    return tuple(rows)


def has_table(name: str) -> bool:
    return resources.files("foodscan.resources").joinpath(name).is_file()
