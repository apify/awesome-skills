# Gotchas: tiktok-trend-research

Cost guardrails, limits and fixes. Read this when estimating a run or when a result looks wrong.

## Cost guardrails

`batscrape/tiktok-scraper` is pay per event, and the price per video depends on the user's Apify
plan tier. Prices checked on 2026-12-10:

| Event | Free (FREE) | Starter (BRONZE) | Scale (SILVER) | Business (GOLD) |
|---|---|---|---|---|
| Actor start, per run | $0.0005 | $0.0005 | $0.0005 | $0.0005 |
| Search result, per unique video saved | $0.00199 | $0.00198 | $0.00197 | $0.00196 |
| 1,000 videos | $1.99 | $1.98 | $1.97 | $1.96 |

- **Confirm the current prices:**
  `curl -s -H "User-Agent: apify-awesome-skills/apify-tiktok-trend-research" https://api.apify.com/v2/actors/batscrape~tiktok-scraper`
  returns them in the last entry of `data.pricingInfos`. There, `apify-actor-start` has an
  `eventPriceUsd`, and `dataset-item` has `eventTieredPricingUsd`, with one price per tier. No token
  is needed. After the first run, compare the cost settled in Console with
  your estimate.
- **Plan to tier:** Apify's pricing page gives Starter the Bronze, Scale the Silver and Business the
  Gold Store discount, and the Free plan none (checked on 2026-12-10).
- **Unknown plan:** when you don't know the user's plan, or it isn't in the table, budget at
  $0.00199, the highest price.
- **The cost ceiling is `$0.0005 + maxItems × tier price`.** A video found by several keywords is
  charged once. At the schema's maximum of 10,000 videos, that is at most about $19.90.
- **No free results.** The README mentions free first pages for paying users, but the live pricing
  doesn't, so budget every saved video.
- **`maxItems` is the only cap on the whole run.** There is no per-keyword cap, and leaving it out
  means 100, so always send it.
- **REST API:** also pass `maxTotalChargeUsd` as a hard stop. The Actor checks every video against
  it before saving, so the run stops cleanly.
- **Apify CLI:** it has no charge-limit flag, so `maxItems` is your cap.
- **Start events follow memory.** Apify charges one start event per GB of run memory, with a minimum
  of one. Leave the memory at its default; the formula above assumes one event.

## The traps

1. **A `#` in keywords.** Send `travel`, not `#travel`: keywords are plain-text search terms.
2. **`region` always applies.** Leaving it out means `US`. The schema lists no worldwide value and
   no supported countries, so for several countries, run once per code.
3. **No newest-first sort or exact dates.** `sortType` is `RELEVANCE` or `MOST_LIKED`, and
   `publishTime` windows are relative. Filter on `createDate` after you fetch; videos outside your
   dates are still charged.
4. **Keyword search only.** There is no username or profile input, so a creator's feed or history
   isn't available.
5. **Caps are ceilings.** Fewer videos than `maxItems` means the searches ran dry, the window was
   narrow, or the run reached its charge budget.
6. **The cap's split between keywords isn't documented.** One broad keyword may take most of it.
   Count the items per `searchKeyword`, and run a starved keyword on its own if needed.
7. **No comment text.** You get `commentCount` only.
8. **Media URLs expire.** They are signed CDN links, and `videoMeta.playUrl` expires within about 24
   hours. The Actor doesn't download files, so fetch any file the user needs right away.
9. **Unreliable fields.** `region` may be `null`, and `authorMeta.heartCount` and
   `authorMeta.videoCount` may be `0` for every item. Don't report them as real values.
10. **`customMapFunction` must not filter.** A function that filters, uses date logic or is
    asynchronous is ignored, and items are stored unchanged. Filter after you fetch.
11. **The default run timeout is 300 seconds** (checked on 2026-12-10). A large run may end as
    `TIMED-OUT`; the videos saved by then stay in the dataset and are charged.

## Symptoms and fixes

| Symptom | Likely cause | Fix |
|---|---|---|
| Input rejected before the run starts | `keywords` missing or misnamed, `maxItems` outside 1–10,000, or an enum value not in the schema | Match the names and values in [input.md](input.md). |
| 0 items | An empty `keywords` list, terms with no matches, or a narrow `publishTime` with a niche keyword | Send broader plain terms and widen the window. |
| Far fewer videos than expected | A narrow window, a rare term, or the charge budget | Widen the window, add related terms, and check `maxTotalChargeUsd`. |
| Most videos from one keyword | The cap's split between keywords isn't documented | Run the other keywords separately, or raise `maxItems` with the user's consent. |
| Status TIMED-OUT | The run passed the 300-second default timeout | Use what was saved, or rerun asynchronously with a longer timeout; a rerun charges for every video again. |
| `region` all `null`, or `heartCount` all `0` | Gaps in the search endpoint | Expected; leave them out of the answer. |
| A map function had no effect | It filtered, used date logic or was asynchronous | Reshape only, synchronously, and filter after fetching. |
| HTTP 401 or 403 | The token is missing or wrong | Run `apify login`, or export `APIFY_TOKEN`. |
| HTTP 408 from run-sync | The run took longer than 300 seconds | Run it asynchronously with a longer `timeout`, and poll. |
| Run ended at the budget | It reached `maxTotalChargeUsd` | Raise the limit with the user's consent, or narrow the input. |
