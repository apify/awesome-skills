# Gotchas: real-estate-market-research

Cost guardrails, limits and fixes. Read this when estimating a run or when a result looks wrong.

## Cost guardrails

`batscrape/realtor-scraper` is pay per event. Prices checked on 2026-12-10:

| Event | Price |
|---|---|
| Actor start | $0.0005 per run, at the default memory |
| Property result | $0.00089 each ($0.89 per 1,000) |

- **Confirm the current prices:**
  `curl -s -A apify-awesome-skills/apify-real-estate-market-research https://api.apify.com/v2/actors/batscrape~realtor-scraper`
  returns them in the last entry of `data.pricingInfos`. No token is needed. After the first run, compare the cost settled in Console with
  your estimate.
- **The cost ceiling is `$0.0005 + properties × $0.00089`.** Properties are at most `maxItems`, and
  at most `maxResultsPerQuery` per location or search URL plus one per property URL. A property
  found twice in one run is charged once, and a search that finds nothing adds no result charge.
- **Set both caps.** `maxResultsPerQuery: 0` means up to 10,000 per search, and `maxItems` at `0` or
  empty means no run cap. With both open, each location or search URL can bill up to 10,000
  properties, about $8.90.
- **The start event follows memory.** The live pricing charges one start event per GB of memory,
  with a minimum of one, so leave the memory at its default.
- **Dedup covers one run.** Batch overlapping places into one run; separate runs over the same area
  can charge for the same property again.
- **REST API:** also pass `maxTotalChargeUsd` as a hard stop. The Actor checks every result against
  the run's charge budget before storing it, so it stops cleanly at the limit.
- **Apify CLI:** it has no charge-limit flag, so `maxItems` and `maxResultsPerQuery` are your caps.
- **Free first page, unverified:** the Actor's README says paying users get the first page of each
  location or search URL (up to 42 properties) free. The live pricing doesn't show it, so leave it
  out of estimates.

### Zillow Actors

Both are maintained by Apify and are pay per event. Prices checked on 2026-12-31, for the free plan;
paid plans pay less:

| Actor | Price per result |
|---|---|
| `maxcopell/zillow-scraper` | $0.0023 |
| `maxcopell/zillow-detail-scraper` | $0.0036 |

- `resultsLimit` on `maxcopell/zillow-scraper` counts per search URL, and without it all results are
  returned. Set it, and estimate `search URLs × resultsLimit × $0.0023`.
- The detail Actor returns one result per property, so estimate `properties × $0.0036` on top of the
  search.

## The traps

1. **Sale prices are often `null`.** Many states, such as Texas, don't disclose them, so
   `lastSoldPrice` and `soldPrice` stay `null` even for sold homes. `price` and `listPrice` are still
   filled in, but they are the listing price, not the sale price. Say so, and don't fill the gap with
   guesses. List prices and `estimates` can stand in if you label them.
2. **Price filters depend on the mode.** In `RENT` mode they are monthly rent. In `SOLD` mode they
   filter on the listing price, not the sale price.
3. **`mode` doesn't apply to `startUrls`.** A search URL keeps its own mode and filters, and input
   filters are added on top.
4. **A `sort` that doesn't fit the mode is ignored,** and the run log says so. See the values per
   mode in [input.md](input.md).
5. **Realtor.com stops at 10,000 per search.** For a bigger market, list its ZIP codes or cities in
   one run; dedup removes the overlaps.
6. **`soldWithin` is a string,** such as `"3"`, and it applies to `SOLD` mode only.
7. **Two shapes in one dataset.** A property whose full details can't be loaded comes back as a
   summary (`propertyId`, `price`, `location`), even with `includeDetails` on.
8. **Input and output types differ.** The `type` filter takes `condo`; the output reports
   `type: "condos"` and `subType: "condo"`.
9. **US only.** International listings aren't supported.
10. **Photos are URLs.** The Actor doesn't download or store image files.
11. **`customMapFunction` must not filter.** Filter the items after you fetch them.
12. **Listing agents' contact details are personal data.** `advertisers` carries names, emails and
    phone numbers. Use them for the user's listing research, not to build lists for unsolicited
    outreach.
13. **The run timeout is short.** The default is 300 seconds (checked on 2026-12-10). A run that
    reaches it ends `TIMED-OUT` with the items it stored so far, and those are charged.

## Symptoms and fixes

| Symptom | Likely cause | Fix |
|---|---|---|
| 0 items, status SUCCEEDED | No `locations` or `startUrls` reached the Actor (wrong field names), a place it doesn't recognise, a start URL that isn't on realtor.com, or filters that leave nothing | Use the real field names, write places as `City, ST`, a 5-digit ZIP code or `County Name, ST`, and loosen the filters. |
| Far fewer properties than expected | Narrow price, bed, year or amenity filters, a small place, or `includePending: false` | Loosen the filters, add `radius`, or add nearby places. |
| The order looks wrong | The `sort` value belongs to another mode, so it was ignored | Use a value for the chosen mode. |
| HTTP 400 when starting | The input doesn't match the schema, such as `soldWithin` sent as a number or an unknown `type` value | Check the values against [input.md](input.md). |
| HTTP 401 or 403 | The token is missing or wrong | Run `apify login`, or export `APIFY_TOKEN`. |
| HTTP 408 from run-sync | The run took longer than 300 seconds | Run it asynchronously with a longer timeout, and poll. |
| Status TIMED-OUT | The run reached its timeout, 300 seconds by default | Fetch what it stored. A rerun with a longer timeout charges again for every property it finds. |
| Run ended at the budget | It reached `maxTotalChargeUsd` | Raise the limit with the user's consent, or narrow the input. |
