"""review-ui-1: three first-time-user fixes in the browser page (owner review, relayed by main 2026-12-17).

1. An empty input produces no result at all: pressing Analyse with an empty box leaves the result panel empty and shows a
   hint in the input area. Before this the page mounted a result card whose only content was "There is no text to read yet",
   which reads as a verdict on an empty label.
2. A complete list is no longer blamed on the user. The abstention copy used to say "Make sure the whole ingredient list is
   there", which accuses a correct list of being incomplete; it now says what stopped it and points at the details.
3. Editing the text updates the result instead of blanking it.

The page is a single static template with its script inline (web_preview/template.html), built into dist/ by
scripts/build_web_preview.py. The behavioural browser check for the page lives in tests/js/result_display.js and needs
playwright; these assertions read the shipped template, so they run everywhere the rest of the suite does.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = (ROOT / "web_preview" / "template.html").read_text(encoding="utf-8")


def test_analyse_with_an_empty_box_renders_no_result():
    # the guard must sit before the render call inside run()
    run_body = TEMPLATE.split("function run(source) {", 1)[1].split("\n  }", 1)[0]
    assert 'if (!String(text || "").trim()) {' in run_body
    assert run_body.index('if (!String(text || "").trim()) {') < run_body.index("render(engine.analyseText")
    assert 'resultBox(activeResultTab).textContent = "";' in run_body
    assert "There is no text to read yet." in run_body
    assert 'id="input-status"' in TEMPLATE                       # the hint has somewhere to go


def test_a_complete_list_is_not_blamed_on_the_user():
    assert "Make sure the whole ingredient list is there" not in TEMPLATE
    assert "We cannot give a group for this list yet. The details below say what stopped it." in TEMPLATE


def test_editing_the_text_updates_the_result_instead_of_clearing_it():
    handler = TEMPLATE.split('$("label-text").addEventListener("input", function () {', 1)[1].split("\n  });", 1)[0]
    assert 'resultBox("text").textContent = ""' not in handler    # the old blanking line
    assert "liveEditTimer" in handler and "setTimeout" in handler
    assert "render(engine.analyseText" in handler                  # the panel follows the text
    # typing into an empty page must not analyse on every keystroke: the guard is the empty result panel
    assert 'if (!String($("result").textContent || "").trim()) return;' in handler
