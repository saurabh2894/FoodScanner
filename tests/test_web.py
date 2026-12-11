import io
import re

from foodscan.ocr import OcrUnavailable
from foodscan.web.app import HOST, create_app


class FakeOcr:
    def __init__(self, text):
        self.text = text

    def extract_text(self, p):
        return self.text


def post(client, name="label.png", data=b"x"):
    return client.post("/", data={"photo": (io.BytesIO(data), name)}, content_type="multipart/form-data")


def test_binds_to_localhost_only():
    assert HOST == "127.0.0.1"


def test_index_renders():
    r = create_app(FakeOcr("")).test_client().get("/")
    assert r.status_code == 200 and b"Upload a photo" in r.data


def test_answer_shows_ingredients_group_and_drivers():
    text = "Ingredients: Sugar, maltodextrin, emulsifier (INS 471), salt."
    r = post(create_app(FakeOcr(text)).test_client())
    html = r.get_data(as_text=True)
    assert "NOVA group 4" in html and "maltodextrin" in html and "INS 471" in html
    assert "Extracted ingredients" in html


def test_abstention_shows_reason_and_no_group():
    r = post(create_app(FakeOcr("Ingredients: Sugar, refined wheat flo")).test_client())
    html = r.get_data(as_text=True)
    assert "Not enough information" in html and "truncated" in html and not re.search(r"NOVA group \d", html)


def test_no_health_judgement_words_in_page():
    for text in ["Ingredients: Sugar, maltodextrin, salt.", "Ingredients: Whole wheat flour."]:
        html = post(create_app(FakeOcr(text)).test_client()).get_data(as_text=True).lower()
        assert not any(w in html for w in ("healthy", "unhealthy", "should not be eaten", "bad for you"))


def test_escapes_html_in_ocr_text():
    r = post(create_app(FakeOcr("Ingredients: <script>alert(1)</script>, salt.")).test_client())
    assert b"<script>alert(1)</script>" not in r.data


def test_rejects_non_image_and_missing_file():
    c = create_app(FakeOcr("")).test_client()
    assert post(c, name="evil.exe").status_code == 400
    assert c.post("/", data={}, content_type="multipart/form-data").status_code == 400


def test_missing_tesseract_shows_clear_error():
    class Broken:
        def extract_text(self, p):
            raise OcrUnavailable("Tesseract OCR is not installed")

    r = post(create_app(Broken()).test_client())
    assert r.status_code == 503 and b"Tesseract OCR is not installed" in r.data


def test_temp_file_deleted(tmp_path):
    seen = []

    class Spy:
        def extract_text(self, p):
            seen.append(p)
            return "Ingredients: Whole wheat flour."

    post(create_app(Spy()).test_client())
    import os
    assert seen and not os.path.exists(seen[0])



def test_additive_codes_are_grouped_with_plain_effect_labels(monkeypatch):
    # UPDATED (pr5): the Codex-derived bulk table was deleted (not open source); the shipped ins_names.csv supplies the display names.
    # UPDATED (ins-coverage-1): INS 330 and 296 are now mapped codes (ins_map.csv), so the two "no rule yet" probes moved to INS 334 and INS 508 (both still unmapped, display names in ins_names.csv).
    # UPDATED (ins-coverage-2): INS 508 is now a mapped code, so the second "no rule yet" probe moved to INS 501(i) (still unmapped, display name in ins_names.csv).
    text = "Ingredients: Rice, Acidity Regulators(INS334, INS501(i)), colour (INS 102), preservative (INS 211), salt."
    html = post(create_app(FakeOcr(text)).test_client()).get_data(as_text=True)
    assert "Additive codes" in html and "4 found: 2 with a usable decision rule, 2 without." in html
    assert "Acidity Regulators" in html and "Ultra-processing marker" in html
    assert "Declared as preservative" in html and "no Group 4 marker detected for this role per Monteiro et al. 2019, FAO" in html   # was the bare "Not a marker by itself" pill
    assert "Declared as acidity regulator" in html and "this class is not named in the NOVA source read" in html   # replaces the bare "No decision rule" where the label declares a class
    assert "Recognised code, no processing rule yet. Classification treats it as unknown." in html
    assert "Name checked against its source page" in html and "Name not in the table yet" not in html
    assert "INS numbers" not in html


def test_abstention_heading_is_short_and_reason_is_body_text():
    from bs4 import BeautifulSoup
    text = "Ingredients: Carbonated Water, Sugar."
    html = post(create_app(FakeOcr(text)).test_client()).get_data(as_text=True)
    soup = BeautifulSoup(html, "html.parser")
    heading = soup.find("h2")
    assert heading.get_text(strip=True) == "Not enough information"
    body = heading.find_next_sibling("p", class_="classification-reason")
    assert "standalone scope is not established" in body.get_text()
    assert "not treated forms or mixtures" in body.get_text()
    assert "named water" not in heading.get_text()
