# Gotchas: douyin-trend-research

Cost guardrails, limits and fixes. Read this when estimating a run or when a result looks wrong.

## Cost guardrails

`batscrape/douyin-scraper` is pay per event, and the result price is tiered by Apify plan. Prices
checked on 2026-12-10:

| Event | Apify plan (tier) | Price |
|---|---|---|
| Actor start | any | $0.0005 per run |
| Search result | Free (FREE) | $0.00449 each ($4.49 per 1,000) |
| Search result | Starter (BRONZE) | $0.00448 each ($4.48 per 1,000) |
| Search result | Scale (SILVER) | $0.00447 each ($4.47 per 1,000) |
| Search result | Business (GOLD) | $0.00446 each ($4.46 per 1,000) |

- **Confirm the current prices:** `curl -s -A apify-awesome-skills/apify-douyin-trend-research https://api.apify.com/v2/actors/batscrape~douyin-scraper`
  returns them in the last entry of `data.pricingInfos`. The result prices by tier are under
  `pricingPerEvent.actorChargeEvents["dataset-item"].eventTieredPricingUsd`. No token is needed.
  After the first run, compare the cost settled in Console with
  your estimate.
- **Plan to tier:** Apify's pricing page gives Starter the Bronze, Scale the Silver and Business the
  Gold Store discount, and the Free plan none (checked on 2026-12-10). This Actor lists no price for
  other plans.
- **Plan unknown? Use $0.00449.** The tiers differ by under 1%, so the highest price rarely changes
  a decision.
- **The cost ceiling is `$0.0005 + maxItems × tier price`.** A post found by several keywords is
  charged once. Memory is fixed at 256 MB, so a run has exactly one start event.
- **Worst case without `maxItems`:** with `maxResultsPerQuery: 0`, each keyword can return up to
  2,000 results, about $8.98 per keyword at $0.00449. An empty `maxResultsPerQuery` isn't
  documented. Send both caps on every run.
- **`maxItems` is the only cap on the whole run.** `maxResultsPerQuery` applies per keyword.
- **REST API:** also pass `maxTotalChargeUsd` as a hard stop. The start plus one result costs up to
  $0.00499, so a lower limit may return nothing.
- **Apify CLI:** it has no charge-limit flag, so `maxItems` is your cap.

## The traps

1. **Form prefills are not API defaults.** The Console form pre-fills `maxResultsPerQuery: 100` and
   `maxItems: 1000`, and the README lists those as defaults, but the schema has them only as
   prefills, which API calls don't use. Through the API, an empty `maxItems` means unlimited.
2. **No custom dates.** `publishTime` has four windows: past day, past week, past 6 months and
   unlimited. For any other period, take the smallest window that covers it and filter on
   `createDate` afterwards. Posts outside the period are still charged. `customMapFunction` can't
   help, because it must not filter and date logic is rejected.
3. **Keyword search only.** There is no account, profile or video-URL input. Creator data comes only
   with the posts a search returns.
4. **Caps are ceilings.** Fewer results than `maxResultsPerQuery` means the keyword ran dry, the
   filters narrowed it, or the run hit its budget. A narrow or rare keyword may return only a few
   posts.
5. **No comment text.** You get only `commentCount`.
6. **No reliable views.** `statistics.playCount`, `authorMeta.followingCount` and
   `authorMeta.awemeCount` were `0` in the README's real-run sample. Don't report views; use likes,
   comments, shares, collects and `followersCount`.
7. **Media URLs are signed CDN links, not files.** If the user needs a video or cover, download it
   right away. How long the links keep working isn't documented.
8. **Chinese captions.** Quote the original and add a translation. `text` carries the trailing
   hashtags inline, so count tags from the `hashtags` array, not from `text`.
9. **Dates and units.** The time zone behind `createDate` isn't documented. `createTime` is Unix
   seconds in the README's sample, so convert it to the user's time zone before you say
   "yesterday". The unit of `videoMeta.duration` isn't documented either (the README's sample shows
   `8867`), so check it against a `duration` filter such as `under_1m` before converting.
10. **Deduplication is documented within a run only.** A post is stored once under one
    `searchKeyword`, so per-keyword counts undercount overlaps. Separate runs, such as scheduled runs
    with overlapping windows, can return and charge for the same post again; dedupe on `id` when you
    merge them.
11. **`customMapFunction` fails quietly.** A rule violation is logged and the function is ignored,
    so the items come back unchanged. Check the run log.

## Run options

Checked on 2026-12-10: memory is fixed at 256 MB, and the default timeout is 300 seconds. A run that
needs longer ends `TIMED-OUT`, and the posts it stored before then stay in its dataset. For a big
pull, start the run asynchronously with a longer timeout: `timeout=SECONDS` on the REST run
endpoint, or `--timeout SECONDS` in the CLI.

## Symptoms and fixes

| Symptom | Likely cause | Fix |
|---|---|---|
| 0 items | `keywords` was empty, a rare term, filters that are too narrow, or a `maxTotalChargeUsd` below $0.00499 | Send at least one keyword, try broader terms and the Chinese form, loosen the filters, or raise the limit. |
| Far fewer posts than expected | A narrow `publishTime` or `duration` filter, a rare term, or the charge budget | Widen the window, add related terms, and raise the budget with the user's consent. |
| Posts outside the requested period | `publishTime` windows are coarse | Filter on `createDate` after fetching. |
| HTTP 400 `invalid-input` | The input doesn't match the schema, for example `keywords` is missing or `sort` has a value outside its list | Use the field names and values in [input.md](input.md). |
| HTTP 401 or 403 | The token is missing or wrong | Run `apify login`, or export `APIFY_TOKEN`. |
| HTTP 408 from run-sync | The run took longer than 300 seconds | Run it asynchronously and poll. |
| Status `TIMED-OUT` | The run passed its timeout, 300 seconds by default | Rerun asynchronously with a longer timeout, or lower the caps. |
| Run ended at the budget | It reached `maxTotalChargeUsd` | Raise the limit with the user's consent, or narrow the input. |
| The CLI rejects `--user-agent` | The CLI is older than 1.5.0, which added the flag | Update the CLI as Troubleshooting in SKILL.md says, or drop the flag and rerun the same command. |
