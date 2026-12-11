"""Display-only INS names come from the JECFA pages that were read (ins_names.csv), so no row or footer may cite Codex CXG 36 for them."""
from pathlib import Path

from foodscan.web.app import create_app

ROOT = Path(__file__).resolve().parent.parent


class FakeOcr:
    def __init__(self, text): self.text = text
    def extract_text(self, p): return self.text


def test_python_page_cites_jecfa_not_codex_for_bare_code_rows():
    from test_web import post
    html = post(create_app(FakeOcr("Ingredients: Water, Sugar, Potassium carbonate (INS 501(i)).")).test_client()).get_data(as_text=True)
    # UPDATED (pr5): 508 now cites a Wikidata item (CC0) instead of a JECFA page; wording says "source page".
    # UPDATED (ins-coverage-2): INS 508 is now a mapped code, so the bare-code probe moved to INS 501(i) (Wikidata Q379885 in ins_names.csv, still unmapped).
    assert "No decision rule (the source page read names it" in html
    assert "wikidata.org/wiki/Q379885" in html
    assert "Codex list" not in html and "Codex CXG" not in html


def test_browser_template_footer_and_help_cite_jecfa():
    t = (ROOT / "web_preview" / "template.html").read_text()
    assert "Codex CXG 36-1989" not in t and "The Codex list names this code" not in t
    assert "A source page that was read names this code" in t and "JECFA database page" in t and "Wikidata item" in t   # UPDATED (pr5)
