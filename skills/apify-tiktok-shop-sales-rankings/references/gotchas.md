# Gotchas: apify-tiktok-shop-sales-rankings

Prices live in one place, Step 2 of [SKILL.md](../SKILL.md). The Actor's Pricing tab is the
authority if they differ.

## Hard cost cap

`apify actors call` has no cost-cap flag. The Run API does; `apify api` reaches it with the login
you already have:

```bash
apify api POST "acts/lergassy~tiktok-shop-top-products-scraper/runs" \
  -p '{"maxTotalChargeUsd":0.15}' \
  -d '{"keywords":["air fryer"],"country":"US","maxResultsPerSource":25}' \
  --user-agent apify-awesome-skills/apify-tiktok-shop-sales-rankings 2>/dev/null
```

It returns at once with the run's `id` and `defaultDatasetId`. When the cap is reached the run
stops and keeps the rows already delivered. Set the cap to the estimate plus about 20%.

## Cost traps

- **`addAnalytics: true`** costs more than 20 times a plain row. The default 100 rows with it on is
  about $7. Turn it on only for a shortlist of `productIds` or named creators, and remember
  the 25-row minimum still applies.
- **`maxResultsPerSource` defaults to 100** and applies to each keyword, category, shop, creator or
  product. Five keywords at the default is 500 rows.
- **`creators` given as @handles** in the products and videos Actors add a look-up fee of about
  $0.06 per handle. Numeric creator IDs from an earlier row (`creatorId`) avoid it.
- **`productPageFields: true`** (products Actor, paid Apify plans) adds nothing to the price but makes
  the run 15 to 30 seconds longer and is empty for many products. TikTok closes product pages in Brazil, Germany, France, Italy and
  Spain. Leave it off for a ranking.

## Reading the numbers

- `revenue` is in USD for every market, also where shoppers pay in another currency.
- `revenueGrowthPercent` is **not** growth against the previous period. For `last7Day` and
  `last30Day` it compares the second half of the window with the first half. For month on month,
  run two months and compare `revenue` yourself.
- For videos the growth figure is always `null`; `sortBy: "revenueGrowth"` only orders the list.
- `adsRoas` is 0 for a video that did not run as an ad. That is not a failed ad.
- A creator's `revenue` in a keyword or category list describes the creator, not one product. To
  tie creators to a product, start from `productIds` and name the product in the answer.
- Rows with `dataSource: "backup"` can have empty `revenue` outside the US.

## Creators as leads

`addAnalytics: true` on the creators Actor adds public contact fields such as `email` and
`instagram` when the creator published them. This is personal data. Collect it only for a purpose
the user has a lawful reason for, and only for a shortlist.
