# Operating notes after 25 December: coverage, deploy policy, display work

Written from the work done on 25 December 2026. Facts here are checked against the repository at
`a6a8093` and against a local build of it. Nothing in this file is a placement decision.

## 1. Deploy policy (owner rule, 25 December, evening)

- Land everything on `main`. Do not push to `release`, do not open a sync pull request, and do not
  post the Vercel deploy hook for a single fix.
- On these projects a push to `release` is itself a production build, so keeping `release` level with
  `main` would deploy on every fix. `release` is meant to sit behind `main` until the owner calls one
  batched deploy.
- The Vercel free plan limits deployments per day across the whole account, not per project. A blocked
  deploy is accepted as a queued job and produces no new page. That is what happened twice on
  25 December before the limit was identified.
- While `release` lags, the live sites are behind `main`. That is expected, not a defect to report.

## 2. Label-driven vocabulary coverage is exhausted

The evaluation inputs no longer offer fresh vocabulary gaps. Evidence, run on 25 December:

- `scripts/mine_unassessed.py` over `evaluation/*/inputs` on the current build leaves 41 open terms
  once noise and photo-only OCR damage are removed. The highest demand is `tomato puree` at two
  inputs; every other term appears in one input.
- 18 of those 41 already carry a recorded verdict in the evaluation record, and the rest are parked
  in `evaluation/demand_bulk_1/decisions_report.csv`, already have a lexicon row, or are OCR and
  parser damage rather than vocabulary. Examples with their queue ranks: `coriander cinnamon` 30,
  `dried mango black salt` 32, `active lactic culture and probiotic culture` 36,
  `microbial cultures and microbial rennet` 60, `dough conditioner` 93, `reconstituted skimmed milk`
  102, `skimmed milk powder or concentrate` 104.
- Two rounds dispatched on that pool added no rows, and the reason was recorded each time
  (`research/14-coverage-round-2.md`).

Consequence: label-driven mining cannot move the canonical placed head count further. Additional
heads can only come from source-driven batches, which are vocabulary breadth and must never be
reported as progress on the share of real-label terms recognised.

## 3. Coverage today

- Canonical placed heads 842 -> 844, lexicon rows 1,117 -> 1,119, strict placed rows 880 -> 882.
- The two rows are `bambara groundnut` and `tepary bean`, both kind `legume`. Identity is Wikidata CC0
  (Q338219, Q1639734), naming only. Placement is the FAO 2019 Table 1 Group 1 pulses clause with the
  item-level brine condition the other legume rows carry.
- No evaluation label contains either term, so the label-coverage figure did not move.

## 4. Display and copy changes landed on 25 December

- Footer credit on every screen: "Built by Saurabh Sharma", linking the GitHub profile and the
  portfolio, opening in a new tab.
- The five example buttons name their result, measured on the live build rather than guessed:
  Biscuit (group 4), Pickle (group 3), Atta (group 1), Jam with pectin (no group),
  Cut-off list (no group).
- A no-group entry in Recent scans carries the reason the result card gives. On a phone the row is one
  clipped line, so a no-group row shows a 12-character ingredient preview (leading "Ingredients:"
  stripped) to leave room for the reason. Group rows still show 48 characters of the full text.
- The paste box now says an example runs as soon as it is picked, and the empty-run hint matches it.
- A width regression introduced with the reason line, the page running to 1,295px at a 390px viewport,
  was fixed with `#recent-row { min-width: 0; }` and measured back to 390/390.

## 5. Known open items

- PR 133 (JS and Python colon-label parity) stays parked. The Python side was fixed separately.
- The nine container test failures in `BACKLOG.md` are known debt; do not chase them without the
  owner's word.
- `release` sits at `e32e94e`, level with `main` at `a6a8093` as of the evening of 25 December,
  because it was synced minutes before the deploy policy changed. Under the policy above it is left
  alone until the owner calls the batched deploy.
