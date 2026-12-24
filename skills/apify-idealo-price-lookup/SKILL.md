---
name: apify-idealo-price-lookup
description: "Look up idealo shop offers by EAN/GTIN, product name, idealo product ID or idealo link on idealo.de, idealo.at, idealo.fr, idealo.it, idealo.es and idealo.co.uk with the public Apify Actor stippled_starfish/idealo-de (Idealo Scraper, latest build 2.0.5). Returns total price including shipping, shipping cost, delivery time, shop rating, payment methods and click-out links, as one row per product or one flat row per shop offer. Supports price watch (only products whose lowest total price changed) and cross-country comparison on the six markets. Use when the user asks for idealo prices, an idealo scraper, EAN or barcode price lookup on idealo, idealo shop offers, an idealo price watch or price-drop alert, or where a product is cheapest in Germany, Austria, France, Italy, Spain or the UK."
author: Corina Florea (the routed Actor is built by the author and is a paid Apify Store Actor)
author_url: https://apify.com/stippled_starfish
metadata:
  category: data-extraction
  keywords: "idealo, price-comparison, ean, gtin, barcode, price-watch, shop-offers, ecommerce, germany, france, spain, italy, austria, uk"
---

# Idealo price lookup (EAN, name, ID or link)

Get public shop offers from idealo on six markets — Germany (idealo.de), Austria (idealo.at), France (idealo.fr), Italy (idealo.it), Spain (idealo.es) and the United Kingdom (idealo.co.uk) — as structured dataset rows.

**Disclosure:** this skill routes to a paid Apify Store Actor built by the author, Corina Florea (`stippled_starfish/idealo-de`). There are no affiliate or referral parameters on the links below.

## Example prompts

Prompts this skill handles:

- "What is the cheapest idealo.de offer for EAN 0195949034572, including shipping?"
- "Compare this barcode on idealo in Germany, France and the UK and list the lowest total price on each market."
- "Watch these EANs daily on idealo.es and only return products whose lowest total price changed by at least 2 percent."

Out of scope (the boundary):

- "Scrape a shop's own website, a logged-in checkout, or voucher / member prices" — this Actor only reads publicly visible idealo offer pages; vouchers, member prices and cart discounts are not included. Send shop-site or checkout scraping to a general web-scraper skill.
- "Get idealo user reviews or full product specification sheets" — those fields are not in this Actor's output. Use another idealo Actor if the user needs reviews or specs.

## Prerequisites

- Apify account ([sign up](https://apify.com))
- Authentication via one of:
  - `apify login` (OAuth, if using the Apify CLI)
  - `APIFY_TOKEN` environment variable
  - Token from [Apify Console → Settings → Integrations](https://console.apify.com/settings/integrations)

Never put a token in a URL. Use the `Authorization: Bearer` header or the CLI's stored login / environment variable.

## The Actor

- Store page: https://apify.com/stippled_starfish/idealo-de
- Actor ID: `stippled_starfish/idealo-de`
- Title on the Store: Idealo Scraper | Prices, Shop Offers & EAN Lookup (6 countries)
- Latest tagged build (verified 1 December 2026): `2.0.5`
- Pricing: pay per event. The listing and the current `product` event are $0.003 per charged product ($3.00 per 1,000 products), plus Apify platform usage for the run. Confirm live prices before a large run (see Cost).
- Default run options on the Store: build `latest`, 1024 MB memory, 480 second timeout.

## Workflow

1. Confirm the request is about public idealo prices or shop offers (EAN / GTIN, product name, idealo ID, or an idealo link). If it is not, stop and point the user elsewhere (see the boundary above).
2. Fetch the live input schema and pricing, do not reuse a remembered payload:

```bash
apify actors info "stippled_starfish/idealo-de" --input --json \
  --user-agent apify-awesome-skills/apify-idealo-price-lookup \
  2>/dev/null
```

```bash
apify actors info "stippled_starfish/idealo-de" --json \
  --user-agent apify-awesome-skills/apify-idealo-price-lookup \
  2>/dev/null
```

3. Build a valid input from the schema. Prefer `eans`, `searchQueries`, `productIds` or `productUrls`. Set `country` for barcodes, IDs and search words (`de`, `at`, `fr`, `it`, `es`, `uk`; default `de`). Links always use the market in the URL. Cap cost with `maxItems` (default 50). For a first exploratory run, use a small cap such as `maxItems: 5` or the schema prefill of 10.
4. Estimate cost (see Cost and [references/gotchas.md](references/gotchas.md)). Warn the user if the estimate is over about $5; get explicit confirmation if it is over about $20. Present cost as a rough estimate, not a guarantee.
5. Run the Actor, then read `storage.defaultDatasetId` from the CLI `--json` envelope (or `defaultDatasetId` on a bare run object) and fetch the rows. Check the `type` field on every row before treating it as a product or an offer (`not_found` rows are free and must not be reported as priced offers).

```bash
apify datasets get-items "$DATASET_ID" --format json \
  --user-agent apify-awesome-skills/apify-idealo-price-lookup \
  2>/dev/null
```

On apify-cli 1.14.0, the JSON output of actors call is an envelope, not a bare run object: read `storage.defaultDatasetId` and `run.id` / `run.status` (the end-to-end test on 1 December 2026 used this shape). Assign `$DATASET_ID` from `storage.defaultDatasetId` before running the command above.

## Actor routing

| User need | Actor ID | Tier | Best for |
|-----------|----------|------|----------|
| idealo prices or shop offers by EAN, name, ID or link, on DE / AT / FR / IT / ES / UK | `stippled_starfish/idealo-de` | community | Current public Actor, latest build 2.0.5; one product row or flat offer rows; price watch and cross-country comparison |

`Tier` = `apify` (Apify-maintained, prefer) or `community` (third-party).

See [references/actor-index.md](references/actor-index.md) for input-shape routing.

## Calling Actors — choose your interface

### Option A: Apify CLI (recommended for portability)

Every `apify` CLI call below includes `--json` (or `--format json` for dataset items), `--user-agent apify-awesome-skills/apify-idealo-price-lookup`, and `2>/dev/null`.

Lookup the schema prefill barcode on idealo.de (one product, default 20 offers):

```bash
apify actors call "stippled_starfish/idealo-de" -i '{"eans":["0195949034572"],"country":"de","maxOffersPerProduct":20,"maxItems":5}' \
  --json \
  --user-agent apify-awesome-skills/apify-idealo-price-lookup \
  2>/dev/null
```

Search by product name, flat rows for a spreadsheet:

```bash
apify actors call "stippled_starfish/idealo-de" -i '{"searchQueries":["airpods pro 2"],"country":"de","maxProductsPerSearch":2,"outputFormat":"offers","maxItems":5}' \
  --json \
  --user-agent apify-awesome-skills/apify-idealo-price-lookup \
  2>/dev/null
```

Cross-country comparison of one barcode (one charged product row per market that has offers):

```bash
apify actors call "stippled_starfish/idealo-de" -i '{"eans":["0195949034572"],"country":"de","compareCountries":["at","fr","it","es","uk"],"maxOffersPerProduct":5,"maxItems":10}' \
  --json \
  --user-agent apify-awesome-skills/apify-idealo-price-lookup \
  2>/dev/null
```

Price watch: return only products whose lowest total price (including shipping) changed by at least 2 percent. The first run returns every product as `priceChangeType: "new"`. Later runs skip unchanged products and do not charge them:

```bash
apify actors call "stippled_starfish/idealo-de" -i '{"eans":["0195949034572"],"country":"es","changeOnly":true,"minChangePct":2,"watchStoreName":"es-watch","outputFormat":"offers","maxItems":20}' \
  --json \
  --user-agent apify-awesome-skills/apify-idealo-price-lookup \
  2>/dev/null
```

Only free-shipping offers from shops rated 4.5+ and not third-party marketplace sellers:

```bash
apify actors call "stippled_starfish/idealo-de" -i '{"productIds":["202092559"],"country":"de","minShopRating":"4.5","onlyFreeShipping":true,"excludeMarketplaces":true,"maxItems":5}' \
  --json \
  --user-agent apify-awesome-skills/apify-idealo-price-lookup \
  2>/dev/null
```

### Option B: Apify MCP connector

Hosted MCP server at <https://mcp.apify.com>. Documented at <https://docs.apify.com/platform/integrations/mcp>. To expose this Actor, add:

`https://mcp.apify.com/?tools=actors,docs,stippled_starfish/idealo-de`

Then ask, for example: "What is the cheapest offer for EAN 0195949034572 on idealo.es, including shipping?"

### Option C: MCP client of your choice (e.g. `mcpc`)

Standalone CLI client. See <https://github.com/apify/mcpc>.

## Inputs

At least one of `eans`, `searchQueries`, `productUrls`, `productIds`, or the version-1 field `startUrls` must be provided. Field names and limits below match the default-build input schema of build 2.0.5. Re-fetch the schema if you are unsure.

- `eans` (array of strings): EAN / GTIN / UPC barcodes, 8–14 digits. Each barcode is matched to the idealo variant whose GTIN equals the barcode. A barcode idealo does not list returns a free `not_found` row.
- `searchQueries` (array of strings): product names as typed in the idealo search box. Opens the top results; count is `maxProductsPerSearch`.
- `productUrls` (array): idealo product, search or category links from idealo.de, .at, .fr, .it, .es or .co.uk. The market is taken from the link.
- `productIds` (array of strings): the number from an idealo product link (for example `203248697`). IDs are the same on all six markets; looked up on `country`.
- `country` (enum `de`, `at`, `fr`, `it`, `es`, `uk`, default `de`): market for barcodes, IDs and search words. Links ignore this and use their own site.
- `compareCountries` (array of the same country codes, default `[]`): also price-check every product found on these markets (one extra product row per market). Markets with no offers return a free `not_found` row.
- `maxProductsPerSearch` (integer 1–50, default 5, schema prefill 2): results opened per search word or search link.
- `maxOffersPerProduct` (integer 1–60, default 20): shop offers included per product, in idealo's order (the first offer page). Included in the product price.
- `outputFormat` (enum `products` or `offers`, default `products`): one row per product with nested `offers[]`, or one flat row per shop offer (better for CSV / Google Sheets). Billing is per product in both formats.
- `minShopRating` (enum `"0"`, `"3"`, `"3.5"`, `"4"`, `"4.5"`, default `"0"`): keep only offers from shops rated at least this on idealo. Shops without a rating are dropped when a minimum is set. This is a string in the schema, not a number.
- `onlyFreeShipping` (boolean, default false): drop offers whose total price is higher than the item price.
- `excludeMarketplaces` (boolean, default false): drop offers sold by third-party sellers on marketplaces (eBay, Kaufland, Amazon Marketplace, and similar).
- `includeVariants` (boolean, default true): list other colours / sizes / storage versions with their idealo IDs and EANs when idealo shows them.
- `changeOnly` (boolean, default false): price watch. Remembers the lowest total price including shipping in a named key-value store in the caller's Apify account. Unchanged products are skipped and not charged. The first run returns everything as `priceChangeType: "new"`.
- `minChangePct` (integer 0–100, default 0): with price watch on, ignore changes smaller than this percentage (`0` means any change of at least 0.01).
- `watchStoreName` (string, default `idealo-price-watch`): key-value store name for the watch memory. Use a different name per watch list.
- `maxItems` (integer, minimum 1, default 50, schema prefill 10): cost cap. The run stops after this many charged products. `not_found` rows are free and do not count. A product that hits the cap is not marked as seen by price watch, so a later run can still report the change.
- `startUrls` (array): version-1 field, kept so older tasks and schedules keep working. Same meaning as `productUrls`. Prefer `productUrls` for new runs. Runs that use `startUrls` are billed with the version-1 `offer` event (see Cost).
- `proxyConfiguration` (object, default `{"useApifyProxy": false}`): direct connection by default. Turn on Apify Proxy only if runs get blocked; proxy usage is billed by Apify to the caller's account.

Do not send the version-1-only field `scrapeOffers`. It is not in the 2.0.5 input schema. The Actor's stored example-run input still shows `startUrls` and `scrapeOffers`; that example is stale relative to the live schema. Use the fields above.

## Output

Every run writes to the default dataset. There are three row types, in the field `type`:

- `product` — one idealo product on one market, with shop offers nested in `offers[]` (default `outputFormat: "products"`).
- `offer` — one shop offer when `outputFormat` is `offers` (product ID, title and GTIN are repeated on each row).
- `not_found` — a barcode, search, market or filtered product with no usable result. These rows are free.

### Product fields

- `country`, `inputType`, `input` — market and what was asked for (`ean`, `search`, `productId`, `url`)
- `productId`, `title`, `productName`, `brand`, `isProductFamily`, `gtin`
- `rating`, `reviewCount` — idealo product rating (1–5) and number of ratings
- `lowestPrice` — lowest item price among the returned offers
- `lowestTotalPrice` — lowest total price including shipping among the returned offers
- `highestPrice`, `currency` — `EUR`, or `GBP` on idealo.co.uk
- `cheapestShop` — shop with the lowest total price (`shopName`, `totalPrice`, `shippingCost`, `deliveryText`, `shopRating`, `clickoutUrl`)
- `offerCount`, `offersReturned` — offers idealo lists in total, versus offers included in this row
- `offers[]` — the shop offers (see below)
- `variants[]` — other variants (`productId`, `name`, `gtin`, `url`) when `includeVariants` is on
- `priceChangeType` — price watch: `new`, `up`, or `down` (unchanged products are not returned)
- `previousLowestTotalPrice`, `priceChange`, `priceChangePct`, `previousCheckedAt`
- `productUrl`, `image`, `scrapedAt` (UTC)

### Offer fields

- `position`, `offerTitle`
- `price`, `shippingCost`, `totalPrice`, `freeShipping`, `currency`
- `shopName`, `shopId`, `shopType`, `shopRating`, `shopReviewCount`
- `deliveryText` — delivery time as written by idealo (text, not a parsed date)
- `carriers`, `paymentMethods`
- `isMarketplace`, `marketplaceSeller`
- `offerKey`, `clickoutUrl`

### `not_found` rows

Typical fields: `type: "not_found"`, `country`, `inputType`, `input`, `message`, `scrapedAt`. Barcode misses may include `suggestions` (closest idealo results). Markets or products with no offers, and products whose offers were all dropped by filters, also arrive as `not_found`.

When comparing markets, do not sort `lowestTotalPrice` across `EUR` and `GBP` as if they were the same unit. Convert or compare within one currency.

## Cost

Billing is pay per event, plus Apify platform usage (memory × time). Confirm live event prices from `pricingInfos` on:

```bash
apify actors info "stippled_starfish/idealo-de" --json \
  --user-agent apify-awesome-skills/apify-idealo-price-lookup \
  2>/dev/null
```

As listed on the Actor on 1 December 2026 (current pricing started 30 November 2026):

- `product` event: $0.003 per charged product — one product on one market, including the shop offers you asked for, or the flat offer rows of that product. $3.00 per 1,000 products.
- `offer` event ($0.002): used for runs that still send the version-1 field `startUrls`, charged once per product row.
- Free: barcodes or searches with no result, markets without offers, and unchanged products in price-watch mode.

Cost scales with charged product rows, not with the number of offer rows. `searchQueries` times `maxProductsPerSearch`, plus one extra row per market in `compareCountries`, is the usual way a run gets large. Always set `maxItems`.

Suggested confirmation thresholds: mention the estimate under about $5, warn over about $5, get explicit confirmation over about $20. Present cost as "around $X", never as a guarantee.

## Honest limits

- Offers are those idealo shows on the first offer page (up to 60). `offerCount` is idealo's total and can be higher than `offersReturned`.
- idealo does not publish a barcode for every product. Barcode lookups match only variants whose GTIN idealo shows; `gtin` can be empty for products found by name or link.
- `deliveryText` is idealo's wording, not a date.
- Shop rating is idealo's shop rating. On markets with few shop reviews, look at `shopReviewCount` as well.
- Prices are public idealo prices at the time of the run. Shops can change them at any moment. Vouchers, member prices and cart discounts are not included.
- The search-result page shows a lowest item price; this Actor reports `lowestTotalPrice` including shipping, which can differ. Offer filters also change the lowest price shown.
- Search words follow idealo's own ranking, which may surface a related or newer model first. For an exact variant, use an EAN or a product link.
- Version 2 changed the output shape relative to version 1 (`startUrls` on idealo.de, fields such as `productTitle`, `shop`, `offerUrl`). New runs should use the v2 field names above. To keep a version-1 integration unchanged, the Actor README says to pin build `1.0.4` until the field names are updated. This skill is written for the current default build 2.0.5.

## Troubleshooting

- A row has `type: "not_found"` → read `message` and, for barcodes, `suggestions`. The run can still be a success. Try another market, a product link, or a looser filter.
- All offers disappeared after filters → the Actor may return a free `not_found` row saying none of the offers matched the filters. Relax `minShopRating`, `onlyFreeShipping` or `excludeMarketplaces`.
- Runs are blocked → turn on Apify Proxy in `proxyConfiguration`. Proxy usage is billed separately by Apify.
- Empty or unexpected fields after a version-1 task → you are probably reading v1 names (`productTitle`, `shop`, `offerUrl`). Map them to `title`, `shopName` and `clickoutUrl`, or pin build `1.0.4` only if the user still needs the old shape.
- Price watch returned everything as `new` → first run, a new `watchStoreName`, or the memory store was deleted. That is expected.
- For detailed cost guardrails and recovery, see [references/gotchas.md](references/gotchas.md).
