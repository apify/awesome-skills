# Gotchas: threads-brand-monitor

Cost guardrails, limits and fixes. Read this when estimating a run or when a result looks wrong.

## Cost guardrails

`batscrape/threads-scraper` is pay per event. Prices checked on 2026-12-10:

| Event | Price |
|---|---|
| Actor start | $0.0005 per run |
| Post delivered | $0.00149 each ($1.49 per 1,000) |

- **Confirm the current prices:** `curl -s -A apify-awesome-skills/apify-threads-brand-monitor https://api.apify.com/v2/actors/batscrape~threads-scraper`
  returns them in the last entry of `data.pricingInfos`. No token is needed. After the first run, compare the cost settled in Console with
  your estimate.
- **The cost ceiling is `$0.0005 + maxItems × $0.00149`.** A post found twice is charged once.
- **`maxItems` is the only cap on the whole run.** `maxItemsPerQuery` applies per keyword, so always
  set `maxItems`.
- **REST API:** also pass `maxTotalChargeUsd` as a hard stop.
- **Apify CLI:** it has no charge-limit flag, so `maxItems` is your cap.
- **Free plan:** one request only, which is the first page of one keyword or one account.

## The traps

1. **A `#` in keywords.** Threads uses topic tags, so send `coffee`, not `#coffee`.
2. **Account mode is a snapshot.** It returns about 15–30 recent posts per account, with no older
   pages, and dates don't apply. For history, use keyword search with a date window, or schedule
   repeated account runs.
3. **Caps are ceilings.** Fewer results than `maxItemsPerQuery` means the search ran dry, reached
   the date window, or hit the budget.
4. **No reply content.** You get only `replyCount`, plus `isReply` on a result that is itself a
   reply.
5. **No views or followers.** Don't promise reach or audience size; use the engagement counts.
6. **Media URLs expire.** If the user needs the files, download them right away.
7. **`customMapFunction` must not filter.** Filter the items after you fetch them.
8. **`createDate` is a UTC date.** Convert it before you say "yesterday" in another time zone.

## Symptoms and fixes

| Symptom | Likely cause | Fix |
|---|---|---|
| 0 items, status SUCCEEDED | No `keywords` or `usernames` reached the Actor (wrong field names), terms with `#`, or only private or unavailable accounts | Use the real field names and plain terms, and check the handles. |
| Far fewer posts than expected | A narrow date window, a rare term, or the free plan | Widen the window, add related terms, and check the plan. |
| HTTP 401 or 403 | The token is missing or wrong | Run `apify login`, or export `APIFY_TOKEN`. |
| HTTP 408 from run-sync | The run took longer than 300 seconds | Run it asynchronously and poll. |
| Run ended at the budget | It reached `maxTotalChargeUsd` | Raise the limit with the user's consent, or narrow the input. |
