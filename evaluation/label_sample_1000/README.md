# Label sample: 1,000 real labels per market (Dec 5, 2026)

Question: on real labels from the internet, how much of the ingredient text does Foodscan recognise?

Source: Open Food Facts bulk export (en.openfoodfacts.org.products.csv.gz, downloaded 2026-12-05; ODbL / DbCL, see NOTICE). Evaluation only: no label text and no Open Food Facts value is stored in this repository or used as a vocabulary source. Only the barcodes of the sampled products (codes_*.txt) and aggregate counts are kept.

Method (eval_label_sample.py, seed 20261205):
1. Keep products whose ingredient text has at least 8 characters, is at least 97% ASCII and contains at least one common English ingredient word; drop exact duplicate texts.
2. Sample A "india": products tagged en:india (6,705 eligible of 8,371 with text). Sample B "other_en": products tagged United States, UK, Canada, Australia, Ireland, New Zealand, South Africa or Singapore (every 7th row of the export first, 64,100 eligible).
3. Draw 1,000 at random from each pool; run `analyse_text(text, source="text")` on each, the same engine the web page uses.

Measures per sample (n = 1,000, 0 errors): labels with a NOVA group assigned; labels where every item was recognised; labels with at least 80% of items recognised; item recognition = (items - not assessed) / items. "Recognised" means the item is in the open-source vocabulary or marker tables, whatever its group effect.

Results are in the report that accompanied this change. The top unrecognised terms per sample are in top_unrecognised_*.csv (group-name rows and HTML residue removed).

Limits: Open Food Facts texts are user-entered and carry typos; the India sample over-represents products people choose to scan; "group assigned" can come from a marker (for example an emulsifier) even when other items are unrecognised, so it is not a correctness measure.
