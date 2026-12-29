---
name: apify-myntra-scraper
description: "Track Myntra fashion products, prices, MRP, discounts, ratings, stock and reviews in India with the Apify Actor redomic/myntra-scraper. Search by category slug, keyword or filtered listing URL, fetch full product detail (description, attributes, seller, return/payment eligibility), read customer reviews without reviewer names, or monitor a scheduled search for new, changed or removed products. Returns flat INR rows with style ID, brand, title, priceAmount, mrpAmount, discountPercent, rating, stockBySize, availableSizes, colour variants, image URLs, offerEndsAt, review rows and monitor changeType. Use when the user asks for Myntra product prices, fashion catalogue exports, discount/stock monitoring, competitor price drops, brand assortment research or Myntra reviews. Pay per row ($3 per 1,000 results/changes), monitor bills only changes, no start fee."
metadata:
  category: data-extraction
  keywords: "myntra, myntra scraper, india fashion, fashion prices, product prices, mrp, discount, stock monitor, price monitor, ecommerce india, product reviews, fashion catalogue, retail data"
author: Redomic
author_url: https://apify.com/redomic
---

# Myntra products, prices, stock and reviews

Turn a Myntra fashion question into structured INR rows: one row per product in search/detail, one row per published review in reviews mode, or change rows in monitor mode.

Disclosure: the routed Actor, `redomic/myntra-scraper`, is built and monetised by this skill's author.

## Example prompts

Prompts this skill handles:

- "Compare Nike and Roadster men's sneakers under ₹2,000 on Myntra with ratings and discounts."
- "Track these 20 Myntra styles daily and tell me when price, rating or stock changes."
- "Summarise recent customer reviews for this kurti style."
- "How many men's T-shirts does this category hold, with price bands?"

Out of scope (the boundary):

- "Buy the product or apply coupons." The Actor only reads public product pages; no cart/checkout/login.
- "Collect reviewer identities or personal contact data." Reviews mode returns review text, rating and date without reviewer names.
- "Other fashion retailers (Ajio, Flipkart, Amazon, Nykaa)." This skill covers Myntra only; use another Actor for other stores.

## Prerequisites

- Apify account ([sign up](https://apify.com))
- Authentication via one of:
  - `apify login` (OAuth, if using the Apify CLI)
  - `APIFY_TOKEN` environment variable
  - Token from [Apify Console → Settings → Integrations](https://console.apify.com/settings/integrations)

## Actor routing

| User need | Actor ID | Tier | Best for |
|-----------|----------|------|----------|
| Myntra product search/catalogue, detail, reviews, price/stock monitor | `redomic/myntra-scraper` | community | Category/search search, style detail, review rows, scheduled monitor |
| Other fashion marketplaces | see another suitable Actor/skill | community | Not this skill |

`Tier` = `apify` (Apify-maintained, prefer) or `community` (third-party).

## Workflow

Copy this checklist and track progress:

```
Task Progress:
- [ ] Step 1: Choose mode and inputs (search/category vs style detail/reviews/monitor)
- [ ] Step 2: Set filters, maxItems and pincode
- [ ] Step 3: Estimate cost and confirm for large catalogue runs
- [ ] Step 4: Run, read STATUS/SUMMARY, fetch dataset
- [ ] Step 5: Validate coverage and deliver price/review table
```

### Step 1: Choose mode

- **Search** (`mode: "search"`, default) — `query` accepts a category slug (`cotton-kurtis`, `men-casual-shoes`, `men-tshirts`), a search term (`kurti`), or a Myntra listing URL. Use `queries` for a batch: each input is searched separately, deduplicated across inputs, and `maxItems` is one cap for the whole run. Filters: `minPrice`/`maxPrice` (INR), `minDiscount` (percent), `minRating`, `brands` (case-insensitive list), `sort` (`price_asc`, `price_desc`, `discount`, `popularity`, `new`, `Customer Rating`), `pincode` (6 digits, sent with the request). Deep categories: the Actor pages through 20 pages and slices the observed price range into bands until `maxItems`; set `maxItems` in the thousands to collect a whole category, or accept `partial` status when it stops at the cap.
- **Detail** (`mode: "detail"`) — `styleIds` and/or `productUrls` (product page or `/reviews/<id>` URLs; the ID is resolved from either). Adds description, material/care, fit, manufacturer, country, seller name/city/state, attributes, reviewCount, return/exchange/COD/EMI/pickup eligibility, return period, procurement time, bank offers and `offerEndsAt` when published.
- **Reviews** (`mode: "reviews"`) — same inputs (`styleIds`/`productUrls`); one row per published customer review, deduplicated by review ID, with rating, text, ISO date, helpful count and no reviewer name. A product listed twice is read once.
- **Monitor** (`mode: "monitor"`) — search-style inputs (`query` or `queries`) on a schedule; state is stored per exact input hash. First run establishes baseline, later runs return only new, changed or removed products. Changed rows list `changedFields` and old/new values; removed rows keep style ID, title and URL. Unchanged products and removed rows are not charged; a quiet rerun returns 0 rows and costs nothing.

### Step 2: Inputs and filters

Live schema wins for unusual fields; fetch it first if needed. Key inputs: `query`, `queries`, `styleIds`, `productUrls`, `sort`, `minPrice`, `maxPrice`, `minDiscount`, `minRating`, `brands`, `pincode`, `maxItems` (default 100; no hard low cap — set an explicit cap), `mode`. `minPrice`/`maxPrice`, `brands`, `minDiscount`, `minRating` are applied to returned rows in search/monitor; `pincode` affects delivery/availability context. Many search queries share one `maxItems` cap.

### Step 3: Cost and caps

Each delivered result costs **$0.003** ($3 per 1,000 rows) in search/detail/reviews, and each changed row in monitor costs the same $0.003. No start fee. The default `cotton-kurtis` run (up to 100 rows) costs at most **$0.30**, usually less; 1,000 rows = $3. Status rows, summary rows, failed inputs, unchanged monitor products and removed products are never charged; zero-row runs cost $0. Start with `maxItems` 10–20, show a sample, then scale. For catalogues above about 1,000 rows (or estimated cost above ~$5), state the cap and confirm; above ~$20 get explicit confirmation. Set a hard ceiling with `maxTotalChargeUsd` via API/MCP where available.

### Step 4: Run and read status

Fetch live schema:

```bash
apify actors info "redomic/myntra-scraper" --input --json \
  --user-agent apify-awesome-skills/apify-myntra-scraper 2>/dev/null
```

Examples:

```bash
apify actors call "redomic/myntra-scraper" \
  -i '{"mode":"search","query":"men-casual-shoes","brands":["Bata"],"minRating":4,"sort":"price_asc","maxItems":20}' \
  --json \
  --user-agent apify-awesome-skills/apify-myntra-scraper \
  2>/dev/null

apify actors call "redomic/myntra-scraper" \
  -i '{"mode":"detail","styleIds":["47331372"],"pincode":"560001"}' \
  --json \
  --user-agent apify-awesome-skills/apify-myntra-scraper \
  2>/dev/null

apify actors call "redomic/myntra-scraper" \
  -i '{"mode":"reviews","styleIds":["47331372","18250958"]}' \
  --json \
  --user-agent apify-awesome-skills/apify-myntra-scraper \
  2>/dev/null
```

Read rows from `defaultDatasetId`:

```bash
apify datasets get-items "DATASET_ID" --format json \
  --user-agent apify-awesome-skills/apify-myntra-scraper 2>/dev/null
```

Read the run's key-value `STATUS`/`SUMMARY` for per-input row counts, reasons, `partial` status, pages/products found and `bands` used. Status rows never enter the dataset and are never charged.

### Step 5: Deliver

- Report count, filters, `maxItems` cap and `STATUS` (especially `partial` with "category holds more; raise maxItems"). Don't present a capped/partial category export as the full category.
- Use INR (`priceCurrency`): distinguish `priceAmount` (current), `mrpAmount` (MRP), `discountAmount`/`discountPercent`/`discountLabel`, and `couponBestPrice` (search rows, when Myntra publishes it). `onSale` equivalent is discount fields; report the basis.
- Flag `isSponsored` placements so ads are not read as organic ranking. Products with no ratings omit `rating`/`ratingCount` rather than zero.
- In detail mode, present `offerEndsAt` carefully (ISO UTC; absent when no end time) and distinguish published eligibility fields (`isReturnable`, `isExchangeable`, `codAvailable`, `emiAvailable`, etc.).
- Reviews mode: deduplicated reviews, no reviewer names; check `STATUS` if a style has no reviews or a page fails.
- Monitor: first run is baseline; later rows carry `changeType` (`new`/`changed`/`removed`), `changedFields`, `previousValues` where provided. Quiet run is healthy and free; removed rows only carry style ID/title/URL.

## Output fields (verified names)

Common/search/detail rows: `id`, `styleId`, `query`, `title`, `brand`, `url`, `priceAmount`, `priceCurrency` (`INR`), `mrpAmount`, `discountAmount`, `discountPercent`, `discountLabel`, `couponBestPrice` (search, when published), `rating`, `ratingCount`, `reviewCount`, `inStock`, `isSponsored`, `availableSizes`, `sizes`, `stockBySize`, `totalStock`, `colourVariantsCount`, `colourVariants`, `imageUrl`, `imageCount`, `imageUrls`, `primaryColour`, `gender`, `articleType`, `subCategory`, `masterCategory`, `catalogDate`, `skuId`, `scrapedAt`. Detail adds `description`, `materialCare`, `sizeFit`, `manufacturer`, `countryOfOrigin`, `sellerName`, `sellerCity`, `sellerState`, `attributeCount`, `attributes`, `offerEndsAt`, `isReturnable`, `isExchangeable`, `codAvailable`, `emiAvailable`, `openBoxPickupAvailable`, `returnPeriodDays`, `returnDescriptors`, `procurementTimeInDays`, `bankOffers` (only when published). Reviews rows: `reviewId`, `reviewText`, `reviewDate`, `helpfulCount`, `rating`, `productId`/`styleId` input context; reviewer names never emitted. Monitor rows add `changeType` (`new`, `changed`, `removed`), `changedFields`, `previousValues`.

## Troubleshooting and honest limits

- **No rows / partial runs:** check `STATUS`; it names the input and reason (no products for query, filters removed everything, dead style/product ID, page not served, or `partial` because the category holds more than `maxItems`). Rows are never silently replaced by a status message. Widen filters or raise `maxItems`; for huge categories use price bands or multiple brand queries.
- **Blocked pages:** Myntra can refuse requests; proxy is on by default. If a page is not served, the run fails or reports it in `STATUS`/`partial`; retry later or adjust proxy/cap. Don't treat an empty/failed input as proof no products exist.
- **Missing fields:** when Myntra does not publish a rating, discount end, seller or attribute, the field is absent or empty — not zero/inferred. `rating`/`ratingCount` are omitted for products awaiting first rating.
- **Price/stock are a snapshot:** values are valid at `scrapedAt`; the Actor promises no future price/stock. Use monitor mode for changes, and note discount `offerEndsAt` can expire between runs.
- **Reviews:** reviewer names are never emitted, and reviews mode returns only published public reviews. A review row's `rating` is the customer star rating, not the product average; `reviewDate` is ISO date and `helpfulCount` is an upvote count.
- **Monitor state:** keyed by exact input (queries/options); changing filters starts a fresh baseline. A quiet rerun is 0 rows and $0. Removed products are free. Use `maxItems` caps consistent between runs so the baseline covers the same scope.
- **Scope:** public Myntra India catalogue only; no checkout, coupons, personal customer data or other marketplaces.
