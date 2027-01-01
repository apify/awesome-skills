# Actor index: inputs, fields and cost

All five Actors return the same row shape (`schemaVersion` `ecommerce-product/1.1`), are paid per result (pay per event) and keep their previous prices in a key-value store of the caller's account. Fetch the live input schema before building an input (`apify actors info "<actor>" --input`); the fields below are the ones this skill relies on.

## Monitor inputs

| Actor | Turn the monitor on | Changes only | Drops only | Store name (default) | One record per |
|-------|--------------------|--------------|------------|----------------------|----------------|
| `myth84/walmart-search-scraper` | `"monitorPrices": true` | `"onlyChanges": true` | — | `monitorStoreName` (`walmart-price-monitor`) | keywords or URL, `site`, `language`, `sortBy`, price range; product pages: one record per site |
| `myth84/amazon-search-scraper` | `"monitorPrices": true` | `"onlyChanges": true` | — | `monitorStoreName` (`amazon-price-monitor`) | keywords or URL, `marketplace`, `sortBy`, price range, `department` |
| `myth84/ebay-search-scraper` | `"monitorPrices": true` | `"onlyChanges": true` | — | `monitorStoreName` (`ebay-price-monitor`) | keywords or URL, `marketplace`, `sortBy`, `condition`, `buyingFormat`, shipping and price filters |
| `myth84/etsy-search-scraper` | `"monitorPrices": true` | `"onlyChanges": true` | — | `monitorStoreName` (`etsy-price-monitor`) | keywords or URL, `locale`, price range, `freeShippingOnly` |
| `myth84/aliexpress-search-scraper` | `"monitorMode": "changes"` (or `"all"`) | `"monitorMode": "changes"` | `"onlyPriceDrops": true` | `monitorStoreName`, required, no default (store `aliexpress-monitor-<name>`) | keywords or URL, `country`, `currency`, `sortBy`, filters |

## Search inputs

| Actor | What to watch | Country or site | Sort for a stable set | Size |
|-------|---------------|-----------------|-----------------------|------|
| Walmart | `searchQueries`, `startUrls` (search or category URLs), `productUrls` (`/ip/` URLs or item IDs) | `site`: `US` (USD) or `CA` (CAD); `language` `en` or `fr` | `sortBy`: `price_low`, `price_high`, `best_seller`, `rating_high`, `new`; `priceMin` / `priceMax`; `includeSponsored` | `maxResults` per search (default 100, about 500 at most) |
| Amazon | `searchQueries`, `startUrls` | `marketplace`: `US`, `UK`, `DE`, `FR`, `IT`, `ES`, `MX`, `JP`, `CA` | `sortBy`: `price_low`, `price_high`, `avg_review`, `newest`, `popularity`; `priceMin` / `priceMax`; `includeSponsored` | `maxResults` per search (default 100, 20 result pages at most) |
| eBay | `searchQueries`, `startUrls` | `marketplace`: `US`, `UK`, `DE`, `FR`, `IT`, `ES`, `NL`, `CA`, `AU` | `sortBy`: `price-asc`, `price-desc`, `newly-listed`, `ending-soonest`; `condition` (`new`, `used`); `buyingFormat` (`buy-it-now`, `auction`); `priceMin` / `priceMax` | `maxResults` per search (default 100) |
| Etsy | `searchQueries`, `startUrls` | `locale`: empty (US), `uk`, `fr`, `de`, `es`, `it`, `nl`, `ie`, `ca`, `au`: a country site, not a currency | `priceMin` / `priceMax`, `freeShippingOnly`, `includeSponsored` | `maxResults` per search (default 60) |
| AliExpress | `searchQueries`, `startUrls` | `country` (ship-to, default `US`) and `currency` (default `USD`) | `sortBy`: `orders`, `price_asc`, `price_desc`; `priceMin` / `priceMax`, `minRating`, `minSold`, `freeShippingOnly` | `maxResults` per search (default 100) |

## Output fields

Every row: `platform`, `platformProductId`, `url`, `title`, `brand`, `currency`, `price`, `originalPrice`, `discountPercent`, `inStock`, `rating`, `reviewCount`, `soldCount`, `shippingFree`, `shippingCost`, `storeName`, `imageUrl`, `attributes`, `isSponsored`, `searchQuery`, `searchRank`, `viewCountryCode`, `scrapedAt`, and the monitor block:

| Field | Meaning |
|-------|---------|
| `changeType` | `new` (not in the previous record), `price_changed`, `unchanged` (returned only when changes-only is off) |
| `previousPrice` | price recorded by the previous run, same currency; null on `new` |
| `priceDelta` | `price - previousPrice`; negative on a drop |
| `priceDeltaPercent` | the same in percent of `previousPrice` |
| `attributes.priceDirection` | AliExpress only: `drop`, `rise` or `same` |

The compared price is `price`, the displayed item price; shipping (`shippingCost`) is never part of it. On Walmart and Amazon, a product shown without a price is reported `unchanged` and keeps its last known price. A product that leaves the results and comes back within 90 days is compared with its last price, not reported as new.

## Cost

Price per 1,000 results (event `result`), by Apify plan:

| Actor | Free | Starter | Scale | Business |
|-------|------|---------|-------|----------|
| Walmart | $1.50 | $1.49 | $1.19 | $0.99 |
| Amazon | $1.50 | $1.49 | $1.19 | $0.99 |
| eBay | $2.50 | $2.49 | $1.99 | $1.69 |
| Etsy | $2.00 | $1.99 | $1.59 | $1.29 |
| AliExpress | $1.80 | $1.79 | $1.49 | $1.19 |

Plus $0.00005 per run start. Compute, proxies and storage are included (nothing is passed on as platform usage). The Pricing tab of each Actor's Store page is the reference if these figures change.

- The reference run charges every compared product: `maxResults` × searches.
- Later runs with changes-only charge the new products and the price changes; with `onlyPriceDrops` (AliExpress), the drops only.
- A blocked or failed run charges the run start only.
- A charge cap (`maxTotalChargeUsd` in the API or an MCP `call-actor`) must be at least $0.05: these Actors refuse a lower cap.
