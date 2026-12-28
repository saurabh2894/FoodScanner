# Browser reliability checks

These checks test result ownership when switching, replacing or cancelling photo/text inputs. The reader is mocked. Passing them does not establish real OCR accuracy, full label preservation or correct NOVA placement.

## Default suite and manual checks

Run `python -m pytest -ra` from the repository root after installing the Python dependencies below. Keep Node.js available for the JavaScript tests. The default selection excludes the two `browser` checks listed below.

On machines without Tesseract, pytest reports three manual checks as skipped. Each carries both `manual` and `ocr`. With native Tesseract and English data installed, they run automatically, including in the existing millet OCR job. To run just these checks, use `python -m pytest -ra -m manual` and confirm three passes.

| File | Manual check | Requirement |
| --- | --- | --- |
| `tests/test_ocr.py` | Read rendered ingredient text | Native Tesseract |
| `tests/test_real_label.py` | Analyse the potato chip photo | Native Tesseract |
| `tests/test_millet_puff_photo.py` | Preserve both sections of the millet puff photo | Native Tesseract 5.5.0 for the reference result |

The other tests in those files stay in the default suite. The browser checks in `tests/test_result_display.py` and `tests/test_result_source_provenance.py` need Playwright, Chromium and a built preview. Neither needs native OCR. Run `python -m pytest -ra -m browser` after setup. Missing setup fails that selection. Use `python -m pytest -ra -m ""` for all markers together.

## Reproducible setup

Use Python 3.12+ and Node.js 20+ with npm. From the repository root:

```sh
python -m pip install -e '.[dev]' beautifulsoup4 numpy
npm ci
npx playwright install chromium
python scripts/fetch_tesseract_assets.py
python scripts/build_web_preview.py
npm run test:provenance
```

The npm lockfile pins Playwright and its dependencies. The asset-fetch script separately pins the existing Tesseract packages. On Linux, browser system libraries may also be needed. Install them using Playwright's documented platform prerequisites for your environment. Nothing installs implicitly during the gate.

An already installed Chromium can be selected with `--browser /path/to/chromium` or `FOODSCAN_BROWSER=/path/to/chromium`. Otherwise the gate uses the Chromium installed by Playwright, without a machine-specific hard-coded path. No NODE_PATH workaround is needed after npm ci.

```sh
python scripts/run_provenance_check.py --out-dir /tmp/foodscan-browser-evidence
python -m pytest -q -m browser
python -m pytest -q tests/test_provenance_runner.py
```

The gate first verifies that the built page exactly matches current sources, using the existing acceptance runner's rebuild comparison. It then serves the built page on localhost only. It does not contact production, publish evidence, alter tracked regression material or install anything. By default evidence goes in a new temporary directory and its path is printed. The 24 check records, screenshot and browser logs are kept there.

Exit codes: 0 means exactly 24 checks passed; 1 means a check failed or execution was incomplete; 2 means setup is missing. Missing setup is never reported as a passing check. The existing pytest wrapper also fails on missing setup rather than silently skipping this reliability gate.

## Limits

This is a narrow deterministic gate, not the entire browser acceptance suite. It does not settle the known millet photo section/code tradeoff. The broader real-label acceptance runner remains `scripts/run_browser_acceptance_18.py` and retains its own build-identity and actual-OCR checks. No CI workflow is enabled here, avoiding assumptions about private-repository runner billing. Nothing about application runtime behavior or ingredient placement changes in this batch.

## Container regression checks

For the seven files covering the nine reported failures, also provide Tesseract 5.5.0 with English data for the real millet photo and Beautiful Soup (beautifulsoup4) for HTML assertions. Follow the setup above to build the preview. If the container already has Chromium, omit the Playwright browser download and export `FOODSCAN_BROWSER` with the executable's absolute path before running pytest. The acceptance runner gives an explicit `--browser` path priority over this variable.

```sh
python -m pytest -ra -m "" tests/test_browser_acceptance_18.py \
  tests/test_item_explanation_review.py tests/test_millet_puff_photo.py \
  tests/test_photo_preview.py tests/test_result_display.py \
  tests/test_result_source_provenance.py tests/test_unplaced_render.py
```

Check the summary for skips. The acceptance tests use the built preview and local OCR assets, and the millet photo test runs the native Tesseract binary.
