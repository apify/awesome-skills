# Gotchas — apify-idealo-price-lookup

Cost guardrails, error recovery, and common pitfalls for `stippled_starfish/idealo-de`.

## Live prices, not remembered ones

```bash
apify actors info "stippled_starfish/idealo-de" --json \
  --user-agent apify-awesome-skills/apify-idealo-price-lookup \
  2>/dev/null
```

Read `pricingInfos` (the current period) and do not trust a number copied from this file if it differs.

As listed on 1 December 2026: `product` = $0.003 per charged product; version-1 `startUrls` runs use `offer` = $0.002 per product row; `not_found` and unchanged price-watch products are free. Platform usage (memory × time) is extra. Default memory is 1024 MB.

## Cost guardrails

- Cap every exploratory run with `maxItems` (try 5, or the schema prefill of 10) until the row shape is confirmed.
- Cost is per charged **product row**, not per shop offer. `outputFormat: "offers"` does not multiply the Actor event price.
- `searchQueries` × `maxProductsPerSearch` (default 5) is an easy way to over-fetch. Lower `maxProductsPerSearch` when the user named a product, or switch to an EAN / product link for an exact variant.
- `compareCountries` adds one charged product row per market that has offers (six markets ⇒ up to six charged rows per product, plus free `not_found` rows for markets with no offers).
- Price watch (`changeOnly: true`) charges the first run in full (`priceChangeType: "new"`). Later runs charge only changed products. Use a distinct `watchStoreName` per watch list so memories do not mix.
- A product stopped by `maxItems` is not stored as seen, so a later watch run can still report its change.
- Leave `proxyConfiguration.useApifyProxy` false unless runs are blocked. Proxy traffic is billed by Apify separately.
- Prefer `productUrls` over `startUrls`. `startUrls` still works but uses the version-1 `offer` event.

### Confirmation thresholds (suggested)

- Estimated cost **>$5** → warn the user.
- Estimated cost **>$20** → require explicit user confirmation before running.
- Always present cost as a **rough estimate** ("around $X"), not a guarantee.

Worked estimates at the $0.003 `product` price, before platform usage: 5 products ≈ $0.015; 50 products (the default `maxItems`) ≈ $0.15; 1,000 products ≈ $3.00; one barcode on six markets ≈ $0.018 if every market returns offers.

## Error recovery

| Symptom | Cause | Fix |
|---------|-------|-----|
| Dataset row `type: "not_found"` | No matching idealo product, no offers on that market, or all offers dropped by filters | Read `message`. For barcodes, inspect `suggestions` or try another `country`. Relax offer filters if the message says they removed every offer. Do not treat a successful run with `not_found` rows as a failed Actor call. |
| `gtin` is empty | idealo did not publish a barcode for that product | Expected for some name or link lookups. Use an EAN input when the user needs exact-variant matching. |
| Cheapest figure does not match the idealo search page | Search pages show a lowest item price; this Actor reports `lowestTotalPrice` including shipping, and filters may drop some offers | Compare against the offer list, not the search snippet. Check `onlyFreeShipping`, `minShopRating` and `excludeMarketplaces`. |
| Cross-country "cheapest" looks wrong | Mixing `EUR` and `GBP` in a raw numeric sort | Convert currencies, or compare markets that share a currency, before ranking. |
| Price watch returns every product as `new` | First run, a new or empty `watchStoreName`, or the key-value store was deleted | Expected. Later runs with the same store name only return `up` / `down`. |
| Missing `totalPrice` or `shopName` on old integrations | Version 1 output used `productTitle`, `shop`, `price` (item only) and `offerUrl` | This skill is for build 2.0.5 (`title`, `shopName`, `totalPrice`, `clickoutUrl`). Pin build `1.0.4` only if the user still needs the old shape. |
| Run blocked or empty when it used to work | idealo started blocking the connection | Set `proxyConfiguration.useApifyProxy` to true. Tell the user that proxy usage is billed by Apify. |
| Unexpected input error mentioning `scrapeOffers` or a dropped field | Payload copied from the Actor's stored example-run input, which still shows version-1 `startUrls` and `scrapeOffers` | Rebuild from the live schema. Use `productUrls` / `eans` / `searchQueries` / `productIds`. |

## Actor-specific notes

### `stippled_starfish/idealo-de`

- `minShopRating` is a **string** enum (`"0"`, `"3"`, `"3.5"`, `"4"`, `"4.5"`), not a number.
- `deliveryText` is idealo's own wording (for example "bis Sa. 12.12."), not a parsed date.
- On markets with few shop reviews, a star rating can rest on a small `shopReviewCount`.
- Prices are a snapshot of public idealo offers. They exclude vouchers, member prices and cart discounts, and can change after the run.
- The Actor returns product and shop data only. Marketplace seller names are the business names idealo shows publicly.
